# Deep Search: Design, Storytelling e UX para HTML Content

Este documento compila as melhores práticas de design de painéis, UI/UX e Data Storytelling para serem aplicadas ao gerar marcação HTML/SVG no Power BI. O objetivo é fugir do design "genérico" e entregar visuais premium, explicativos e alinhados à identidade corporativa.

## 1. A Anatomia de um Visual Premium (HTML)

Ao invés de renderizar apenas um gráfico solto, o HTML Content permite encapsular uma "história" inteira em um único visual. A estrutura ideal de um card/tabela deve ser:

1. **Cabeçalho (Contexto):** Título claro do que está sendo visto (ex: "Vendas por Região") e um subtítulo com a janela de tempo ou filtro aplicado (ex: "Acumulado YTD 2026 vs 2025").
2. **Resumo (Big Number):** O KPI principal consolidado em destaque antes de quebrar nas categorias.
3. **O Gráfico / Tabela:** O visual SVG ou as barras HTML em si.
4. **Legenda & Orientação ("Como Ler"):** Microcopy (texto pequeno) ou um ícone de "info" no rodapé explicando o visual se for denso. Exemplo: *"Barra Cinza = Ano Anterior | Barra Azul = Atual | Círculo Vermelho = Abaixo da Meta"*.

## 2. Seleção de Gráficos: Quando usar o quê (SVG/HTML)

O HTML Content brilha onde os visuais nativos do Power BI falham. Use estas referências para decidir o que construir:

| Tipo de Gráfico (SVG) | Quando Usar | Storytelling |
| --- | --- | --- |
| **Bullet Chart** | Acompanhamento de metas. Substitui o clássico *Gauge* (velocímetro) que ocupa muito espaço. | Mostra o valor atual (barra principal), a meta (linha marcadora) e faixas de qualidade (ruim, bom, ótimo em tons pastéis de fundo). |
| **Variance Bar Chart (IBCS)** | Mostrar desvios absolutos ou percentuais (Ex: YoY, vs Budget). | Barras verdes/vermelhas flutuando a partir de um eixo zero central. Opcionalmente usar Azul/Laranja para ser seguro para daltônicos. |
| **Sparklines** | Mostrar tendência histórica dentro de tabelas/matrizes. | A linha deve ser cinza neutra, destacando apenas pontos focais com círculos (Primeiro, Último, Mínimo, Máximo). |
| **Dumbbell Plot (Haltere)**| Comparar a mudança de duas métricas entre categorias (Ex: Vendas 2025 vs 2026 por Produto). | Reduz a poluição de um gráfico de barras duplas. Mostra um ponto inicial, uma linha de conexão, e um ponto final. |
| **Progress/Status Pill** | Indicadores de status de projetos ou SLAs. | Pílulas arredondadas com texto ("Em Risco", "Concluído") com a cor de fundo preenchida de acordo com a brand guide. |

## 3. Branding e Cores Corporativas (Theming)

Nunca use cores padrão genéricas (`red`, `blue`). O DAX que gera o HTML deve parametrizar as cores com base no *Brand Book* da empresa.

**Padrão Ouro de Implementação DAX:**
```dax
VAR BrandPrimary = "#0047AB"   -- Azul Corporativo
VAR BrandSecondary = "#5A5A5A" -- Cinza Neutro
VAR ColorGood = "#107C10"      -- Verde Microsoft
VAR ColorBad = "#D13438"       -- Vermelho Microsoft
VAR BackgroundColor = "#F8F9FA"

-- Aplicação em CSS
VAR CSS = "
<style>
    .kpi-title { color: " & BrandSecondary & "; font-size: 12px; }
    .kpi-value { color: " & BrandPrimary & "; font-weight: bold; font-size: 24px; }
    .variance.positive { color: " & ColorGood & "; }
    .variance.negative { color: " & ColorBad & "; }
</style>
"
```

## 4. Orientação Cognitiva (Reduzindo a Carga)

Se o HTML Content está gerando uma matriz densa ou um visual inovador, adicione **helpers contextuais**:

- **Regra de Contraste:** Textos devem ter contraste suficiente com o fundo. Use `#333333` para texto principal em fundo claro, não `#000000` absoluto (reduz fadiga ocular).
- **Tooltips Customizados:** Use o atributo `title='sua explicação'` no HTML para que, ao passar o mouse, o navegador/PBI mostre o detalhe (Funciona bem na versão Regular).
- **Cabeçalhos Explicativos em Tabelas:** Em vez de colunas com nomes técnicos ("Pct_YoY"), use HTML para renderizar um cabeçalho empilhado: 
  `<th>Crescimento<br><span style='font-size:10px; color:#888;'>(vs Ano Anterior)</span></th>`
