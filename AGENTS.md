# Maelstrom

Copy trading de memecoins na Solana orientado por grafos, acumulação e gestão de risco, com inteligência off-chain e propostas de proteção on-chain. Documentação primeiro; ainda sem bot ou programas implementados.

## Contexto e fonte de verdade

1. Leia `maelstrom-docs/DECISIONS.md` antes de propor mudanças. Decisões `sealed` só reabrem por pedido explícito do usuário.
2. Consulte `maelstrom-docs/index.md` e apenas as páginas da wiki pertinentes à tarefa.
3. `maelstrom-docs/raw/` e `raw/processed/` são fontes históricas: leia por pedido explícito ou para conferir evidência, nunca como contexto automático.

`maelstrom-docs/README.md` explica o fluxo e `log.md` registra a história. Sugestão de IA não é decisão do fundador, implementação ou comprovação. Divergência sem decisão aplicável deve ser exposta, não resolvida silenciosamente.

# Second Brain Schema

## Frontmatter (mandatory on every wiki page)

```yaml
---
titulo: "Page Title"          # matches the h1
tipo: wiki                    # wiki
status: active                # active | superseded | draft
atualizado: 2026-10-26        # date of last substantive edit
decisoes: [D-001, D-015]      # sealed decisions this page implements
supersede: []                 # pages this one replaces
---
```

Purpose: `status` + `supersede` make supersession **explicit**. When two pages diverge, the one with `status: active` wins and the other carries `status: superseded`.

## INGEST — when the user says "ingest this" or drops a file in `/maelstrom-docs/raw`:
1. Read the source completely
2. Extract core ideas as separate atomic pages in `/maelstrom-docs/wiki/`
3. Each page: frontmatter (above) + clear title, one-sentence summary, idea in own words, source attribution
4. Link each new page to related existing pages using **markdown links** `[Title](file.md)` — never `[[wikilinks]]`
5. Pages connecting to 3+ existing pages → flag as hub
6. Add each new page to `maelstrom-docs/index.md` (create if missing)
7. Append entry to `maelstrom-docs/log.md` with date and source
8. Move source to `/maelstrom-docs/raw/processed/`
9. Run `python3 maelstrom-docs/scripts/wiki-lint.py`

## QUERY — when the user asks a question:
- Read `maelstrom-docs/DECISIONS.md` first; then search `maelstrom-docs/wiki/` before answering
- Cite supporting pages
- Surface conflicts between pages
- File answer back as a new page if worth keeping

## LINT — when the user says "lint the wiki" or `/wiki-lint`:
```bash
python3 maelstrom-docs/scripts/wiki-lint.py            # report
python3 maelstrom-docs/scripts/wiki-lint.py --strict   # exit 1 on error
```
Checks: broken links · orphan pages · index coverage · index duplicates · frontmatter · retired patterns.
**Report everything; fix only the page, never relax the check.** Prose-level consistency stays a human ritual.

## Rules
- One idea per page
- Write in user's voice, not source's voice
- Never lose source attribution
- Surface non-obvious connections aggressively
- **Markdown links only** — `[Title](file.md)`, never `[[wikilink]]`
- **Absolute paths forbidden** — no `file:///` links
- `status: active` means current documentation, not empirical proof. Use `draft` for unapproved technical proposals; `decisoes: []` when no sealed decision is implemented.
- Record only explicit user decisions with stable `D-NNN` IDs and evidence. Preserve superseded decisions and link replacements; never import IDs from Adrix.

---

# Engineering Rules

1. **No backward compatibility.** Outdated code is deleted directly: no compatibility layers, no migrations, no fallbacks.
2. **Simplest solution for current needs.** No speculative abstractions, no over-engineered config layers.
3. **Keep the system runnable.** Get a minimal end-to-end version working, then add on top.
4. **Stay modular.** Components remain modular with separation of concerns.
5. **Prefer mature, maintained libraries.** Only rewrite yourself with a clear reason.
6. **Check existing dependencies first.** Before adding a new package or writing from scratch, see what's already available.
7. **Architectural decisions are long-term.** Don't accept stopgaps like "change this now, fix it properly later".
8. **Model after proven solutions.** Look at how mature products solve the same problem; don't invent from scratch.
9. **One artifact per job.** Never two commands/skills/pages that do the same thing — the model will pick the wrong one.
10. **Anything deterministic is a script.** The model does only what requires judgment.
