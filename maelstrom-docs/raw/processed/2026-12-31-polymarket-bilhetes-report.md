# Dinheiro nos bilhetes de até 15 centavos: resultado da Etapa 1 (D-060)

**Data:** 2026-12-31. **Plano:** [regra publicada antes da coleta](../../plans/2026-12-31-polymarket-bilhetes-contra-opcoes.md). BTC e ETH, contratos "acima de X" encerrados de setembro a novembro.

## Veredito: PARAR
Os bilhetes de até 15 centavos, com 24 horas ou mais até o fim, movimentam **US$ 258 mil por mês** (faixa de 95%: US$ 194 mil a US$ 335 mil). O corte era US$ 1,7 milhão. **Mesmo o lado alto da faixa fica 5 vezes abaixo.**

| Mês | Estimativa |
|---|---:|
| Setembro | US$ 285 mil |
| Outubro | US$ 291 mil |
| Novembro | US$ 198 mil |

**Quanto isso renderia:** com 10% do mercado e 12% de excesso, cerca de **US$ 3 mil por mês**. Um Vault precisaria de perto de US$ 8 milhões nessa faixa, 31 vezes mais.

**A Etapa 2 não começa.** Não medimos se os bilhetes estão caros; só que há pouco dinheiro neles.

## Por que a D-060 parecia tão boa
**O volume da Polymarket é contado em contratos, não em dólares.** Nos 59 contratos lidos, o campo bateu com a soma de contratos negociados.

| Por mês, em média | |
|---|---:|
| Volume publicado | 51,7 milhões de contratos |
| Dinheiro realmente pago | US$ 20,3 milhões |
| Bilhetes até 15¢, com 24 h ou mais | US$ 0,26 milhão |

Os "US$ 45 a 61 milhões" da [D-060](2026-12-31-polymarket-limiar-report.md) eram contratos. O corte dela foi generoso demais, e esta etapa corrigiu.

## Onde está o dinheiro
| Preço pago na compra | US$ por mês |
|---|---:|
| Até 5¢ | 0,26 milhão |
| 5 a 15¢ | 0,40 milhão |
| 15 a 40¢ | 0,66 milhão |
| 40 a 60¢ | 0,23 milhão |
| 60 a 85¢ | 1,30 milhão |
| **Acima de 85¢** | **14,53 milhões** |

- **O grosso vai para o quase certo,** não para a loteria.
- **73% dos contratos trocam de mão no último dia,** quando o hedge é mais caro.
- **O bilhete médio custa 4¢,** e não 7 ou 8¢ como eu supunha.

## E se a medida for estreita demais?
Contei só compras de quem tomou a oferta. Testei definições mais largas depois do resultado, só como robustez:

| Definição | US$ por mês |
|---|---:|
| A da regra | 258 mil |
| Qualquer negócio com um lado até 15¢, comprando ou vendendo | 414 mil |
| O mesmo, incluindo o último dia | 1,15 milhão |

**Nenhuma chega a US$ 1,7 milhão.**

## Conferência
- **72 consultas** de 300, sem erro nem bloqueio. Os 59 contratos foram lidos até o fim: 41.153 negócios, contando um contrato sorteado duas vezes.
- **Conta refeita por outro código:** US$ 257.756 contra US$ 257.753, com faixa parecida.
- **Dados:** [`report.json`](2026-12-31-polymarket-bilhetes/report.json) e [`sample.json`](2026-12-31-polymarket-bilhetes/sample.json). Os negócios ficam fora do git.
- D-050, D-058, v5b, v6 e gravador intocados.

## O que isso diz sobre "tocar em X"
Nada foi medido ali. Mas dá para limitar: são uns 60 milhões de contratos por mês. Para US$ 8 milhões em bilhetes de até 15¢, **seriam necessários mais de 53 milhões deles**, mesmo se todos custassem 15¢. **Um Vault é praticamente impossível.** Sobraria, no máximo, uma operação pequena com banca própria, com hedge mais difícil.
