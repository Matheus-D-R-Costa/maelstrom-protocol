---
titulo: "Motor de Pesos do Índice de Traders — Hyperliquid"
tipo: wiki
status: draft
atualizado: 2026-12-22
decisoes: []
supersede: []
---

# Motor de Pesos do Índice de Traders — Hyperliquid

Hipótese: em vez de **escolher** 10 traders, o índice deveria **pesar** todos os candidatos pela evidência acumulada e ajustar esses pesos aos poucos, para falhar de forma suave quando o sinal é fraco.

**Hipótese sugerida pelo assistente e registrada a pedido do fundador em 2026-12-21. Não é estratégia aprovada.** Continua dentro de D-009 (triagem gratuita, sem capital, ordens ou bot) e não altera a v5b.

## Por que trocar escolha por peso
O Gate v5b e suas extensões não acharam poder preditivo no ranking ([relatório](../raw/processed/2026-12-21-hyperliquid-gate-v5b-report.md); [H5](sorte-ruido-selecao-hyperliquid.md)). Com sinal fraco, o corte "top 10" é onde mais se erra: um ranking ruidoso decide tudo ou nada. Pesar todos reduz o impacto de cada erro. Sem habilidade nenhuma, o motor vira um índice diversificado; com alguma, ele a concentra aos poucos.

## As quatro peças
1. **Peso por evidência (encolhimento).** O retorno médio de cada trader é puxado em direção à média do universo, mais forte quando o histórico é curto ou ruidoso. É o estimador de Bayes empírico, também chamado de credibilidade em seguros. O peso é proporcional ao retorno encolhido dividido pela variância.
2. **Atualização por pesos multiplicativos.** A cada período, o peso de cada trader é multiplicado por `exp(η × retorno)`. Métodos relacionados de aprendizado online têm limites de arrependimento sob hipóteses definidas de perdas e comparador; não se demonstrou que a variante com entradas, saídas, tetos e custos aqui tenha a mesma garantia nem que gere lucro.
3. **Livro consolidado.** Somar posições ponderadas por ativo e operar a diferença pode evitar ordens opostas desnecessárias. Custos das posições líquidas remanescentes e atrasos continuam; a v5b apenas bloqueia a nova posição oposta, conforme [Rotação Contínua](rotacao-filtros-hyperliquid.md).
4. **Travas no índice.** Limite de exposição líquida por direção e por ativo, para que uma alta forte não atinja todos ao mesmo tempo, como em agosto/2026. Pode usar o [sinal contrário das contas voláteis](sinal-contrario-volateis-hyperliquid.md) como termômetro.

**Limite:** nenhuma peça cria edge. Se os traders não tiverem habilidade, o motor entrega um índice diversificado de traders menos custos.

## Regras fixadas para a simulação das peças 1 e 2 (registradas antes de rodar)
As peças 3 e 4 precisam de posições e só podem ser testadas daqui para frente.

**Base:** a mesma da [simulação das séries](series-promocao-rebaixamento-hyperliquid.md).
- 1.970 contas do Gate v5b, decisões no fim de cada mês de jan a out/2026 e resultado no mês seguinte, sem consultas novas.
- Retorno copiado = `forward_change`, com perda limitada a −100%.
- Só é copiável quem tem saldo perp médio ≥ US$ 10 mil no mês da decisão.
- **Teto de 10% por trader** em todas as variantes.

**Histórico de cada conta na decisão:** até os últimos 24 retornos mensais válidos (`monthly_returns`), com média `m`, desvio `s` (piso de 0,005) e número de meses `n`.

**Variantes:**
- **W1 — evidência:** todas as aprovadas na consistência no mês.
  - Média do universo `μ0` e variância entre contas `τ²`, ambas calculadas sobre todas as elegíveis copiáveis, com `τ² = variância das médias − média de s²/n` e piso 0.
  - Retorno encolhido `μ̂ = μ0 + k(m − μ0)`, com `k = τ² / (τ² + s²/n)`.
  - Peso ∝ `max(μ̂, 0) / s²`. Se ninguém tiver `μ̂ > 0`, pesos iguais.
- **W2 — multiplicativo nas aprovadas:**
  - Começa com pesos iguais entre as aprovadas.
  - Depois de cada mês, cada peso é multiplicado por `exp(η × r)`, com `η = 1` e `r` = retorno copiado do mês limitado a [−1, 1].
  - Quem deixa de ser aprovada ou copiável sai. Quem entra recebe o peso médio atual.
- **W3 — multiplicativo em todas as elegíveis:** igual à W2, mas sobre todas as elegíveis copiáveis, aprovadas ou não. Testa se o aprendizado substitui o filtro.

