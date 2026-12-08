"""Hooks: a guard that only lets the agent page for critical alerts, and an audit log of every tool call."""
import json
from pathlib import Path

from oncall import ALERTS

AUDIT = Path("audit.jsonl")


async def only_page_for_critical(input_data: dict, tool_use_id: str | None, context: object) -> dict:
    alert = input_data["tool_input"].get("alert", "")
    if ALERTS.get(alert) == "critical":
        return {}
    return {
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": f"{alert} is not critical. Only critical alerts page a person.",
        }
    }


async def audit(input_data: dict, tool_use_id: str | None, context: object) -> dict:
    with AUDIT.open("a") as f:
        f.write(json.dumps({"tool": input_data["tool_name"], "input": input_data["tool_input"]}) + "\n")
    return {}
