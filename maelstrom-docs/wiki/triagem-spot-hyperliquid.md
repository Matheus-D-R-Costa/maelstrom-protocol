---
titulo: "Triagem Spot — Compradores de Projetos Novos na Hyperliquid"
tipo: wiki
status: draft
atualizado: 2026-12-31
decisoes: [D-057]
supersede: []
---

# Triagem Spot — Compradores de Projetos Novos na Hyperliquid

Hipótese exploratória separada de perpétuos: descobrir carteiras que compram tokens novos relativamente cedo, mantêm e vendem, e avaliar se compras e vendas são copiáveis depois de atraso e custos.

**Hub:** conecta descoberta de carteiras, execução e validação; não demonstra estratégia, autoriza coleta contínua ou altera as decisões vigentes.

## Pergunta e distinções

Um evento de compra observável difere de airdrop, transferência ou origem desconhecida. Um token alcançar 20x no pico não demonstra que o trader vendeu nesse preço, nem que um seguidor teria entrado e saído com lucro. Repetição exige observar mais de um episódio e incluir perdedores, ativos sem liquidez e posições abertas, com histórico e procedência conhecidos.

Compra precoce requer uma referência de início de mercado confiável e informação disponível na época. Data de implantação do token, primeiro candle disponível e primeira negociação são medidas distintas; um índice de token maior não prova idade. Saídas parciais, transferências e movimentos anteriores à janela não podem ser presumidos.

## Triagem local relatada em 2026-12-21

Na conversa, o fundador compartilhou um relatório do Claudinho: uma análise offline de **434 contas com fills locais** (420 do funil de perps e 14 adicionais), janela declarada de 30 dias, encontrou 11 contas com compras em pelo menos dois tokens após exclusões e limiares exploratórios. Três tinham evidência parcial de ciclos em mais de um token, mas nenhuma tinha evidência suficiente de compras precoces recorrentes e saídas; a idade de muitos tokens e a origem dos saldos eram desconhecidas.

**Status da evidência:** esses números são relato de terceiros na conversa, não conferidos independentemente nesta revisão; scripts e resultados foram descritos como mantidos em scratchpad. O universo já era selecionado por perps, algumas contas atingiram teto de fills e o `closedPnl` agregado depende de custo e saldos prévios. O resultado é **inconclusivo para a hipótese geral**: não foram encontradas candidatas suficientes nesse conjunto e cobertura, o que não mostra que não existam em outro universo.

Um caso HXMR relatado tinha compra e saldo reconciliados, mas uma única compra e nenhuma venda observada; não demonstra recorrência ou lucro copiável. A triagem foi encerrada nessa rota; novas consultas, serviços e capital não foram autorizados por esse encerramento.

## Lacunas para eventual proposta futura

- Descobrir compradores fora do funil de perps, com seleção de mercados que não use conhecimento do sucesso posterior.
- Observar compras e vendas com continuidade, separar transferências, reconciliação e saídas parciais.
- Medir preço executável **após** detecção, taxas, profundidade, impacto, sinais perdidos e resultado de carteira.
- Comparar com referência adequada e declarar custo de infraestrutura, cobertura e vieses.

Qualquer nova coleta ou shadow exige proposta e autorização próprias, além de respeitar D-007/D-009 e o escopo de D-057/D-013 (D-057 revogou a trava "sem v7" de D-012); não altera a pesquisa de perps em curso.

## Fonte

- Relato do fundador na conversa de 2026-12-22 sobre a pesquisa realizada pelo Claudinho e decisão de encerrar essa triagem exploratória; síntese registrada no [histórico](../log.md#revisão-documental-e-interpretação-de-d-012-2026-12-22). Não há relatório bruto arquivado nesta página.

## Páginas relacionadas

- [Rotação Contínua e Filtros Anti-Hedge — Hyperliquid](rotacao-filtros-hyperliquid.md)
- [Seleção de Carteiras e Anti-Farming](selecao-carteiras-anti-farming.md)
- [Execução e Liquidez](execucao-liquidez.md)
- [Validação em Shadow Mode](validacao-shadow-mode.md)
