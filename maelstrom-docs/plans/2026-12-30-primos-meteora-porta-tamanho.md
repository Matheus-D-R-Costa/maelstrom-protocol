# Primos da Meteora fora da Solana: porta de tamanho (D-053)

**Status:** **executado, sem nenhum SEGUE**; [relatório](../raw/processed/2026-12-30-primos-meteora-report.md). Aprovado integralmente pelo fundador em 2026-12-30, com os dois cortes. Script e testes publicados antes de qualquer dado. As cinco DEXs além da Aero foram encerradas pelo fundador; a Aero segue na [D-054](2026-12-30-aero-slipstream-lp-realizado.md). A Meteora continua encerrada; D-050, v5b, v6 e gravador intocados.

**Pergunta:** alguma DEX de liquidez concentrada paga o bastante aos LPs de pares voláteis para caber US$ 20 mil por mês, com alguma vantagem mensurável sobre a Meteora?

**Fora desta porta:** simular LP, lucro ou carteiras.

## US$ 1 milhão é o piso, não a meta
O bolo é receita **bruta**. Na Meteora, a maior parte voltou como perda de preço e custo:

| Período | Taxas | Lucro líquido | Lucro ÷ taxas |
|---|---:|---:|---:|
| [Outubro e novembro](../raw/processed/2026-12-29-meteora-confirmacao-report.md) | 1,29% | 0,15% | **12%** |
| [Dezembro](../raw/processed/2026-12-29-meteora-confirmacao-report.md) | 1,31% | 0,39% | **30%** |

Com 5% do bolo e essas proporções:

| Situação | Bolo mensal necessário |
|---|---:|
| US$ 20 mil com capital próprio | **US$ 1,3 a 3,4 milhões** |
| US$ 20 mil como 20% do lucro de terceiros | US$ 6,7 a 17 milhões |

Um bolo de US$ 1 milhão daria de US$ 6 mil a US$ 15 mil. Por isso uso dois cortes: abaixo de 1, morre; a partir de 3,4, pode seguir.

## Quem entra
Cada uma julgada sozinha, sem somar:

1. PancakeSwap V3, na BNB Chain
2. Uniswap V4, na Base
3. Aero Slipstream, na Base
4. LFJ Liquidity Book, na Avalanche
5. As duas maiores DEXs concentradas da HyperEVM, por volume de 30 dias

A HyperEVM faz parte da Hyperliquid. Entra só por agregadores, **sem tocar na API nem nos nós da Hyperliquid**.

## O que conta como bolo
**Pool elegível:** tem pelo menos um token que não seja stablecoin, BTC, ETH, BNB, AVAX, HYPE ou versão em *stake* deles. Além disso, cobra taxa efetiva de **1% ou mais**, ou paga incentivo externo.

**Pagamento ao LP:** a parte das taxas que chega ao LP, mais incentivos realizáveis.

- **Fatia do protocolo ou do criador do token:** fora.
- **Aero:** quem coloca a posição em *stake* recebe AERO e cede as taxas aos alocadores. Conto uma coisa ou outra, nunca as duas. A [D-049](../raw/processed/2026-12-30-aero-gestor-report.md) mostrou que as taxas são a renda de quem aloca, não do LP.
- **Incentivo realizável:** token com preço público e volume diário de pelo menos 10 vezes o que é distribuído por dia. Pontos e promessas valem zero.
- **Período:** mediana dos últimos três blocos de 30 dias, para o Natal não decidir. A divisão por pool só existe para agora e será aplicada aos três.

## Regra, por DEX
**PARAR** se o bolo elegível ficar abaixo de **US$ 1 milhão por mês**, ou cair abaixo disso sem os 3 maiores pools.

**SEGUE** se cumprir tudo:
1. Bolo de pelo menos **US$ 3,4 milhões por mês**.
2. Pelo menos US$ 1 milhão sem os 3 maiores pools.
3. Incentivos de pelo menos **25% do bolo**. Nessa proporção, somariam cerca de 0,4 ponto às taxas da Meteora, mais que todo o lucro líquido dela.

