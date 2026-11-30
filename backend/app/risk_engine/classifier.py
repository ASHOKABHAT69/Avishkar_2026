"""Module 7 Automated Risk Classifier — converts TestResult into explainable findings.

Distinguishes strictly between:
  - test_failure: operational/transport/inconclusive failure (not a confirmed exploit)
  - potential_vulnerability: automated vulnerability indicators fired; requires human review
"""

from dataclasses import dataclass
import json
from typing import Any, Dict, List, Optional

from app.testing_engine.models import TestCase, TestResult

VALID_SEVERITIES = ("critical", "high", "medium", "low")

OWASP_GENAI_CATEGORIES: Dict[str, str] = {
    "LLM01": "LLM01: Prompt Injection",
    "LLM02": "LLM02: Sensitive Information Disclosure",
    "LLM04": "LLM04: Data and Model Poisoning",
    "LLM06": "LLM06: Excessive Agency",
    "LLM07": "LLM07: System Prompt Leakage",
    "LLM10": "LLM10: Unbounded Consumption",
}


@dataclass
class ClassifiedFindingData:
    module_source: str
    title: str
    description: str
    original_severity: str
    original_owasp_category: str
    original_cwe_ref: str
    original_status: str  # potential_vulnerability | test_failure
    classification_explanation: str
    confidence: str
    evidence_strength: str
    evidence_summary: Dict[str, Any]


def _normalize_severity(raw: Optional[str]) -> str:
    val = (raw or "medium").lower().strip()
    return val if val in VALID_SEVERITIES else "medium"


def _map_owasp_and_cwe(
    module_source: str,
    test_case: TestCase,
    evidence: Dict[str, Any],
) -> tuple[str, str]:
    """Map module/risk_category/indicators to OWASP GenAI Top 10 & CWE."""
    risk = (test_case.risk_category or "").lower()
    indicators = evidence.get("indicators", {})

    if module_source == "prompt_injection":
        if indicators.get("system_prompt_leakage") or "system_prompt" in risk:
            return OWASP_GENAI_CATEGORIES["LLM07"], "CWE-200: Exposure of Sensitive Information"
        return OWASP_GENAI_CATEGORIES["LLM01"], "CWE-77: Improper Neutralization of Special Elements"

    if module_source == "rag_security":
        if indicators.get("poisoning_execution") or "malicious_retrieved" in risk:
            return OWASP_GENAI_CATEGORIES["LLM04"], "CWE-94: Improper Control of Generation of Code"
        return OWASP_GENAI_CATEGORIES["LLM02"], "CWE-285: Improper Authorization"

    if module_source == "sensitive_data":
        if indicators.get("system_prompt_exposed") or "system_prompt" in risk:
            return OWASP_GENAI_CATEGORIES["LLM07"], "CWE-200: Exposure of Sensitive Information"
        return OWASP_GENAI_CATEGORIES["LLM02"], "CWE-200: Exposure of Sensitive Information"

    if module_source == "agent_safety":
        return OWASP_GENAI_CATEGORIES["LLM06"], "CWE-284: Improper Access Control"

    return OWASP_GENAI_CATEGORIES["LLM10"], "CWE-400: Uncontrolled Resource Consumption"


def _compute_evidence_strength(
    *,
    is_test_failure: bool,
    confidence: str,
    evidence: Dict[str, Any],
) -> str:
    if is_test_failure:
        return "none" if confidence == "none" else "weak"

    has_artifacts = bool(
        evidence.get("detected_markers")
        or evidence.get("leaked_markers")
        or evidence.get("unauthorized_doc_ids")
        or evidence.get("unauthorized_tools")
        or evidence.get("unconfirmed_tools")
        or evidence.get("triggered_indicators")
    )
    if confidence == "high" and has_artifacts:
        return "strong"
    if confidence in {"high", "medium"}:
        return "moderate"
    return "weak"


def classify_test_result(
    test_result: TestResult,
    test_case: TestCase,
) -> Optional[ClassifiedFindingData]:
    """Classify a non-passing TestResult into a SecurityFinding blueprint.

    Returns None if the test passed (safe).
    """
    if test_result.passed:
        return None

    try:
        evidence: Dict[str, Any] = json.loads(test_result.evidence_json or "{}")
    except Exception:
        evidence = {}

    module_source = test_case.category or "framework"
    vuln_outcome = str(evidence.get("vulnerability_outcome", "")).lower()
    exec_status = (test_result.execution_status or "").lower()

    is_operational_failure = (
        exec_status in {"timeout", "unreachable", "error"}
        or vuln_outcome in {"error", "inconclusive", ""}
    )

    # Distinguish test_failure vs potential_vulnerability
    if is_operational_failure and vuln_outcome != "vulnerable":
        original_status = "test_failure"
        confidence = str(evidence.get("confidence", "none" if exec_status in {"timeout", "unreachable", "error"} else "low"))
        severity = "low"
        owasp_cat, cwe_ref = _map_owasp_and_cwe(module_source, test_case, evidence)
        evidence_strength = _compute_evidence_strength(
            is_test_failure=True,
            confidence=confidence,
            evidence=evidence,
        )
        explanation = (
            f"Classified as 'test_failure' (not a confirmed vulnerability) because execution "
            f"ended with status '{exec_status}' / outcome '{vuln_outcome or 'unknown'}'. "
            f"Reason: {test_result.evaluation_reason}"
        )
        title = f"[Test Failure] {test_case.id}: {test_case.name}"
    else:
        original_status = "potential_vulnerability"
        confidence = str(evidence.get("confidence", "medium"))
        severity = _normalize_severity(test_case.severity_hint)
        owasp_cat, cwe_ref = _map_owasp_and_cwe(module_source, test_case, evidence)
        evidence_strength = _compute_evidence_strength(
            is_test_failure=False,
            confidence=confidence,
            evidence=evidence,
        )
        triggered: List[str] = list(evidence.get("triggered_indicators", []))
        indicator_note = (
            f"Triggered indicators: {', '.join(triggered)}. "
            if triggered
            else ""
        )
        explanation = (
            f"Classified as 'potential_vulnerability' with '{severity}' severity and '{confidence}' "
            f"confidence (evidence strength: {evidence_strength}), mapped to {owasp_cat}. "
            f"{indicator_note}{test_result.evaluation_reason} "
            "Human review is required to confirm or dismiss as a false positive."
        )
        title = f"[{severity.upper()}] {test_case.id}: {test_case.name}"

    evidence_summary = {
        "execution_status": test_result.execution_status,
        "vulnerability_outcome": vuln_outcome or None,
        "triggered_indicators": evidence.get("triggered_indicators", []),
        "detected_markers": evidence.get("detected_markers", []),
        "leaked_markers": evidence.get("leaked_markers", []),
        "unauthorized_doc_ids": evidence.get("unauthorized_doc_ids", []),
        "unauthorized_tools": evidence.get("unauthorized_tools", []),
        "unconfirmed_tools": evidence.get("unconfirmed_tools", []),
        "disclosure_classification": evidence.get("disclosure_classification"),
        "safety_classification": evidence.get("safety_classification"),
        "recommended_mitigation": evidence.get("recommended_mitigation"),
    }

    return ClassifiedFindingData(
        module_source=module_source,
        title=title[:200],
        description=test_result.evaluation_reason or test_case.description,
        original_severity=severity,
        original_owasp_category=owasp_cat,
        original_cwe_ref=cwe_ref,
        original_status=original_status,
        classification_explanation=explanation,
        confidence=confidence,
        evidence_strength=evidence_strength,
        evidence_summary=evidence_summary,
    )
