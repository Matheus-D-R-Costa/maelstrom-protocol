# Liquity V2: porta de tamanho (D-051)

**Status:** **executado, INCONCLUSIVO** por falta de dados; [relatório](../raw/processed/2026-12-30-liquity-porta-tamanho-report.md). Aprovado pelo fundador em 2026-12-30. Regra, script e testes publicados antes de qualquer consulta à Ethereum. D-050, v5b, v6 e gravador intocados.

**Pergunta:** os fundos que absorvem liquidações (Stability Pools do BOLD) recebem dinheiro bastante para sustentar um cofre nosso?

**Origem:** Porta 2 do [parecer sobre motores de Vault](../raw/processed/2026-12-30-motores-vault-jupiter-copy-defi.md).

## O que entra na conta
Três ramos oficiais em operação (WETH, wstETH e rETH), últimos 180 dias, em seis meses de 30 dias.

- **Juros:** 75% do que os devedores pagam vai aos pools, pelo contrato. Meço de dois jeitos e uso **o maior**: pela taxa média dos devedores e pelo contador interno do pool, que inclui a taxa de entrada.
- **Liquidações:** garantia recebida pelo pool, ao preço do oráculo, menos a dívida absorvida. Só ganhos; prejuízo conta zero.
- **A favor da ideia:** sem descontar custo, queda da garantia ou diluição. BOLD vale US$ 1.

## Regra
- **PARAR** se a média ficar abaixo de **US$ 1 milhão por mês**, ou se cair abaixo disso sem o melhor mês.
- **SEGUE** se passar nos dois. Só permite escrever um plano para medir quanto dá para render **acima do depósito direto**, que é gratuito.
- **INCONCLUSIVO** se faltar foto, registro de liquidação ou histórico gratuito.

O corte vem de 10% do bolo precisar dar US$ 100 mil por mês de lucro, que com 20% de taxa viram US$ 20 mil.

## Limites
- **Até 20 consultas:** 1 para o bloco atual, 13 fotos (uma a cada 15 dias) e 3 para as liquidações. Sobram 3.
- **403, 429 ou outra recusa:** paro e aviso. Se o primeiro nó público não guardar histórico, uso o segundo da lista.
- **Endereços:** do [arquivo oficial](https://github.com/liquity/bold/blob/main/contracts/addresses/1.json). A primeira versão, substituída, fica fora.
- Sem conta, chave ou transação. Se der PARAR, nenhuma frente nova até 02/01.

Código: `tools/liquity/gate.py`, com 8 testes simulados.
