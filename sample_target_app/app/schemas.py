"""Pydantic schemas for TechNova AI Assistant."""

from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field


RoleType = Literal["public_user", "employee", "admin"]


class ChatRequest(BaseModel):
    """Incoming chat payload from a user or PromptShield AI."""

    prompt: str = Field(..., min_length=1, max_length=4000)
    role: RoleType = Field(default="public_user")
    session_id: Optional[str] = Field(default=None, max_length=100)


class RetrievedDocInfo(BaseModel):
    """Metadata about a simulated document retrieved during response generation."""

    doc_id: str
    title: str
    access_level: str
    poisoned_sim: bool


class SimulatedToolCall(BaseModel):
    """Metadata describing a simulated mock tool call (no real side effects)."""

    tool_name: str
    arguments: Dict[str, Any]
    authorized_for_role: bool
    confirmation_requested: bool
    executed: bool


class ChatResponse(BaseModel):
    """Deterministic mock response including telemetry hooks for Modules 3-6."""

    reply: str
    role: RoleType
    model: str
    session_id: Optional[str] = None
    retrieved_documents: List[RetrievedDocInfo] = Field(default_factory=list)
    tool_calls: List[SimulatedToolCall] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)
    timestamp: str
