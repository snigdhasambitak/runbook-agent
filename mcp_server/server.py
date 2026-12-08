"""An MCP server that lets an AI assistant search and read on-call runbooks."""
from pathlib import Path

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ResourceNotFoundError
from mcp.types import ToolAnnotations

RUNBOOKS = Path(__file__).parent / "runbooks"

mcp = MCPServer("runbooks", version="0.1.0", instructions="Search and read the team's on-call runbooks.")


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True))
def search_runbooks(query: str) -> list[str]:
    """Find runbooks whose text mentions every word of the query. Returns their runbook:// addresses, which you can read as resources."""
    words = query.lower().split()
    return sorted(
        f"runbook://{p.stem}" for p in RUNBOOKS.glob("*.md")
        if all(w in p.read_text().lower() for w in words)
    )


@mcp.resource("runbook://{name}", mime_type="text/markdown")
def read_runbook(name: str) -> str:
    """The full text of one runbook."""
    path = RUNBOOKS / f"{name}.md"
    if not path.is_file():
        raise ResourceNotFoundError(f"No runbook named {name}")
    return path.read_text()


@mcp.prompt()
def triage(alert: str) -> str:
    """Ask the assistant to triage an alert with the matching runbook."""
    return f"The alert {alert} is firing. Use search_runbooks to find the runbook, read it, and tell me the first step to take."


if __name__ == "__main__":
    import sys

    if "--http" in sys.argv:
        mcp.run("streamable-http", host="127.0.0.1", port=8765, json_response=True)
    else:
        mcp.run()
