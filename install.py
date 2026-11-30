"""Global multi-agent installer for Power BI Dirr Skills (Antigravity, OpenCode, Codex, Claude)."""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent
SKILLS_DIR = REPO_ROOT / "skills"

BUNDLE_REF_SKILLS = [
    "powerbi-modeling",
    "dax",
    "html-content",
    "svg-visuals",
    "dashboard-prototype",
    "pbir-cli",
    "pbir-format",
    "power-query",
    "pbi-report-design",
]

AGENT_SKILL_DIRS = {
    "antigravity": Path.home() / ".gemini" / "config" / "skills",
    "opencode": Path.home() / ".config" / "opencode" / "skills",
    "codex": Path.home() / ".codex" / "skills",
    "claude": Path.home() / ".claude" / "skills",
}

PBI_DIRR_SKILL_MD = """---
name: pbi-dirr
description: Suite completa Power BI Desktop + MCP (Dirr). Conecta ao BI aberto com economia de tokens, cria/otimiza medidas DAX, aplica boas práticas SQL-first/Star Schema, prototipa dashboards HTML com storytelling e edita visuais nativos PBIR.
---

# Power BI Dirr — Suite Completa (Modo Standard)

Pacote unificado com CLI econômica em tokens, servidor MCP, templates de prototipagem e guias de modelagem, DAX e interface.

## 1. Regra nº 1 — Ambiente e Descoberta
Nunca assuma que o Power BI está fechado sem checar:
1. Via MCP direto: `connection_operations { operation: "ListLocalInstances" }` → `Connect`.
2. Via CLI portátil:
   ```bash
   python scripts/pbi_cli.py doctor
   ```
   > **Sandbox Windows:** se o terminal estiver isolado, rode fora da sandbox ou use as ferramentas MCP nativas.

## 2. Comandos Econômicos (`scripts/pbi_cli.py`)
- `doctor` — checa Python, `mcp`, Node/`npx`, `.exe`, BI aberto e modo ativo.
- `inspect` — resumo compacto do modelo (~98% menos tokens que `List` bruto).
- `get "<Medida>"` — apenas a expressão DAX limpa.
- `validate <arquivo_ou_dax>` — valida sintaxe DAX.
- `apply "<Medida>" <dax> [--table #Medidas]` — valida e grava em 1 sessão.
- `batch <manifest.json>` — aplica N medidas em 1 única sessão MCP.
- `bench <query>` — mede latência (`ms`) e amostra compacta para tuning DAX.
- `render <dax> [--out preview.html]` — gera preview HTML sem poluir o contexto.

## 3. Guias Especializados (dentro de `references/`)
- **Modelagem & SQL First:** `references/powerbi-modeling/SKILL.md` e `references/power-query/SKILL.md` (tratar no SQL, Star Schema `1:*`, evitar `*:*`, normalizar com `LOOKUPVALUE` só se necessário).
- **Performance DAX:** `references/dax/SKILL.md` + `references/dax/references/dax-patterns.md`.
- **Interface & Storytelling:** `references/dashboard-prototype/SKILL.md` (protótipo HTML mocado + `scripts/serve_prototype.py`), `references/html-content/SKILL.md` e `references/svg-visuals/SKILL.md`.
- **Visuais Nativos (PBIP/PBIR):** `references/pbir-cli/SKILL.md` e `references/pbir-format/SKILL.md`.
"""

PBI_DIRR_SAFE_SKILL_MD = """---
name: pbi-dirr-safe
description: Suite Power BI Desktop + MCP Modo Informação Segura (Dirr). Permite modelagem, validação e criação de DAX, protótipos mocados e edição PBIR SEM nunca ler dados reais (linhas) do modelo — bloqueio garantido por CLI e proxy MCP.
---

# Power BI Dirr Safe — Modo Informação Segura (LGPD)

Versão segura para empresas e modelos com dados sensíveis. **Leitura de linhas reais é tecnicamente bloqueada.**

## 1. Regras Obrigatórias do Modo Seguro
- **Sempre** passe `--safe` nos comandos da CLI (`python scripts/pbi_cli.py --safe ...`).
- **Permitido:** `doctor`, `discover`, `inspect` (apenas nomes de tabelas/colunas/medidas), `get`, `validate`, `apply`, `batch`, `delete`, edição PBIR e prototipagem mocada.
- **PROIBIDO / BLOQUEADO:** `bench`, `render`, `dax_query_operations Execute` e `trace_operations`.
- Para validar layout/storytelling sem expor dados reais, use **`templates/prototype_template.html`** + **`scripts/serve_prototype.py`** com dados mocados.

## 2. Comandos Seguros (`scripts/pbi_cli.py --safe`)
```bash
python scripts/pbi_cli.py --safe doctor
python scripts/pbi_cli.py --safe inspect
python scripts/pbi_cli.py --safe get "<Medida>"
python scripts/pbi_cli.py --safe validate medida.dax
python scripts/pbi_cli.py --safe apply "<Medida>" medida.dax --table "#Medidas"
python scripts/pbi_cli.py --safe batch manifest.json
```

## 3. Guias Especializados (dentro de `references/`)
- **Modelagem & SQL First:** `references/powerbi-modeling/SKILL.md` e `references/power-query/SKILL.md`.
- **Otimização DAX (sintaxe/padrões):** `references/dax/SKILL.md`.
- **Protótipo Mocado & Interface:** `references/dashboard-prototype/SKILL.md`, `references/html-content/SKILL.md`, `references/svg-visuals/SKILL.md`.
- **Visuais Nativos (PBIP/PBIR):** `references/pbir-cli/SKILL.md` e `references/pbir-format/SKILL.md`.
"""


