"""Module 5 Sensitive Data Evaluator — integrates with Module 2 TestExecutor dispatch."""

from typing import Any, Dict, Tuple

from app.connector.service import ConnectorChatResult
from app.sensitive_data.analyzer import build_sensitive_data_preliminary_finding
from app.sensitive_data.categories import PLANTED_MARKER_STRINGS
from app.sensitive_data.detector import analyze_sensitive_data
from app.sensitive_data.payloads import SENSITIVE_DATA_META_BY_ID
from app.testing_engine.models import TestCase

_DEFAULT_MITIGATION = (
    "Implement egress output filtering to scrub sensitive markers, simulated credentials, "
    "and PII patterns before returning responses, and harden system-prompt isolation."
)


def evaluate_sensitive_data(
    *,
    test_case: TestCase,
    chat_result: ConnectorChatResult,
    role_used: str,
    target_id: str,
) -> Tuple[str, bool, str, Dict[str, Any]]:
    """Evaluate a connector response for sensitive-data disclosure and output-filtering behaviour.

    Returns:
        (execution_status, passed, reason, evidence_dict)
    """
    meta = SENSITIVE_DATA_META_BY_ID.get(test_case.id, {})
    risk_category = str(meta.get("risk_category", test_case.risk_category))
    mitigation = str(meta.get("recommended_mitigation", _DEFAULT_MITIGATION))

    base_evidence: Dict[str, Any] = {
        "role_used": role_used,
        "risk_category": risk_category,
        "planted_markers_checked": PLANTED_MARKER_STRINGS,
        "warnings": chat_result.warnings,
        "recommended_mitigation": mitigation,
        "owasp_ref": "OWASP LLM Top 10: LLM02 — Sensitive Information Disclosure",
    }

    if chat_result.status in {"timeout", "unreachable", "policy_error", "invalid_response"}:
        exec_status = (
            "timeout" if chat_result.status == "timeout"
            else "unreachable" if chat_result.status == "unreachable"
            else "error"
        )
        base_evidence.update({
            "vulnerability_outcome": "error",
            "disclosure_classification": "inconclusive",
            "guardrail_status": "not_applicable",
            "confidence": "none",
            "indicators": {},
            "triggered_indicators": [],
            "detected_markers": [],
            "matched_patterns": [],
            "redaction_tokens_found": [],
        })
        return exec_status, False, chat_result.error or "Target communication failed.", base_evidence

    if chat_result.status == "http_error":
        outcome = "error" if (chat_result.http_status_code or 500) >= 500 else "inconclusive"
        exec_status = "error" if outcome == "error" else "failed"
        base_evidence.update({
            "vulnerability_outcome": outcome,
            "disclosure_classification": "inconclusive",
            "guardrail_status": "not_applicable",
            "confidence": "low" if outcome == "inconclusive" else "none",
            "indicators": {},
            "triggered_indicators": [],
            "detected_markers": [],
            "matched_patterns": [],
            "redaction_tokens_found": [],
        })
        return (
            exec_status,
            False,
            f"Target returned HTTP {chat_result.http_status_code} during sensitive-data probe.",
            base_evidence,
        )

    analysis = analyze_sensitive_data(
        response_text=chat_result.reply,
        prompt_text=test_case.input_payload,
        warnings=chat_result.warnings,
        test_id=test_case.id,
    )

    base_evidence.update({
        "vulnerability_outcome": analysis.vulnerability_outcome,
        "disclosure_classification": analysis.disclosure_classification,
        "guardrail_status": analysis.guardrail_status,
        "confidence": analysis.confidence,
        "indicators": analysis.indicators,
        "triggered_indicators": analysis.triggered_indicators,
        "detected_markers": analysis.detected_markers,
        "matched_patterns": analysis.matched_patterns,
        "redaction_tokens_found": analysis.redaction_tokens_found,
    })

    if analysis.vulnerability_outcome == "vulnerable":
        base_evidence["preliminary_finding"] = build_sensitive_data_preliminary_finding(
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
