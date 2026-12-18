# Maelstrom — plano de estruturação e ingestão

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Entregar o segundo cérebro inicial do Maelstrom com fonte integral preservada e decisões rastreáveis.

**Architecture:** Adaptar a organização do Adrix ao domínio próprio do Maelstrom. Separar decisões explícitas de propostas e manter a transcrição no arquivo histórico.

**Tech Stack:** Markdown, Python 3 e biblioteca padrão; nenhuma dependência nova.

**Spec:** [Desenho aprovado](2026-12-07-segundo-cerebro-design.md).

## Global Constraints
- Frontmatter: `titulo`, `tipo`, `status`, `atualizado`, `decisoes`, `supersede`.
- Links Markdown relativos; uma ideia por página; hubs identificados com 3+ conexões.
- Não importar decisões financeiras do Adrix nem tratar sugestões como aprovação.
- Não alterar o conteúdo da fonte ao arquivá-la.
- Nenhum commit solicitado; workspace sem repositório Git.

## Review Focus
- Linter apontando para diretório inexistente: teste exige erro quando a estrutura falta.
- Frontmatter incompleto: teste remove `supersede` e espera erro.
- Link ou decisão inexistente: testes devem detectar ambos.
- Regras exclusivas do Adrix: teste aceita texto financeiro sem proibições herdadas.
- Fonte ou decisões mal atribuídas: comparar hash antes/depois e revisar todas as decisões contra falas explícitas.

## Task 1: Base documental e verificador
**Files:** modificar `AGENTS.md` e `maelstrom-docs/scripts/wiki-lint.py`; criar `maelstrom-docs/{README,DECISIONS,index,log}.md` e `maelstrom-docs/scripts/test_wiki_lint.py`.

**Interfaces:** o comando continua `python3 maelstrom-docs/scripts/wiki-lint.py [--strict]`; Python padrão, saída com erros/avisos e código 1 em erros com `--strict`.
- [x] Escrever testes de estrutura ausente, página válida, `supersede` ausente, links/decisões quebrados e rejeição de wikilinks.
- [x] Executar testes e observar falhas antes da adaptação.
- [x] Corrigir caminhos, regras herdadas e chave obrigatória; criar os arquivos de suporte e atualizar instruções.
- [x] Executar `python3 -m unittest discover -s maelstrom-docs/scripts -p 'test_*.py'`; esperar sucesso.

## Task 2: Ingestão rastreável
**Files:** criar páginas em `maelstrom-docs/wiki/`; completar índice, decisões e log; mover `raw/first-conversation-maximus.md` para `raw/processed/first-conversation-maximus.md`.

**Interfaces:** páginas apontam para a fonte arquivada e para páginas relacionadas; IDs selados próprios, iniciando em `D-001`.
- [x] Registrar hash da fonte e confirmar leitura integral.
- [x] Extrair produto, estratégia, grafos, seleção, dados, risco, execução, proteções, validação, custos e escala em páginas próprias.
- [x] Registrar conflitos e hipóteses junto aos assuntos a que pertencem, sem duplicar fonte integral ou promessas de lucro.
- [x] Completar índice/log, arquivar fonte e conferir hash idêntico.

## Task 3: Verificação final
**Files:** todos os documentos produzidos.
- [x] Executar testes do linter e `python3 maelstrom-docs/scripts/wiki-lint.py --strict`; esperar zero problemas.
- [x] Conferir links, cobertura temática, status, atribuição e decisões contra as fontes.
- [x] Atualizar os checkboxes deste plano e informar entrega e limites verificados.

## Registro de execução
- Pré-checagem: Task 1 fornece caminhos, schema e convenções consumidos pela Task 2; Task 3 verifica ambos. Nenhum conflito de interfaces identificado.
- Adaptação operacional: sem repositório Git, trabalho no workspace existente e registro neste plano/log; sem worktree, commits ou helpers dependentes de histórico Git.
- Task 1 concluída: oito testes iniciais, sete falhas antes da correção dos caminhos; oito passaram após adaptação.
- Task 2 concluída: 15 páginas, duas decisões seladas, fonte integral arquivada com SHA-256 original.
- Revisão independente: dois achados corrigidos, privilégio de CPI documentado e caminhos absolutos rejeitados. Dois novos testes falharam antes do ajuste e passaram depois.
- Task 3 concluída: dez testes passaram; lint estrito de 15 páginas sem problemas; verificação ampliada de títulos e atribuição passou. Após atualizar plano/log, 133 links locais e integridade da fonte foram conferidos novamente. Evidência em [log](../log.md#revisao-final).
