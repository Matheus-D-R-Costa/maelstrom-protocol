# Índice curado de *User Vaults* contra 100% HLP, 2024–2026 — relatório (Hyperliquid)

**Veredito pré-registrado: PARAR, com folga.** De abril de 2024 a novembro de 2026 (32 meses, 31 válidos), as três variantes perderam dinheiro depois das duas camadas de taxa:
- V0: **−76,2% a.a.**
- V1: **−29,6% a.a.**
- V2: **−24,9% a.a.**

No mesmo período, 100% no HLP rendeu **+17,2% a.a.**, com Sharpe 2,48 e maior queda de 0,9%. O diagnóstico com `allowDeposits` e o recálculo com outro método de retorno (Modified Dietz semanal) levam à mesma conclusão. O plano foi pré-registrado antes de qualquer dado: [índice de vaults](../../plans/2026-12-23-hyperliquid-vault-index.md) ([D-023](../../DECISIONS.md)). Papel, R$ 0, sem capital, contrato nem ordens; v5b e v6 não foram tocadas.

## Execução
- **Coleta desta máquina local**, com IPv4 distinto da OCI:
  - 1 GET da lista `stats-data` (HTTP 200, 9.482 linhas);
  - piloto de 2 consultas `vaultDetails`;
  - 1.253 consultas `vaultDetails`.
  - Total de **1.256 consultas, todas 200**, peso 25.100 a até 960 por minuto, nenhum 429. Registradas em [`requests.json`](2026-12-23-hyperliquid-vault-index/requests.json).
- **Universo coletado:** HLP + 1.254 vaults que não são *child*, com max(|PnL `allTime`|) ou TVL ≥ US$ 10 mil. **623 estão hoje fechados.** Todos têm `leaderCommission` de 10%, exceto 1 com 0%. 279 estão hoje com `allowDeposits = false`.
- **Brutos fora do git:** a lista e os 1.255 detalhes (52,2 MB), listados no [`manifest.json`](2026-12-23-hyperliquid-vault-index/manifest.json) com SHA-256; o agregado é `ac66bfdb…`. Resultado em [`analysis.json`](2026-12-23-hyperliquid-vault-index/analysis.json).
- **Emendas registradas antes da simulação:** a contagem de coleta, e, depois do piloto, que vault fechado segue com pontos de valor 0. Por isso o denominador usa só os pontos com conta viva, e a conta precisa estar viva no corte.
- **Correção no script depois da 1ª execução**, sem mudar regra: um vault que perdeu 100% num mês e continuou elegível zerava o índice do *high-water mark* e causava divisão por zero. A posição zerada passou a ser recomprada com índice novo, como manda o rebalanceamento mensal. Teste adicionado.
- **Período:** primeiro corte com ≥ 5 vaults elegíveis em **2024-04**, último mês completo em **2026-11**.
  - Vaults elegíveis por corte: 4 a 16 em 2024, 19 a 58 em 2025 e 61 a 70 em 2026.
  - Meses válidos (≥ 5 elegíveis): 31 de 32.

## Resultados (rodada principal, líquidos das duas taxas)

| Carteira | CAGR | Total | Sharpe | Maior queda | 2024* | 2025 | 2026** | Metades (a.a.) | Vaults em média | Peso médio no HLP |
|---|---|---|---|---|---|---|---|---|---|---|
| **100% HLP** | **+17,2%** | — | **2,48** | −0,9% | +21,2% | +16,1% | +8,6% | +20,7% / +13,9% | — | 100% |
| V0 (todos os elegíveis) | −76,2% | −97,8% | −2,14 | −97,8% | −88,5% | −71,2% | −34,5% | −88,1% / −52,5% | 39,0 | 1% |
| V1 (PnL > 0, 1/vol) | −29,6% | −60,8% | −0,68 | −60,8% | −48,4% | −12,4% | −13,2% | −42,3% / −14,1% | 26,4 | 19% |
| V2 (Top 10, 1/vol) | −24,9% | −53,5% | −0,54 | −55,4% | −42,6% | −12,7% | −7,2% | −40,1% / −5,9% | 8,9 | 24% |

\* 2024 a partir de abril. \*\* 2026 até novembro.

- **Vaults escolhidos que fecharam depois:**
  - V0 escolheu 218 vaults diferentes; **82 estão hoje fechados**, com contribuição somada de −208 pp.
  - V1: 168 escolhidos, 63 fechados (−82 pp).
  - V2: 95 escolhidos, 39 fechados (−74 pp).
- **Concentração:** sem ganho líquido positivo, a fatia por vault não se aplica.
  - O maior ganho isolado foi do DJ_ (+37 pp na V1 e na V2), que depois esvaziou.
  - As maiores perdas foram de vaults que quebraram ou esvaziaram (Sifu, MoonMath, coast escape shell, DWF Labs Test).

