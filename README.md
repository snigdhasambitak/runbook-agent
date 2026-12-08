# runbook-agent

An on-call agent built with the [Claude Agent SDK](https://code.claude.com/docs/en/agent-sdk/overview) for Python. It uses the runbook MCP server from [mcp-server-from-scratch](https://github.com/snigdhasambitak/mcp-server-from-scratch) to find the right runbook for an alert and tell you the first step.

Walkthrough: [Turn Your MCP Server Into an Agent You Can Trust](https://snigdhasambit.com/blog/agent-sdk-from-scratch/)

## What is in it

| Path | What it is |
| --- | --- |
| `agent.py` | The first agent: one `query()` call with the runbook MCP server |
| `triage.py` | The improved agent: on-call tools, a paging guard and an audit log |
| `oncall.py` | Two in-process tools: `current_alerts` and `page_oncall` |
| `hooks.py` | A `PreToolUse` guard that only allows paging for critical alerts, and a `PostToolUse` audit log |
| `evals.py` | Five known-answer checks that grade what the agent did |
| `tests/test_hooks.py` | Unit tests for the hooks, no model calls |
| `mcp_server/` | A copy of the runbook MCP server and its three runbooks |

## Run it

You need [uv](https://docs.astral.sh/uv/) and a Claude API key from the [Claude Console](https://platform.claude.com/).

```sh
export ANTHROPIC_API_KEY=your-api-key
uv run pytest -q          # 4 passed, no API calls
uv run agent.py           # asks about CertificateExpiresSoon
uv run triage.py          # checks the current alerts
uv run evals.py           # 5/5 passed
```

Each agent run costs a few cents. `max_budget_usd` in `triage.py` stops one run at $0.50.

## License

MIT
