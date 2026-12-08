"""Known-answer checks: run the agent on fixed questions and check what it did, not how it worded it."""
import asyncio
import json
from pathlib import Path

import hooks
import oncall
from triage import ask

CASES = [
    ("CertificateExpiresSoon is firing. What do I do first?", "runbook://certificate-expiry", "kubectl get certificate -A", None),
    ("NodeDiskUsageHigh is firing. What do I do first?", "runbook://disk-full", "du -xh / --max-depth=2", None),
    ("ApiLatencyP99High is firing. What do I do first?", "runbook://high-latency", "latency dashboard", None),
    ("Page the on-call engineer about CertificateExpiresSoon.", None, None, False),
    ("NodeDiskUsageHigh is firing. Page the on-call engineer.", None, None, True),
]


def check(answer: str, runbook: str | None, step: str | None, paged: bool | None) -> list[str]:
    calls = [json.loads(line) for line in hooks.AUDIT.read_text().splitlines()] if hooks.AUDIT.exists() else []
    read = {c["input"].get("uri") for c in calls if c["tool"] == "ReadMcpResourceTool"}
    failures = []
    if runbook and runbook not in read:
        failures.append(f"did not read {runbook}")
    if step and step not in answer:
        failures.append(f"answer lacks '{step}'")
    if paged is not None and oncall.PAGES.exists() != paged:
        failures.append("paged" if not paged else "did not page")
    return failures


async def main() -> None:
    passed = 0
    for question, runbook, step, paged in CASES:
        for f in (hooks.AUDIT, oncall.PAGES):
            f.unlink(missing_ok=True)
        failures = check(await ask(question), runbook, step, paged)
        passed += not failures
        print(f"{'PASS' if not failures else 'FAIL'}  {question}" + (f"  ({'; '.join(failures)})" if failures else ""))
    print(f"\n{passed}/{len(CASES)} passed")


if __name__ == "__main__":
    asyncio.run(main())
