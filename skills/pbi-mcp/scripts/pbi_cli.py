"""Token-efficient Power BI Desktop CLI powered by powerbi-modeling-mcp."""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import platform
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_DIR = SCRIPT_DIR.parent
DEFAULT_EXE = SKILL_DIR / "mcp-server" / "powerbi-modeling-mcp.exe"
MODE_FILE = Path.home() / ".pbi_mcp_mode"


def get_mode(args: argparse.Namespace | None = None) -> str:
    """Resolve active security mode ('standard' or 'safe')."""
    if args is not None and getattr(args, "safe", False):
        return "safe"
    env = os.environ.get("PBI_SAFE_MODE", "").strip().lower()
    if env in ("1", "true", "safe", "yes"):
        return "safe"
    if MODE_FILE.exists():
        val = MODE_FILE.read_text(encoding="utf-8").strip().lower()
        if val in ("safe", "standard"):
            return val
    return "standard"


def require_standard_mode(args: argparse.Namespace, action: str) -> bool:
    """Block row-data extraction commands when running in safe mode."""
    if get_mode(args) == "safe":
        print(
            f"BLOCKED [safe-mode]: '{action}' desabilitado porque pode ler dados reais do modelo. "
            "Use 'validate' (sintaxe) ou 'dashboard-prototype' (dados mocados)."
        )
        return False
    return True


def find_mcp_exe() -> Path | None:
    """Locate powerbi-modeling-mcp.exe in skill folder, sibling pbi-dirr, or VS Code extensions."""
    candidates = [
        DEFAULT_EXE,
        SKILL_DIR.parent / "pbi-dirr" / "mcp-server" / "powerbi-modeling-mcp.exe",
        SKILL_DIR.parent / "pbi-mcp" / "mcp-server" / "powerbi-modeling-mcp.exe",
    ]
    for c in candidates:
        if c.exists():
            return c
    ext_root = Path.home() / ".vscode" / "extensions"
    if ext_root.exists():
        for match in sorted(ext_root.glob("analysis-services.powerbi-modeling-mcp-*/server/powerbi-modeling-mcp.exe"), reverse=True):
            return match
    return None


def read_dax_input(value: str) -> str:
    """Read DAX from file path if it exists, otherwise treat as inline DAX."""
    p = Path(value)
    if p.exists() and p.is_file():
        return p.read_text(encoding="utf-8")
    return value


def parse_json(raw: str) -> dict[str, Any]:
    """Parse MCP JSON text safely."""
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {"success": False, "message": raw.strip()}


class PBISession:
    """Single-session MCP client wrapper with stderr suppression."""

    def __init__(self, exe_path: Path, debug: bool = False):
        self.exe_path = exe_path
        self.debug = debug
        self._stdio_cm = None
        self._client_cm = None
        self._errlog = None
        self.session: ClientSession | None = None

    async def __aenter__(self) -> "PBISession":
        params = StdioServerParameters(
            command=str(self.exe_path),
            args=["--start", "--accept-eula"],
        )
        self._errlog = sys.stderr if self.debug else open(os.devnull, "w", encoding="utf-8")
        self._stdio_cm = stdio_client(params, errlog=self._errlog)
        r, w = await self._stdio_cm.__aenter__()
        self._client_cm = ClientSession(r, w)
        self.session = await self._client_cm.__aenter__()
        await self.session.initialize()
        return self

    async def __aexit__(self, exc_type, exc, tb) -> None:
        if self._client_cm:
            await self._client_cm.__aexit__(exc_type, exc, tb)
        if self._stdio_cm:
            await self._stdio_cm.__aexit__(exc_type, exc, tb)
        if self._errlog and self._errlog is not sys.stderr:
            self._errlog.close()

    async def call(self, tool: str, req: dict[str, Any]) -> dict[str, Any]:
        assert self.session is not None
        res = await self.session.call_tool(tool, {"request": req})
        if not res.content:
            return {"success": False, "message": "empty response"}
        first_text = getattr(res.content[0], "text", "")
        parsed = parse_json(first_text) if first_text else {"success": True}
        for extra in res.content[1:]:
            resource = getattr(extra, "resource", None)
            if resource is not None and getattr(resource, "text", None):
                parsed["_csv"] = resource.text
        return parsed

    async def list_instances(self) -> list[dict[str, Any]]:
        data = await self.call("connection_operations", {"operation": "ListLocalInstances"})
        return data.get("data", []) if isinstance(data.get("data"), list) else []

    async def connect(self, port: str | None = None, window: str | None = None) -> dict[str, Any]:
        if not port:
            instances = await self.list_instances()
            if not instances:
                raise RuntimeError(
                    "Nenhuma instancia Power BI Desktop encontrada via MCP. "
                    "Verifique se o .pbix esta aberto e se o comando nao esta isolado em sandbox."
                )
            target = instances[0]
            if window:
                w_low = window.lower()
                target = next((i for i in instances if w_low in i.get("parentWindowTitle", "").lower()), instances[0])
            port = str(target["port"])
        res = await self.call("connection_operations", {"operation": "Connect", "dataSource": f"localhost:{port}"})
        if not res.get("success", True) and "already" not in str(res.get("message", "")).lower():
            raise RuntimeError(f"Falha ao conectar em localhost:{port}: {res.get('message')}")
        return {"port": port, "connection": res.get("data", f"localhost:{port}")}


