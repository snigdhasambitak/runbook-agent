"""Two in-process tools: the alerts firing right now, and paging the on-call engineer."""
import json
from pathlib import Path

from claude_agent_sdk import create_sdk_mcp_server, tool

ALERTS = {"CertificateExpiresSoon": "warning", "NodeDiskUsageHigh": "critical"}
PAGES = Path("pages.log")


@tool("current_alerts", "List the alerts firing right now, with their severity.", {})
async def current_alerts(args: dict) -> dict:
    return {"content": [{"type": "text", "text": json.dumps(ALERTS)}]}


@tool("page_oncall", "Page the on-call engineer about an alert.", {"alert": str, "reason": str})
async def page_oncall(args: dict) -> dict:
    with PAGES.open("a") as f:
        f.write(f"{args['alert']}: {args['reason']}\n")
    return {"content": [{"type": "text", "text": f"Paged on-call about {args['alert']}."}]}


server = create_sdk_mcp_server("oncall", tools=[current_alerts, page_oncall])
