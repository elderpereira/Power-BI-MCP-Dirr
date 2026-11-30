"""Stdio MCP proxy that enforces safe mode (blocks row-data execution at protocol level)."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import threading
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_DIR = SCRIPT_DIR.parent
MCP_EXE = next(
    (
        p for p in (
            SKILL_DIR / "mcp-server" / "powerbi-modeling-mcp.exe",
            SKILL_DIR.parent / "pbi-dirr" / "mcp-server" / "powerbi-modeling-mcp.exe",
            SKILL_DIR.parent / "pbi-mcp" / "mcp-server" / "powerbi-modeling-mcp.exe",
        )
        if p.exists()
    ),
    SKILL_DIR / "mcp-server" / "powerbi-modeling-mcp.exe",
)
MODE_FILE = Path.home() / ".pbi_mcp_mode"


def is_safe_mode() -> bool:
    env = os.environ.get("PBI_SAFE_MODE", "").strip().lower()
    if env in ("1", "true", "safe", "yes"):
        return True
    if env in ("0", "false", "standard", "no"):
        return False
    if MODE_FILE.exists():
        return MODE_FILE.read_text(encoding="utf-8").strip().lower() == "safe"
    return False


def check_blocked(msg: dict) -> str | None:
    if not is_safe_mode() or msg.get("method") != "tools/call":
        return None
    params = msg.get("params") or {}
    tool = params.get("name", "")
    req = (params.get("arguments") or {}).get("request") or {}
    op = str(req.get("operation", "")).strip()

    if tool == "dax_query_operations" and op.lower() != "validate":
        return (
            f"BLOCKED [safe-mode]: dax_query_operations '{op}' desabilitado no modo seguro "
            "(apenas 'Validate' e permitido para nao expor dados reais)."
        )
    if tool == "trace_operations":
        return "BLOCKED [safe-mode]: trace_operations desabilitado no modo seguro."
    return None


def forward_stdout(proc: subprocess.Popen[bytes]) -> None:
    assert proc.stdout is not None
    for line in proc.stdout:
        sys.stdout.buffer.write(line)
        sys.stdout.buffer.flush()


def main() -> int:
    if not MCP_EXE.exists():
        print(f"ERRO: {MCP_EXE} nao encontrado", file=sys.stderr)
        return 1

    args = sys.argv[1:] or ["--start", "--accept-eula"]
    proc = subprocess.Popen(
        [str(MCP_EXE), *args],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=sys.stderr,
    )
    assert proc.stdin is not None
    t = threading.Thread(target=forward_stdout, args=(proc,), daemon=True)
    t.start()

    for raw in sys.stdin.buffer:
        line = raw.decode("utf-8", errors="replace").strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            proc.stdin.write(raw)
            proc.stdin.flush()
            continue

        reason = check_blocked(msg)
        if reason is not None and "id" in msg:
            resp = {
                "jsonrpc": "2.0",
                "id": msg["id"],
                "result": {
                    "content": [{"type": "text", "text": reason}],
                    "isError": True,
                },
            }
            out = (json.dumps(resp, ensure_ascii=False) + "\n").encode("utf-8")
            sys.stdout.buffer.write(out)
            sys.stdout.buffer.flush()
            continue

        proc.stdin.write(raw)
        proc.stdin.flush()

    proc.stdin.close()
    return proc.wait()


if __name__ == "__main__":
    raise SystemExit(main())
