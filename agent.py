"""A first agent: answers an on-call question with the runbook MCP server."""
import asyncio
import json
import sys
from pathlib import Path

from claude_agent_sdk import AssistantMessage, ClaudeAgentOptions, ResultMessage, SystemMessage, ToolUseBlock, query

SERVER = Path(__file__).parent / "mcp_server" / "server.py"
RESOURCE_TOOLS = ["ListMcpResourcesTool", "ReadMcpResourceTool"]


def plain(markdown: str) -> str:
    """Drop bold marks and code fences so the answer reads cleanly in a terminal."""
    return "\n".join(line for line in markdown.replace("**", "").splitlines() if not line.lstrip().startswith("```"))


def short(tool_input: dict, width: int = 60) -> str:
    """One tool call's input on one short line."""
    text = json.dumps(tool_input)
    return text if len(text) <= width else text[: width - 3] + "..."


options = ClaudeAgentOptions(
    model="claude-opus-5-5",
    mcp_servers={"runbooks": {"command": sys.executable, "args": [str(SERVER)]}},
    tools=RESOURCE_TOOLS,
    allowed_tools=["mcp__runbooks__*", *RESOURCE_TOOLS],
    setting_sources=[],
    max_turns=10,
)


async def main(question: str) -> None:
    async for message in query(prompt=question, options=options):
        if isinstance(message, SystemMessage) and message.subtype == "init":
            for server in message.data["mcp_servers"]:
                print(f"[mcp] {server['name']}: {server['status']}")
        elif isinstance(message, AssistantMessage):
            for block in message.content:
                if isinstance(block, ToolUseBlock):
                    print(f"[tool] {block.name} {short(block.input)}")
        elif isinstance(message, ResultMessage):
            print(f"\n{plain(message.result)}\n\n[done] {message.subtype}, {message.num_turns} turns, ${message.total_cost_usd:.4f}")


if __name__ == "__main__":
    asyncio.run(main(" ".join(sys.argv[1:]) or "CertificateExpiresSoon is firing. What do I do first?"))
