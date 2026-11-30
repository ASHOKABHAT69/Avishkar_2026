"""API router registry."""

from fastapi import APIRouter

from app.agent_safety.routes import router as agent_safety_router
from app.api.health import router as health_router
from app.connector.router import router as connector_router
from app.prompt_injection.routes import router as prompt_injection_router
from app.rag_security.routes import router as rag_security_router
from app.reporting.routes import router as reporting_router
from app.risk_engine.routes import router as risk_engine_router
from app.sensitive_data.routes import router as sensitive_data_router
from app.testing_engine.routes import router as testing_router

api_router = APIRouter()
api_router.include_router(health_router)
api_router.include_router(connector_router)
api_router.include_router(testing_router)
api_router.include_router(prompt_injection_router)
api_router.include_router(rag_security_router)
api_router.include_router(sensitive_data_router)
api_router.include_router(agent_safety_router)
api_router.include_router(risk_engine_router)
api_router.include_router(reporting_router)
