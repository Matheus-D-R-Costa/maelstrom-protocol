# Maelstrom — segundo cérebro

Documentação do copy trading de memecoins na Solana orientado por grafos, acumulação e gestão de risco. A inteligência é off-chain; proteções on-chain estão em proposta. O produto está definido, mas ainda não há implementação ou desempenho comprovado.

## Como consultar
1. Leia as [decisões](DECISIONS.md), que prevalecem sobre propostas conflitantes.
2. Use o [índice](index.md) para chegar às páginas relevantes.
3. Confira o [histórico](log.md) e a fonte atribuída quando precisar reconstruir a origem de uma ideia.

## Estrutura
| Local | Papel |
|---|---|
| `DECISIONS.md` | Decisões explícitas do fundador, evidências e pendências |
| `wiki/` | Ideias atômicas com resumo, fonte e conexões |
| `index.md` | Navegação por assunto, cada página listada uma vez |
| `log.md` | Registro cronológico de ingestões e alterações |
| `raw/` | Material recebido ainda não ingerido |
| `raw/processed/` | Fontes integrais arquivadas após ingestão |
| `scripts/` | Verificador e seus testes de regressão |
| `plans/` | Desenho aprovado e plano de trabalho documental |

## Como ingerir
Leia a fonte inteira, extraia uma ideia por página, atribua a fonte e interligue assuntos. Use o frontmatter definido no `AGENTS.md` da raiz e marque como **Hub** páginas com três ou mais conexões. Atualize índice e log; registre decisões apenas quando houver aprovação explícita; mova a fonte integral para `raw/processed/` e valide.

```bash
python3 maelstrom-docs/scripts/wiki-lint.py --strict
python3 -B -m unittest discover -s maelstrom-docs/scripts -p 'test_*.py'
```

Os comandos acima partem da raiz do projeto; o linter localiza a documentação pelo próprio caminho, independentemente do diretório de execução.

## Como interpretar
- `active`: documento vigente; não é garantia de resultado ou entrega de software.
- `draft`: proposta ainda não aprovada em seus detalhes.
- `superseded`: substituído, com sucessor identificado.
- `decisoes`: somente IDs próprios que a página implementa; lista vazia quando não há decisão selada aplicável.
- Fonte histórica preserva até afirmações questionáveis; a wiki explicita limites e conflitos sem reescrever o original.

O linter verifica links da wiki, órfãs, cobertura/duplicação do índice, presença das chaves do frontmatter, referências de decisões e convenções de links. Não é um parser YAML completo, auditoria técnica ou verificador da verdade das alegações. A revisão de conteúdo é separada.
