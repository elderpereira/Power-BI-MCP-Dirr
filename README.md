# Power BI Skills

> **Repositório portátil de skills para Power BI Desktop — com preferência por MCP Server.**

Automatize Power BI Desktop via **Model Context Protocol (MCP)**: crie medidas DAX, gere visuals HTML/SVG, valide e publique no modelo sem sair do terminal ou do agente. Quando o MCP não alcança, o repo já traz os fallbacks (`te` CLI, TOM, TMDL, PBIR).

<p>

![Power BI](https://img.shields.io/badge/Power%20BI-Desktop-F2C811?style=flat-square&logo=powerbi&logoColor=000)
![MCP](https://img.shields.io/badge/MCP-powerbi--modeling--mcp-0B4FA3?style=flat-square)
![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square&logo=python&logoColor=white)
![Windows](https://img.shields.io/badge/Windows-10%2F11-0078D6?style=flat-square&logo=windows&logoColor=white)
![Skills](https://img.shields.io/badge/skills-22%20(2%20bundles)-16A34A?style=flat-square)

</p>

---

## Por que este projeto?

Trabalhar com Power BI Desktop hoje exige alternar entre DAX, cliques no Desktop, Tabular Editor e edição manual de JSON. Este repo unifica tudo em **skills acionáveis por IA ou CLI**, com uma regra simples:

> **MCP primeiro. Sempre.**

- **MCP Server (`powerbi-modeling-mcp`)** faz 95% do trabalho (conectar, listar, validar, gravar medidas) via XMLA — sem PowerShell, sem TOM manual.
- **Fallbacks já curados** (`connect-pbid` via TOM, `te` CLI, `tmdl`/`pbip`, `pbir-cli`) só entram quando o MCP não cobre.

Resultado: um agente (Hermes, OpenCode, Claude) ou você no terminal executa o mesmo comando e obtém o mesmo efeito no `.pbix`/`.pbip` aberto.

## Comece em 1 minuto (copie e cole no seu agente)

Cole este prompt no **Antigravity, OpenCode, Codex ou Claude Code** para ele clonar, instalar as skills (`pbi-dirr` e `pbi-dirr-safe`), registrar o MCP e validar seu ambiente:

```text
Instale e configure o pacote Power BI Dirr no meu ambiente seguindo estes passos:
1. Clone o repositório https://github.com/elderpereira/Power-BI-MCP-Dirr.git (se ainda não existir localmente).
2. Instale as dependências Python: pip install mcp (e opcionalmente pip install pbir-cli para editar visuais nativos em .pbip).
3. Rode: python install.py --register-mcp
   (Se eu pedir apenas o modo seguro/LGPD sem leitura de dados reais, use: python install.py --profile safe --register-mcp).
4. Rode: python skills/pbi-mcp/scripts/pbi_cli.py doctor
5. Me mostre o resultado do doctor confirmando quais agentes, dependências e instâncias do Power BI foram detectadas.
```

---

## Dois Modos de Uso: Normal (`pbi-dirr`) vs. Informação Segura (`pbi-dirr-safe`)

Escolha o modo conforme a sensibilidade dos dados do seu Power BI:

| Modo | Skill instalada | O que a IA pode fazer | O que é bloqueado |
|---|---|---|---|
| **Normal (`standard`)** | **`pbi-dirr`** | Tudo: inspecionar modelo, criar/otimizar medidas DAX, executar queries (`bench`), gerar previews (`render`), prototipar e editar visuais PBIR | Nada |
| **Informação Segura (`safe` / LGPD)** | **`pbi-dirr-safe`** | Ler **apenas metadados** (tabelas, colunas, relacionamentos, nomes/fórmulas de medidas), validar sintaxe DAX, gravar medidas e prototipar com dados mocados | **Leitura de dados reais (linhas)**: `bench`, `render`, `dax_query_operations Execute` e `trace_operations` bloqueados na CLI e no proxy MCP (`pbi_mcp_proxy.py`) |

> Detalhes técnicos e auditoria de segurança: [`docs/MODO-SEGURO.md`](docs/MODO-SEGURO.md)

Alternar modo a qualquer momento:
```powershell
python skills/pbi-mcp/scripts/pbi_cli.py mode safe      # ativa Modo Informação Segura
python skills/pbi-mcp/scripts/pbi_cli.py mode standard  # volta ao modo normal
```

---

## Demonstração (30s)

```bash
# 1. Checa Python, Node, MCP e porta do Power BI aberto
python skills/pbi-mcp/scripts/pbi_cli.py doctor

# 2. Resumo do modelo gastando ~98% menos tokens
python skills/pbi-mcp/scripts/pbi_cli.py inspect

# 3. Valida e grava medida em 1 única sessão MCP
python skills/pbi-mcp/scripts/pbi_cli.py apply "Dashboard HTML" medida.dax --table "#Medidas"

# 4. Preview no navegador (modo normal)
python skills/pbi-mcp/scripts/pbi_cli.py render medida.dax --out preview.html
```

Via agente com MCP direto:
```
connection_operations ListLocalInstances → Connect localhost:64857 → dax_query_operations Validate → measure_operations Update
```

## Catálogo de skills (22 no repo → empacotadas em `pbi-dirr` e `pbi-dirr-safe`)

### Núcleo — MCP First
| Skill | O que faz | Quando usar |
|-------|-----------|-------------|
| **pbi-mcp** | CLI econômica (`pbi_cli.py`) + proxy seguro (`pbi_mcp_proxy.py`) + `.exe` | Conectar, `doctor`, `inspect`, `get`, `apply`, `batch`, `bench`, `render` |
| **powerbi-modeling** | Workflow oficial MS + SQL-first + Star Schema / RLS | Modelagem e relacionamentos (`1:*`, evitar `*:*`) |
| **dax** | Otimização DAX + `references/dax-patterns.md` | Tuning de performance e correção de anti-patterns |
| **dashboard-prototype** | Protótipo HTML mocado + storytelling 3-30-300 + servidor local | Planejar layout e especificações antes de ir para o PBI |
| **html-content** / **svg-visuals** | Visuais HTML/SVG performáticos (`ADDCOLUMNS`/`SUMMARIZE` + `CONCATENATEX`) | Cards KPI, sparklines, bullet charts e tabelas ricas |
| **pbir-cli** / **power-query** | Edição de visuais nativos em `.pbip` + partições M (SQL-first) | Criar/editar páginas/visuais nativos e consultas M |

### Complementares
`connect-pbid` (TOM/ADOMD fallback) · `semantic-model` · `tmdl` · `pbip` · `bpa-rules` · `te-cli` / `te2-cli` · `c-sharp-scripting` · `standardize-naming-conventions` · `pbir-format` · `create-pbi-report` · `review-report` · `pbi-report-design` · `modifying-theme-json` · `deneb-visuals`

> Curadoria e guias: [`docs/CURADORIA.md`](docs/CURADORIA.md) · [`docs/INDICE-SKILLS.md`](docs/INDICE-SKILLS.md) · [`docs/MODO-SEGURO.md`](docs/MODO-SEGURO.md) · [`docs/benchmarks/`](docs/benchmarks/)

## Arquitetura

```
Power BI Desktop (msmdsrv.exe :porta XMLA)
        ▲
        │  localhost:<PORTA>  (MCP first)
        │
  ┌─────┴──────┐
  │ MCP Server │  powerbi-modeling-mcp.exe --start
  │  (preferência 1)  │  connection/measure/dax_query/table/relationship ops
  └─────┬──────┘
        │  fallback
  ┌─────┴──────┐
  │  te CLI / TOM / TMDL  │  te-cli, connect-pbid (PowerShell), tmdl/pbip
  └─────┬──────┘
        │  reports
  ┌─────┴──────┐
  │ pbir CLI   │  pbir-cli, pbir-format, svg-visuals, deneb
  └────────────┘

skills/pbi-mcp/scripts/pbi_apply_exe.py  ──→  MCP Server  ──→  Desktop
skills/powerbi-modeling/SKILL.md         ──→  workflow/roteamento
```

## Comece agora

### Pré-requisitos
- Windows 10/11, Power BI Desktop aberto com `.pbix`/`.pbip`
- Python 3.11+ (`pip install mcp`), Node.js opcional (fallback `npx`)
- `mcp-server/powerbi-modeling-mcp.exe` já incluso (~38MB) — ou `npx @microsoft/powerbi-modeling-mcp`

### Instalação Global (Antigravity, OpenCode, Codex e Claude)

O instalador empacota tudo em **apenas 2 skills principais** por agente (com modelagem, DAX, interface HTML/SVG, protótipo e PBIR embutidos dentro de `references/`):
- **`pbi-dirr`** — Suite completa (modo `standard`)
- **`pbi-dirr-safe`** — Modo Informação Segura / LGPD (bloqueia leitura de linhas reais via CLI + proxy MCP)

```powershell
# Simular instalação nos 4 agentes (pbi-dirr + pbi-dirr-safe + MCP)
python install.py --dry-run --register-mcp

# Instalar pbi-dirr + pbi-dirr-safe + MCP nos 4 agentes
python install.py --register-mcp

# Instalar apenas o Modo Informação Segura (pbi-dirr-safe + proxy MCP)
python install.py --profile safe --register-mcp

# Escolher agentes específicos
python install.py --targets antigravity,opencode --register-mcp
```

Caminhos globais suportados:
- **Antigravity**: `~/.gemini/config/skills/` (`mcp_config.json`)
- **OpenCode**: `~/.config/opencode/skills/` (`opencode.json`)
- **Codex**: `~/.codex/skills/` (`config.toml`)
- **Claude Code**: `~/.claude/skills/` (`~/.claude.json`)

### Uso rápido (`pbi_cli.py`)

```bash
# Verificar Python, Node, MCP exe e instâncias Power BI abertas
python skills/pbi-mcp/scripts/pbi_cli.py doctor

# Inspecionar modelo gastando ~90% menos tokens
python skills/pbi-mcp/scripts/pbi_cli.py inspect

# Validar e aplicar medida em 1 única sessão MCP
python skills/pbi-mcp/scripts/pbi_cli.py apply "Minha Medida" medida.dax --table "#Medidas"

# Benchmark de consulta DAX
python skills/pbi-mcp/scripts/pbi_cli.py bench "EVALUATE TOPN(10, 'Calendario')"
```

Hermes:
```bash
hermes mcp add --command "<repo>/mcp-server/powerbi-modeling-mcp.exe" --args "--start" --name powerbi-modeling
```

## Estrutura de pastas

```
/
├── SKILL.md                 # skill raiz — MCP First (para o agente)
├── README.md                # este arquivo
├── skills/                  # 32 skills (cada uma com SKILL.md)
│   ├── pbi-mcp/             # canônico: scripts + mcp-server + templates
│   ├── powerbi-modeling/    # oficial MS + references/
│   ├── connect-pbid/        # fallback TOM (só se MCP/te falharem)
│   ├── semantic-model/ tmdl/ pbip/ dax/ bpa-rules/ te-cli/ ...
│   ├── pbir-cli/ pbir-format/ svg-visuals/ deneb-visuals/ ...
│   └── _template/           # copie para criar nova skill
├── templates/dax/           # templates DAX compartilhados
├── scripts/ + mcp-server/   # aliases raiz (compatibilidade)
└── docs/                    # CURADORIA.md, CONTRIBUTING.md
```

## Criar nova skill

```powershell
Copy-Item -Recurse skills/_template skills/minha-skill
# edite SKILL.md, adicione scripts/, atualize README
```

Guia: [`docs/CONTRIBUTING.md`](docs/CONTRIBUTING.md) · Template: [`skills/_template/README.md`](skills/_template/README.md)

## Roadmap

- [ ] Unificar `dax` + `pbi-dax-optimization`
- [ ] Publicar MCP Python próprio a partir de `pbi_apply_exe.py` (`mcp-python-generator`)
- [ ] Templates `svg-visuals` para medidas HTML (sparklines, bullet, gauges)

---

**Repositório oficial do MCP:** https://github.com/microsoft/powerbi-modeling-mcp · **Docs:** https://learn.microsoft.com/power-bi/