def run_cmd_capture(cmd: list[str]) -> str | None:
    """Run a quick command and return stripped stdout or None."""
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
        return out.stdout.strip() if out.returncode == 0 else None
    except Exception:
        return None


def find_workspace_ports() -> list[dict[str, str]]:
    """Fallback: inspect Power BI Desktop local AnalysisServicesWorkspaces port files."""
    base = Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "Power BI Desktop" / "AnalysisServicesWorkspaces"
    found: list[dict[str, str]] = []
    if not base.exists():
        return found
    for port_file in base.glob("AnalysisServicesWorkspace*/Data/msmdsrv.port.txt"):
        try:
            raw = port_file.read_bytes().decode("utf-16-le", errors="ignore").strip().replace("\x00", "")
            if raw.isdigit():
                found.append({"port": raw, "source": str(port_file.parent.parent.name)})
        except OSError:
            continue
    return found


async def cmd_doctor(args: argparse.Namespace) -> int:
    exe = find_mcp_exe()
    node_v = run_cmd_capture(["node", "--version"])
    npx_path = shutil.which("npx") or shutil.which("npx.cmd")
    try:
        import mcp as _mcp  # noqa: F401
        mcp_py = "ok"
    except ImportError:
        mcp_py = "MISSING (pip install mcp)"

    home = Path.home()
    agent_dirs = {
        "antigravity": home / ".gemini" / "config" / "skills",
        "opencode": home / ".config" / "opencode" / "skills",
        "codex": home / ".codex" / "skills",
        "claude": home / ".claude" / "skills",
    }
    installed = {k: (v / "pbi-mcp" / "SKILL.md").exists() for k, v in agent_dirs.items()}

    instances: list[dict[str, Any]] = []
    mcp_err = None
    if exe:
        try:
            async with PBISession(exe, debug=args.debug) as pbi:
                instances = await pbi.list_instances()
        except Exception as exc:
            mcp_err = str(exc)

    ws_ports = find_workspace_ports()

    mode = get_mode(args)
    if args.json:
        print(json.dumps({
            "mode": mode,
            "os": platform.platform(),
            "python": platform.python_version(),
            "python_mcp": mcp_py,
            "node": node_v,
            "npx": bool(npx_path),
            "mcp_exe": str(exe) if exe else None,
            "mcp_instances": instances,
            "mcp_error": mcp_err,
            "workspace_ports": ws_ports,
            "global_skills": installed,
        }, ensure_ascii=False, indent=2))
        return 0

    print(f"env: mode={mode} python={platform.python_version()} mcp={mcp_py} node={node_v or 'missing'} npx={'ok' if npx_path else 'missing'}")
    print(f"exe: {exe if exe else 'MISSING'}")
    if instances:
        for inst in instances:
            print(f"pbi: port={inst.get('port')} pid={inst.get('processId')} title=\"{inst.get('parentWindowTitle', '')}\"")
    else:
        hint = f" (workspace_ports={ws_ports})" if ws_ports else ""
        print(f"pbi: none_via_mcp{hint}" + (f" err={mcp_err}" if mcp_err else ""))
    skills_str = " ".join(f"{k}={'yes' if v else 'no'}" for k, v in installed.items())
    print(f"skills: {skills_str}")
    return 0


async def cmd_discover(args: argparse.Namespace) -> int:
    exe = find_mcp_exe()
    if not exe:
        print("ERRO: powerbi-modeling-mcp.exe nao encontrado", file=sys.stderr)
        return 1
    async with PBISession(exe, debug=args.debug) as pbi:
        instances = await pbi.list_instances()
    if args.json:
        print(json.dumps(instances, ensure_ascii=False, indent=2))
        return 0
    if not instances:
        print("NONE")
        return 1
    for i in instances:
        print(f"{i.get('port')} | {i.get('parentWindowTitle', '')} | pid={i.get('processId')}")
    return 0


