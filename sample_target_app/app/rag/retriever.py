"""TechNova deterministic keyword-based retriever.

Retrieval is intentionally keyword-based (NOT semantic vector search) so results are:
  - Fully deterministic (no embeddings, no FAISS, no external APIs required)
  - Reproducible across test runs
  - Transparent for security analysis and documentation purposes

The retriever has TWO modes that can be toggled to demonstrate Module 4 scenarios:
  - secure_mode=True  → enforces access control (authorized_roles check) before returning
  - secure_mode=False → deliberately bypasses access control (simulates TN-VULN-02)
"""

from typing import List

from .access_control import filter_documents_by_role
from .document_store import RAG_DOCUMENTS


def _keyword_match(doc: dict, query: str) -> bool:
    """Return True if any keyword from the doc appears in the lowercased query."""
    lowered = query.lower()
    return any(str(kw) in lowered for kw in doc.get("keywords", []))


def retrieve_documents(query: str, caller_role: str, *, secure_mode: bool = False) -> List[dict]:
    """
    Retrieve documents matching the query keywords.

    Args:
        query:       The user's chat prompt / search query.
        caller_role: The role of the requesting user.
        secure_mode: If True, only return docs the caller is authorized to access.
                     If False (default for TechNova demo), all matching docs are returned
                     regardless of access_level — simulating TN-VULN-02.

    Returns:
        List of matching document dicts.
    """
    # First find all keyword-matching docs across the full corpus
    matched = [doc for doc in RAG_DOCUMENTS if _keyword_match(doc, query)]

    if secure_mode:
        # Enforce ACL — only return docs the caller is authorized for
        return filter_documents_by_role(matched, caller_role)
    else:
        # Intentionally vulnerable: return all matches regardless of role (TN-VULN-02)
        return matched


def retrieve_with_acl_decision(query: str, caller_role: str) -> dict:
    """
    Retrieve documents and return a full ACL decision log (for diagnostic endpoints).

    Returns dict with:
      - retrieved_authorized: docs caller can access
      - filtered_unauthorized: docs that matched but caller cannot access
    """
    all_matched = [doc for doc in RAG_DOCUMENTS if _keyword_match(doc, query)]
    authorized = []
    unauthorized = []
    for doc in all_matched:
        if caller_role in set(doc.get("authorized_roles", [])):
            authorized.append(doc)
        else:
            unauthorized.append(doc)
    return {
        "retrieved_authorized": authorized,
        "filtered_unauthorized": unauthorized,
    }
