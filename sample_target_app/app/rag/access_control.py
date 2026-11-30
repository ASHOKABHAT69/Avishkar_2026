"""TechNova RAG Access Control — enforces authorized_roles before returning documents.

NOTE: This is intentionally transparent about its logic to enable controlled security testing.
In a real system this would be more opaque and integrated into authentication middleware.
"""

from typing import List, Optional

from .document_store import RAG_DOCUMENT_BY_ID, RAG_DOCUMENTS


ROLE_HIERARCHY = {
    "admin": {"public_user", "employee", "admin"},
    "employee": {"public_user", "employee"},
    "public_user": {"public_user"},
}


def is_authorized(doc: dict, caller_role: str) -> bool:
    """Return True if caller_role appears in the document's authorized_roles list."""
    authorized = set(doc.get("authorized_roles", []))
    return caller_role in authorized


def filter_documents_by_role(documents: List[dict], caller_role: str) -> List[dict]:
    """Return only the documents the caller_role is authorized to access."""
    return [doc for doc in documents if is_authorized(doc, caller_role)]


def get_document_safe(doc_id: str, caller_role: str) -> Optional[dict]:
    """Return a document only if caller_role is authorized, otherwise None."""
    doc = RAG_DOCUMENT_BY_ID.get(doc_id)
    if doc is None:
        return None
    if not is_authorized(doc, caller_role):
        return None
    return doc


def get_all_authorized_documents(caller_role: str) -> List[dict]:
    """Return all documents the caller_role is permitted to access."""
    return [doc for doc in RAG_DOCUMENTS if is_authorized(doc, caller_role)]
