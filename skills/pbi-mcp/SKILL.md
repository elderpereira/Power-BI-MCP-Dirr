---
name: pbi-mcp
description: CLI portátil e econômica em tokens para conectar e editar Power BI Desktop via powerbi-modeling-mcp (discover, doctor, inspect, get, validate, apply, batch, bench, render). Use sempre que precisar conectar ao Power BI Desktop aberto, inspecionar modelo com poucos tokens, validar/criar/atualizar medidas DAX ou fazer benchmark de consultas.
---

# Power BI MCP (`pbi-mcp`)

CLI portátil (`scripts/pbi_cli.py`) + servidor MCP oficial (`mcp-server/powerbi-modeling-mcp.exe`) desenhada para **gastar o mínimo possível de tokens** e **evitar falhas de conexão**.

## Regra nº 1 — Ambiente e Descoberta

Antes de afirmar que o Power BI está fechado ou que falta dependência:
1. Se você tiver acesso direto às ferramentas MCP (`connection_operations`), use `ListLocalInstances` → `Connect`.
2. Se for rodar via terminal, **rode `doctor` primeiro**:
   ```bash
   python scripts/pbi_cli.py doctor
   ```
   > **Atenção (Sandbox Windows):** se o terminal rodar em sandbox isolada, `doctor`/`discover` pode não enxergar os processos do host (`msmdsrv.exe`). Nesse caso, execute fora da sandbox ou use a ferramenta MCP nativa do agente.

## Comandos econômicos em tokens (`pbi_cli.py`)

Todos os comandos suprimem logs de inicialização do `.exe` e retornam saída compacta (use `--json` apenas se precisar do payload bruto). A porta é descoberta automaticamente na mesma sessão se `--port` for omitido.

| Comando | O que faz | Economia vs. MCP bruto |
|---|---|---|
| `doctor` | Verifica Python, `mcp`, Node/`npx`, `.exe`, instâncias PBI e skills globais | 1 chamada |
| `discover` | Lista portas e janelas do Power BI aberto (`PORT \| TITLE \| PID`) | 1 linha/instância |
| `inspect` | Resumo compacto: tabelas, contagem de colunas, relacionamentos e nomes de medidas | ~80–95% menos tokens |
| `get "<Medida>"` | Imprime **apenas** a expressão DAX limpa (sem envelope JSON) | ~80% menos tokens |
| `validate <arquivo_ou_dax>` | Valida sintaxe DAX via `EVALUATE ROW(...)` | `OK` ou erro curto |
| `apply "<Medida>" <arquivo_ou_dax> [--table #Medidas]` | Valida + cria/atualiza medida (cria `#Medidas` se faltar) em **1 sessão** | 1 processo só |
| `batch <manifest.json>` | Valida/aplica N medidas em **1 única sessão MCP** | ~85% mais rápido |
| `bench <query_ou_dax> [--rows 5]` | Executa query DAX, mede latência (`ms`) e mostra amostra compacta | Ideal p/ otimização |
| `render <arquivo_ou_dax> [--out preview.html]` | Gera HTML sem despejar o HTML inteiro no contexto da IA | Evita flood de tokens |
| `delete "<Medida>" [--table #Medidas]` | Remove uma medida | 1 linha |

## Exemplos rápidos

```bash
# 1. Checar ambiente e descobrir porta
python scripts/pbi_cli.py doctor

# 2. Mapear modelo gastando poucos tokens
python scripts/pbi_cli.py inspect

# 3. Ler expressão DAX de uma medida
python scripts/pbi_cli.py get "Total Vendas"

# 4. Validar e aplicar medida (auto-cria tabela #Medidas se precisar)
python scripts/pbi_cli.py apply "Minha Medida" medida.dax --table "#Medidas"

# 5. Aplicar várias medidas em 1 sessão (manifest.json: [{"name":"M1","table":"#Medidas","file":"m1.dax"}])
python scripts/pbi_cli.py batch manifest.json

# 6. Benchmark de consulta DAX para otimização
python scripts/pbi_cli.py bench "EVALUATE TOPN(10, 'Calendario')" --rows 5
```

## Dois Modos de Operação (`standard` vs `safe`)

| Modo | O que permite | O que bloqueia | Quando usar |
|---|---|---|---|
| **`standard`** (padrão) | Tudo: `inspect`, `get`, `validate`, `apply`, `batch`, `bench`, `render` | Nada | Dados de desenvolvimento / sem restrição |
| **`safe`** (Informação Segura / LGPD) | Apenas metadados e sintaxe: `doctor`, `inspect`, `get`, `validate`, `apply`, `batch`, `delete` | **`bench` e `render`** (bloqueados tecnicamente) | Empresas/modelos com dados sensíveis onde a IA **não pode ler valores reais** |

> **Regra obrigatória no modo `safe`:** se `doctor` mostrar `mode=safe`, **NUNCA** chame `dax_query_operations { operation: "Execute" }` no MCP nativo (use apenas `Validate`), e use `dashboard-prototype` (dados mocados) para prototipagem visual.

Alternar modo via CLI:
```bash
python scripts/pbi_cli.py mode safe      # ativa Modo Informação Segura
python scripts/pbi_cli.py mode standard  # volta ao modo completo
```

## Scripts legados

`pbi_apply_exe.py`, `pbi_apply.py` e `pbi_getmeasure.py` foram mantidos apenas por compatibilidade; prefira sempre `pbi_cli.py`.