**Diagnóstico com `allowDeposits == true`** (estado de hoje): V0 −76,1%, V1 −19,7% e V2 −16,8% a.a.; também PARAR. O filtro tira 279 vaults, mas não os fechados: muitos fechados ainda mostram `true`.

## Aplicação do critério
- **PASSAR:** nenhuma variante. Todas têm CAGR negativo, contra pisos de HLP + 5 p.p. (22,2%) e 15% a.a.
- **PARAR:** nenhuma variante é viável. Todas ficam abaixo de HLP + 3 p.p. e têm Sharpe abaixo do HLP (2,48). Resultado: **PARAR**.

## Robustez do método de retorno (diagnóstico, não decide)
A série pública traz só o valor da conta e o PnL acumulado do vault inteiro, um ponto por semana, sem o horário dos depósitos e saques. Por isso o retorno do depositante é aproximado. Foram comparados três métodos:

| Método | HLP | V0 | V1 | V2 |
|---|---|---|---|---|
| Δ PnL mensal / valor médio (pré-registrado) | +17,2% | −76,2% | −29,6% | −24,9% |
| Modified Dietz semanal encadeado (padrão para fluxos) | +18,2% | −56,4% | −17,2% | −14,4% |
| Δ PnL semanal / valor no início da semana | +19,4% | +1.124% | +911% | +975% |

- O último método é artefato. Quando a conta tem quase nada no início da semana e recebe um depósito grande que depois rende, o PnL fica dividido por uma base minúscula. Por exemplo, o DJ_ tinha US$ 1,6 mil no começo de julho de 2024 e fez +US$ 485 mil no mês.
- Nos meses de posição, a mediana é **0%** nos três métodos, com percentis 10 e 90 em torno de −42% a −52% e +22% a +24%. O que muda é só a cauda.
- O Modified Dietz, que trata os fluxos pela metade, dá a mesma conclusão do método pré-registrado: as três variantes negativas e muito abaixo do HLP.

## O que o teste mostra
- **Os *User Vaults* elegíveis, em média, destroem capital.** Isso vale mesmo filtrando por TVL ≥ US$ 100 mil, 3 meses de histórico, PnL acumulado positivo e melhor retorno/risco.
  - Cerca de 6% dos meses de posição são quebras de −100%.
  - Mais de um terço dos vaults escolhidos estão hoje fechados.
- **Filtrar ajuda, mas não basta.** De V0 para V2, a perda cai de −76% para −25% a.a., e boa parte disso vem de mais peso no HLP (24% contra 1%). O histórico recente de um vault prevê pouco o mês seguinte.
- **O HLP é a barra difícil.** Rendeu +17% a.a. com queda máxima abaixo de 1%, sem taxa de líder. Um índice de vaults paga 10% ao líder e mais a taxa do Meta-Vault, e ainda carrega o risco de quebra de cada vault.
- **Viés do painel público:** o que se vê na lista de vaults hoje (66 abertos com TVL ≥ US$ 100 mil, ver [Vaults de Referência](../../wiki/vaults-referencia-hyperliquid.md)) é o lado sobrevivente. Com os fechados incluídos, o retorno típico é negativo.

## Limites
- **Retorno do depositante aproximado** a partir da série semanal do vault inteiro (líder incluído). O sinal do resultado é estável nos dois métodos razoáveis; a magnitude não é precisa.
- Os campos `allowDeposits`, `leaderCommission` e `isClosed` mostram só o estado de hoje.
- A seleção para coleta usa o PnL `allTime` e o TVL de hoje. Vaults que tiveram TVL ≥ US$ 100 mil e |PnL| sempre abaixo de US$ 10 mil ficaram fora. Esses dificilmente mudariam o sinal, porque têm retorno perto de zero.
- Não modelados: prazos de resgate (4 dias no HLP, 1 dia nos vaults de usuário), capacidade do vault subjacente e custo de gás do `CoreWriter`.
- Antes de 2025, poucos vaults elegíveis (4 a 16), o que deixa 2024 mais concentrado.

## Encerramento
Pelo critério pré-registrado, **PARAR**. Um Meta-Vault que escolhe *User Vaults* por regras objetivas, sem olhar o futuro, perdeu de 15% a 76% a.a. contra +17% a.a. de simplesmente ficar no HLP, nos três métodos de retorno razoáveis. Não se justifica estudar o contrato `ERC-7540` + `CoreWriter.vaultTransfer`. O fundador encerrou a frente ([D-024](../../DECISIONS.md)). v5b e v6 seguem intocadas na OCI.
