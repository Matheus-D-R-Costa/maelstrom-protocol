---
titulo: "O Que É Previsível na Cópia de Traders — Hyperliquid"
tipo: wiki
status: draft
atualizado: 2026-12-22
decisoes: []
supersede: []
---

# O Que É Previsível na Cópia de Traders — Hyperliquid

Hipótese: na cópia de traders, risco, custos e quebras são bem mais previsíveis que o retorno; o motor deveria se apoiar no que é previsível e tratar a escolha de vencedores como sinal fraco.

**Hipótese sugerida pelo assistente e registrada a pedido do fundador em 2026-12-21. As referências a estudos são lembranças do assistente, não verificadas nesta sessão; conferir antes de citar como fato.** Nenhuma decisão selada é implementada aqui.

## A ideia
O objetivo não é saber o futuro. É encontrar algo que deixe as apostas **um pouco melhores que o acaso, na média**, depois dos custos. Nem tudo é igualmente previsível:

| O quê | Previsível? | Por quê |
|---|---|---|
| Volatilidade e correlação | Bem | Períodos agitados vêm em sequência; grupos com a mesma inclinação caem juntos (agosto/2026, ver [mercado ou habilidade](../raw/processed/2026-12-21-hyperliquid-gate-v5b-report.md)) |
| Custos (taxa, slippage, atraso) | Parcialmente estimáveis | Tarifas podem ser conhecidas; spread, profundidade, latência e execução variam com mercado e infraestrutura |
| Quebra | Razoavelmente | Alavancagem alta e martingale antecedem falência |
| Quem vai perder | Melhor que quem vai ganhar | Ver evidência abaixo |
| Quem vai ganhar mais | Fracamente, só numa minoria | Ver evidência abaixo |

## Evidência de outros mercados (a conferir)
- **Fundos de investimento:** estudo clássico de Carhart (1997, *On Persistence in Mutual Fund Performance*). A persistência dos melhores gestores seria explicada quase toda por fatores comuns e custos; a persistência mais forte seria a dos **piores**.
- **Day traders em Taiwan:** Barber, Lee, Liu e Odean (2014, *The cross-section of speculator skill*). Uma **minoria pequena** de traders teria habilidade persistente; os melhores do passado continuariam ganhando, mas seriam uma fração pequena do total.

## O que isso sugere para o motor
1. **Testar controles de risco:** a diversificação e alguns pesos reduziram quedas nas simulações de 2026-12-21, sem demonstrar vantagem econômica. Travas de direção, livro consolidado e efeito de custos não foram testados nessas simulações ([séries](series-promocao-rebaixamento-hyperliquid.md), [motor de pesos](motor-pesos-hyperliquid.md)).
2. **Usar filtros para evitar perdedores, não para achar vencedores.** É compatível com a pista do Gate v5b de que os aprovados tiveram com mais frequência meses positivos, sem retorno maior.
3. **Dar peso à habilidade só devagar,** se ela aparecer com evidência acumulada, porque a minoria hábil, se existir, é pequena e difícil de separar da sorte ([H1, H3 e H5](sorte-ruido-selecao-hyperliquid.md)).
4. **Lembrar que muito lucro em mercados não vem de previsão,** e sim de prestar serviço ou assumir risco: formação de mercado, arbitragem de *funding*, *vaults* de liquidação. Ver [Monetização e Oportunidades — Hyperliquid](monetizacao-hyperliquid.md).

## Como saber se vale para a Hyperliquid
O teste do universo "como era na data" ([protocolo](../plans/2026-12-21-hyperliquid-gate-v5b.md)) inclui contas que perderam saldo após o corte e reduz esse viés, sem eliminar limitações de cobertura e seleção. Procura medir:
- se os filtros evitam perdedores;
- se há uma minoria com resultado persistente.

O teste limpo, com meses que ninguém viu, vem com o [universo congelado](../plans/2026-12-21-hyperliquid-universe-frozen.json).

**Primeiro indício na Hyperliquid (2026-12-21):** ter acumulado ≥ US$ 50 mil de lucro em perps até a data previu resultado futuro um pouco melhor (camada 1 do Gate v5b, PASSAR, +1,55 p.p./mês), enquanto consistência mensal e ranking não previram. Ainda com viés de sobrevivência.

No universo "como era na data", o mesmo sinal ficou mais fraco (INCONCLUSIVO, p = 0,060), mas as contas com lucro acumulado quebraram menos (12–14% × 17–19%), o que é compatível com a ideia de que quebras são mais previsíveis que vencedores. Ver [relatório](../raw/processed/2026-12-21-hyperliquid-gate-v5b-report.md).

## Fonte
- Explicação do assistente ao fundador em 2026-12-21, registrada como hipótese a pedido do fundador.
- Carhart, M. (1997), *Journal of Finance*; Barber, B., Lee, Y.-T., Liu, Y.-J. e Odean, T. (2014), *Journal of Financial Markets*: referências citadas de memória, a conferir.

## Páginas relacionadas
- [Sorte, Maldição do Vencedor e Ruído na Seleção — Hyperliquid](sorte-ruido-selecao-hyperliquid.md)
- [Motor de Pesos do Índice de Traders — Hyperliquid](motor-pesos-hyperliquid.md)
- [Séries de Promoção e Rebaixamento de Carteiras — Hyperliquid](series-promocao-rebaixamento-hyperliquid.md)
- [Monetização e Oportunidades — Hyperliquid](monetizacao-hyperliquid.md)
- [Gestão de Risco](gestao-risco.md)
