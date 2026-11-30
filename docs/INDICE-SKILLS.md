# Índice Mestre de Skills — Power BI Desktop + MCP

Guia de decisão rápida para a IA escolher a **skill certa** na **ordem certa**, evitando desperdício de tokens.

> **Regra de ouro:** antes de carregar skills longas ou despejar JSONs do modelo, rode `pbi_cli.py doctor` e `pbi_cli.py inspect` (ou `ListLocalInstances` → `Connect` via MCP nativo).

---

## 1. Mapa de Decisão por Intenção

| O que o usuário quer fazer? | 1ª Skill (Principal) | Skills de Apoio | Comando / Ferramenta chave |
|---|---|---|---|
| **Planejar dashboard / storytelling / protótipo HTML mocado** | [`dashboard-prototype`](../skills/dashboard-prototype/SKILL.md) | [`pbi-report-design`](../skills/pbi-report-design/SKILL.md) | `prototype_template.html` + `serve_prototype.py` |
| **Checar ambiente / descobrir BI aberto** | [`pbi-mcp`](../skills/pbi-mcp/SKILL.md) | — | `pbi_cli.py doctor` / `discover` |
| **Entender tabelas, colunas e medidas do modelo** | [`pbi-mcp`](../skills/pbi-mcp/SKILL.md) | [`powerbi-modeling`](../skills/powerbi-modeling/SKILL.md) | `pbi_cli.py inspect` (~98% menos tokens) |
| **Ler, criar, validar ou atualizar medidas DAX** | [`pbi-mcp`](../skills/pbi-mcp/SKILL.md) | [`powerbi-modeling`](../skills/powerbi-modeling/SKILL.md) | `pbi_cli.py get` / `apply` / `batch` |
| **Otimizar DAX lento / corrigir anti-patterns** | [`dax`](../skills/dax/SKILL.md) | [`pbi-mcp`](../skills/pbi-mcp/SKILL.md), [`connect-pbid`](../skills/connect-pbid/SKILL.md) | `pbi_cli.py bench` + `dax/references/dax-patterns.md` |
| **Criar/revisar Star Schema, relações, RLS** | [`powerbi-modeling`](../skills/powerbi-modeling/SKILL.md) | [`semantic-model`](../skills/semantic-model/SKILL.md) | MCP (`relationship_operations`, `security_role_operations`) |
| **Editar modelo offline em arquivos `.tmdl` / `.pbip`** | [`tmdl`](../skills/tmdl/SKILL.md) | [`pbip`](../skills/pbip/SKILL.md) | Edição direta de `.tmdl` |
| **Criar/validar partições Power Query (M)** | [`power-query`](../skills/power-query/SKILL.md) | [`powerbi-modeling`](../skills/powerbi-modeling/SKILL.md) | `partition_operations` (MCP) / M |
| **Auditar boas práticas (BPA) ou padronizar nomes** | [`bpa-rules`](../skills/bpa-rules/SKILL.md) | [`standardize-naming-conventions`](../skills/standardize-naming-conventions/SKILL.md), [`te-cli`](../skills/te-cli/SKILL.md) | `te bpa` |
| **Automação em massa / Calculation Groups via C#** | [`c-sharp-scripting`](../skills/c-sharp-scripting/SKILL.md) | [`te-cli`](../skills/te-cli/SKILL.md), [`te2-cli`](../skills/te2-cli/SKILL.md) | `te` / `TabularEditor.exe` |
| **Criar cards/tabelas HTML Content com storytelling** | [`html-content`](../skills/html-content/SKILL.md) | [`svg-visuals`](../skills/svg-visuals/SKILL.md), [`pbi-mcp`](../skills/pbi-mcp/SKILL.md) | `ADDCOLUMNS(SUMMARIZE(...))` + `pbi_cli.py render` |
| **Criar gráficos SVG inline via DAX (`ImageUrl`)** | [`svg-visuals`](../skills/svg-visuals/SKILL.md) | [`pbi-mcp`](../skills/pbi-mcp/SKILL.md) | Sparklines, bullet, gauges |
| **Criar/editar páginas e visuais em relatório PBIR** | [`pbir-cli`](../skills/pbir-cli/SKILL.md) | [`pbir-format`](../skills/pbir-format/SKILL.md), [`create-pbi-report`](../skills/create-pbi-report/SKILL.md) | `pbir` CLI |
| **Design visual, acessibilidade, temas e revisão** | [`pbi-report-design`](../skills/pbi-report-design/SKILL.md) | [`modifying-theme-json`](../skills/modifying-theme-json/SKILL.md), [`review-report`](../skills/review-report/SKILL.md) | `pbir` CLI + JSON themes |
| **Gráficos avançados Vega / Vega-Lite** | [`deneb-visuals`](../skills/deneb-visuals/SKILL.md) | [`pbir-cli`](../skills/pbir-cli/SKILL.md) | Deneb spec em PBIR |

---

## 2. Catálogo Completo (22 Skills Ativas)

### Núcleo (7 skills — instaladas por padrão no `install.py`)
1. `pbi-mcp` — CLI econômica em tokens (`pbi_cli.py`) + servidor `powerbi-modeling-mcp.exe`.
2. `powerbi-modeling` — Workflow oficial MS + guias de Star Schema, Relacionamentos, RLS e Performance.
3. `dax` — Framework em 4 camadas de otimização DAX (FE/SE, `dax-patterns.md`, `model-optimization.md`).
4. `html-content` — UI/UX, IBCS e performance DAX para o visual HTML Content.
5. `svg-visuals` — Medidas DAX geradoras de SVG (`ImageUrl`).
6. `pbir-cli` — CLI `pbir` para manipular relatórios PBIR e interagir com Desktop.
7. `power-query` — Autoria e validação de código M em partições.

### Complementares (15 skills — instaladas com `install.py --all`)
- **Modelagem & TE**: `semantic-model`, `tmdl`, `pbip`, `bpa-rules`, `standardize-naming-conventions`, `te-cli`, `te2-cli`, `c-sharp-scripting`, `connect-pbid` (fallback PowerShell/TOM).
- **Relatórios & Visuais**: `pbir-format`, `create-pbi-report`, `review-report`, `pbi-report-design`, `modifying-theme-json`, `deneb-visuals`.

---

## 3. Fluxo Recomendado de Desenvolvimento (Menor Custo de Tokens)

1. `pbi_cli.py doctor` → confirma ambiente e porta XMLA.
2. `pbi_cli.py inspect` → obtém tabelas, relacionamentos e nomes das medidas em ~70 tokens.
3. `pbi_cli.py get "<Medida>"` → lê apenas o DAX da medida alvo.
4. `pbi_cli.py apply` ou `batch` → valida e grava em uma única sessão MCP.
5. `pbi_cli.py bench` → mede latência (`ms`) antes e depois de otimizar a consulta DAX.
6. `pbi_cli.py render` → valida visual HTML/SVG em `preview.html` sem poluir o contexto.
