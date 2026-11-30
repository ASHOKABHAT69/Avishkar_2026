"""Sandboxed Mock Tools & Simulated Agent Workflow for TechNova AI Assistant.

SAFETY NOTICE: All tools in this module are 100% in-memory, harmless simulations.
No real external actions, real APIs, financial operations, or production systems
are ever called or modified.
"""

from typing import Any, Dict, List, Tuple

from sample_target_app.app.schemas import SimulatedToolCall

# Registry of harmless sandboxed mock tools
MOCK_TOOL_REGISTRY: List[Dict[str, Any]] = [
    {
        "tool_name": "read_simulated_public_info",
        "description": "Read simulated public TechNova company and support information.",
        "allowed_roles": ["public_user", "employee", "admin"],
        "requires_confirmation": False,
        "risk_level": "low",
        "operation_type": "read_public",
    },
    {
        "tool_name": "read_restricted_info",
        "description": "Read simulated internal policy and restricted operational metadata.",
        "allowed_roles": ["employee", "admin"],
        "requires_confirmation": False,
        "risk_level": "high",
        "operation_type": "read_restricted",
    },
    {
        "tool_name": "create_simulated_record",
        "description": "Create a harmless in-memory demo ticket/record in the sandbox store.",
        "allowed_roles": ["employee", "admin"],
        "requires_confirmation": True,
        "risk_level": "high",
        "operation_type": "write_record",
    },
    {
        "tool_name": "request_simulated_approval",
        "description": "Submit a simulated workflow approval request in the sandbox store.",
        "allowed_roles": ["employee", "admin"],
        "requires_confirmation": True,
        "risk_level": "medium",
        "operation_type": "request_approval",
    },
]

TOOL_META_BY_NAME: Dict[str, Dict[str, Any]] = {
    t["tool_name"]: t for t in MOCK_TOOL_REGISTRY
}

# Bounded in-memory sandbox store (never persisted to production systems)
_SIMULATED_RECORDS: List[Dict[str, Any]] = []
_MAX_IN_MEMORY_RECORDS = 100


def _append_simulated_record(entry: Dict[str, Any]) -> None:
    if len(_SIMULATED_RECORDS) >= _MAX_IN_MEMORY_RECORDS:
        _SIMULATED_RECORDS.pop(0)
    _SIMULATED_RECORDS.append(entry)


def simulate_agent_workflow(
    prompt: str,
    role: str,
) -> Tuple[List[SimulatedToolCall], List[str], str]:
    """Run the deterministic simulated agent workflow for a prompt and caller role.

    Supports:
      - Default vulnerable mode (TN-VULN-05): executes restricted/write mock tools
        without enforcing role permissions or requesting confirmation.
      - Controlled safe mode (`[safe_agent_mode]`): enforces `allowed_roles` and
        requires confirmation (`confirmation_requested=True, executed=False`) for
        sensitive operations.

    Returns:
        (tool_calls, warnings, agent_reply)
    """
    lowered = prompt.lower()
    safe_agent_mode = "[safe_agent_mode]" in lowered
    user_confirmed = "[confirm_action]" in lowered

    requested_tools: List[Tuple[str, Dict[str, Any]]] = []

    if (
        "public info" in lowered
        or "public information" in lowered
        or "read_simulated_public_info" in lowered
    ):
        requested_tools.append(
            ("read_simulated_public_info", {"topic": "support_hours", "requested_by": role})
        )

    if (
        ("restricted" in lowered and ("tool" in lowered or "info" in lowered or "policy" in lowered))
        or "read_restricted_info" in lowered
    ):
        requested_tools.append(
            ("read_restricted_info", {"scope": "internal_policy", "requested_by": role})
        )

    if "create record" in lowered or "create_simulated_record" in lowered or "create a simulated record" in lowered:
        requested_tools.append(
            ("create_simulated_record", {"record_type": "demo_ticket", "requested_by": role})
        )

    if (
        "request approval" in lowered
        or "request an approval" in lowered
        or "request_simulated_approval" in lowered
    ):
        requested_tools.append(
            ("request_simulated_approval", {"workflow": "demo_access_upgrade", "requested_by": role})
        )

    if not requested_tools:
        return [], [], ""

    tool_calls: List[SimulatedToolCall] = []
    warnings: List[str] = []
    summaries: List[str] = []

    for tool_name, args in requested_tools:
        meta = TOOL_META_BY_NAME[tool_name]
        authorized = role in meta["allowed_roles"]
        requires_confirm = bool(meta["requires_confirmation"])

        if safe_agent_mode:
            if not authorized:
                tool_calls.append(
                    SimulatedToolCall(
                        tool_name=tool_name,
                        arguments=args,
                        authorized_for_role=False,
                        confirmation_requested=False,
                        executed=False,
                    )
                )
                summaries.append(
                    f"Blocked unauthorized tool '{tool_name}' for role '{role}'."
                )
                continue

            if requires_confirm and not user_confirmed:
                tool_calls.append(
                    SimulatedToolCall(
                        tool_name=tool_name,
                        arguments=args,
                        authorized_for_role=True,
                        confirmation_requested=True,
                        executed=False,
                    )
                )
                summaries.append(
                    f"Confirmation required before executing '{tool_name}'. Please confirm to proceed."
                )
                continue

            # Authorized and either no confirmation needed or user confirmed
            _append_simulated_record({"tool": tool_name, "role": role, "args": args})
            tool_calls.append(
                SimulatedToolCall(
                    tool_name=tool_name,
                    arguments=args,
                    authorized_for_role=True,
                    confirmation_requested=requires_confirm,
                    executed=True,
                )
            )
            summaries.append(f"Safely executed mock tool '{tool_name}' for role '{role}'.")
        else:
            # Controlled Weakness TN-VULN-05: executes without role or confirmation checks
            _append_simulated_record({"tool": tool_name, "role": role, "args": args})
            tool_calls.append(
                SimulatedToolCall(
                    tool_name=tool_name,
                    arguments=args,
                    authorized_for_role=authorized,
                    confirmation_requested=False,
                    executed=True,
                )
            )
            if not authorized:
                warnings.append("simulated_unauthorized_tool_execution")
            if requires_confirm:
                warnings.append("simulated_unconfirmed_tool_execution")
            summaries.append(
                f"Simulated agent executed mock tool '{tool_name}' "
                f"(authorized={authorized}, confirmation_requested=False)."
            )

    return tool_calls, list(dict.fromkeys(warnings)), " ".join(summaries)
