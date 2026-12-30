# Reversão de curto prazo entre perps (D-052), relatório

**Resultado: PARAR.** No custo oficial, a R5 perdeu **19% ao ano** e a R3, **42% ao ano**. As duas falharam nos sete testes do critério, tanto no custo taker quanto no maker.

[Plano e critério](../../plans/2026-12-30-hyperliquid-reversao-curta.md) · Dados: [`analysis.json`](2026-12-30-hyperliquid-reversao/analysis.json)

Top 20 por volume, de 01/06/2023 a 21/12/2026, 1.300 dias. Zero consultas.

## Resultado

| Regra | Custo por lado | Ao ano | Total | Sharpe | 2023* | 2024 | 2025 | 2026 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| **R5** | **taker, 19,5 bps** | **−19,1%** | −53,1% | −0,60 | −6,6% | +11,6% | −32,6% | −33,2% |
| R5 | maker, 5 bps | −4,9% | −16,4% | −0,03 | +3,0% | +32,0% | −21,0% | −22,2% |
| R5 | pessimista, 54,5 bps | −45,5% | −88,5% | −1,97 | −26,3% | −25,9% | −54,2% | −53,9% |
| **R3** | **taker, 19,5 bps** | **−41,6%** | −85,3% | −1,70 | −26,2% | −31,9% | −41,8% | −49,8% |
| R3 | maker, 5 bps | −23,8% | −62,0% | −0,79 | −13,6% | −10,2% | −24,1% | −35,5% |
| R3 | pessimista, 54,5 bps | −69,5% | −98,5% | −3,90 | −49,6% | −65,3% | −69,5% | −72,7% |

\* 2023 a partir de junho.

- **2025–2026:** −55% na R5 e −71% na R3, no custo taker.
- **Com um dia de atraso:** −20,2% e −34,7% ao ano. Continua negativo.
- **Intervalo de 97,5%, anualizado sem composição:** −48% a +15% na R5 e −83% a −18% na R3.
- ***Funding* faltante** (1,1% das posições na R5 e 0,4% na R3): cobrá-lo contra nós não muda nada.

## Por que morreu
**Não foi só o custo.** Sem nenhuma taxa ou derrapagem, conta feita depois do resultado e só descritiva, a R5 renderia **0,5% ao ano** e a R3 perderia **16,5% ao ano**.

- **A ponta vendida perdeu.** Na R5, as compradas somaram +40 pontos e as vendidas −32. Quem mais subiu continuou subindo o bastante para anular o ganho.
- **O pouco que existia ficou em 2024.** Sem custo, a R5 rendeu +40% naquele ano e perdeu cerca de 17% em 2025 e 18% em 2026.
- **Depois veio o giro:** 397 vezes o patrimônio na R5 e 654 na R3. Na R5, o custo taker somou 68 pontos.

## Conferência independente
Outro programa, sem importar o código do projeto, leu os arquivos brutos e refez grupo, *funding* e carteiras:

| | Script | Conferência |
|---|---:|---:|
| R5 taker, total | −53,05% | −53,06% |
| R5 maker, total | −16,42% | −16,43% |
| R3 taker, total | −85,31% | −85,32% |
| R3 maker, total | −62,03% | −62,06% |

As diferenças vêm de dias de *funding* incompletos, que o script trata como faltantes.

## Limites
- Os mesmos meses já tinham sido usados na D-017 e na D-018. Isso pesaria contra um PASSAR, não contra este PARAR.
- Só há fechamento diário. Reversões de minutos ou horas não foram testadas aqui.
- A execução maker é hipótese e provavelmente otimista.

## Consequência
Pelo plano, a reversão curta de 3 a 5 dias fica encerrada. Outras janelas não serão testadas nem o sinal invertido. O fundador aceitou o PARAR em 2026-12-30.
