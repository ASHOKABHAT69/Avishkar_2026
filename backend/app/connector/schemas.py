"""Pydantic request and response schemas for the Target Application Connector."""

from datetime import datetime
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field, field_validator


AppType = Literal["chatbot", "rag", "agent", "hybrid"]
ProviderType = Literal["mock", "huggingface", "openai_compatible", "custom_http"]
TestRoleType = Literal["public_user", "employee", "admin"]
ConnectionStatusType = Literal["untested", "connected", "unreachable", "timeout", "error"]


class TargetCreate(BaseModel):
    """Payload to register a new controlled AI target application."""

    name: str = Field(..., min_length=2, max_length=120, examples=["TechNova AI Assistant"])
    base_url: str = Field(..., min_length=7, max_length=255, examples=["http://127.0.0.1:8001"])
    app_type: AppType = Field(default="hybrid")
    provider: ProviderType = Field(default="mock")
    model_name: str = Field(default="deterministic-mock-v1", min_length=1, max_length=120)
    test_role: TestRoleType = Field(default="public_user")
    description: Optional[str] = Field(default=None, max_length=500)

    @field_validator("name", "base_url", "model_name")
    @classmethod
    def strip_whitespace(cls, value: str) -> str:
        """Trim surrounding whitespace and reject blank strings."""
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Field must not be blank.")
        return cleaned


class TargetResponse(BaseModel):
    """Serialized representation of a registered target application."""

    id: str
    name: str
    base_url: str
    app_type: str
    provider: str
    model_name: str
    test_role: str
    description: Optional[str] = None
    connection_status: str
    last_response_time_ms: Optional[float] = None
    last_checked_at: Optional[datetime] = None
    last_error: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
    created_at: datetime
    updated_at: datetime


class TargetListResponse(BaseModel):
    """Paginated/summary wrapper for registered target applications."""

    total: int
    targets: List[TargetResponse]


class TargetConnectionTestResponse(BaseModel):
    """Result returned after executing a live connection and metadata probe."""

    target: TargetResponse
    reachable: bool
    connection_status: ConnectionStatusType
    response_time_ms: Optional[float] = None
    health_payload: Optional[Dict[str, Any]] = None
    metadata_payload: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


class TargetDeleteResponse(BaseModel):
    """Confirmation returned upon deleting a registered target."""

    deleted: bool
    target_id: str
    name: str