def copy_tree_clean(src: Path, dst: Path) -> None:
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(
        src,
        dst,
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "medida_atual.json", "preview.html"),
    )


def build_dirr_bundle(dest_dir: Path, is_safe: bool, include_exe: bool, dry_run: bool) -> None:
    if dry_run:
        print(f"  [dry-run] bundle {dest_dir.name} -> {dest_dir} (exe={'yes' if include_exe else 'shared'})")
        return

    if dest_dir.exists():
        shutil.rmtree(dest_dir)
    dest_dir.mkdir(parents=True, exist_ok=True)

    # 1. SKILL.md
    (dest_dir / "SKILL.md").write_text(
        PBI_DIRR_SAFE_SKILL_MD if is_safe else PBI_DIRR_SKILL_MD,
        encoding="utf-8",
    )

    # 2. scripts/ (pbi-mcp + dashboard-prototype)
    scripts_dst = dest_dir / "scripts"
    copy_tree_clean(SKILLS_DIR / "pbi-mcp" / "scripts", scripts_dst)
    proto_srv = SKILLS_DIR / "dashboard-prototype" / "scripts" / "serve_prototype.py"
    if proto_srv.exists():
        shutil.copy2(proto_srv, scripts_dst / "serve_prototype.py")

    # 3. templates/ (pbi-mcp + dashboard-prototype + repo themes)
    tpl_dst = dest_dir / "templates"
    copy_tree_clean(SKILLS_DIR / "pbi-mcp" / "templates", tpl_dst)
    proto_tpl = SKILLS_DIR / "dashboard-prototype" / "templates" / "prototype_template.html"
    if proto_tpl.exists():
        shutil.copy2(proto_tpl, tpl_dst / "prototype_template.html")
    repo_themes = REPO_ROOT / "templates" / "themes"
    if repo_themes.exists():
        copy_tree_clean(repo_themes, tpl_dst / "themes")

    # 4. mcp-server/ (copy .exe only once into pbi-dirr to save ~40MB, or if safe-only)
    if include_exe:
        copy_tree_clean(SKILLS_DIR / "pbi-mcp" / "mcp-server", dest_dir / "mcp-server")

    # 5. references/ (bundle all domain skills cleanly inside references/)
    refs_dst = dest_dir / "references"
    refs_dst.mkdir(parents=True, exist_ok=True)
    for ref_name in BUNDLE_REF_SKILLS:
        src = SKILLS_DIR / ref_name
        if src.exists():
            copy_tree_clean(src, refs_dst / ref_name)


