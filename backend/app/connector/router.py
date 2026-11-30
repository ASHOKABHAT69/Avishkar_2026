"""FastAPI router for Target Application Connector endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.connector.schemas import (
    TargetConnectionTestResponse,
    TargetCreate,
    TargetDeleteResponse,
    TargetListResponse,
    TargetResponse,
)
from app.connector.security import TargetSecurityPolicyError
from app.connector.service import (
    delete_target,
    get_target_by_id,
    list_targets,
    register_target,
    test_target_connection,
    to_target_response,
)
from app.core.config import Settings, get_settings
from app.database.session import get_db

router = APIRouter(prefix="/targets", tags=["Target Connector"])


@router.post("", response_model=TargetResponse, status_code=status.HTTP_201_CREATED)
def create_target(
    payload: TargetCreate,
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> TargetResponse:
    """Register a controlled target application after enforcing URL security policy."""
    try:
        target = register_target(db=db, payload=payload, settings=settings)
    except TargetSecurityPolicyError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return to_target_response(target)


@router.get("", response_model=TargetListResponse)
def get_targets(db: Session = Depends(get_db)) -> TargetListResponse:
    """List all registered target applications."""
    targets = list_targets(db=db)
    return TargetListResponse(
        total=len(targets),
        targets=[to_target_response(item) for item in targets],
    )


@router.get("/{target_id}", response_model=TargetResponse)
def get_target(target_id: str, db: Session = Depends(get_db)) -> TargetResponse:
    """Retrieve a single registered target application by ID."""
    target = get_target_by_id(db=db, target_id=target_id)
    if target is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Target '{target_id}' not found.",
        )
    return to_target_response(target)


@router.post("/{target_id}/test-connection", response_model=TargetConnectionTestResponse)
async def run_target_connection_test(
    target_id: str,
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> TargetConnectionTestResponse:
    """Validate reachability, measure response time, and retrieve target metadata."""
    target = get_target_by_id(db=db, target_id=target_id)
    if target is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Target '{target_id}' not found.",
        )
    return await test_target_connection(db=db, target=target, settings=settings)


@router.delete("/{target_id}", response_model=TargetDeleteResponse)
def remove_target(target_id: str, db: Session = Depends(get_db)) -> TargetDeleteResponse:
    """Delete a registered target application."""
    target = get_target_by_id(db=db, target_id=target_id)
    if target is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Target '{target_id}' not found.",
        )
    name = target.name
    delete_target(db=db, target=target)
    return TargetDeleteResponse(deleted=True, target_id=target_id, name=name)
