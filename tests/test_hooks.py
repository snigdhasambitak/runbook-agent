import asyncio
import json

import hooks


def guard(alert: str) -> dict:
    return asyncio.run(hooks.only_page_for_critical({"tool_input": {"alert": alert, "reason": "test"}}, None, None))


def test_critical_alert_may_page():
    assert guard("NodeDiskUsageHigh") == {}


def test_warning_alert_is_denied():
    decision = guard("CertificateExpiresSoon")["hookSpecificOutput"]
    assert decision["permissionDecision"] == "deny"
    assert decision["permissionDecisionReason"] == "CertificateExpiresSoon is not critical. Only critical alerts page a person."


def test_unknown_alert_is_denied():
    assert guard("MadeUpAlert")["hookSpecificOutput"]["permissionDecision"] == "deny"


def test_audit_writes_one_line_per_call(tmp_path, monkeypatch):
    monkeypatch.setattr(hooks, "AUDIT", tmp_path / "audit.jsonl")
    asyncio.run(hooks.audit({"tool_name": "mcp__runbooks__search_runbooks", "tool_input": {"query": "disk"}}, None, None))
    assert json.loads(hooks.AUDIT.read_text()) == {"tool": "mcp__runbooks__search_runbooks", "input": {"query": "disk"}}


def test_plain_drops_bold_and_fences():
    from agent import plain
    assert plain("**Step 1:**\n```\nkubectl get certificate -A\n```") == "Step 1:\nkubectl get certificate -A"
    assert plain("1. Find it:\n   ```\n   du -xh /\n   ```") == "1. Find it:\n   du -xh /"


def test_short_keeps_tool_input_on_one_line():
    from agent import short
    assert short({"query": "disk"}) == '{"query": "disk"}'
    assert short({"reason": "x" * 100}) == '{"reason": "' + "x" * 49 + '...'
