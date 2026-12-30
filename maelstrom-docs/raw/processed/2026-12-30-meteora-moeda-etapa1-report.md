# LP só com SOL na Meteora: escolha da moeda, Etapa 1 (D-045) — PARAR

**Data:** 2026-12-30. **Plano e regra:** [escolha de moeda](../../plans/2026-12-30-meteora-escolha-de-moeda.md). **Script:** [`coin_rule.py`](../../../tools/meteora/coin_rule.py), sem mudança desde antes da coleta. **Resultado completo:** [`result.json`](2026-12-30-meteora-moeda-etapa1/result.json). **Cortes, publicados antes de qualquer retorno:** [`cuts.json`](2026-12-30-meteora-moeda-etapa1/cuts.json).

**Veredito pela regra: PARAR.** Nenhuma das nove candidatas cumpre todas as condições em outubro e novembro. Dezembro não foi usado.

**Uma ficou perto:** pools com mais de 4,5 dias. Ela falhou por causa da hipótese de pior caso de diluição. Mas a vantagem dela é do tamanho que aparece por acaso quando se testam nove candidatas.

## As nove candidatas
Cortes: idade em 5,9 horas e 4,5 dias; volume da hora anterior em US$ 11,5 mil e US$ 51 mil; preço na hora anterior em +2% e +32%.

| Candidata | Retorno | Pior intervalo de 95% | Vantagem | Sem 5 carteiras | Sem 5 moedas | Serve? |
|---|---|---|---|---|---|---|
| Idade baixa | +0,003% | −0,24% a +0,21% | −0,04% | −0,11% | −0,12% | não |
| Idade média | −0,07% | −0,22% a +0,05% | −0,14% | −0,13% | −0,17% | não |
| **Idade alta** | **+0,12%** | −0,01% a +0,30% | **+0,15%** | **−0,001%** | +0,04% | **não** |
| Volume baixo | −0,01% | −0,16% a +0,11% | −0,02% | −0,08% | −0,08% | não |
| Volume médio | −0,001% | −0,11% a +0,09% | −0,01% | −0,07% | −0,07% | não |
| Volume alto | +0,02% | −0,18% a +0,18% | +0,03% | −0,16% | −0,12% | não |
| Preço caindo ou parado (até +2%) | −0,06% | −0,26% a +0,10% | −0,10% | −0,18% | −0,15% | não |
| Preço em alta média | +0,09% | −0,05% a +0,23% | +0,13% | −0,02% | −0,02% | não |
| Preço em alta forte | −0,02% | −0,19% a +0,13% | −0,03% | −0,10% | −0,10% | não |

Retornos já no pior caso de diluição, que é o da regra. O "pior intervalo" é o de menor limite inferior entre carteiras e moedas.

### Nossa parte por mês, em SOL
A régua é de 340 SOL, na primeira coluna. As outras duas são informativas.

| Candidata | **Pior caso (regra)** | Diluição de 3% | Sem diluição |
|---|---|---|---|
| Idade baixa | 4 | 159 | 236 |
| Idade média | −108 | 3 | 58 |
| **Idade alta** | **257** | **391** | **457** |
| Volume baixo | −18 | 89 | 141 |
| Volume médio | −2 | 111 | 167 |
| Volume alto | 39 | 202 | 282 |
| Preço caindo ou parado | −109 | 15 | 76 |
| Preço em alta média | 150 | 276 | 337 |
| Preço em alta forte | −23 | 111 | 177 |
| *Mercado inteiro* | *152* | *554* | *751* |

**Oito das nove falham até sem diluição nenhuma.** Volume e movimento de preço não separaram moedas boas de ruins com força suficiente.

## A que chegou perto: pool com mais de 4,5 dias
Estas contas foram feitas depois do resultado e não mudam o veredito.

**A favor: com diluição de 3%, ela teria passado em tudo.**

| Diluição | Retorno | Intervalo por carteira | Sem 5 carteiras | Nossa parte |
|---|---|---|---|---|
| **Pior caso (9,1%)** | +0,12% | −0,01% a +0,30% | −0,001% | 257 SOL |
| 3% | +0,18% | +0,04% a +0,38% | +0,05% | 391 SOL |
| Nenhuma | +0,21% | +0,07% a +0,42% | +0,07% | 457 SOL |

- Alcança 340 SOL se a diluição tirar até cerca de 5% das taxas. **A diluição real nunca foi medida.**
- A vantagem apareceu em outubro e em novembro, e nas mesmas 340 carteiras: +0,10% nos pools antigos contra −0,03% nos outros.

**Contra: a vantagem pode ser acaso.**
- **Testar nove tem preço:** trocando os perfis entre moedas de tamanho parecido, a melhor das nove tem uma vantagem desse tamanho ou maior em **41% das vezes**.
- **Concentração:** mesmo com diluição de 3%, sem as 10 melhores carteiras sobra +0,01%; sem as 20, −0,05%.
- **O corte importa:** com 2 ou 3 dias, nossa parte no pior caso seria de cerca de 300 SOL; com 7 dias, cai para 199.
- **O retorno positivo é quase o do mercado.** Sem diluição, ela rende +0,21%, contra +0,15% de todos.

## O que isso diz sobre o tamanho
- **Como taxa de Vault, não chega perto da meta.** No melhor caso, sem diluição, 20% de 457 SOL são cerca de 91 SOL por mês, ou US$ 5 mil a US$ 58,79 por SOL.
- **Com capital próprio,** 10% desses depósitos ocupariam em média cerca de 3.700 SOL (US$ 216 mil), sem contar picos. Seria preciso acompanhar cerca de 205 mil aberturas por mês.
- **A folga no custo de rede some:** entrar com 10% do tamanho em todas essas posições só fecha com o custo medido na D-043, de 0,0005 SOL, sem margem.

## Coleta e conferência
- **9.410 consultas** à API da Meteora, todas aceitas, das 9h31 às 10h43. Nenhuma à Solana.
- **Cobertura:** 100% dos depósitos para idade e 98% para volume e preço. A trava exigia 90%. 1.101 das 78.229 posições não tinham vela fechada antes da entrada.
- **Conta refeita com código separado:** a tabela das nove bateu em retorno, vantagem, retiradas e tamanho.

## Recomendação do agente
1. **Respeitar o PARAR** e encerrar a linha de filtros simples de uma hora.
2. **Não levar "pool antigo" para dezembro trocando a diluição.** Seria mudar a régua depois de ver o resultado, com 41% de chance de a vantagem ser só acaso.
3. **Deixar a Meteora parada.** Política de saída seria outra hipótese sobre a mesma margem, de +0,15% antes da diluição em outubro e novembro.

**Correção (mesmo dia):** a primeira versão dizia que a política de saída teria "o mesmo limite de tamanho para um Vault". Isso não foi demonstrado. O limite de US$ 5 mil vale para a candidata "pool antigo", não para toda mecânica possível.

Encerrar a Meteora inteira ou avaliar o que ficou de fora é decisão do fundador.

## Limites
- Mede LPs reais nas moedas de cada faixa, não um robô.
- Idade é do pool, não da moeda.
- O teste de acaso é aproximado: troca perfis entre moedas inteiras, sem recriar cada posição.