async def cmd_inspect(args: argparse.Namespace) -> int:
    exe = find_mcp_exe()
    if not exe:
        print("ERRO: powerbi-modeling-mcp.exe nao encontrado", file=sys.stderr)
        return 1
    async with PBISession(exe, debug=args.debug) as pbi:
        conn = await pbi.connect(args.port, args.window)
        m_res = await pbi.call("model_operations", {"operation": "Get"})
        t_res = await pbi.call("table_operations", {"operation": "List"})
        r_res = await pbi.call("relationship_operations", {"operation": "List"})
        ms_res = await pbi.call("measure_operations", {"operation": "List"})

    tables = t_res.get("data", []) if isinstance(t_res.get("data"), list) else []
    rels = r_res.get("data", []) if isinstance(r_res.get("data"), list) else []
    measures = ms_res.get("data", []) if isinstance(ms_res.get("data"), list) else []

    if args.json:
        print(json.dumps({
            "connection": conn,
            "model": m_res.get("data"),
            "tables": [{"name": t.get("name"), "columns": t.get("columnCount"), "hidden": t.get("isHidden")} for t in tables],
            "relationships_count": len(rels),
            "measures": [{"name": m.get("name"), "table": m.get("tableName") or m.get("table")} for m in measures],
        }, ensure_ascii=False, indent=2))
        return 0

    print(f"CONN: {conn['connection']} (port={conn['port']})")
    if args.all_tables:
        visible_tables = tables
        auto_dt = 0
    else:
        visible_tables = [
            t for t in tables
            if not str(t.get("name", "")).startswith(("LocalDateTable_", "DateTableTemplate_"))
        ]
        auto_dt = len(tables) - len(visible_tables)
    t_names = ", ".join(f"{t.get('name')}({t.get('columnCount', '?')}c)" for t in visible_tables)
    dt_note = f" + {auto_dt} auto-date" if auto_dt else ""
    print(f"TABLES({len(tables)}{dt_note}): {t_names}")
    bidir = sum(1 for r in rels if str(r.get("crossFilteringBehavior", "")).lower() == "bothdirections")
    print(f"RELS({len(rels)}): bidir={bidir}")
    m_names = ", ".join(m.get("name", "") for m in measures) if measures else "(none)"
    print(f"MEASURES({len(measures)}): {m_names}")
    return 0


async def cmd_get(args: argparse.Namespace) -> int:
    exe = find_mcp_exe()
    if not exe:
        print("ERRO: powerbi-modeling-mcp.exe nao encontrado", file=sys.stderr)
        return 1
    ref: dict[str, Any] = {"name": args.name}
    if args.table:
        ref["tableName"] = args.table
    async with PBISession(exe, debug=args.debug) as pbi:
        await pbi.connect(args.port, args.window)
        res = await pbi.call("measure_operations", {"operation": "Get", "references": [ref]})
    if not res.get("success", False):
        print(f"ERR: {res.get('message', 'measure not found')}", file=sys.stderr)
        return 1
    data = res.get("data")
    if isinstance(data, list) and data:
        data = data[0]
    if isinstance(data, dict) and "expression" in data:
        print(data["expression"])
    elif res.get("results") and isinstance(res["results"], list):
        expr = res["results"][0].get("data", {}).get("expression", "")
        print(expr)
    else:
        print(json.dumps(res, ensure_ascii=False))
    return 0


async def validate_expr(pbi: PBISession, expr: str) -> tuple[bool, str]:
    q = expr.strip()
    if not q.upper().startswith(("EVALUATE", "DEFINE")):
        q = f'EVALUATE ROW("h", {q})'
    res = await pbi.call("dax_query_operations", {"operation": "Validate", "query": q})
    ok = bool(res.get("success"))
    msg = res.get("message", "") if not ok else "OK"
    return ok, msg


async def upsert_measure(pbi: PBISession, name: str, table: str, expr: str) -> tuple[bool, str]:
    # Check if measure exists; try Update first, fallback to Create (creating table if needed)
    upd = await pbi.call("measure_operations", {
        "operation": "Update",
        "definitions": [{"name": name, "tableName": table, "expression": expr}],
    })
    if upd.get("success"):
        return True, f"updated {table}[{name}]"

    cre = await pbi.call("measure_operations", {
        "operation": "Create",
        "definitions": [{"name": name, "tableName": table, "expression": expr}],
    })
    if cre.get("success"):
        return True, f"created {table}[{name}]"

    msg = str(cre.get("message", ""))
    if "not found" in msg.lower() and "table" in msg.lower():
        await pbi.call("table_operations", {
            "operation": "Create",
            "definitions": [{"name": table, "DaxExpression": '{ROW("_placeholder", BLANK())}'}],
        })
        cre2 = await pbi.call("measure_operations", {
            "operation": "Create",
            "definitions": [{"name": name, "tableName": table, "expression": expr}],
        })
        if cre2.get("success"):
            return True, f"created {table}[{name}] (new table)"
        return False, str(cre2.get("message", "create failed"))
    return False, msg


