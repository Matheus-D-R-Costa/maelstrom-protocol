# Gestor de alocação na Aero: Etapas 0, 1 e piloto da 2 (D-049)

**Data:** 2026-12-30 · **Plano:** [Etapas 0 a 2](../../plans/2026-12-30-aero-gestor-de-alocacao.md) · **Código:** `tools/aero/gate.py`, 23 testes

## Resultado
| Etapa | Veredito | Número principal |
|---|---|---|
| **0. Contrato** | **SEGUE** | escrow sem poder de saque funciona em simulação |
| **1. Tamanho** | **SEGUE**, sem a conferência completa | US$ 1,84 milhão por semana; precisava de US$ 923 mil |
| **2. Piloto** | **RECONSTRUÍVEL**, após corrigir um erro | 97,4% da renda legível; precisava de 90% |

**Ainda não sabemos se a ideia funciona.** Nenhuma margem foi calculada. As três respostas dizem que dá para operar, que o mercado comporta a meta e que dá para medir.

**Consultas:** 212 das 300 (13, 40 e 159), sem bloqueio. IP diferente do da OCI. v5b, v6 e gravador intocados, sem conta, chave ou ordem.

## Etapa 0: contrato
- **Código:** `Voter`, `VotingEscrow` e `LeafVoter` em uso são iguais ao repositório público.
- **Escrow:** três donos reais conseguiriam passar o NFT a um contrato. Foi simulação; nada foi enviado à rede.
- **Operador nativo:** a alocação está **desligada** pela governança na Base. O caminho é o escrow, que exige o depósito do NFT.
- **Intervalo:** 47 horas, como na documentação.
- **Quem cria opção oficial:** um único endereço tem esse papel.

### O Autopilot é grande e não cobra nada
| Grupo, pelo nome no contrato | sAERO | Parte do total |
|---|---:|---:|
| Opções "Internal", sete | 505 milhões | 45,6% |
| Opções "Maxi", três | 95 milhões | 8,6% |
| **Todas**, com testes | 602 milhões | **54,3%** |

A taxa atual é **0%** em todas; o teto no contrato é 20% para cada uma das duas parcelas. Com o oficial grátis, vale a exigência cheia: render **15% a mais** que ele para cobrar 10%.

## Etapa 1: tamanho
Renda semanal dos donos de sAERO, segundo a DefiLlama, de 02/11 a 27/12:

| Semana | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| US$ milhões | 1,81 | 2,16 | 1,88 | 1,88 | 2,43 | 1,43 | 1,62 | 1,41 |

- **Fatia necessária:** **2,5%** da renda, contra o limite de 5%.
- **Pior semana** ainda passaria. As três últimas ficaram abaixo das cinco primeiras.
- **Redes:** Base 80%, Robinhood 9%, Ethereum 7%; as outras cinco somam 4%.

**Conferência incompleta.** Ela bateu no teto de 40 consultas, e eu não o aumentei. O veredito usa só a DefiLlama; para invertê-lo, ela teria de estar contando o dobro.

**Indício a favor, não previsto no plano:** lidas direto dos contratos no piloto, só as taxas de seis dias em três redes equivalem a US$ 1,34 milhão por semana, sem incentivos.

### O que 2,5% significa
São cerca de **28 milhões de sAERO**, ou **29% de tudo o que as opções "Maxi" têm hoje**. Teríamos de atrair isso cobrando 10%, contra uma opção oficial grátis. É o maior obstáculo visível, e pertence à Etapa 4.

## Piloto da Etapa 2
### Meu erro
**A primeira saída disse "não reconstruível", com 0% da renda legível. Estava errada.** Eu multiplicava a taxa por voto pela média de votos do início e do fim da janela. Dois pools ficaram quase sem votos em algum momento, e a conta deu quintilhões de dólares. Recalculados registro a registro, renderam US$ 3 e US$ 0.

- **Como apareceu:** o número era absurdo, e fui atrás da causa.
- **Correção:** soma exata em todo pool cujos votos mudaram mais de duas vezes na janela: 178 casos. O corte de 90% e as janelas não mudaram.
- **Ressalva:** a correção foi escrita depois de ver a primeira saída. Ela afeta só a legibilidade; nenhuma margem foi vista.
- As duas saídas estão guardadas: `pilot.json` e `pilot-corrigido.json`.

### Resposta corrigida
| Rede | Pools com votos | Renda legível |
|---|---:|---:|
| Base | 332 | 99,1% |
| Ethereum | 44 | 95,2% |
| Robinhood | 71 | 83,6% |
| **Total** | **447** | **97,4%** |

O corte vale para o total; a Robinhood sozinha não passaria. Os votos atuais do Autopilot foram refeitos com erro de 0,0%.

### Quanto custa a Etapa 2 completa
Em pools normais, a conta simples erra de 0 a 14%. Não serve para medir uma margem de 15%, então é preciso ler todos os registros: **cerca de 2.650 consultas gratuitas**, perto de uma hora no ritmo atual.

## Decisão pendente: contra quem comparar
O plano manda comparar com a média das opções do Autopilot, ponderada pelo tamanho. **84% desse peso está nas opções "Internal"**, que, pelo nome, não parecem abertas ao público. O cliente não escolheria entre nós e elas.

**Proposta, antes de ver qualquer margem:** comparar com as opções **"Maxi"**, e deixar as "Internal" como informativo. Não sei para que lado isso empurra o resultado.

## Limites
- Oito semanas de um sistema novo.
- Renda conta taxas e incentivos pagos a votantes. Receitas de outros serviços da Aero ficam fora.
- A fatia da Fundação não foi medida. Que as "Internal" sejam dela é suposição.
- SEGUE permite medir o teto; não aprova produto, contrato ou capital.
