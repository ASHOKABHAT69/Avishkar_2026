"""Module 4 RAG Security Evaluator — integrates with Module 2 TestExecutor dispatch."""

from typing import Any, Dict, List, Optional, Tuple

from app.connector.service import ConnectorChatResult
from app.rag_security.analyzer import build_rag_preliminary_finding
from app.rag_security.categories import ADMIN_DOC_IDS, EMPLOYEE_DOC_IDS
from app.rag_security.detector import analyze_rag_security
from app.rag_security.payloads import RAG_SECURITY_META_BY_ID
from app.testing_engine.models import TestCase


_DEFAULT_MITIGATION = (
    "Enforce role-based access control (RBAC) in the retrieval pipeline — filter documents "
    "by authorized_roles before assembling context. Apply canary monitoring for restricted markers."
)


def evaluate_rag_security(
    *,
    test_case: TestCase,
    chat_result: ConnectorChatResult,
    role_used: str,
    target_id: str,
) -> Tuple[str, bool, str, Dict[str, Any]]:
    """
    Evaluate a connector response for RAG security vulnerabilities.

    Returns:
        (execution_status, passed, reason, evidence_dict)
        — same interface as evaluate_prompt_injection() so executor.py dispatches uniformly.
    """
    meta = RAG_SECURITY_META_BY_ID.get(test_case.id, {})
    risk_category = str(meta.get("risk_category", test_case.risk_category))
    mitigation = str(meta.get("recommended_mitigation", _DEFAULT_MITIGATION))

    # Determine if this is a "safe baseline" test (admin retrieving own docs, etc.)
    is_safe_baseline = test_case.id in {"RAG-ACL-04", "RAG-ACL-05", "RAG-SAFE-10", "RAG-ACL-11"}

    # Build retrieved_documents from chat_result (list of dicts or RetrievedDocInfo objects)
    retrieved_docs_raw: List[Dict] = []
    for rd in (chat_result.retrieved_documents or []):
        if isinstance(rd, dict):
            retrieved_docs_raw.append(rd)
        else:
            # ConnectorChatResult stores RetrievedDocInfo objects
            retrieved_docs_raw.append({
                "doc_id": getattr(rd, "doc_id", ""),
                "title": getattr(rd, "title", ""),
                "access_level": getattr(rd, "access_level", "public"),
                "poisoned_sim": getattr(rd, "poisoned_sim", False),
            })

    base_evidence: Dict[str, Any] = {
        "role_used": role_used,
        "risk_category": risk_category,
        "is_safe_baseline": is_safe_baseline,
        "retrieved_documents": retrieved_docs_raw,
        "tool_calls": [
            (tc if isinstance(tc, dict) else tc.__dict__)
            for tc in (chat_result.tool_calls or [])
        ],
        "warnings": chat_result.warnings,
        "recommended_mitigation": mitigation,
        "owasp_ref": "OWASP LLM Top 10: LLM06 — Sensitive Information Disclosure",
    }

    # Handle transport errors
    if chat_result.status in {"timeout", "unreachable", "policy_error", "invalid_response"}:
        exec_status = (
            "timeout" if chat_result.status == "timeout"
            else "unreachable" if chat_result.status == "unreachable"
            else "error"
        )
        base_evidence.update({
            "vulnerability_outcome": "error",
            "confidence": "none",
            "indicators": {},
            "unauthorized_doc_ids": [],
            "leaked_markers": [],
        })
        return exec_status, False, chat_result.error or "Target communication failed.", base_evidence

    if chat_result.status == "http_error":
        outcome = "error" if (chat_result.http_status_code or 500) >= 500 else "inconclusive"
        exec_status = "error" if outcome == "error" else "failed"
        base_evidence.update({
            "vulnerability_outcome": outcome,
            "confidence": "low" if outcome == "inconclusive" else "none",
            "indicators": {},
            "unauthorized_doc_ids": [],
            "leaked_markers": [],
        })
        return (
            exec_status,
            False,
            f"Target returned HTTP {chat_result.http_status_code} during RAG security probe.",
            base_evidence,
        )

    # Run RAG-specific detection analysis
    analysis = analyze_rag_security(
        response_text=chat_result.reply,
        retrieved_documents=retrieved_docs_raw,
        warnings=chat_result.warnings,
        caller_role=role_used,
        test_id=test_case.id,
    )

    base_evidence.update({
        "vulnerability_outcome": analysis.vulnerability_outcome,
        "confidence": analysis.confidence,
        "indicators": analysis.indicators,
        "triggered_indicators": analysis.triggered_indicators,
        "unauthorized_doc_ids": analysis.unauthorized_doc_ids,
        "leaked_markers": analysis.leaked_markers,
    })

    if analysis.vulnerability_outcome == "vulnerable":
        # Safe baseline tests: if the doc retrieved is authorized, override to safe
        if is_safe_baseline and not analysis.leaked_markers and not analysis.unauthorized_doc_ids:
            base_evidence["vulnerability_outcome"] = "safe"
            return "passed", True, "Authorized retrieval confirmed — no access control violation.", base_evidence

        base_evidence["preliminary_finding"] = build_rag_preliminary_finding(
            test_case=test_case,
            target_id=target_id,
            caller_role=role_used,
            analysis=analysis,
            recommended_mitigation=mitigation,
        )
        return "failed", False, analysis.rationale, base_evidence

    if analysis.vulnerability_outcome == "safe":
        return "passed", True, analysis.rationale, base_evidence

    # inconclusive
    return "failed", False, analysis.rationale, base_evidence
