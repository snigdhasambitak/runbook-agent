"""The improved agent: custom on-call tools, a paging guard and an audit log, on top of the runbook MCP server."""
import asyncio
import sys
from pathlib import Path

from claude_agent_sdk import (AssistantMessage, ClaudeAgentOptions, ClaudeSDKClient, HookMatcher, ResultMessage,
                              ToolUseBlock)

import oncall
from agent import plain, short
from hooks import audit, only_page_for_critical

SERVER = Path(__file__).parent / "mcp_server" / "server.py"
RESOURCE_TOOLS = ["ListMcpResourcesTool", "ReadMcpResourceTool"]

options = ClaudeAgentOptions(
    model="claude-opus-5-5",
    system_prompt=(
        "You are an on-call assistant. Find the runbook for each alert with search_runbooks, "
        "read it, and give the first step as the exact command from the runbook. Keep answers short."
    ),
    mcp_servers={
        "runbooks": {"command": sys.executable, "args": [str(SERVER)]},
        "oncall": oncall.server,
    },
    tools=RESOURCE_TOOLS,
    allowed_tools=["mcp__runbooks__*", "mcp__oncall__*", *RESOURCE_TOOLS],
    hooks={
        "PreToolUse": [HookMatcher(matcher="mcp__oncall__page_oncall", hooks=[only_page_for_critical])],
        "PostToolUse": [HookMatcher(hooks=[audit])],
    },
    setting_sources=[],
    max_turns=15,
    max_budget_usd=0.50,
)


async def ask(question: str) -> str:
    async with ClaudeSDKClient(options=options) as client:
        await client.query(question)
        async for message in client.receive_response():
            if isinstance(message, AssistantMessage):
                for block in message.content:
                    if isinstance(block, ToolUseBlock):
                        print(f"[tool] {block.name} {short(block.input)}")
            elif isinstance(message, ResultMessage):
                print(f"[done] {message.subtype}, {message.num_turns} turns, ${message.total_cost_usd:.4f}")
                return message.result or ""
    return ""


if __name__ == "__main__":
    print(plain(asyncio.run(ask(" ".join(sys.argv[1:]) or "Check the current alerts and tell me what to do first for each."))))
