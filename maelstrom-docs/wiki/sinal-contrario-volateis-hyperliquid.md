---
titulo: "Sinal Contrário das Contas Voláteis — Hyperliquid"
tipo: wiki
status: draft
atualizado: 2026-12-22
decisoes: [D-015]
supersede: []
---

# Sinal Contrário das Contas Voláteis — Hyperliquid

Hipótese: quando muitas contas voláteis e alavancadas se amontoam na mesma direção, o movimento tende a estar esticado, e apostar contra esse amontoado pode render.

**Hipótese sugerida pelo assistente e registrada a pedido do fundador em 2026-12-21. Não testada e não é estratégia aprovada.** Continua dentro de D-009 (triagem gratuita, sem capital, ordens ou bot) e não altera nada do que está rodando.

## A ideia
- **Quem é observado:** as contas que **falham** na consistência por serem voláteis: muitas oscilações mensais grandes, alavancagem alta, um ou dois meses explicando o lucro.
- **O que se mede:** a exposição líquida conjunta delas por ativo. Quantas estão compradas ou vendidas, com quanto, e quanto isso mudou.
- **O sinal:** um amontoado extremo numa direção sugere a direção oposta, ou pelo menos reduzir exposição a ela.

É o espelho do [sinal agregado de contas consistentes](sinal-agregado-hyperliquid.md): lá se segue quem é estável; aqui se usa quem é instável como termômetro de excesso.

## Por que pode funcionar
- **Alavancagem cria liquidações em cadeia.** Quando muitas contas alavancadas estão do mesmo lado, uma virada força vendas ou compras forçadas e acelera o movimento contra elas.
- **Agosto/2026 mostrou que grupos inteiros perdem juntos** quando o mercado vai contra a inclinação comum: os aprovados no corte de julho estavam inclinados para venda, e o BTC subiu 25% ([extensão mercado ou habilidade](../raw/processed/2026-12-21-hyperliquid-gate-v5b-report.md)). O mesmo vale, com mais força, para contas mais alavancadas.
- **Indicadores de posicionamento do varejo existem em outros mercados** e são usados como sinal contrário. É uma ideia conhecida, não inventada aqui.
- **Não depende de escolher o melhor trader.** Usa a multidão, e não o indivíduo, o que contorna o ruído do ranking ([H5](sorte-ruido-selecao-hyperliquid.md)).

## Por que pode falhar
- **Amontoado também é tendência:** em alta forte, todo mundo comprado pode continuar ganhando por semanas. Apostar contra cedo demais é perder.
- **Sinal disputado:** dados de posicionamento e de liquidações da Hyperliquid são públicos e acompanhados por muita gente.
- **Definição de "volátil" pode virar ajuste ao passado** se for escolhida olhando o resultado.
- **Contas voláteis entram e saem do universo** (quebram, sacam), o que torna o grupo instável e sujeito a viés de sobrevivência.

## Como testaria (não autorizado)
1. **Definição fixada antes:** contas elegíveis com ≥ 12 meses que falham na consistência e estão no terço de maior desvio mensal, congeladas na data de início.
2. **Coleta daqui para frente:** posição líquida conjunta por ativo, em intervalos fixos. O histórico de `portfolio` só tem PnL e saldo, não posições.
3. **Comparação:** o amontoado prevê o retorno do ativo nas horas ou dias seguintes **melhor que** o simples *momentum* do preço e que o amontoado de um grupo sorteado?
4. **Versão barata, só como indício:** com os dados já baixados, ver se o PnL mensal conjunto das contas voláteis antecipa o retorno do BTC no mês seguinte. Mede o resultado delas, não a posição, então é fraca.

A coleta nova exige autorização explícita e cuidado com o orçamento de IP dos *shadows* na OCI.

## Versão barata testada (2026-12-22)
A versão com dados já baixados (item 4 acima) rodou no [Bloco 2](../plans/2026-12-22-hyperliquid-bloco2-pos-cascata.md) sem consultas, com o grupo volátil redefinido a cada mês só com dados anteriores. Em 18 meses, o resultado mediano das voláteis teve correlação de **+0,17** com o BTC do mês seguinte, e o lado contrário acertou só 10 de 18 meses (56%). Não houve sinal contrário. O *funding* extremo, usado como indicador público de manada, também não ajudou a reverter choques. Com a etapa A em PARAR, a coleta de posições ao vivo não é aberta. Ver o [relatório](../raw/processed/2026-12-22-hyperliquid-bloco2-stage-a-report.md).

**Encerrado em 2026-12-22 por [D-015](../DECISIONS.md):** o Bloco 2 não abre a etapa B; novas frentes de pesquisa ficam pausadas.

## Fonte
- Proposta do assistente ao fundador em 2026-12-21, registrada como hipótese a pedido do fundador.
- Resultado de agosto/2026 da [extensão mercado ou habilidade do Gate v5b](../raw/processed/2026-12-21-hyperliquid-gate-v5b-report.md).

## Páginas relacionadas
- [Motor de Pesos do Índice de Traders — Hyperliquid](motor-pesos-hyperliquid.md)
- [Sinal Agregado de Contas Consistentes — Hyperliquid](sinal-agregado-hyperliquid.md)
- [Séries de Promoção e Rebaixamento de Carteiras — Hyperliquid](series-promocao-rebaixamento-hyperliquid.md)
- [Sorte, Maldição do Vencedor e Ruído na Seleção — Hyperliquid](sorte-ruido-selecao-hyperliquid.md)
- [Rotação Contínua e Filtros Anti-Hedge — Hyperliquid](rotacao-filtros-hyperliquid.md)
- [Gestão de Risco](gestao-risco.md)
