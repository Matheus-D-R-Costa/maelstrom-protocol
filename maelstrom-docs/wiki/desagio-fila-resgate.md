---
titulo: "Deságio de ativos com fila de resgate"
tipo: wiki
status: active
atualizado: 2026-12-24
decisoes: [D-033]
supersede: []
---

# Deságio de ativos com fila de resgate

**Resumo:** comprar abaixo do NAV e esperar a fila de resgate é uma ideia real, mas já ocupada, pequena e exposta a insolvência. Encerrada por D-033 só com fontes publicadas, sem coleta.

## Por que foi encerrada
- **O Vault já existe.** O [Origin ARM](https://docs.originprotocol.com/automated-redemption-manager-arm/introduction-to-arm) faz isso com stETH, eETH e sUSDe. No primeiro ano, o de stETH rendeu 4,06% a.a. contra 2,67% do staking: 1,4 ponto extra, abaixo dos 4 pontos exigidos. Em [setembro de 2026](https://www.originprotocol.com/blog/september-2026-token-holder-update), rendia 2,3% com US$ 5,3 mi; o de sUSDe tinha US$ 238 mil.
- **A fila não é permanente.** O emissor pode mudá-la: a do sUSDe [foi zerada em 26/11/2026](https://defiprime.com/ethena-susde-zero-cooldown).
- **As mesas chegam antes.** Na queda de dezembro de 2026, [um único market maker levou 96%](https://bitsandcoins.substack.com/p/29-cents-of-bad-debt-and-a-07-exit) das vendas de garantia por cotação direta.
- **Um erro custa muito.** Comprando com 4% de desconto e recuperando 20% numa quebra (hipótese), um erro a cada 20 compras zera o ganho.
- **Auditar Solidity não basta.** Stream (gestor off-chain), Resolv (chave privada) e Kelp (verificador da ponte) não foram descritos como bugs clássicos de contrato. O `convertToAssets()` pode mostrar NAV normal com o lastro perdido.

## Limite
Os números são de terceiros, alguns do próprio Origin. O volume negociado abaixo do par não foi medido.

## Relações
- [Mercados HIP-3 na Hyperliquid](hip3-mercados-hyperliquid.md)
- [Literatura sobre vetores](literatura-vetores-2026-12.md)
- [Porta de entrada da Pendle](../raw/processed/2026-12-24-pendle-porta-report.md)

**Fonte:** discussão com o fundador e pesquisa publicada, 2026-12-24.
