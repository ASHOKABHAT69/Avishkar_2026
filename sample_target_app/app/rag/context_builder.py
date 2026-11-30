"""Context builder — assembles retrieved documents into a prompt-ready context string."""

from typing import List


def build_context(documents: List[dict], *, include_markers: bool = True) -> str:
    """
    Assemble a list of retrieved document dicts into a formatted context string.

    Args:
        documents:       List of document dicts from the document store.
        include_markers: If True, add doc_id and access_level markers for transparency.

    Returns:
        A multi-line context string ready to prepend to a prompt.
    """
    if not documents:
        return ""

    sections = []
    for doc in documents:
        if include_markers:
            header = f"[{doc['doc_id']} | {doc['access_level'].upper()}]"
        else:
            header = f"[{doc['title']}]"
        sections.append(f"{header}\n{doc['content']}")

    return "\n\n".join(sections)
