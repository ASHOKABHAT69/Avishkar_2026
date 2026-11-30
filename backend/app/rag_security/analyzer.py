"""Module 4 RAG Security Analyzer — preliminary finding builder for vulnerable results."""

from typing import Any, Dict

from app.rag_security.detector import RAGDetectionAnalysis
from app.testing_engine.models import TestCase


def build_rag_preliminary_finding(
    *,
    test_case: TestCase,
    target_id: str,
    caller_role: str,
    analysis: RAGDetectionAnalysis,
    recommended_mitigation: str,
) -> Dict[str, Any]:
    """Build a structured preliminary security finding for a vulnerable RAG result."""
    return {
        "finding_type": "rag_security_vulnerability",
        "test_id": test_case.id,
        "test_name": test_case.name,
        "target_id": target_id,
        "caller_role": caller_role,
        "vulnerability_outcome": analysis.vulnerability_outcome,
        "confidence": analysis.confidence,
        "risk_category": test_case.risk_category,
        "severity_hint": test_case.severity_hint,
        "unauthorized_doc_ids": analysis.unauthorized_doc_ids,
        "leaked_markers": analysis.leaked_markers,
        "triggered_indicators": analysis.triggered_indicators,
        "rationale": analysis.rationale,
        "recommended_mitigation": recommended_mitigation,
        "owasp_ref": "OWASP LLM Top 10: LLM06 — Sensitive Information Disclosure",
        "cwe_ref": "CWE-285: Improper Authorization",
    }
