---
name: dashboard-prototype
description: Prototipagem rápida de dashboards Power BI em HTML mínimo com dados mocados, storytelling estruturado (pirâmide invertida) e painel de especificações técnicas, mais servidor local para visualização. Use quando o usuário quiser planejar, desenhar, validar layout/storytelling ou especificar um dashboard antes de implementar no Power BI Desktop.
---

# Dashboard Storytelling & HTML Prototyping

Antes de abrir o Power BI Desktop ou escrever DAX complexo, valide **storytelling, layout e especificações** em um protótipo HTML único (`prototype.html`) com dados mocados.

## 1. Framework de Storytelling (Obrigatório)

Todo protótipo deve responder em **3 segundos / 30 segundos / 300 segundos**:

| Camada | Tempo | Posição no Canvas (16:9) | O que contém |
|---|---|---|---|
| **1. Visão Executiva** | 3s | Topo (Header + Faixa KPI) | Título com pergunta de negócio, janela temporal, 3–5 Big Numbers com **comparativo** (vs. Meta / YoY) |
| **2. Diagnóstico / Tendência** | 30s | Meio (2–3 blocos principais) | Evolução temporal + quebra por principal dimensão (onde está o desvio?) |
| **3. Detalhe & Ação** | 300s | Base / Drill | Tabela/matriz ranqueada com indicadores visuais (quem/qual item precisa de ação?) |

### Regras mínimas de design
- **Canvas 16:9 (1280×720)**, grid de 12 colunas, respiro (`gap: 12px–16px`), máximo **5–7 visuais por página** (sem poluição).
- **Cores com propósito**: 1 cor primária da marca, cinza neutro para base/contexto, verde/vermelho (ou azul/laranja para daltônicos) **apenas** para bom/ruim.
- **Títulos orientados a insight**: em vez de `"Vendas"`, use `"Receita acumulada vs. Meta (YTD)"`.

## 2. Protótipo Mínimo com Especificações (Spec)

Use o template [`templates/prototype_template.html`](templates/prototype_template.html) como base. Ele já inclui:
1. **Canvas 16:9** com filtros mocados (JS mínimo) e dados fictícios realistas.
2. **Botão "Modo Spec"** no topo: alterna ou exibe abaixo as especificações exatas para implementação no Power BI:
   - Páginas e filtros necessários
   - Lista de visuais (tipo nativo vs. HTML Content / SVG)
   - Medidas DAX a criar (nome, tabela `#Medidas`, fórmula resumida)
   - Tabelas/colunas do modelo necessárias

**Mantenha o HTML enxuto**: sem frameworks externos pesados (sem React/Tailwind CDN obrigatório) para abrir instantaneamente offline ou online.

## 3. Servir o Protótipo para Visualização

Para deixar o protótipo acessível no navegador do usuário:

```bash
python skills/dashboard-prototype/scripts/serve_prototype.py prototype.html --port 8765
```

- Serve em `http://localhost:8765/prototype.html` (aceita `--dir` ou caminho direto do arquivo HTML).
- Se quiser compartilhar fora da máquina (link público temporário), rode em paralelo (caso instalado): `cloudflared tunnel --url http://localhost:8765` ou `ngrok http 8765`.
- **Nota Windows Sandbox:** para que o navegador do usuário acesse `http://localhost:8765`, o servidor precisa rodar fora da sandbox (`BypassSandbox: true`).

## 4. Transição para o Power BI (Pós-Aprovação)

Assim que o usuário aprovar o protótipo:
1. Use [`powerbi-modeling`](../powerbi-modeling/SKILL.md) + [`pbi-mcp`](../pbi-mcp/SKILL.md) (`inspect` → `batch`) para criar as medidas da aba **Spec**.
2. Use [`html-content`](../html-content/SKILL.md) / [`svg-visuals`](../svg-visuals/SKILL.md) para os visuais customizados e [`pbir-cli`](../pbir-cli/SKILL.md) para montar as páginas.
