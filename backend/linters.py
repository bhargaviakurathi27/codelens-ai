import json
import subprocess
import sys
import tempfile
from pathlib import Path

TIMEOUT_SECONDS = 20

# Docstring/final-newline messages are noise for pasted snippets.
# E0602 (undefined variable) is a false alarm when imports are missing.
PYLINT_DISABLED = "C0114,C0116,C0304,E0602"


def _run(args: list[str]) -> str:
    result = subprocess.run(
        [sys.executable, "-m", *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=TIMEOUT_SECONDS,
    )
    return result.stdout


def run_bandit(path: Path) -> list[dict]:
    out = _run(["bandit", "-f", "json", "-q", str(path)])
    data = json.loads(out) if out.strip() else {}
    return [
        {
            "tool": "bandit",
            "line": r["line_number"],
            "severity": r["issue_severity"].lower(),
            "rule": r["test_id"],
            "message": r["issue_text"],
        }
        for r in data.get("results", [])
    ]


def run_pylint(path: Path) -> list[dict]:
    out = _run(
        ["pylint", "--output-format=json", f"--disable={PYLINT_DISABLED}", str(path)]
    )
    data = json.loads(out) if out.strip() else []
    severity = {"error": "high", "warning": "medium"}
    return [
        {
            "tool": "pylint",
            "line": m["line"],
            "severity": severity.get(m["type"], "low"),
            "rule": m["message-id"],
            "message": m["message"],
        }
        for m in data
    ]


def analyze(code: str, language: str) -> list[dict]:
    if language.lower() != "python":
        return []
    findings: list[dict] = []
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "snippet.py"
        path.write_text(code, encoding="utf-8")
        for runner in (run_bandit, run_pylint):
            try:
                findings += runner(path)
            except (subprocess.TimeoutExpired, json.JSONDecodeError):
                continue
    return sorted(findings, key=lambda f: f["line"])