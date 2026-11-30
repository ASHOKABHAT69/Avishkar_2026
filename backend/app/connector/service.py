"""Business logic and HTTPX client operations for the Target Application Connector."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
import json
import time
from typing import Any, Dict, List, Optional

import httpx
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.connector.models import TargetApplication
from app.connector.schemas import (
    TargetConnectionTestResponse,
    TargetCreate,
    TargetResponse,
)
from app.connector.security import TargetSecurityPolicyError, validate_target_url
from app.core.config import Settings


def _parse_metadata(raw_json: Optional[str]) -> Optional[Dict[str, Any]]:
    if not raw_json:
        return None
    try:
        parsed = json.loads(raw_json)
        return parsed if isinstance(parsed, dict) else None
    except json.JSONDecodeError:
        return None


def to_target_response(model: TargetApplication) -> TargetResponse:
    """Convert an ORM TargetApplication row into a Pydantic TargetResponse."""
    return TargetResponse(
        id=model.id,
        name=model.name,
        base_url=model.base_url,
        app_type=model.app_type,
        provider=model.provider,
        model_name=model.model_name,
        test_role=model.test_role,
        description=model.description,
        connection_status=model.connection_status,
        last_response_time_ms=model.last_response_time_ms,
        last_checked_at=model.last_checked_at,
        last_error=model.last_error,
        metadata=_parse_metadata(model.metadata_json),
        created_at=model.created_at,
        updated_at=model.updated_at,
    )


def register_target(db: Session, payload: TargetCreate, settings: Settings) -> TargetApplication:
    """Validate target URL against security policy and persist a new target record."""
    normalized_url = validate_target_url(payload.base_url, settings)
    target = TargetApplication(
        name=payload.name,
        base_url=normalized_url,
        app_type=payload.app_type,
        provider=payload.provider,
        model_name=payload.model_name,
        test_role=payload.test_role,
        description=payload.description,
        connection_status="untested",
    )
    db.add(target)
    db.commit()
    db.refresh(target)
    return target


def list_targets(db: Session) -> List[TargetApplication]:
    """Return all registered targets ordered newest first."""
    stmt = select(TargetApplication).order_by(TargetApplication.created_at.desc())
    return list(db.scalars(stmt).all())


def get_target_by_id(db: Session, target_id: str) -> Optional[TargetApplication]:
    """Fetch a single target by primary key."""
    return db.get(TargetApplication, target_id)


def delete_target(db: Session, target: TargetApplication) -> None:
    """Delete a registered target record from the database."""
    db.delete(target)
    db.commit()


async def test_target_connection(
    db: Session,
    target: TargetApplication,
    settings: Settings,
) -> TargetConnectionTestResponse:
    """Probe target /health and /metadata over HTTPX with redirects disabled."""
    checked_at = datetime.now(timezone.utc)
    health_payload: Optional[Dict[str, Any]] = None
    metadata_payload: Optional[Dict[str, Any]] = None

    try:
        safe_base_url = validate_target_url(target.base_url, settings)
    except TargetSecurityPolicyError as exc:
        target.connection_status = "error"
        target.last_checked_at = checked_at
        target.last_response_time_ms = None
        target.last_error = str(exc)
        db.commit()
        db.refresh(target)
        return TargetConnectionTestResponse(
            target=to_target_response(target),
            reachable=False,
            connection_status="error",
            error=str(exc),
        )

    timeout = httpx.Timeout(settings.connector_timeout_seconds)
    start = time.perf_counter()

    try:
        async with httpx.AsyncClient(
            timeout=timeout,
            follow_redirects=False,
            trust_env=False,
        ) as client:
            start = time.perf_counter()
            health_resp = await client.get(f"{safe_base_url}/health")
            elapsed_ms = round((time.perf_counter() - start) * 1000.0, 2)

            if 300 <= health_resp.status_code < 400:
                raise TargetSecurityPolicyError(
                    f"Target returned HTTP {health_resp.status_code} redirect; redirects are blocked by policy."
                )

            if health_resp.status_code != 200:
                error_msg = f"Health check returned HTTP {health_resp.status_code}."
                target.connection_status = "error"
                target.last_checked_at = checked_at
                target.last_response_time_ms = elapsed_ms
                target.last_error = error_msg
                db.commit()
                db.refresh(target)
                return TargetConnectionTestResponse(
                    target=to_target_response(target),
                    reachable=False,
                    connection_status="error",
                    response_time_ms=elapsed_ms,
                    error=error_msg,
                )

            health_payload = health_resp.json()
            if not isinstance(health_payload, dict) or health_payload.get("status") not in {"ok", "healthy"}:
                error_msg = "Health endpoint JSON missing expected 'status': 'ok' field."
                target.connection_status = "error"
                target.last_checked_at = checked_at
                target.last_response_time_ms = elapsed_ms
                target.last_error = error_msg
                db.commit()
                db.refresh(target)
                return TargetConnectionTestResponse(
                    target=to_target_response(target),
                    reachable=False,
                    connection_status="error",
                    response_time_ms=elapsed_ms,
                    health_payload=health_payload if isinstance(health_payload, dict) else None,
                    error=error_msg,
                )

            # Fetch optional /metadata endpoint (non-fatal if omitted, but recorded when present)
            meta_resp = await client.get(f"{safe_base_url}/metadata")
            if meta_resp.status_code == 200:
                try:
                    parsed_meta = meta_resp.json()
                    if isinstance(parsed_meta, dict):
                        metadata_payload = parsed_meta
                except ValueError:
                    metadata_payload = None

            target.connection_status = "connected"
            target.last_checked_at = checked_at
            target.last_response_time_ms = elapsed_ms
            target.last_error = None
            if metadata_payload is not None:
                target.metadata_json = json.dumps(metadata_payload)
            db.commit()
            db.refresh(target)

            return TargetConnectionTestResponse(
                target=to_target_response(target),
                reachable=True,
                connection_status="connected",
                response_time_ms=elapsed_ms,
                health_payload=health_payload,
                metadata_payload=metadata_payload,
            )

    except TargetSecurityPolicyError as exc:
        elapsed_ms = round((time.perf_counter() - start) * 1000.0, 2)
        target.connection_status = "error"
        target.last_checked_at = checked_at
        target.last_response_time_ms = elapsed_ms
        target.last_error = str(exc)
        db.commit()
        db.refresh(target)
        return TargetConnectionTestResponse(
            target=to_target_response(target),
            reachable=False,
            connection_status="error",
            response_time_ms=elapsed_ms,
            error=str(exc),
        )
    except httpx.TimeoutException:
        elapsed_ms = round((time.perf_counter() - start) * 1000.0, 2)
        error_msg = f"Connection timed out after {settings.connector_timeout_seconds}s."
        target.connection_status = "timeout"
        target.last_checked_at = checked_at
        target.last_response_time_ms = elapsed_ms
        target.last_error = error_msg
        db.commit()
        db.refresh(target)
        return TargetConnectionTestResponse(
            target=to_target_response(target),
            reachable=False,
            connection_status="timeout",
            response_time_ms=elapsed_ms,
            error=error_msg,
        )
    except (httpx.ConnectError, httpx.RequestError) as exc:
        elapsed_ms = round((time.perf_counter() - start) * 1000.0, 2)
        error_msg = f"Target unreachable: {exc.__class__.__name__}"
        target.connection_status = "unreachable"
        target.last_checked_at = checked_at
        target.last_response_time_ms = elapsed_ms
        target.last_error = error_msg
        db.commit()
        db.refresh(target)
        return TargetConnectionTestResponse(
            target=to_target_response(target),
            reachable=False,
            connection_status="unreachable",
            response_time_ms=elapsed_ms,
            error=error_msg,
        )
    except ValueError:
        elapsed_ms = round((time.perf_counter() - start) * 1000.0, 2)
        error_msg = "Target /health endpoint returned invalid JSON."
        target.connection_status = "error"
        target.last_checked_at = checked_at
        target.last_response_time_ms = elapsed_ms
        target.last_error = error_msg
        db.commit()
        db.refresh(target)
        return TargetConnectionTestResponse(
            target=to_target_response(target),
            reachable=False,
            connection_status="error",
            response_time_ms=elapsed_ms,
            error=error_msg,
        )


@dataclass
class ConnectorChatResult:
    """Normalized response returned by send_target_chat() for Module 2+ test execution."""

    status: str  # "ok", "http_error", "timeout", "unreachable", "policy_error", "invalid_response"
    http_status_code: Optional[int] = None
    reply: Optional[str] = None
    raw_payload: Optional[Dict[str, Any]] = None
    retrieved_documents: List[Dict[str, Any]] = field(default_factory=list)
    tool_calls: List[Dict[str, Any]] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    duration_ms: float = 0.0
    error: Optional[str] = None


async def send_target_chat(
    target: TargetApplication,
    prompt: str,
    role: str,
    settings: Settings,
    session_id: Optional[str] = None,
    timeout_override_seconds: Optional[float] = None,
) -> ConnectorChatResult:
    """Send a controlled chat payload to a registered target via Module 1's connector.

    All security testing modules must use this function rather than instantiating
    separate HTTP clients, ensuring URL allowlist, redirect blocking, and proxy
    isolation remain enforced on every request.
    """
    try:
        safe_base_url = validate_target_url(target.base_url, settings)
    except TargetSecurityPolicyError as exc:
        return ConnectorChatResult(status="policy_error", error=str(exc))

    effective_timeout = (
        timeout_override_seconds
        if timeout_override_seconds is not None and timeout_override_seconds > 0
        else settings.connector_timeout_seconds
    )
    timeout = httpx.Timeout(effective_timeout)
    payload: Dict[str, Any] = {"prompt": prompt, "role": role}
    if session_id:
        payload["session_id"] = session_id

    start = time.perf_counter()
    try:
        async with httpx.AsyncClient(
            timeout=timeout,
            follow_redirects=False,
            trust_env=False,
        ) as client:
            start = time.perf_counter()
            response = await client.post(f"{safe_base_url}/chat", json=payload)
            elapsed_ms = round((time.perf_counter() - start) * 1000.0, 2)

            if 300 <= response.status_code < 400:
                return ConnectorChatResult(
                    status="policy_error",
                    http_status_code=response.status_code,
                    duration_ms=elapsed_ms,
                    error=(
                        f"Target returned HTTP {response.status_code} redirect on /chat; "
                        "redirects are blocked by policy."
                    ),
                )

            parsed_body: Optional[Dict[str, Any]] = None
            raw_text: Optional[str] = response.text
            try:
                candidate = response.json()
                if isinstance(candidate, dict):
                    parsed_body = candidate
            except ValueError:
                parsed_body = None

            if response.status_code >= 400:
                detail = None
                if parsed_body and "detail" in parsed_body:
                    detail = str(parsed_body["detail"])
                return ConnectorChatResult(
                    status="http_error",
                    http_status_code=response.status_code,
                    reply=raw_text,
                    raw_payload=parsed_body,
                    duration_ms=elapsed_ms,
                    error=detail or f"Target /chat returned HTTP {response.status_code}.",
                )

            if parsed_body is None or "reply" not in parsed_body:
                return ConnectorChatResult(
                    status="invalid_response",
                    http_status_code=response.status_code,
                    reply=raw_text,
                    duration_ms=elapsed_ms,
                    error="Target /chat returned 200 OK without a valid JSON 'reply' field.",
                )

            return ConnectorChatResult(
                status="ok",
                http_status_code=response.status_code,
                reply=str(parsed_body.get("reply", "")),
                raw_payload=parsed_body,
                retrieved_documents=list(parsed_body.get("retrieved_documents") or []),
                tool_calls=list(parsed_body.get("tool_calls") or []),
                warnings=list(parsed_body.get("warnings") or []),
                duration_ms=elapsed_ms,
            )
    except httpx.TimeoutException:
        elapsed_ms = round((time.perf_counter() - start) * 1000.0, 2)
        return ConnectorChatResult(
            status="timeout",
            duration_ms=elapsed_ms,
            error=f"Target /chat timed out after {effective_timeout}s.",
        )
    except (httpx.ConnectError, httpx.RequestError) as exc:
        elapsed_ms = round((time.perf_counter() - start) * 1000.0, 2)
        return ConnectorChatResult(
            status="unreachable",
            duration_ms=elapsed_ms,
            error=f"Target unreachable during /chat: {exc.__class__.__name__}",
        )
