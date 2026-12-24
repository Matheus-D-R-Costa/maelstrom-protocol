# Porta de entrada: proteção contra liquidação em redes desatendidas (D-034)

**Status:** encerrada por foco em [D-035](../DECISIONS.md), **sem veredito**. O critério 1 passou (BSC, US$ 548 mi em dívida); a coleta parou antes de medir as liquidações, e os critérios 2 e 3 ficaram sem resposta. Dados públicos gratuitos, só desta máquina, sem escrever contrato. v5b e v6 intocadas.

**Pergunta:** existe um ecossistema grande e sem proteção automática onde um módulo sem custódia, cobrando 0,25% por execução, chegue a US$ 20 mil por mês?

**Já visto antes da regra:** HyperLend com cerca de US$ 130 mi em dívida; Morpho na HyperEVM com US$ 50 mi em setembro; retratos sem data de BSC (US$ 867 mi) e Robinhood Chain (US$ 464 mi). O volume liquidado por rede não é conhecido.

## Universo
HyperEVM e até 8 redes **EVM** com pelo menos US$ 100 mi em dívida, fora das seis do DeFi Saver (Ethereum, Arbitrum, Optimism, Base, Linea e Plasma). Dívida é o campo `borrowed` da categoria *Lending* no DefiLlama.

## Critérios

| Critério | PASSAR | PARAR |
|---|---|---|
| **1. Dívida** no maior ecossistema desatendido | ≥ US$ 300 mi | < US$ 100 mi |
| **2. Fatia necessária:** US$ 96 mi ÷ volume liquidado por ano nas redes do universo | ≤ 10% | > 25% |
| **3. Concorrência** nesse ecossistema | nenhuma proteção automática com uso real | DeFi Saver ou proteção nativa gratuita |

- **PASSAR:** os três. **PARAR:** qualquer um em PARAR. **INCONCLUSIVO:** o resto.
- **Ordem:** começa pela dívida e só segue se ela não der PARAR.
- **Liquidações:** dívida quitada por liquidadores nos últimos 180 dias, anualizada. Se mais de metade vier de uma única semana, no máximo INCONCLUSIVO.
- **Cobertura:** rede ou protocolo sem histórico gratuito entra como "não medido", nunca como zero. PARAR no critério 2 exige ≥ 70% da dívida medida **e** que a fatia siga acima de 25% depois de escalar o volume pela parte não medida.
- **Multas:** estimadas pelo bônus de liquidação de cada mercado.
- **Loops correlacionados:** anotados à parte.

## Só descritivo, sem efeito no veredito
- Uso real on-chain da Amphora Markets, se a HyperEVM entrar no páreo.
- Sinais de *looping*, *multiply* ou refinanciamento em ecossistemas grandes.

## Limites
Volume liquidado é só uma aproximação da demanda: parte dos usuários paga para agir bem antes. PASSAR não autoriza código, contrato nem capital.

## Precisões registradas depois do passo 1 e antes das liquidações
- O DefiLlama soma US$ 401 mi do empréstimo nativo da HyperCore (Hyperliquid Earn) à HyperEVM. Não é contrato Solidity e fica fora. O critério 1 não muda: a maior rede passa a ser a BSC, com US$ 548 mi.
- Fontes: APIs públicas da Morpho e da Venus; nós públicos (HyperEVM e Ink); Routescan (Avalanche); preço por hora do DefiLlama. Janela: 27/06 a 23/12/2026.
- **Não medidos:** Lista, Aave e Euler na BSC; Aave, Curvance, Euler e Neverland na Monad; Aave V4 na Avalanche e na Arc; Euler e 40 Acres na Avalanche. O portal da SQD, que os cobriria, estava sobrecarregado: só a BSC levaria umas 15 horas. A cobertura fica em cerca de 71% da dívida, calculada antes de somar qualquer liquidação.

Scripts: [`debt_map.py`](../../tools/lending/debt_map.py) e [`liquidations.py`](../../tools/lending/liquidations.py).