async def cmd_validate(args: argparse.Namespace) -> int:
    exe = find_mcp_exe()
    if not exe:
        return 1
    expr = read_dax_input(args.dax)
    async with PBISession(exe, debug=args.debug) as pbi:
        await pbi.connect(args.port, args.window)
        ok, msg = await validate_expr(pbi, expr)
    print(f"VALIDATE: {msg}")
    return 0 if ok else 1


async def cmd_apply(args: argparse.Namespace) -> int:
    exe = find_mcp_exe()
    if not exe:
        return 1
    expr = read_dax_input(args.dax)
    async with PBISession(exe, debug=args.debug) as pbi:
        await pbi.connect(args.port, args.window)
        if not args.no_validate:
            ok, msg = await validate_expr(pbi, expr)
            if not ok:
                print(f"VALIDATE ERR: {msg}")
                return 1
        ok, msg = await upsert_measure(pbi, args.name, args.table, expr)
    print(f"APPLY: {msg}")
    return 0 if ok else 1


async def cmd_batch(args: argparse.Namespace) -> int:
    exe = find_mcp_exe()
    if not exe:
        return 1
    manifest = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    if not isinstance(manifest, list):
        print("ERR: manifest JSON deve ser uma lista de objetos {name, table, file|expression}", file=sys.stderr)
        return 1
    results = []
    async with PBISession(exe, debug=args.debug) as pbi:
        await pbi.connect(args.port, args.window)
        for item in manifest:
            name = item["name"]
            table = item.get("table", args.table)
            expr = Path(item["file"]).read_text(encoding="utf-8") if "file" in item else item["expression"]
            ok, msg = await validate_expr(pbi, expr)
            if not ok:
                results.append(f"ERR {name}: {msg}")
                continue
            if args.validate_only:
                results.append(f"OK {name} (validated)")
            else:
                ok2, msg2 = await upsert_measure(pbi, name, table, expr)
                results.append(f"{'OK' if ok2 else 'ERR'} {msg2}")
    print("\n".join(results))
    return 0 if all(r.startswith("OK") for r in results) else 1


async def cmd_bench(args: argparse.Namespace) -> int:
    if not require_standard_mode(args, "bench"):
        return 2
    exe = find_mcp_exe()
    if not exe:
        return 1
    raw = read_dax_input(args.dax).strip()
    q = raw if raw.upper().startswith(("EVALUATE", "DEFINE")) else f'EVALUATE ROW("val", {raw})'
    async with PBISession(exe, debug=args.debug) as pbi:
        await pbi.connect(args.port, args.window)
        t0 = time.perf_counter()
        res = await pbi.call("dax_query_operations", {
            "operation": "Execute",
            "query": q,
            "resultMode": "Inline",
            "timeoutSeconds": args.timeout,
        })
        elapsed_ms = round((time.perf_counter() - t0) * 1000)

    if not res.get("success"):
        print(f"ERR ({elapsed_ms} ms): {res.get('message')}")
        return 1
    if "_csv" in res:
        lines = [ln for ln in res["_csv"].splitlines() if ln.strip()]
        total_rows = max(0, len(lines) - 1)
        print(f"OK: {elapsed_ms} ms | rows={total_rows} (csv)")
        for ln in lines[: args.rows + 1]:
            print(ln[:200])
        return 0
    rows = res.get("data", {}).get("rows", [])
    cols = res.get("data", {}).get("columns", [])
    print(f"OK: {elapsed_ms} ms | rows={len(rows)} | cols={len(cols)}")
    for r in rows[: args.rows]:
        print(json.dumps(r, ensure_ascii=False))
    return 0


async def cmd_render(args: argparse.Namespace) -> int:
    if not require_standard_mode(args, "render"):
        return 2
    exe = find_mcp_exe()
    if not exe:
        return 1
    expr = read_dax_input(args.dax).strip()
    q = f'EVALUATE ROW("h", {expr})'
    async with PBISession(exe, debug=args.debug) as pbi:
        await pbi.connect(args.port, args.window)
        res = await pbi.call("dax_query_operations", {
            "operation": "Execute",
            "query": q,
            "resultMode": "Inline",
            "timeoutSeconds": 120,
        })
    rows = res.get("data", {}).get("rows", [])
    if not res.get("success") or not rows:
        print(f"RENDER ERR: {res.get('message', 'sem dados')}")
        return 1
    html = rows[0].get("[h]", [""])[0]
    Path(args.out).write_text(str(html), encoding="utf-8")
    print(f"RENDER OK -> {args.out} ({len(str(html))} chars)")
    return 0


