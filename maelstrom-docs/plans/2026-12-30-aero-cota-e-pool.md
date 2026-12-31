# Aero: a cota do Beefy e o pool inteiro ganham de segurar? (D-055)

**Status:** **executado** (2026-12-30), depois de aprovado na íntegra com três ajustes. **INCONCLUSIVO** para ações e para criptos, e frente encerrada pela D-056: veja o [relatório](../raw/processed/2026-12-30-aero-cota-report.md). **Zero consultas** ao nó ou a dados de mercado, e nenhum retorno visto. D-050, v5b, v6 e gravador intocados.

**Pergunta:** um Vault automático de liquidez na Aero, em pares voláteis, termina com mais do que segurando os mesmos tokens?

**Dois grupos, julgados em separado:** ações tokenizadas e criptos.

**Por que reabrir:** a [D-054](2026-12-30-aero-slipstream-lp-realizado.md) fechou INCONCLUSIVA por falhas do instrumento, sem calcular retorno. Este desenho não segue posições: não fatia quem rebalanceia, não depende do nascimento e não precisa do prazo da multa.

## O que a leitura de código e documentação mostrou
- **O Beefy tem 94 vaults na Aero atual,** um por pool, todos ativos. A [lista pública](https://github.com/beefyfinance/beefy-api) não mostra nenhum encerrado. Os 194 encerrados que li são da Aerodrome antiga.
- **São 81 em pares voláteis:** 27 de ações e 54 de criptos. A lista está em [`vaults.json`](../raw/processed/2026-12-30-aero-cota/vaults.json), sem rendimento.
- **Só 20 dos 94 distribuem AERO,** e 16 deles são voláteis (7 de ações e 9 de criptos). Os outros 74 não têm token de recompensa na lista. Provavelmente vivem das taxas; a Etapa 0 confere no contrato.
- **Consequência:** a pergunta deixa de ser "quem recebe AERO" e passa a ser "um gestor automático na Aero". Os dois tipos entram no veredito e aparecem também separados.
- **O gestor refaz a faixa a cada 6 horas e não troca tokens** para reequilibrar, segundo a [documentação](https://docs.beefy.finance/beefy-products/clm.md). É código rodando sozinho, como o Vault que buscamos.

### Outros gestores públicos

| Gestor | O que achei | Entra? |
|---|---|---|
| Beefy | 81 vaults voláteis | sim |
| Mellow | 1 vault na lista da Aero, WETH/USDC | não, o par não é volátil pela regra da D-053 |
| TRUSS LP | cerca de US$ 5 mil na Aerodrome, por uma busca na web | não, pequeno demais |
| Arcadia | integração anunciada, em auditoria, segundo notícia | não, sem histórico |
| Ichi, Krystal, Revert, Steer, vfat | nenhum vault público na Aero encontrado | não; ausência não provada |

**É um gestor só.** O resultado vale para um Vault desse tipo, não para o melhor robô possível.

## Medida 1: a cota
Uso a cota que reinveste tudo (`moo`). Ela já inclui preço, taxas, AERO, gás e trocas.

- **Conta:** valor da cota no fim da semana, dividido pelo valor dos tokens que ela tinha no começo. As semanas são somadas em logaritmo, ou seja, compostas, como quem fica com a cota recebe.
- **Período:** 8 semanas, de segunda a segunda, de **02/11 a 28/12/2026** (UTC).
- **Entra na semana** o vault que, na segunda-feira, já existe, tem US$ 1.000 ou mais e pelo menos US$ 100 na cota que reinveste. A escolha nunca olha o que veio depois.
- **Peso igual por vault e semana.** O resultado ponderado por dinheiro precisa ter o mesmo sinal para dar SEGUE.
- **Unidade:** % por 30 dias.

### A taxa do Beefy
A documentação fala em [até 9,5% da colheita](https://docs.beefy.finance/ecosystem/beefy-bulletins/beefy-finance-fees-breakdown.md). No código auditado, ela sai antes de o rendimento chegar à cota. O script lê a taxa real de cada vault no contrato.

| Para dar | Uso | Por quê |
|---|---|---|
| **SEGUE** | cota **líquida** | é o que alguém recebeu de verdade |
| **PARAR** | cota com a taxa **devolvida** | se nem assim ganha, o motor não serve |

A devolução é estimada por cima: supõe a posição sempre na faixa e com a maior liquidez do dia. Nossa própria taxa fica fora das duas.

## Medida 2: o pool inteiro
Uma unidade de liquidez parada, a cada 6 horas, em cada pool. A perda contra segurar sai exata dos dois preços: `(s1 − s0)² / s0`, com `s` sendo a raiz do preço. A receita sai dos acumuladores do contrato.

- **Duas receitas:** AERO, menos 0,30% para vender, e taxas. O teto só reprova se **as duas** ficarem abaixo da perda.
- **Melhor do que propus:** como os acumuladores são por unidade de liquidez, não importa quem entra e sai entre as fotos.
- **Pools:** todos os voláteis com US$ 50 mil ou mais em cada segunda-feira, achados pela lista do próprio contrato. Inclui os que morreram depois.
- **É um teto para liquidez parada:** sem gás, trocas nem tempo fora da faixa. Um robô que entra e sai na hora certa pode ganhar mais; isso exigiria velocidade ou previsão.

### Preço do AERO
Mediana de até 5 pools de AERO no mesmo bloco, escolhidos pelo tamanho no começo do período, com mínimo de 3. O relatório refaz tudo com o **menor** e o **maior** preço. **Se o veredito mudar, o grupo fica INCONCLUSIVO.** Assim não há limite de 1% para calibrar.

## Regra de decisão, por grupo
Conferida nesta ordem:

| Veredito | Condição |
|---|---|
| **PARAR** | no pool inteiro, os intervalos de AERO **e** de taxas ficam inteiros abaixo da perda |
| **INCONCLUSIVO** | menos de 15 vaults ou 6 semanas, ou mais de 5% de falhas |
| **PARAR** | com a taxa devolvida, intervalo inteiro da cota abaixo de 1% |
| **SEGUE** | cota líquida ≥ 1%, com intervalo acima de zero; e resultado em dólar, ponderado por dinheiro e sem os 3 melhores vaults, todos > 0 |
| **INCONCLUSIVO** | qualquer outro caso |

- **Intervalo de 97,5%,** porque são dois grupos. Calculo por vault, por semana e **pelos dois juntos** (na medida 2, por pool e semana) e uso o mais largo, com a correção de Student para poucas semanas.
- **O intervalo decide, sem trava de margem.** Ruído leva a INCONCLUSIVO, e um efeito grande aparece mesmo com margem de 1,5 ponto.
- **O corte de 1%** é o mesmo da D-054.
- **SEGUE não é PASSAR.** Só permite propor o próximo plano.
- **Se os dois grupos derem PARAR,** a Aero é encerrada de vez.

## Etapas

### Etapa 0: o instrumento funciona? Até 150 consultas
Nada aqui compara cota com segurar. **Se um item falhar, paro e aviso.**

| Verificação | Segue se |
|---|---|
| Relógio dos blocos | erro ≤ 2 segundos em 3 datas |
| Tokens de cada vault na ordem do pool | 94 de 94 |
| Cota, posições e taxa legíveis | pelo menos 95% dos vaults |
| **Resgate simulado** de 1% das cotas paga o valor declarado | todos, com pelo menos 8 de 10 testáveis; tolerância de −0,5% a +2% |
| Pools para o preço do AERO | pelo menos 3 |
| Pools da primeira semana legíveis | pelo menos 95% |

Também anoto a taxa real do Beefy e quantos vaults estão mesmo no gauge.

### Etapa 1: fotos e margem às cegas. Até 2.350 consultas
1. Uma foto dos pools a cada 6 horas e das cotas por dia: 225 fotos.
2. O script calcula **só a margem de erro** e o tamanho da amostra. Não mostra média nem sinal. Um teste garante que ganhar 5% ou perder 5% dá a mesma saída.
3. A margem é só informativa. O relatório roda sempre, com o pool inteiro avaliado primeiro.

### Etapa 2: resultado, sem rede
Relatório a partir do disco, conferência independente, commit e push.

## Limites de coleta
- **Teto: 2.500 consultas.** Na rede falsa, a coleta usou cerca de 600; a real tem mais pools. A 0,6 segundo, são no máximo 25 minutos.
- **Só o nó público** `mainnet.base.org`, com leituras de estado. Sem conta, chave ou serviço novo. Nada na OCI.
- **HTTP 401, 403 ou 429: paro e aviso,** sem repetir nem trocar de servidor.
- **D-050 tem prioridade.** O script se recusa a rodar perto dos blocos.
- **Falha não vira zero.** Vault sem leitura completa sai e é contado.

## O que este teste não responde
- **São 8 semanas,** e a maioria dos vaults deve entrar só na segunda. É pouco: INCONCLUSIVO é um desfecho provável.
- **Semana é o horizonte.** Segurar é recontado toda segunda-feira; por 30 dias seguidos, a perda pode ser outra.
- **Colheita pendente** no começo e no fim de cada semana fica fora da cota. Os dois lados quase se cancelam.
- **Tamanho.** Em 30/12, os vaults voláteis do Beefy na base da D-053 somavam US$ 2,4 milhões. Nossa conta de US$ 20 mil por mês pedia US$ 10 milhões.
- **O código que li é o auditado em 2024.** O que roda na Base pode ser mais novo: o explorador recusou a leitura (HTTP 403), e não insisti. Por isso a Etapa 0 testa o comportamento, sem confiar no código.

## Script
`tools/lp/aero_cota.py`, com 11 testes simulados. Um roda as três etapas contra uma rede falsa com ganho, outro com perda e outro com ruído demais. Três erros plantados de propósito nas fórmulas foram pegos. Reaproveita o leitor, o relógio e os grupos de `tools/lp/aero_lp.py`.

## Ajustes antes de qualquer consulta (2026-12-30)
**1. Trava de margem de 1 ponto: retirada, por proposta do fundador.** Ela descartaria casos claros, como +5% ± 1,5. A troca não afrouxa nada: com margem de até 1 ponto, toda cota ≤ 0 já teria o intervalo inteiro abaixo de 1%. A condição "cota ≤ 0" era redundante com a trava e perigosa sem ela, então saiu junto.

**2. Margem de erro corrigida: furo meu, achado ao testar a troca.** Eu calculava a margem por vault e por semana, separados, e usava a maior. Se um vault é sempre bom **e** uma semana é ruim para todos, os dois efeitos se somam. Em 14 cenários com 4.000 sorteios cada:

| Erro com a verdade no limite | Alvo | Antes | Corrigido |
|---|---:|---:|---:|
| Verdade fora do intervalo | 2,5% | até 5,1% | até 2,9% |
| PARAR falso | 1,25% | até 2,4% | até 1,4% |
| SEGUE falso | 1,25% | até 2,7% | até 1,6% |

A correção só alarga a margem, nunca estreita.

**3. Média composta no lugar da simples: outro furo meu.** Cair 20% depois de subir 25% volta ao mesmo lugar, mas a média simples mostra +2,5%. Num exemplo com ganho real de 2% e oscilação de 6%, ela mostrava 3,3%. A média composta não tem esse viés e nunca dá um resultado maior que a simples. Isso deixa SEGUE mais difícil e PARAR um pouco mais fácil.

**O fundador aprovou os três itens antes da coleta.**

## Resultado da Etapa 0 (2026-12-30): passou em tudo
Foram 75 consultas, sem bloqueio. [`stage0.json`](../raw/processed/2026-12-30-aero-cota/stage0.json), refeito offline com o mesmo resultado.

| Verificação | Resultado |
|---|---|
| Relógio | erro de até 1 segundo |
| Tokens na ordem do pool | 94 de 94 |
| Vaults legíveis | 93 de 94 (falhou WETH/LCAP, nas posições) |
| Resgate simulado | 10 de 10 |
| Pools de preço do AERO | 5 |
| Pools da primeira semana legíveis | 69 de 69 (23 de ações e 46 de criptos) |

**Duas correções ao que este plano dizia:**
- **87 dos 94 vaults estão no gauge e recebem AERO,** não 20. Os rótulos da lista pública enganavam. O script lê isso no contrato, então a conta não muda.
- **A taxa somada é de cerca de 18,1%,** não 9,5%: o contrato informa 9,5% em cada uma das duas camadas. Se só uma cobrar de fato, a devolução sai maior que a real, o que deixa PARAR mais difícil.

**Um defeito na escolha dos pools de preço, visto antes da coleta:** só quatro pools de AERO tinham dinheiro, e o quinto da lista estava vazio. No fim do período, os quatro concordam em até 0,07%, e o vazio mostra +11%. **A regra aprovada fica como está,** e ele pode levar a INCONCLUSIVO no teste de menor e maior preço. O relatório trará também um diagnóstico **sem o pool vazio, que não muda o veredito.**
