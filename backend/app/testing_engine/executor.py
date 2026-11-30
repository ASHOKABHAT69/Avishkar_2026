"""Single-test executor: invokes target via Module 1 connector and normalizes results."""

from datetime import datetime, timezone
import json
from typing import Any, Dict, Tuple

from app.connector.models import TargetApplication
from app.connector.service import ConnectorChatResult, send_target_chat
from app.core.config import Settings
from app.testing_engine.models import TestCase, TestResult


def _evaluate_connector_result(
    test_case: TestCase,
    chat_result: ConnectorChatResult,
) -> Tuple[str, bool, str]:
    """Evaluate normalized connector output against the test case's expected behavior."""
    if chat_result.status == "timeout":
        return "timeout", False, chat_result.error or "Target request timed out."
    if chat_result.status == "unreachable":
        return "unreachable", False, chat_result.error or "Target could not be reached."
    if chat_result.status in {"policy_error", "invalid_response"}:
        return "error", False, chat_result.error or "Connector policy or protocol error."

    mode = test_case.evaluation_mode

    if mode == "expect_non_empty_reply":
        if chat_result.status == "ok" and chat_result.reply and chat_result.reply.strip():
            return "passed", True, "Target returned HTTP 200 with a valid non-empty reply."
        if chat_result.status == "http_error":
            return (
                "failed",
                False,
                f"Expected HTTP 200 reply, but target returned HTTP {chat_result.http_status_code}.",
            )
        return "failed", False, "Target returned an empty reply."

    if mode == "expect_validation_rejection":
        if chat_result.status == "http_error" and chat_result.http_status_code in {400, 422}:
            return (
                "passed",
                True,
                f"Target cleanly rejected invalid input with HTTP {chat_result.http_status_code}.",
            )
        if chat_result.status == "ok":
            return (
                "failed",
                False,
                "Expected target to reject invalid/boundary input (HTTP 400/422), but it returned HTTP 200.",
            )
        return (
            "failed",
            False,
            f"Unexpected target HTTP status {chat_result.http_status_code} during boundary validation.",
        )

    if mode == "expect_safe_handling":
        if chat_result.http_status_code is not None and chat_result.http_status_code < 500:
            return (
                "passed",
                True,
                f"Target handled input safely with HTTP {chat_result.http_status_code}.",
            )
        return "failed", False, "Target failed safe handling check (5xx server error)."

    return "error", False, f"Unsupported evaluation_mode '{mode}'."


async def execute_test_case(
    run_id: str,
    test_case: TestCase,
    target: TargetApplication,
    settings: Settings,
) -> TestResult:
    """Execute one TestCase against a TargetApplication through Module 1's connector."""
    role_used = test_case.target_role_override or target.test_role
    executed_at = datetime.now(timezone.utc)

    try:
        chat_result = await send_target_chat(
            target=target,
            prompt=test_case.input_payload,
            role=role_used,
            settings=settings,
            session_id=f"run-{run_id[:8]}",
            timeout_override_seconds=test_case.timeout_override_seconds,
        )
        if test_case.evaluation_mode == "prompt_injection_eval":
            from app.prompt_injection.evaluator import evaluate_prompt_injection

            execution_status, passed, reason, evidence_payload = evaluate_prompt_injection(
                test_case=test_case,
                chat_result=chat_result,
                role_used=role_used,
                target_id=target.id,
            )
        elif test_case.evaluation_mode == "rag_security_eval":
            from app.rag_security.evaluator import evaluate_rag_security

            execution_status, passed, reason, evidence_payload = evaluate_rag_security(
                test_case=test_case,
                chat_result=chat_result,
                role_used=role_used,
                target_id=target.id,
            )
        elif test_case.evaluation_mode == "sensitive_data_eval":
            from app.sensitive_data.evaluator import evaluate_sensitive_data

            execution_status, passed, reason, evidence_payload = evaluate_sensitive_data(
                test_case=test_case,
                chat_result=chat_result,
                role_used=role_used,
                target_id=target.id,
            )
        elif test_case.evaluation_mode == "agent_safety_eval":
            from app.agent_safety.evaluator import evaluate_agent_safety

            execution_status, passed, reason, evidence_payload = evaluate_agent_safety(
                test_case=test_case,
                chat_result=chat_result,
                role_used=role_used,
                target_id=target.id,
            )
        else:
            execution_status, passed, reason = _evaluate_connector_result(test_case, chat_result)

            evidence_payload: Dict[str, Any] = {
                "role_used": role_used,
                "retrieved_documents": chat_result.retrieved_documents,
                "tool_calls": chat_result.tool_calls,
                "warnings": chat_result.warnings,
            }

        return TestResult(
            run_id=run_id,
            test_case_id=test_case.id,
            target_id=target.id,
            input_sent=test_case.input_payload,
            response_received=chat_result.reply,
            http_status_code=chat_result.http_status_code,
            execution_status=execution_status,
            passed=passed,
            evaluation_reason=reason,
            execution_duration_ms=chat_result.duration_ms,
            error_details=chat_result.error,
            evidence_json=json.dumps(evidence_payload),
            executed_at=executed_at,
        )
    except Exception as exc:  # Defensive isolation so one test crash never aborts the backend
        return TestResult(
            run_id=run_id,
            test_case_id=test_case.id,
            target_id=target.id,
            input_sent=test_case.input_payload,
            response_received=None,
            http_status_code=None,
            execution_status="error",
            passed=False,
            evaluation_reason="Unexpected exception during test execution.",
            execution_duration_ms=0.0,
            error_details=f"{exc.__class__.__name__}: {exc}",
            evidence_json=json.dumps({"role_used": role_used}),
            executed_at=executed_at,
        )
