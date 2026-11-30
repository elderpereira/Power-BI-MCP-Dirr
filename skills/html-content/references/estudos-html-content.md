# Estudos: HTML Content Visual para Power BI

Documento compilado a partir do site oficial (https://html-content.com/) e das melhores práticas da comunidade (YouTube, Data Stories, etc.).

## 1. Visão Geral dos 2 Complementos (Edições)

O HTML Content é um custom visual de Power BI de Daniel Marsh-Patrick, que interpreta texto ou DAX como HTML/CSS/SVG nativo e renderiza no canvas. Ele vem em duas edições:

| Funcionalidade | HTML Content (Regular) | HTML Content Lite (Certified) 🛡️ |
| --- | --- | --- |
| **Certificação Microsoft** | Não ❌ | Sim ✅ |
| **Exportação p/ PDF/PPTX** | Não suportada (em branco) | Suportada |
| **Sanitização de Código** | Nenhuma (todo o HTML passa) | Rigorosa (apenas tags e atributos permitidos) |
| **Arquivos Remotos (Imagens/CSS)**| Permitido via URLs HTTP/HTTPS | **Bloqueado** (CSP). Imagens apenas via `data:image/...;base64` |
| **Fontes Web / `@font-face`** | Permitido | **Bloqueado** (use System fonts: `Segoe UI`) |
| **JavaScript / Eventos `on*`** | Não recomendado/Apoio limitado no sandbox | **Bloqueado e removido** |
| **Links / Hyperlinks `<a>`** | Requer consentimento (API custom) | Requer a opção *Allow opening URLs* ativada |

**Como Escolher:**
- Use a **Lite (Certified)** se sua organização possui políticas estritas que barram visuais não-certificados ou se o dashboard precisar ser exportado para PDF.
- Use a **Regular** para incorporar SVGs dinâmicos via URL remota, iframes ou usar fonts customizadas.

## 2. Como Trabalhar com Cada Um

### Para a Versão Regular:
Pode usar HTML direto:
```dax
<HTML> Flag = "<img src='https://html-content.com/img/flags/" & [Country Code] & ".png'>"
```
Pode usar CSS com imports remotos sem problemas.

### Para a Versão Lite (Certified):
A segurança exige adaptações de código:
- **Imagens devem ser Base64 ou SVG Inline:**
  Não use `src="https://..."`. Em vez disso, incorpore via DAX: `src="data:image/svg+xml;utf8,<svg>...</svg>"`
- **Não use `//` para comentários no CSS:**
  Comentários em bloco `/* ... */` são permitidos. O parser sanitiza e apaga os blocos se houver tokens perigosos.
- **Interatividade nativa:**
  Ao invés de `<a onclick="...">`, use os mecanismos de *Cross-filtering* do Power BI ou *Allow opening URLs* para enviar links (apenas `http:` e `https:`, esquemas `javascript:` são varridos via NFKC-normalized check).

## 3. Padrões de Uso DAX + HTML

### A. Contexto de Linha Simples (Granularidade)
Jogue a coluna categórica no campo "Granularity" (ou "Values" antigo) do visual e use uma medida `FORMAT()` simples:
```dax
<HTML> Sales KPI = 
VAR val = FORMAT([Total Sales], "$#,##0")
RETURN "<div><span class='kpi'>" & val & "</span></div>"
```

### B. O Padrão de Tabela HTML Completa (Singleton / Encapsulamento)
Muitos criadores (como visto no YouTube por "How to Power BI" e Enterprise DNA) montam a tabela na própria medida, com CSS acoplado:
```dax
<HTML> Matriz Rica = 
VAR SourceData = 
    ADDCOLUMNS(
        SUMMARIZE('Table', 'Table'[Country]),
        "Sales", FORMAT([Total Sales], "$#,##0")
    )
VAR TableRows = 
    CONCATENATEX(
        SourceData,
        "<tr><td>" & [Country] & "</td><td>" & [Sales] & "</td></tr>"
    )
RETURN 
"<style>table { width:100%; border-collapse: collapse; } td { padding: 4px; }</style>" &
"<table>" & TableRows & "</table>"
```
*Esse padrão é vital para aplicar condicionais ricas via IF() no DAX, trocando classes CSS dinamicamente com base nas metas (ex: `<span class='megabucks'>`).*

## 4. Deep Search & Comunidade

Pesquisas externas do YouTube e galerias do AppSource mostram que o visual é mais utilizado para:
1. **Bullet Charts Dinâmicos (SVG):** Medidas DAX construindo `<svg>` strings com base nos limites. 
2. **Sparklines:** Injeção de pontos poligonais calculados em M ou DAX dentro do `<svg viewBox="...">`.
3. **Cartões de Múltiplos Estados:** Um card que renderiza ícones (Base64) diferentes dependendo da variação Year-Over-Year.
4. **Tabelas Estilizadas "Paginated-like":** Quando o visual nativo *Table* ou *Matrix* do PBI não alcança o visual esperado pelo cliente, o HTML Content preenche o gap renderizando a grid completa.

## 5. Próximos Passos (Para a Skill)
O template da Skill deve orientar o Agente a:
- Conhecer as limitações da versão *Lite*.
- Escrever o DAX sempre convertendo aspas duplas de HTML para aspas simples (ex: `<div class='teste'>`) ou usando duplas com escape DAX (`""`).
- Quando gerando HTML, construir tabelas virtuais no DAX e empacotar via `CONCATENATEX`.
- Validar via MCP (`dax_query_operations Execute`) para ver o HTML resultante antes de publicar no PBIX.