**Referências:**
- **R:** a cada mês, sortear entre as elegíveis copiáveis tantas contas quantas forem as aprovadas, com pesos iguais; 2.000 sorteios, semente `20261221`.
- **T:** todas as aprovadas com pesos iguais. **E:** todas as elegíveis com pesos iguais.

**Critério:**
- Uma variante é **promissora** se ficar no percentil ≥ 98,33 de R (0,05 dividido por 3 variantes) em retorno total ou em menor queda acumulada, e não abaixo da mediana de R na outra medida.
- Caso contrário, **sem evidência**.
- **Diagnóstico:** W1 e W2 contra T, e W3 contra E, mostram se pesar ganha de pesos iguais no mesmo grupo.

**Limitações:**
- Sem custos, sem atraso e sem *netting*.
- Os mesmos 10 meses já vistos.
- Universo de sobreviventes, que favorece contas voláteis.
- `η` e os limites foram escolhidos sem calibração, para não ajustar ao passado.
- Com 10 períodos mensais, os pesos multiplicativos aprendem pouco.

## Resultado da simulação (2026-12-21)
Rodada com as regras acima, sem emendas. Saída em [analysis-weights.json](../raw/processed/2026-12-21-hyperliquid-gate-v5b/analysis-weights.json); script `tools/hyperliquid/weight_sim.py` (5 testes).

| Fev–nov/2026 | Retorno total | Pior mês | Maior queda | Meses positivos | Percentil vs R (total / queda) | Veredito |
|---|---|---|---|---|---|---|
| W1 evidência (aprovadas) | +41,9% | −3,6% | −4,5% | 7 | 0 / 41 | sem evidência |
| W2 multiplicativo (aprovadas) | +168% | −16,7% | −16,7% | 8 | 3 / 0,2 | sem evidência |
| W3 multiplicativo (todas as elegíveis) | +198% | −11,0% | −11,0% | 7 | 6 / 4 | sem evidência |
| T aprovadas, pesos iguais | +146% | −15,3% | −15,3% | 8 | — | referência |
| E elegíveis, pesos iguais | +376% | −0,7% | −0,7% | 9 | — | referência |
| R sorteio do mesmo tamanho (mediana) | +360% | | −3,4% | | — | referência |

- **Nenhuma variante foi promissora.** Carteiras sorteadas com o mesmo número de contas (~55–80) foram melhores em retorno e quase sempre em queda.
- **A diversificação sozinha explicou quase tudo.** Com dezenas de contas, até o sorteio teve queda máxima de ~3%. O ganho de estabilidade veio de ter muitos nomes, não de escolhê-los bem.
- **W1 fez o que a peça 1 promete, mas pagou caro.** Contra as mesmas aprovadas com pesos iguais (T), a queda máxima caiu de −15,3% para −4,5% e o pior mês de −15,3% para −3,6%, com retorno muito menor (+42% contra +146%).
- **A atualização multiplicativa não aprendeu nada útil.** W3 ficou bem abaixo das mesmas contas com pesos iguais (+198% contra +376%). Dar mais peso a quem acabou de ganhar concentrou em contas que depois voltaram. É o mesmo sinal das extensões anteriores: quem ganha num mês não tende a ganhar no seguinte.
- **Os retornos absolutos não valem como expectativa:** o universo de sobreviventes infla as referências e favorece contas voláteis, o que pesa contra W1 e contra as aprovadas.

## Fonte
- Proposta do assistente ao fundador em 2026-12-21, registrada como hipótese a pedido do fundador.
- Referências de método: Freund e Schapire (1997), *A decision-theoretic generalization of on-line learning*; Cover (1991), *Universal Portfolios*; estimador de Bayes empírico (James-Stein).

## Páginas relacionadas
- [O Que É Previsível na Cópia de Traders — Hyperliquid](o-que-e-previsivel-hyperliquid.md)
- [Plano da v6 — índice amplo](../plans/2026-12-21-hyperliquid-v6-indice-amplo.md)
- [Séries de Promoção e Rebaixamento de Carteiras — Hyperliquid](series-promocao-rebaixamento-hyperliquid.md)
- [Sorte, Maldição do Vencedor e Ruído na Seleção — Hyperliquid](sorte-ruido-selecao-hyperliquid.md)
- [Sinal Agregado de Contas Consistentes — Hyperliquid](sinal-agregado-hyperliquid.md)
- [Sinal Contrário das Contas Voláteis — Hyperliquid](sinal-contrario-volateis-hyperliquid.md)
- [Rotação Contínua e Filtros Anti-Hedge — Hyperliquid](rotacao-filtros-hyperliquid.md)
- [Gestão de Risco](gestao-risco.md)