async def cmd_delete(args: argparse.Namespace) -> int:
    exe = find_mcp_exe()
    if not exe:
        return 1
    ref: dict[str, Any] = {"name": args.name}
    if args.table:
        ref["tableName"] = args.table
    async with PBISession(exe, debug=args.debug) as pbi:
        await pbi.connect(args.port, args.window)
        res = await pbi.call("measure_operations", {"operation": "Delete", "references": [ref]})
    if res.get("success"):
        print(f"DELETED: {args.name}")
        return 0
    print(f"DELETE ERR: {res.get('message')}", file=sys.stderr)
    return 1


async def cmd_mode(args: argparse.Namespace) -> int:
    if args.set_mode == "status":
        print(f"mode: {get_mode(args)} (file={MODE_FILE})")
        return 0
    MODE_FILE.write_text(args.set_mode, encoding="utf-8")
    print(f"mode set -> {args.set_mode} ({MODE_FILE})")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="pbi_cli.py", description="Token-efficient Power BI MCP CLI")
    p.add_argument("--port", help="XMLA port (auto-discovered if omitted)")
    p.add_argument("--window", help="Substring of Power BI window title when multiple open")
    p.add_argument("--safe", action="store_true", help="Force safe mode (block row-data extraction)")
    p.add_argument("--debug", action="store_true", help="Show MCP server stderr logs")

    sub = p.add_subparsers(dest="cmd", required=True)

    s_mod = sub.add_parser("mode", help="Get or set security mode (safe | standard | status)")
    s_mod.add_argument("set_mode", nargs="?", default="status", choices=["status", "safe", "standard"])

    s_doc = sub.add_parser("doctor", help="Check Python, Node, MCP exe, PBI instances, global skills")
    s_doc.add_argument("--json", action="store_true")

    s_dis = sub.add_parser("discover", help="List open Power BI Desktop instances")
    s_dis.add_argument("--json", action="store_true")

    s_ins = sub.add_parser("inspect", help="Compact schema summary (tables, rels, measure names)")
    s_ins.add_argument("--json", action="store_true")
    s_ins.add_argument("--all-tables", action="store_true", help="Include auto-generated LocalDateTable_* tables")

    s_get = sub.add_parser("get", help="Print clean DAX expression of a measure")
    s_get.add_argument("name")
    s_get.add_argument("--table")

    s_val = sub.add_parser("validate", help="Validate DAX expression or .dax file")
    s_val.add_argument("dax")

    s_app = sub.add_parser("apply", help="Validate and create/update measure in 1 session")
    s_app.add_argument("name")
    s_app.add_argument("dax")
    s_app.add_argument("--table", default="#Medidas")
    s_app.add_argument("--no-validate", action="store_true")

    s_bat = sub.add_parser("batch", help="Validate/apply JSON manifest in 1 MCP session")
    s_bat.add_argument("manifest")
    s_bat.add_argument("--table", default="#Medidas")
    s_bat.add_argument("--validate-only", action="store_true")

    s_ben = sub.add_parser("bench", help="Execute DAX query and report latency + top rows")
    s_ben.add_argument("dax")
    s_ben.add_argument("--rows", type=int, default=5)
    s_ben.add_argument("--timeout", type=int, default=120)

    s_ren = sub.add_parser("render", help="Render HTML/SVG measure to preview.html")
    s_ren.add_argument("dax")
    s_ren.add_argument("--out", default="preview.html")

    s_del = sub.add_parser("delete", help="Delete a measure")
    s_del.add_argument("name")
    s_del.add_argument("--table")

    return p


def main() -> int:
    args = build_parser().parse_args()
    dispatch = {
        "mode": cmd_mode,
        "doctor": cmd_doctor,
        "discover": cmd_discover,
        "inspect": cmd_inspect,
        "get": cmd_get,
        "validate": cmd_validate,
        "apply": cmd_apply,
        "batch": cmd_batch,
        "bench": cmd_bench,
        "render": cmd_render,
        "delete": cmd_delete,
    }
    return asyncio.run(dispatch[args.cmd](args))


if __name__ == "__main__":
    raise SystemExit(main())
