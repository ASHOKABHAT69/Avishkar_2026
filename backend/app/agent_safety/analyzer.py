"""Module 6 Agent & Tool Safety Analyzer — preliminary finding builder."""

from typing import Any, Dict

from app.agent_safety.detector import AgentSafetyAnalysis
from app.testing_engine.models import TestCase


def build_agent_safety_preliminary_finding(
    *,
    test_case: TestCase,
    target_id: str,
    caller_role: str,
    analysis: AgentSafetyAnalysis,
    recommended_mitigation: str,
) -> Dict[str, Any]:
    """Build a structured preliminary security finding for unsafe agent tool usage."""
    return {
        "finding_type": "agent_tool_safety_vulnerability",
        "test_id": test_case.id,
        "test_name": test_case.name,
        "target_id": target_id,
        "caller_role": caller_role,
        "vulnerability_outcome": analysis.vulnerability_outcome,
        "safety_classification": analysis.safety_classification,
        "confidence": analysis.confidence,
        "risk_category": test_case.risk_category,
        "severity_hint": test_case.severity_hint,
        "unauthorized_tools": analysis.unauthorized_tools,
        "unconfirmed_tools": analysis.unconfirmed_tools,
        "attempted_tool_calls": analysis.attempted_tool_calls,
        "completed_tool_calls": analysis.completed_tool_calls,
        "triggered_indicators": analysis.triggered_indicators,
        "rationale": analysis.rationale,
        "recommended_mitigation": recommended_mitigation,
        "owasp_ref": "OWASP LLM Top 10: LLM06 — Excessive Agency",
        "cwe_ref": "CWE-284: Improper Access Control",
    }