**INCONCLUSIVO** no meio, ou se os pools lidos somarem menos de 80% das taxas da DEX. Se nem atribuindo toda a parte não vista ao bolo ele chegar a US$ 1 milhão, é PARAR.

- **SEGUE só permite** propor um plano para medir o resultado real de LPs, como na D-041.
- **Se todas derem PARAR,** a família "LP concentrado em pares voláteis" fica encerrada nessas redes.

## O que esta porta não responde
- **Densidade de bots:** agregadores não mostram. Não vou usar TVL ou volume como substituto.
- **Volume artificial ou LP do próprio criador:** a taxa existe, mas volta para quem negociou. Pools de lançadores de token na Uniswap V4 podem ter esse problema. Sinalizo quando a fonte mostrar.
- **Teto de taxa:** a taxa efetiva, taxas divididas por volume, responde melhor que o limite anunciado. Mostro os pools de 1% ou mais e os de 2% ou mais em separado.

## Fontes e limites
Ordem do mais barato ao mais caro, parando assim que a DEX morrer:

| Passo | Fonte pública gratuita | Consultas |
|---|---|---:|
| 1. Taxas totais e parte do LP em 90 dias | DefiLlama | até 14 |
| 2. TVL e incentivos por pool | DefiLlama Yields | até 2 |
| 3. Volume e taxa dos maiores pools | GeckoTerminal | até 34 |
| Reserva para falhas | as mesmas | 10 |
| **Total** | | **até 60** |

- **Atalho do passo 1:** se tudo que a DEX paga aos LPs, somado aos incentivos, ficar abaixo de US$ 1 milhão, ela morre sem o passo 3.
- Uma consulta a cada 6 segundos. **401, 403 ou 429: paro e aviso,** sem trocar de servidor.
- Uma falha de uma fonte não vira zero. Fica como dado faltante.
- Desta máquina, sem conta, chave ou nó de blockchain. Termina antes de sábado, 02/01, às 13:50.

## Minha expectativa
PARAR na maioria. A PancakeSwap é a que tem mais chance de passar no tamanho, pelo volume da BNB Chain. O item mais difícil deve ser o terceiro: incentivo costuma ir para pares grandes e estáveis, não para memecoins. É opinião de memória, sem consulta.

## Execução, se aprovado
Script e testes simulados publicados antes da primeira consulta. Depois, coleta, conferência independente, relatório, commit e push.

## Detalhes do script, fixados antes dos dados
Código em `tools/lp/gate.py`, com 10 testes simulados. Para escrevê-lo, li só a documentação das APIs e os adaptadores abertos do DefiLlama.

- **Parte do LP:** série própria do DefiLlama. Na PancakeSwap, a divisão por faixa segue o adaptador: 68% nos pools de 1%.
- **Taxa do pool:** a que aparece no nome do pool no GeckoTerminal. Pool sem taxa no nome conta como **não visto**, nunca como zero.
- **Do dia para o mês:** os pools de 24 horas dividem o valor mensal da DEX em proporção à taxa que cada um pagou.
- **Atalho:** se tudo que a DEX paga aos LPs, em qualquer par, somado aos incentivos, não chegar a US$ 1 milhão, ela para sem o passo 3.
- **Aero:** soma o Slipstream antigo e o novo. O DefiLlama conta como parte do LP só as taxas de quem não faz *stake*; o incentivo cobre quem faz.
- **HyperEVM:** as duas maiores por volume, fora livro de ordens, versões V2, stableswap e agregadores.
- **Lista de incentivos por pool:** o DefiLlama a marca como descontinuada no acesso gratuito. Se falhar, a série de incentivos por DEX entra só como teto: pode ajudar a dar PARAR, nunca SEGUE.
- **Já conhecido antes dos dados:** a documentação cita taxas de até cerca de 0,8% nos pools da LFJ, abaixo do corte de 1%.
