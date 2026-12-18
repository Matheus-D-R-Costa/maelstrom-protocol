---
titulo: "Estudo de Copy Trading — Alcance da Evidência"
tipo: wiki
status: draft
atualizado: 2026-12-07
decisoes: []
supersede: []
---

# Estudo de Copy Trading — Alcance da Evidência

O estudo citado na Rodada 1 apresenta resultados históricos de seleção e um retorno de copiador modelado, sem validar diretamente a execução proposta para o Maelstrom.

**Hub:** separa resultado publicado, pressupostos de execução e transferência para nossa estratégia.

## Identificação e consulta
*Resisting Manipulative Bots in Meme Coin Copy Trading: A Multi-Agent Approach with Chain-of-Thought Reasoning*, Yichen Luo, Yebo Feng, Jiahua Xu e Yang Liu, arXiv:2601.08641v2, revisado em 26 de janeiro de 2026. O assistente consultou a página e as seções pertinentes do HTML em 2026-12-07. A página do arXiv informa uma versão v3 posterior; esta conferência se refere à **v2 citada pelo Maximus**, não a uma análise das diferenças entre versões.

## O que foi conferido
| Trecho | Conteúdo observado | Consequência |
|---|---|---|
| Resumo e §4.4 | Dataset de 6.000 projetos de memecoins | Diverge dos aproximadamente 4.000 da Rodada 1; na corrigenda, Maximus admite erro e ausência de subconjunto verificado |
| Resumo | Média de 14% para trades selecionados dos alvos e retorno estimado de 3% para copiadores | Números do estudo, não expectativa do Maelstrom |
| §5.1.1 | Separação temporal de amostras de treino/validação/teste em 70%/15%/15% | É parte da metodologia declarada; não é reprodução independente do estudo |
| §5.4 | Retorno do copiador calculado pelo modelo de execução de A.6 na bonding curve da Pump.fun | Não demonstra diretamente a execução em AMMs pós-migração |
| A.6 | Trades do alvo exógenos; replicação imediata após o alvo, na mesma quantidade de tokens | Não modela nesse apêndice uma reação estratégica do alvo à nossa presença nem uma distribuição de atrasos do nosso pipeline |

## Limites de uso
O modelo de A.6 demonstra uma penalidade mecânica de execução sob seus pressupostos. Sua expressão de fluxos na curva não é um replay completo com nossas taxas, tips, ordens concorrentes, falhas, tamanho diferente do alvo e política própria de saída. Não tratar “fricções realistas” do resumo como comprovação de todas essas dimensões.

O trabalho usa seleção por características e uma arquitetura multiagente baseada em LLM. Isso não comprova a vantagem incremental de um funding graph próprio nem justifica adotar agentes LLM no Maelstrom sem comparação. A leitura das seções não é auditoria de código/dados, replicação estatística ou medição de capital real.

## Atualização da base
Na conversa original, os números 14%/3% não tinham referência identificada. A Rodada 1 forneceu o identificador, permitindo localizar o estudo. Essa descoberta melhora a atribuição, mas não remove os limites nem valida as projeções mensais anteriores, que o próprio Maximus retirou por falta de base.

Na corrigenda da Rodada 1, Maximus reconheceu 6.000 projetos e os pressupostos de A.6. A correção de atribuição está recebida; continuam sem demonstração o desempenho próprio do Maelstrom e a transferência do modelo para outro universo/execução. Não foi feita nova reprodução do estudo ao registrar as rodadas seguintes.

## Fonte
- [Artigo v2 — texto e seções](https://arxiv.org/html/2601.08641v2), especialmente §4.4, §5.1.1, §5.4 e A.6.
- [Metadados da v2](https://arxiv.org/abs/2601.08641v2).
- [Rodada 1 recebida](../raw/processed/2026-12-07-maximus-rodada-1.md), resposta 1. Interpretação e comparação feitas pelo assistente nesta revisão.
- [Corrigenda da Rodada 1 — síntese](../raw/processed/2026-12-07-maximus-corrigenda-rodada-1-sintese.md), retratação da amostra e alcance.

## Páginas relacionadas
- [Premissas Financeiras e Evidência](premissas-financeiras.md)
- [Validação em Shadow Mode](validacao-shadow-mode.md)
- [Seleção de Carteiras e Anti-Farming](selecao-carteiras-anti-farming.md)
- [Execução e Liquidez](execucao-liquidez.md)
