# Vender volatilidade na Derive: porta de acesso, tamanho e preço (D-058)

**Status:** **executado** (2026-12-31): **INCONCLUSIVO, sem nenhum PARAR.** Veja o [relatório](../raw/processed/2026-12-31-opcoes-derive-report.md). **Repetição aprovada** para 04/01/2027 às 9h, com a emenda no fim desta página.

**Ideia:** quem compra opção paga por proteção ou alavancagem. Um Vault em USDC vende essa opção, neutraliza a direção com perps e fica com a diferença entre a volatilidade paga e a que acontece. Não depende de prever o preço nem de velocidade.

## O que a leitura pública mostrou

### Acesso: condicional
| Ponto | Achado |
|---|---|
| Criar vault | [sem aprovação manual](https://docs.derive.xyz/vaults/create-a-vault.md), em código, por chave de sessão |
| Capital do gestor | mínimo de US$ 10 mil **ou 1% do vault**, o que for maior, mais US$ 500. **Com US$ 10 milhões, são US$ 100 mil nossos** |
| Taxas permitidas | até 3% de gestão ao ano e 50% de performance; a Derive fica com uma parte não informada |
| KYC | não achei exigência para o vault aberto. Os [termos](https://derive.xyz/terms-of-use) permitem pedir informações depois |
| Países | proíbem EUA, Canadá, Austrália, Panamá e outros, e proíbem VPN. O Brasil não é citado |
| Contrato | pode ser dono da conta, mas quem negocia é uma chave fora da rede. Falta confirmar se ela pode ficar sem poder de saque |

### Tamanho: passa com folga na leitura
Números da [Castle Labs](https://castlelabs.io/research/onchain-options), 30 dias até 30/12:

| | Derive | Nosso Vault, US$ 10 milhões a 1× | Fatia |
|---|---:|---:|---:|
| Nocional negociado | US$ 3,17 bilhões | US$ 20 milhões | 0,6% |
| Prêmios | US$ 122,9 milhões | cerca de US$ 1 milhão | 0,8% |
| Contratos em aberto | US$ 1,37 bilhão | US$ 20 milhões | 1,5% |

As outras não servem: Rysk (US$ 1,4 milhão em prêmios), Hypercall (1,2), Panoptic (0,02) e Stryke (0,005) são pequenas. A Paradex tem US$ 20,9 milhões e fica como segunda opção, sem acesso conferido. A Premia não apareceu nas buscas.

### Margem: existe no papel, com cauda pesada
Fonte: um [estudo público no GitHub](https://github.com/LeonB1501/crypto-variance-risk-premium), com dados da Deribit de 2021 a 2026. **Não é revisado, e não o reproduzi.**

| Venda de compra + venda no dinheiro, 30 dias, com hedge | BTC | ETH |
|---|---:|---:|
| Ganho médio, com taxas e funding | 5,5 pontos de vol (t = 4,0) | 1,0 (t = 0,5) |
| Em % do Vault por mês, a 1× (conta minha) | **+1,3%** | +0,2% |
| Oscilação mensal | ±3,6% | não informada |
| Média dos 5% piores meses | **−5,5%** | não informada |

- **Só o BTC chega a 1% ao mês,** e por pouco. O ganho vem dos períodos de volatilidade alta. Com o índice abaixo de 48, a venda não rendeu nada.
- **O custo do estudo vem de um único dia,** aplicado a cinco anos.
- **Dezembro de 2026 parece um mês ruim para quem vendeu:** a volatilidade paga era de cerca de 58 em 21/11, e a realizada em 30 dias chegou a uns 86 em 18/12, segundo fontes diferentes.
- **Vaults antigos de opções encolheram** de US$ 550 milhões em 2022 para [cerca de US$ 37 milhões](https://www.aicoin.com/en/article/560199). Nossa meta seria mais de um quarto da categoria inteira.
- **Quem compra na Derive pode ser profissional.** A [Oak Research](https://oakresearch.io/en/reports/sectors/why-on-chain-options-never-took-off-anatomy-five-generations-failure) diz que a liquidez ali é concentrada e subsidiada.

## A porta proposta
Só dados públicos da Derive e da Deribit, sem conta nem chave. **Não calcula retorno.** Só BTC.

| Pergunta | SEGUE se | PARAR se |
|---|---|---|
| **1. O tamanho é estável?** Prêmios de BTC por mês, últimos 6 meses completos | mediana ≥ US$ 20 milhões (nós seríamos até 5%) | mediana < US$ 10 milhões, ou média < US$ 10 milhões sem o melhor mês |
| **2. Dá para vender?** Opções no dinheiro, 20 a 40 dias, em 3 fotos com 30 minutos entre elas | US$ 500 mil de nocional por dia até 2 pontos abaixo do preço de referência, nas 3 | não sai por este item hoje (veja abaixo) |
| **3. O preço é justo?** Compra na Derive contra compra na Deribit, no mesmo instante | mediana até 1 ponto pior | mais de 2,75 pontos pior: come metade do ganho do estudo |
| **4. A chave pode ficar sem saque?** Só documentação | sim | gestor consegue sacar o dinheiro dos clientes |

- **Qualquer PARAR encerra.** Quatro SEGUE levam ao plano do teste de retorno. O resto é INCONCLUSIVO.
- **Véspera de Ano-Novo tem livro vazio.** Se os itens 2 ou 3 falharem hoje, o resultado é INCONCLUSIVO, e repito uma vez em dia útil. Se passarem hoje, vale.
- **Informativo:** dinheiro em cada vault da Derive e quanto do volume passa por negociação em bloco.
- **Limite:** 150 consultas, no ritmo de uma por segundo. HTTP 401, 403 ou 429: paro e aviso.
- **Regra, script e testes vão para o repositório antes da coleta.**

## Depois, se passar
O teste de verdade é o retorno: cinco anos de BTC na Deribit, com custos da Derive e a regra fixada antes. Ele teria plano e aprovação próprios. **SEGUE nesta porta não diz que a ideia dá lucro.**

D-050, v5b, v6 e gravador intocados.

## Como o script aplica a regra (publicado antes da coleta)
`tools/options/derive_gate.py`, com 9 testes simulados.

**Item 1, prêmios por mês.** Junho a novembro de 2026, os seis últimos meses completos.
- Cada negócio conta uma vez, pelo lado de quem tomou a oferta. Prêmio = preço × quantidade.
- Pode haver páginas demais para 150 consultas. Nesse caso, sorteio páginas e estimo o mês, com faixa de 95%.
- **SEGUE usa o lado baixo da faixa; PARAR usa o lado alto.** Mês sem leitura deixa o item INCONCLUSIVO.

**Item 2, dá para vender.** Os dois vencimentos mais próximos de 30 dias, dentro de 20 a 40, e os 3 preços de exercício mais perto do dinheiro, compra e venda: até 12 opções por foto. Somo as ofertas de compra até 2 pontos de vol abaixo da referência da própria Derive. É uma soma otimista: quem compra numa opção pode sair das outras.

**Item 3, preço.** Só as opções no dinheiro, 4 por foto. Comparo a melhor compra das duas bolsas em pontos de vol, com a mesma fórmula. **Sem comprador na Derive, conta como o pior caso.** Mínimo de 8 pares.

**Item 4, já respondido pela documentação: SEGUE, com uma condição.**
- A chave do robô [pode receber só o poder de negociar](https://docs.derive.xyz/authentication/access-scopes.md); saque e transferência são poderes separados.
- **O dono da conta é outra história:** o vault é uma subconta da carteira do gestor, e o dono tem todos os poderes. Não achei regra que o impeça de sacar do vault, nem que diga que ele pode.
- **Condição:** o dono teria de ser um [contrato nosso](https://docs.derive.xyz/authentication/contract-owned-accounts.md) que só saiba autorizar a chave de negociar e de acertar cotas. Antes de qualquer capital, isso precisa ser provado na rede de testes.
- Mesmo assim, uma chave de negociar roubada pode perder dinheiro com ordens ruins.

## Emenda da repetição (aprovada em 31/12, publicada antes da coleta)
O fundador aprovou comparar 3 preços de exercício por foto e fazer mais 76 consultas, além das 28 que sobravam. Roda em **04/01/2027 às 9h**, com o script atualizado e 9 testes. Teto: 104 consultas; previsão: 85.

- **Item 1:** leio as 64 páginas que faltam. Sem amostra, não há faixa, e a mediana decide pelos mesmos cortes. Se o histórico tiver mudado de tamanho, paro.
- **Item 2:** já é SEGUE e não será refeito.
- **Item 3:** 3 fotos com 30 minutos entre elas, 6 comparações em cada, 18 no total; mínimo de 8. **Só as fotos novas contam.** Os cortes são os mesmos. Como é dia útil, mais de 2,75 pontos agora é PARAR.
- **Vencimento fixo em 29/01/2027,** o mensal, que existe nas duas bolsas. Isso evita repetir o erro do vencimento inativo.
- **Bloqueio 401, 403 ou 429:** paro e aviso.
