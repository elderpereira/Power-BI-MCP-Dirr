# Modo Informação Segura (`safe`) — Arquitetura e Auditoria

O **Modo Informação Segura (`safe`)** permite que a IA ajude a modelar, escrever e validar DAX e montar protótipos de dashboard **sem nunca ler dados reais (linhas) do modelo semântico** — ideal para empresas com dados sensíveis, RH, financeiro ou conformidade LGPD.

---

## 1. Os 2 Modos de Operação

| Modo | O que permite | O que bloqueia | Como ativar |
|---|---|---|---|
| **`standard`** (padrão) | Tudo: `inspect`, `get`, `validate`, `apply`, `batch`, `bench`, `render` | Nada | `python skills/pbi-mcp/scripts/pbi_cli.py mode standard` |
| **`safe`** (Informação Segura) | Apenas estrutura e fórmulas DAX: `doctor`, `inspect`, `get`, `validate`, `apply`, `batch`, `delete` | **`bench`, `render`**, **`dax_query_operations Execute`** e **`trace_operations`** | `python install.py --mode safe --register-mcp` ou `python skills/pbi-mcp/scripts/pbi_cli.py mode safe` |

---

## 2. Como o bloqueio funciona na prática (Defesa em Profundidade)

O servidor oficial `powerbi-modeling-mcp.exe` não possui flag nativa para impedir `dax_query_operations Execute` (mesmo em `--read-only`, consultas de leitura continuam liberadas). Por isso, o bloqueio foi implementado em **3 camadas**:

1. **Camada de Protocolo MCP ([`pbi_mcp_proxy.py`](../skills/pbi-mcp/scripts/pbi_mcp_proxy.py))**:
   - Quando instalado com `install.py --mode safe --register-mcp`, o proxy stdio intercepta chamadas JSON-RPC antes de chegarem ao Power BI:
     - Permite `connection_operations`, `model_operations`, `table_operations`, `column_operations`, `measure_operations`, `relationship_operations` e `dax_query_operations` com `operation: "Validate"`.
     - **Bloqueia** `dax_query_operations` (`Execute` ou qualquer operação != `Validate`) e `trace_operations`, retornando erro `isError: True`.
2. **Camada CLI ([`pbi_cli.py`](../skills/pbi-mcp/scripts/pbi_cli.py) e [`pbi_apply_exe.py`](../skills/pbi-mcp/scripts/pbi_apply_exe.py))**:
   - Comandos `bench` e `render` retornam `BLOCKED [safe-mode]` (`rc=2`) sem abrir conexão para leitura de linhas.
3. **Camada de Instrução (`SKILL.md`) + Prototipagem Mocada (`dashboard-prototype`)**:
   - Orienta a IA a usar `validate` para checar sintaxe e [`dashboard-prototype`](../skills/dashboard-prototype/SKILL.md) com dados mocados para validar layout e storytelling.

---

## 3. Resultado da Auditoria Adversarial

Auditado ao vivo contra instância aberta do Power BI Desktop (resultados salvos em [`docs/benchmarks/safe_mode_audit.json`](benchmarks/safe_mode_audit.json)):

- **V1 (`pbi_cli.py --safe bench`)**: Bloqueado (`rc=2`)
- **V2 (`pbi_cli.py --safe render`)**: Bloqueado (`rc=2`)
- **V3 (`pbi_apply_exe.py render`)**: Bloqueado (`rc=2`)
- **V4 (`pbi_cli.py --safe inspect`)**: Permitido (`rc=0`, `280 chars` — apenas metadados estruturais)
- **V5 (Proxy MCP JSON-RPC)**: `Validate` permitido · `Execute` bloqueado · `Trace` bloqueado

---

## 4. Recomendação para Ambientes Corporativos de Alta Segurança

- **Na camada MCP/CLI**, o `pbi_mcp_proxy.py` garante o bloqueio mesmo se o usuário ou um prompt tentar forçar `dax_query_operations Execute`.
- **Na camada do agente (Shell/Bash)**, se o objetivo for impedimento absoluto contra escrita de scripts arbitrários fora da skill, desabilite a ferramenta de shell/bash livre no agente corporativo e deixe apenas o servidor MCP `powerbi-modeling` (via `pbi_mcp_proxy.py`) habilitado.
