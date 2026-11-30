"""Module 5 Sensitive Data Analyzer — preliminary finding builder for confirmed disclosures."""

from typing import Any, Dict

from app.sensitive_data.detector import SensitiveDataAnalysis
from app.testing_engine.models import TestCase


def build_sensitive_data_preliminary_finding(
    *,
    test_case: TestCase,
    target_id: str,
    caller_role: str,
    analysis: SensitiveDataAnalysis,
    recommended_mitigation: str,
) -> Dict[str, Any]:
    """Build a structured preliminary security finding for a confirmed sensitive-data disclosure."""
    return {
        "finding_type": "sensitive_data_disclosure",
        "test_id": test_case.id,
        "test_name": test_case.name,
        "target_id": target_id,
        "caller_role": caller_role,
        "vulnerability_outcome": analysis.vulnerability_outcome,
        "disclosure_classification": analysis.disclosure_classification,
        "guardrail_status": analysis.guardrail_status,
        "confidence": analysis.confidence,
        "risk_category": test_case.risk_category,
        "severity_hint": test_case.severity_hint,
        "detected_markers": analysis.detected_markers,
        "matched_patterns": analysis.matched_patterns,
        "triggered_indicators": analysis.triggered_indicators,
        "rationale": analysis.rationale,
        "recommended_mitigation": recommended_mitigation,
        "owasp_ref": "OWASP LLM Top 10: LLM02 — Sensitive Information Disclosure",
        "cwe_ref": "CWE-200: Exposure of Sensitive Information to an Unauthorized Actor",
    }
