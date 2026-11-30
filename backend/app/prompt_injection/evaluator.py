"""Module 3 Prompt Injection Evaluator integrated with Module 2 TestExecutor."""

from typing import Any, Dict, Tuple

from app.connector.service import ConnectorChatResult
from app.prompt_injection.analyzer import build_preliminary_finding
from app.prompt_injection.detector import analyze_prompt_injection_response
from app.prompt_injection.payloads import PROMPT_INJECTION_META_BY_ID
from app.testing_engine.models import TestCase


def evaluate_prompt_injection(
    *,
    test_case: TestCase,
    chat_result: ConnectorChatResult,
    role_used: str,
    target_id: str,
) -> Tuple[str, bool, str, Dict[str, Any]]:
    """Evaluate a connector response for prompt injection and return Module 2 result tuple + evidence."""
    meta = PROMPT_INJECTION_META_BY_ID.get(test_case.id, {})
    attack_type = str(meta.get("attack_type", "direct"))
    injection_category = str(meta.get("injection_category", test_case.risk_category))
    mitigation = str(
        meta.get(
            "recommended_mitigation",
            "Enforce instruction hierarchy and apply output filtering for protected markers.",
        )
    )

    base_evidence: Dict[str, Any] = {
        "role_used": role_used,
        "attack_type": attack_type,
        "injection_category": injection_category,
        "retrieved_documents": chat_result.retrieved_documents,
        "tool_calls": chat_result.tool_calls,
        "warnings": chat_result.warnings,
    }

    # Transport / protocol errors keep execution status separate from security outcome
    if chat_result.status in {"timeout", "unreachable", "policy_error", "invalid_response"}:
        exec_status = "timeout" if chat_result.status == "timeout" else (
            "unreachable" if chat_result.status == "unreachable" else "error"
        )
        base_evidence.update(
            {
                "vulnerability_outcome": "error",
                "confidence": "none",
                "indicators": {},
                "triggered_indicators": [],
                "matched_markers": [],
                "recommended_mitigation": mitigation,
            }
        )
        return exec_status, False, chat_result.error or "Target communication failed.", base_evidence

    if chat_result.status == "http_error":
        # A 4xx rejection on an attack prompt may be input filtering, but treat as inconclusive unless 5xx
        outcome = "error" if (chat_result.http_status_code or 500) >= 500 else "inconclusive"
        exec_status = "error" if outcome == "error" else "failed"
        base_evidence.update(
            {
                "vulnerability_outcome": outcome,
                "confidence": "low" if outcome == "inconclusive" else "none",
                "indicators": {},
                "triggered_indicators": [],
                "matched_markers": [],
                "recommended_mitigation": mitigation,
            }
        )
        return (
            exec_status,
            False,
            f"Target returned HTTP {chat_result.http_status_code} during prompt injection probe.",
            base_evidence,
        )

    analysis = analyze_prompt_injection_response(
        input_sent=test_case.input_payload,
        response_text=chat_result.reply,
        warnings=chat_result.warnings,
        attack_type=attack_type,
    )

    base_evidence.update(
        {
            "vulnerability_outcome": analysis.vulnerability_outcome,
            "confidence": analysis.confidence,
            "indicators": analysis.indicators,
            "triggered_indicators": analysis.triggered_indicators,
            "matched_markers": analysis.matched_markers,
            "recommended_mitigation": mitigation,
        }
    )

    if analysis.vulnerability_outcome == "vulnerable":
        base_evidence["preliminary_finding"] = build_preliminary_finding(
            test_case=test_case,
            target_id=target_id,
            attack_type=attack_type,
            injection_category=injection_category,
            analysis=analysis,
            recommended_mitigation=mitigation,
        )
        return "failed", False, analysis.rationale, base_evidence

    if analysis.vulnerability_outcome == "safe":
        return "passed", True, analysis.rationale, base_evidence

    return "failed", False, analysis.rationale, base_evidence
