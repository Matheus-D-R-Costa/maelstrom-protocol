# Primos da Meteora fora da Solana (D-053), relatório da porta de tamanho

**Nenhuma DEX deu SEGUE.** PancakeSwap V3, LFJ e nest CL deram **PARAR**. Uniswap V4, Aero Slipstream e Project X ficaram **INCONCLUSIVAS**, porque o GeckoTerminal respondeu HTTP 429 antes da leitura dos pools.

**A Aero é a única que merece discussão:** só em incentivos, paga cerca de **US$ 4,7 milhões por mês** aos LPs de pares voláteis.

[Plano e regra](../../plans/2026-12-30-primos-meteora-porta-tamanho.md) · Resultado: [`report.json`](2026-12-30-primos-meteora/report.json)

## Resultado
Dólares por 30 dias. Taxas ao LP são a mediana de três blocos até 29/12; incentivos são o pagamento das últimas 24 horas vezes 30.

| DEX | Taxas ao LP, todos os pares | Incentivos, todos os pares | Veredito | Motivo |
|---|---:|---:|---|---|
| PancakeSwap V3 (BNB Chain) | 3,6 mi | ~0 | **PARAR** | nenhum par volátil de 1% nos 80 maiores pools |
| LFJ (Avalanche) | 0,02 mi | 0 | **PARAR** | tudo somado não chega a US$ 1 milhão |
| nest CL (HyperEVM) | até 0,7 mi | 0,4 mi | **PARAR** | só 0,17 mi dos incentivos vai a pares voláteis |
| Uniswap V4 (Base) | 2,9 mi | 0 | **INCONCLUSIVO** | pools não lidos |
| Project X (HyperEVM) | 1,4 mi | 0 | **INCONCLUSIVO** | pools não lidos |
| **Aero Slipstream (Base)** | 1,9 mi | **7,7 mi** | **INCONCLUSIVO** | pools não lidos |

- **PancakeSwap passou perto do outro lado.** A cobertura foi de 75%, abaixo dos 80%. O PARAR vale pela segunda parte da regra: mesmo que tudo que não vi fosse elegível, daria US$ 0,91 milhão. Com cobertura abaixo de 72%, seria INCONCLUSIVO.
- **Queda recente:** na PancakeSwap, o pagamento ao LP caiu de US$ 4,9 para 2,6 milhões entre o bloco mais antigo e o mais novo. Na LFJ, caiu 88%.

## Pista para as inconclusivas, sem valor de veredito
A lista de pools do DefiLlama, feita com as taxas de um dia, mostra em pares voláteis de 1% ou mais:

| DEX | Por 30 dias |
|---|---:|
| Uniswap V4 | US$ 0,63 mi, mais da metade em um único pool |
| PancakeSwap V3 | US$ 0,26 mi |
| Project X | US$ 0,01 mi |

A lista não cobre tudo, principalmente na Uniswap V4. Nela, o pagamento ao LP variou de US$ 1,1 a 5,6 milhões entre os blocos.

## Aero: por que é diferente
**O tamanho não depende dos pools que faltaram.** Só os incentivos em pares voláteis somam US$ 4,7 milhões, e US$ 3,3 milhões sem os 3 maiores pools. O AERO negociou US$ 18 milhões em 24 horas, 70 vezes o que é pago por dia. Ainda assim, a regra exige 80% de cobertura e o veredito fica INCONCLUSIVO.

**Três ressalvas, vistas depois do resultado:**

1. **O incentivo não é todo extra.** Quem recebe AERO cede as taxas. Em todos os pares, os LPs cederam cerca de US$ 5,6 milhões e receberam US$ 7,7 milhões. O subsídio líquido fica perto de US$ 2 milhões, **21% do que recebem**. Pelos valores do último dia, seria 31%. O corte de 25% cai no meio.
2. **Não são memecoins.** Pelos símbolos, quase metade parece ser de ações e índices tokenizados, como Nvidia e AMD. VVV leva 20% e pares com AERO, 14%.
3. **É a foto de um dia.** A série histórica de incentivos deu erro 500, e a Aero atual só existe desde 21/10.

Os rendimentos anunciados passam de 200% ao ano em vários pools. Isso não é lucro: a perda de preço não está descontada, e na Meteora ela levou a maior parte.

## O que saiu do plano
- **21 das 60 consultas.** O 429 veio na 21ª, com uma consulta a cada 6 segundos, como planejado. Parei sem repetir.
- **Quatro erros 500** na série de incentivos do DefiLlama. Usei a lista de pools no lugar.
- **O script mudou depois dos totais e antes dos pools:** aceitar o nome "Pancake AMM V3"; tirar a Unit, que é ponte, da escolha na HyperEVM; não tratar incentivo desconhecido como zero; e usar as taxas totais como teto na nest CL. Os cortes não mudaram.
- **Densidade de bots:** sem resposta, como previsto.

## Conferência independente
Outro programa, sem importar o código do projeto, refez as contas a partir dos brutos. Taxas e pagamento ao LP saíram iguais. O incentivo volátil da Aero deu US$ 4,76 milhões contra US$ 4,73 milhões, por diferença na lista de moedas principais. Os brutos ficam fora do git.

## Leitura
Uniswap V4 e Project X não têm o incentivo que a regra exige para SEGUE. Completar a leitura delas só poderia levar a PARAR ou de novo a INCONCLUSIVO.

Na Aero, ler mais pools também não resolve. A pergunta que importa é quanto sobra para o LP depois da perda de preço. Isso exigiria um plano próprio, como o da D-041, e autorização do fundador.
