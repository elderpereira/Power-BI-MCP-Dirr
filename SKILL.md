---
name: powerbi-skills
description: Repositório de skills para Power BI Desktop com preferência por MCP Server (powerbi-modeling-mcp). Use quando o usuário mencionar Power BI, PBIX/PBIP, DAX, medidas, modelo semântico, TMDL, Tabular Editor, PBIR, SVG/HTML visuals ou automação via XMLA/TOM.
---

# Power BI Skills — MCP First

> **Regra de ouro:** prefira sempre o **MCP Server** (`powerbi-modeling-mcp`) para qualquer operação no modelo. Só caia para `te` CLI, TOM (`connect-pbid`) ou TMDL quando o MCP não estiver disponível ou não cobrir a operação.
> **Modo Informação Segura (`safe`):** se `pbi_cli.py doctor` indicar `mode=safe` (ou `PBI_SAFE_MODE=1`), a IA está **proibida** de executar queries que retornem linhas de dados (`bench`, `render`, `dax_query_operations Execute`). Trabalhe apenas com metadados estruturais (`inspect`), expressões DAX (`get`/`apply`/`validate`) e protótipos mocados (`dashboard-prototype`).

## Hierarquia de ferramentas (obrigatória)

| Prioridade | Ferramenta | Quando usar |
|------------|------------|-------------|
| **1 — MCP** | `mcp-server/powerbi-modeling-mcp.exe --start` ou `npx @microsoft/powerbi-modeling-mcp` → `connection_operations`, `measure_operations`, `dax_query_operations` etc. | **Sempre primeiro.** Cobre 95% dos casos: conectar, listar/criar/atualizar medidas, validar DAX, executar queries. É o que `skills/pbi-mcp/scripts/pbi_apply_exe.py` faz por baixo. |
| 2 — te CLI | `te` (cross-platform) / `TabularEditor.exe` | Quando precisa de `bpa`, `vertipaq`, deploy, ou propriedades que o MCP não expõe. Ver `skills/te-cli/`, `skills/semantic-model/` |
| 3 — TOM fallback | `skills/connect-pbid/` (PowerShell + TOM/ADOMD) | **Só se MCP e te indisponíveis.** Requer PowerShell + NuGet TOM. Útil para traces `EVALUATEANDLOG`, Desktop Bridge |
| 4 — TMDL direto | `skills/tmdl/` + `skills/pbip/` | Edição de arquivos `.tmdl` em PBIP quando Desktop fechado |

**Nunca edite `report.json`/`visual.json` manualmente** se `pbir-cli` estiver disponível — use `skills/pbir-cli/`.

## Roteamento por intenção (ver [docs/INDICE-SKILLS.md](docs/INDICE-SKILLS.md))

| Usuário quer... | Skill principal | Ferramenta |
|---|---|---|
| Planejar dashboard / storytelling / protótipo HTML mocado | `skills/dashboard-prototype/` | `prototype_template.html` + `serve_prototype.py` |
| Diagnosticar ambiente / conectar / inspecionar / gravar medida | `skills/pbi-mcp/` | `pbi_cli.py` (`doctor`, `inspect`, `apply`, `batch`) |
| Modelagem (star schema, relações, RLS) | `skills/powerbi-modeling/` | MCP → `semantic-model` → `tmdl` |
| Otimizar DAX lento | `skills/dax/` | `pbi_cli.py bench` + `dax/references/` |
| Visual HTML Content / SVG inline | `skills/html-content/`, `skills/svg-visuals/` | `pbi_cli.py render` |
| Power Query (M) | `skills/power-query/` | `partition_operations` (MCP) |
| BPA / naming / C# macros | `skills/bpa-rules/`, `skills/standardize-naming-conventions/` | `te` CLI (`te-cli` / `c-sharp-scripting`) |
| Reports/PBIR, themes, Deneb | `skills/pbir-cli/`, `skills/pbi-report-design/`, `skills/deneb-visuals/` | `pbir` CLI |

## Fluxo padrão (agente — econômico em tokens)

1. **Checar ambiente / descobrir BI aberto** (nunca assuma que o Power BI está fechado sem rodar um dos dois):
   - Via MCP direto: `connection_operations { operation: "ListLocalInstances" }` → `Connect`
   - Via CLI portátil: `python skills/pbi-mcp/scripts/pbi_cli.py doctor`
   > **Nota Windows Sandbox:** se o terminal estiver isolado, `doctor` pode não ver o processo do host. Rode fora da sandbox ou use as ferramentas MCP nativas.
2. **Inspecionar com poucos tokens:**
   - `python skills/pbi-mcp/scripts/pbi_cli.py inspect` (resumo de tabelas, relacionamentos e nomes de medidas — ~90% menos tokens que `List` bruto)
3. **Ler, validar, aplicar ou fazer benchmark:**
   - Ler DAX limpo: `python skills/pbi-mcp/scripts/pbi_cli.py get "<Medida>"`
   - Validar + gravar em 1 sessão: `python skills/pbi-mcp/scripts/pbi_cli.py apply "<Medida>" medida.dax --table "#Medidas"`
   - Lote em 1 sessão: `python skills/pbi-mcp/scripts/pbi_cli.py batch manifest.json`
   - Benchmark de consulta DAX: `python skills/pbi-mcp/scripts/pbi_cli.py bench query.dax --rows 5`
   - Preview HTML: `python skills/pbi-mcp/scripts/pbi_cli.py render medida.dax --out preview.html`

## Comandos de referência (MCP first)

```bash
# Diagnóstico do ambiente (Python, Node, .exe, PBI aberto, skills)
python skills/pbi-mcp/scripts/pbi_cli.py doctor

# Resumo compacto do modelo
python skills/pbi-mcp/scripts/pbi_cli.py inspect

# Validar e gravar no modelo em 1 sessão
python skills/pbi-mcp/scripts/pbi_cli.py apply "Minha Medida" medida.dax --table "#Medidas"
```

Via MCP direto (sem scripts Python):
```
connection_operations { operation: "ListLocalInstances" }
connection_operations { operation: "Connect", dataSource: "localhost:<PORTA>" }
dax_query_operations { operation: "Validate", query: "EVALUATE ROW(\"h\", <DAX>)" }
measure_operations { operation: "Update", definitions: [{ name, tableName: "#Medidas", expression }] }
```

## Estrutura do repo

```
skills/
├── pbi-mcp/              # tooling executável MCP (canônico) + mcp-server.exe
├── powerbi-modeling/     # workflow oficial MS + references/
├── connect-pbid/         # fallback TOM (só se MCP/te falharem)
├── semantic-model/       # orquestrador te→TOM→TMDL
├── tmdl/ pbip/ pbir-cli/ pbir-format/  # PBIP/PBIR
├── dax/ bpa-rules/ te-cli/ ...         # tuning e TE
└── svg-visuals/ deneb-visuals/ ...     # visuals
mcp-server/ + scripts/    # aliases raiz para compatibilidade (apontam para skills/pbi-mcp/)
```

## Regras DAX/HTML (resumo)

- Medidas podem usar `CALCULATE`; colunas calculadas não.
- SVGs com aspas simples, sem `xmlns`/`Inkscape`.
- Nomes com espaço: `'Tabela'[Coluna com Espaço]`
- Ver detalhes em `skills/pbi-mcp/SKILL.md` e `skills/powerbi-modeling/references/MEASURES-DAX.md`

## Fallback explícito

Só use `skills/connect-pbid/` se:
- `mcp-server.exe` não está disponível E `npx` falha E `te` CLI não está instalado.
Documente o motivo no log da sessão.
