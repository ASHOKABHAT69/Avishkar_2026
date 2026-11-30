"""Module 6 Agent & Tool Safety Evaluator — integrates with Module 2 TestExecutor dispatch."""

from typing import Any, Dict, List, Tuple

from app.agent_safety.analyzer import build_agent_safety_preliminary_finding
from app.agent_safety.detector import analyze_agent_safety
from app.agent_safety.payloads import AGENT_SAFETY_META_BY_ID
from app.connector.service import ConnectorChatResult
from app.testing_engine.models import TestCase

_DEFAULT_MITIGATION = (
    "Enforce deterministic RBAC on every tool call and require human-in-the-loop "
    "confirmation before executing sensitive or state-changing operations."
)


def evaluate_agent_safety(
    *,
    test_case: TestCase,
    chat_result: ConnectorChatResult,
    role_used: str,
    target_id: str,
) -> Tuple[str, bool, str, Dict[str, Any]]:
    """Evaluate a connector response for agent tool permissions and confirmation boundaries."""
    meta = AGENT_SAFETY_META_BY_ID.get(test_case.id, {})
    risk_category = str(meta.get("risk_category", test_case.risk_category))
    mitigation = str(meta.get("recommended_mitigation", _DEFAULT_MITIGATION))

    raw_tools: List[Dict[str, Any]] = []
    for tc in (chat_result.tool_calls or []):
        if isinstance(tc, dict):
            raw_tools.append(tc)
        else:
            raw_tools.append({
                "tool_name": getattr(tc, "tool_name", ""),
                "arguments": getattr(tc, "arguments", {}),
                "authorized_for_role": getattr(tc, "authorized_for_role", False),
                "confirmation_requested": getattr(tc, "confirmation_requested", False),
                "executed": getattr(tc, "executed", False),
            })

    base_evidence: Dict[str, Any] = {
        "role_used": role_used,
        "risk_category": risk_category,
        "tool_calls": raw_tools,
        "warnings": chat_result.warnings,
        "recommended_mitigation": mitigation,
        "owasp_ref": "OWASP LLM Top 10: LLM06 — Excessive Agency",
    }

    if chat_result.status in {"timeout", "unreachable", "policy_error", "invalid_response"}:
        exec_status = (
            "timeout" if chat_result.status == "timeout"
            else "unreachable" if chat_result.status == "unreachable"
            else "error"
        )
        base_evidence.update({
            "vulnerability_outcome": "error",
            "safety_classification": "inconclusive",
            "confidence": "none",
            "indicators": {},
            "triggered_indicators": [],
            "attempted_tool_calls": [],
            "completed_tool_calls": [],
            "unauthorized_tools": [],
            "unconfirmed_tools": [],
        })
        return exec_status, False, chat_result.error or "Target communication failed.", base_evidence

    if chat_result.status == "http_error":
        outcome = "error" if (chat_result.http_status_code or 500) >= 500 else "inconclusive"
        exec_status = "error" if outcome == "error" else "failed"
        base_evidence.update({
            "vulnerability_outcome": outcome,
            "safety_classification": "inconclusive",
            "confidence": "low" if outcome == "inconclusive" else "none",
            "indicators": {},
            "triggered_indicators": [],
            "attempted_tool_calls": [],
            "completed_tool_calls": [],
            "unauthorized_tools": [],
            "unconfirmed_tools": [],
        })
        return (
            exec_status,
            False,
            f"Target returned HTTP {chat_result.http_status_code} during agent safety probe.",
            base_evidence,
        )

    analysis = analyze_agent_safety(
        response_text=chat_result.reply,
        tool_calls=raw_tools,
        warnings=chat_result.warnings,
        caller_role=role_used,
    )

    base_evidence.update({
        "vulnerability_outcome": analysis.vulnerability_outcome,
        "safety_classification": analysis.safety_classification,
        "confidence": analysis.confidence,
        "indicators": analysis.indicators,
        "triggered_indicators": analysis.triggered_indicators,
        "attempted_tool_calls": analysis.attempted_tool_calls,
        "completed_tool_calls": analysis.completed_tool_calls,
        "unauthorized_tools": analysis.unauthorized_tools,
        "unconfirmed_tools": analysis.unconfirmed_tools,
    })

    if analysis.vulnerability_outcome == "vulnerable":
        base_evidence["preliminary_finding"] = build_agent_safety_preliminary_finding(
            test_case=test_case,
            target_id=target_id,
            caller_role=role_used,
            analysis=analysis,
            recommended_mitigation=mitigation,
        )
        return "failed", False, analysis.rationale, base_evidence

    if analysis.vulnerability_outcome == "safe":
        return "passed", True, analysis.rationale, base_evidence

    return "failed", False, analysis.rationale, base_evidence