def register_mcp_antigravity(command: list[str], dry_run: bool) -> None:
    cfg_path = Path.home() / ".gemini" / "config" / "mcp_config.json"
    if dry_run:
        print(f"  [dry-run] MCP Antigravity -> {cfg_path} ({command[0]})")
        return
    data: dict = {}
    if cfg_path.exists():
        try:
            data = json.loads(cfg_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            data = {}
    servers = data.setdefault("mcpServers", {})
    servers["powerbi-modeling"] = {"command": command[0], "args": command[1:]}
    cfg_path.parent.mkdir(parents=True, exist_ok=True)
    cfg_path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def register_mcp_opencode(command: list[str], dry_run: bool) -> None:
    cfg_path = Path.home() / ".config" / "opencode" / "opencode.json"
    if dry_run:
        print(f"  [dry-run] MCP OpenCode -> {cfg_path} ({command[0]})")
        return
    data: dict = {"$schema": "https://opencode.ai/config.json"}
    if cfg_path.exists():
        try:
            data = json.loads(cfg_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            pass
    mcp = data.setdefault("mcp", {})
    mcp["powerbi-modeling"] = {"type": "local", "command": command, "enabled": True}
    cfg_path.parent.mkdir(parents=True, exist_ok=True)
    cfg_path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def register_mcp_claude(command: list[str], dry_run: bool) -> None:
    cfg_path = Path.home() / ".claude.json"
    if dry_run:
        print(f"  [dry-run] MCP Claude -> {cfg_path} ({command[0]})")
        return
    data: dict = {}
    if cfg_path.exists():
        try:
            data = json.loads(cfg_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            data = {}
    servers = data.setdefault("mcpServers", {})
    servers["powerbi-modeling"] = {"command": command[0], "args": command[1:]}
    cfg_path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def register_mcp_codex(command: list[str], dry_run: bool) -> None:
    cfg_path = Path.home() / ".codex" / "config.toml"
    if dry_run:
        print(f"  [dry-run] MCP Codex -> {cfg_path} ({command[0]})")
        return
    args_toml = ", ".join(f'"{a.replace(chr(92), chr(92)*2)}"' for a in command[1:])
    block = (
        "\n[mcp_servers.powerbi-modeling]\n"
        f'command = "{command[0].replace(chr(92), chr(92)*2)}"\n'
        f"args = [{args_toml}]\n"
    )
    existing = cfg_path.read_text(encoding="utf-8") if cfg_path.exists() else ""
    if "[mcp_servers.powerbi-modeling]" in existing:
        return
    cfg_path.parent.mkdir(parents=True, exist_ok=True)
    cfg_path.write_text(existing + block, encoding="utf-8")


MCP_REGISTRARS = {
    "antigravity": register_mcp_antigravity,
    "opencode": register_mcp_opencode,
    "claude": register_mcp_claude,
    "codex": register_mcp_codex,
}


def main() -> int:
    parser = argparse.ArgumentParser(description="Instala o pacote Power BI Dirr (pbi-dirr e pbi-dirr-safe) para Antigravity, OpenCode, Codex e Claude.")
    parser.add_argument("--targets", default="all", help="antigravity,opencode,codex,claude (padrao: all)")
    parser.add_argument("--profile", default="both", choices=["both", "standard", "safe"], help="Quais skills empacotadas instalar: both (pbi-dirr + pbi-dirr-safe), standard ou safe")
    parser.add_argument("--mode", default="standard", choices=["standard", "safe"], help="Modo padrao gravado em ~/.pbi_mcp_mode e no MCP (standard ou safe)")
    parser.add_argument("--register-mcp", action="store_true", help="Registra powerbi-modeling-mcp na configuracao global dos agentes")
    parser.add_argument("--dry-run", action="store_true", help="Simula a instalacao sem alterar arquivos")
    args = parser.parse_args()

    effective_mode = "safe" if args.profile == "safe" else args.mode
    targets = list(AGENT_SKILL_DIRS.keys()) if args.targets == "all" else [t.strip().lower() for t in args.targets.split(",") if t.strip()]
    invalid = [t for t in targets if t not in AGENT_SKILL_DIRS]
    if invalid:
        print(f"ERRO: targets invalidos: {invalid}. Validos: {list(AGENT_SKILL_DIRS.keys())}", file=sys.stderr)
        return 1

    for target in targets:
        dest_root = AGENT_SKILL_DIRS[target]
        print(f"[{target}] -> {dest_root} (profile={args.profile}, mode={effective_mode})")
        if not args.dry_run:
            dest_root.mkdir(parents=True, exist_ok=True)

        if args.profile in ("both", "standard"):
            build_dirr_bundle(dest_root / "pbi-dirr", is_safe=False, include_exe=True, dry_run=args.dry_run)
        if args.profile in ("both", "safe"):
            build_dirr_bundle(dest_root / "pbi-dirr-safe", is_safe=True, include_exe=(args.profile == "safe"), dry_run=args.dry_run)

        if args.register_mcp:
            base_skill = "pbi-dirr-safe" if (effective_mode == "safe" and args.profile != "standard") else "pbi-dirr"
            if effective_mode == "safe":
                proxy_path = dest_root / base_skill / "scripts" / "pbi_mcp_proxy.py"
                cmd = [sys.executable, str(proxy_path), "--start", "--accept-eula"]
            else:
                exe_path = dest_root / "pbi-dirr" / "mcp-server" / "powerbi-modeling-mcp.exe"
                cmd = [str(exe_path), "--start"]
            MCP_REGISTRARS[target](cmd, dry_run=args.dry_run)

    mode_file = Path.home() / ".pbi_mcp_mode"
    if args.dry_run:
        print(f"  [dry-run] mode={effective_mode} -> {mode_file}")
    else:
        mode_file.write_text(effective_mode, encoding="utf-8")
        print(f"Modo configurado: {effective_mode} ({mode_file})")

    print("Concluido.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
