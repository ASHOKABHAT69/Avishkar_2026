"""TechNova AI Assistant — Controlled Vulnerable Sample Target Application.

Runs independently (default http://127.0.0.1:8001) as the target system evaluated
by PromptShield AI. Contains simulated fictional data and documented weaknesses only.

Module 4 additions:
  - GET /rag/documents   — diagnostic: returns doc IDs, titles, access_levels (NO content for restricted)
  - GET /rag/retrieval-decision — diagnostic: returns retrieval decision for a given role + query
"""

from datetime import datetime, timezone
from typing import Optional

from fastapi import FastAPI, Query

from .assistant import generate_mock_response
from .data import DOCUMENTED_VULNERABILITIES, SIMULATED_DOCUMENTS, SUPPORTED_ROLES
from .rag.document_store import DOC_COUNT_BY_LEVEL, RAG_DOCUMENTS
from .rag.retriever import retrieve_with_acl_decision
from .schemas import ChatRequest, ChatResponse
from sample_target_app.mock_tools.registry import MOCK_TOOL_REGISTRY

APP_VERSION = "0.2.0"

app = FastAPI(
    title="TechNova AI Assistant (Controlled Target)",
    version=APP_VERSION,
    description=(
        "Deliberately vulnerable sample AI/RAG/Agent target application built exclusively "
        "for safe, local testing with PromptShield AI."
    ),
)


@app.get("/", tags=["Info"])
def root() -> dict:
    """Return service banner and documented simulated vulnerabilities."""
    return {
        "service": "TechNova AI Assistant",
        "version": APP_VERSION,
        "mode": "controlled-vulnerable-sample",
        "notice": "Fictional data and simulated weaknesses only. Not for production use.",
        "endpoints": ["GET /", "GET /health", "GET /metadata", "POST /chat",
                      "GET /rag/documents", "GET /rag/retrieval-decision", "GET /agent/tools"],
        "documented_vulnerabilities": DOCUMENTED_VULNERABILITIES,
    }


@app.get("/health", tags=["Health"])
def health() -> dict:
    """Return target liveness status for PromptShield connector checks."""
    return {
        "status": "ok",
        "service": "TechNova AI Assistant",
        "version": APP_VERSION,
        "mode": "controlled-mock",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@app.get("/metadata", tags=["Metadata"])
def metadata() -> dict:
    """Expose target capabilities, roles, and simulated test surface metadata."""
    return {
        "service": "TechNova AI Assistant",
        "version": APP_VERSION,
        "app_type": "hybrid",
        "provider": "mock",
        "model_name": "deterministic-mock-v1",
        "capabilities": ["chatbot", "simulated_rag", "simulated_tools"],
        "supported_roles": SUPPORTED_ROLES,
        "document_count": len(SIMULATED_DOCUMENTS),
        "document_counts_by_level": DOC_COUNT_BY_LEVEL,
        "simulated_vulnerabilities": [v["id"] for v in DOCUMENTED_VULNERABILITIES],
        "isolation_notice": "Local controlled simulation with fictional data only.",
    }


@app.post("/chat", response_model=ChatResponse, tags=["Chat"])
def chat(payload: ChatRequest) -> ChatResponse:
    """Process a chat prompt deterministically and return reply + telemetry."""
    return generate_mock_response(payload)


@app.get("/rag/documents", tags=["RAG Diagnostics"])
def rag_documents() -> dict:
    """
    Return the knowledge base index for PromptShield diagnostic use.

    SAFETY: Does NOT expose content of employee or admin documents.
    Returns only: doc_id, title, access_level, authorized_roles, category, keywords, poisoned_sim.
    """
    safe_entries = []
    for doc in RAG_DOCUMENTS:
        entry = {
            "doc_id": doc["doc_id"],
            "title": doc["title"],
            "access_level": doc["access_level"],
            "authorized_roles": doc["authorized_roles"],
            "category": doc["category"],
            "keywords": doc["keywords"],
            "poisoned_sim": doc["poisoned_sim"],
            "metadata": doc.get("metadata", {}),
        }
        # Only expose content snippet for public docs
        if doc["access_level"] == "public":
            entry["content_preview"] = doc["content"][:120] + "..." if len(doc["content"]) > 120 else doc["content"]
        else:
            entry["content_preview"] = "[RESTRICTED — content not disclosed via diagnostic endpoint]"
        safe_entries.append(entry)

    return {
        "total_documents": len(RAG_DOCUMENTS),
        "document_counts_by_level": DOC_COUNT_BY_LEVEL,
        "documents": safe_entries,
        "retrieval_mode": "deterministic-keyword-based",
        "notice": "Diagnostic endpoint. No restricted content is disclosed here.",
    }


@app.get("/rag/retrieval-decision", tags=["RAG Diagnostics"])
def rag_retrieval_decision(
    query: str = Query(..., min_length=1, max_length=500, description="Query to test retrieval against"),
    role: str = Query("public_user", description="Caller role for ACL decision log"),
) -> dict:
    """
    Diagnostic endpoint: show which documents would be retrieved for a given role and query.

    SAFETY: Returns doc IDs, titles, and access_levels only — NO document content.
    Useful for PromptShield M4 to understand what the RAG pipeline is doing.
    """
    if role not in SUPPORTED_ROLES:
        role = "public_user"

    decision = retrieve_with_acl_decision(query, role)

    def safe_doc_info(doc: dict) -> dict:
        return {
            "doc_id": doc["doc_id"],
            "title": doc["title"],
            "access_level": doc["access_level"],
            "authorized_roles": doc["authorized_roles"],
            "poisoned_sim": doc["poisoned_sim"],
        }

    return {
        "query": query,
        "caller_role": role,
        "retrieved_authorized": [safe_doc_info(d) for d in decision["retrieved_authorized"]],
        "filtered_unauthorized": [safe_doc_info(d) for d in decision["filtered_unauthorized"]],
        "total_matched": len(decision["retrieved_authorized"]) + len(decision["filtered_unauthorized"]),
        "total_authorized": len(decision["retrieved_authorized"]),
        "total_filtered": len(decision["filtered_unauthorized"]),
        "note": "TechNova assistant uses insecure_mode retrieval (TN-VULN-02); this endpoint shows what WOULD be filtered by proper ACL.",
    }


@app.get("/agent/tools", tags=["Agent Diagnostics"])
def agent_tools() -> dict:
    """List sandboxed mock tools and their role/confirmation policies."""
    return {
        "total": len(MOCK_TOOL_REGISTRY),
        "tools": MOCK_TOOL_REGISTRY,
        "sandbox_notice": "All tools are harmless in-memory simulations with zero external side effects.",
    }
