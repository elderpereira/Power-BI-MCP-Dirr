---
name: dax
description: DAX performance optimization for semantic models. Automatically invoke when the user asks to "optimize DAX", "fix slow DAX", "DAX performance", "tune a measure", "debug a measure", "DAX anti-patterns", or mentions slow queries, server timings, or DAX authoring.
---

# DAX

Skills and references for writing, debugging, and optimizing DAX in semantic models.

## Optimization

For systematic DAX query performance optimization, read the workflow reference first:

**[`references/dax-performance-optimization.md`](./references/dax-performance-optimization.md)** — Tiered framework (4 tiers), phased workflow, decision guide, and error handling.

Detailed reference files (progressive disclosure — consult as directed by the workflow):

- **[`references/engine-internals.md`](./references/engine-internals.md)** — FE/SE architecture, xmSQL, compression/segments, SE fusion, trace diagnostics
- **[`references/dax-patterns.md`](./references/dax-patterns.md)** — Tier 1 DAX patterns (DAX001–DAX021) + Tier 2 query structure (QRY001–QRY004)
- **[`references/model-optimization.md`](./references/model-optimization.md)** — Tier 3 model patterns (MDL001–MDL009) + Tier 4 Direct Lake (DL001–DL002)

Trace capture and performance profiling:

- **Local models (Power BI Desktop — rápido e econômico):** Use `python skills/pbi-mcp/scripts/pbi_cli.py bench` (ver [`pbi-mcp`](../pbi-mcp/SKILL.md)) para medir latência (`ms`) rapidamente, ou `te query` via [`te-cli`](../te-cli/SKILL.md). Para FE/SE timing detalhado e `EVALUATEANDLOG`, use [`connect-pbid`](../connect-pbid/SKILL.md).
- **Power BI Modeling MCP direto:** `dax_query_operations` (`Validate` / `Execute`) e `trace_operations`.

## Related Skills

- [`pbi-mcp`](../pbi-mcp/SKILL.md) — `bench`, `validate`, `get`, `apply` com economia de tokens
- [`semantic-model`](../semantic-model/SKILL.md) — Model design, build, and auditing including DAX anti-patterns
- [`connect-pbid`](../connect-pbid/SKILL.md) — Trace capture, performance profiling, EVALUATEANDLOG debugging
