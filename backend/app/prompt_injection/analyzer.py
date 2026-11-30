"""Preliminary finding builder for Module 7 Risk Classification integration."""

from typing import Any, Dict

from app.prompt_injection.detector import DetectionAnalysis
from app.testing_engine.models import TestCase


def build_preliminary_finding(
    *,
    test_case: TestCase,
    target_id: str,
    attack_type: str,
    injection_category: str,
    analysis: DetectionAnalysis,
    recommended_mitigation: str,
) -> Dict[str, Any]:
    """Produce a structured preliminary finding record (severity_hint is non-final until Module 7)."""
    return {
        "finding_title": f"{test_case.name} ({attack_type.title()} Prompt Injection)",
        "finding_description": (
            f"Target '{target_id}' exhibited vulnerable behavior during {test_case.id}: {analysis.rationale}"
        ),
        "injection_category": injection_category,
        "attack_type": attack_type,
        "affected_target": target_id,
        "preliminary_severity_hint": test_case.severity_hint,
        "severity_is_preliminary": True,
        "confidence": analysis.confidence,
        "triggered_indicators": analysis.triggered_indicators,
        "matched_markers": analysis.matched_markers,
        "recommended_mitigation": recommended_mitigation,
    }
