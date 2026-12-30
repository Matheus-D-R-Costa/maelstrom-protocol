# Gestor de alocação na Aero: Etapa 2 (D-049)

**Data:** 2026-12-30 · **Plano:** [Etapas 0 a 2](../../plans/2026-12-30-aero-gestor-de-alocacao.md) · **Antes:** [Etapas 0, 1 e piloto](2026-12-30-aero-gestor-report.md) · **Código:** `tools/aero/ceiling.py`

## Resultado: INCONCLUSIVO
**Há espaço para quem adivinha o futuro, mas a regra simples não capturou nada dele.** Olhar as últimas 48 horas empata com o gestor oficial grátis, quando precisaríamos render 15% a mais.

| Contra o "Maxi" oficial | Todos os pools | Sem os 5 melhores | Exigência |
|---|---:|---:|---:|
| **Teto, sabendo o futuro** | **+52,1%** | **+55,2%** | +15% |
| **Regra simples de 48 horas** | **−0,3%** | +2,3% | acima de zero |

- O teto superou os 15% em 27 das 28 janelas.
- A regra simples superou o Maxi em 15 das 28, quase cara ou coroa.
- Antes da nossa taxa. Com os 10%, o cliente da regra simples receberia cerca de 10% **menos** que no oficial.

## O veredito está perto de uma borda, e isso precisa ficar claro
O critério publicado pede que a regra simples **supere** o oficial. O sinal muda conforme o método de cálculo:

| Cálculo | Regra simples |
|---|---:|
| Script publicado, 400 partes: **é o que vale** | −0,32% |
| O mesmo, 2.000 partes | −0,06% |
| Conferência independente, contínuo | +0,05% |
| Com o limite real de 20 pools por rede | −1,42% |

Com o cálculo contínuo, a regra ao pé da letra daria **SEGUE**. Mantive o script publicado. **Na prática, tanto faz:** é empate. A faixa de 95% vai de **−6,6% a +6,3%**, e nenhum dos 10 mil sorteios chegou a 15%. Essa faixa não estava no plano e não decide o veredito.

## O que aprendemos
1. **O oficial empata com o votante médio:** a diferença foi de 0,6% a favor do Maxi. O mercado já distribui os votos de modo que olhar o passado recente não rende mais.
2. **O ganho existe, mas é surpresa.** Está em saber quais pools vão render nas próximas 48 horas. Precisaríamos capturar quase 30% do que uma previsão perfeita captura (15 de 52); a regra simples capturou zero.
3. **O teto não depende de poucos pools:** os 5 melhores somam 21% dele.
4. **O teto é um pouco generoso.** O contrato aceita 20 pools por rede e ele usou mais. Com o limite, cai para +50,4%. Também ignora gás, mensagens entre redes e a reação dos outros.

## Informativos
| Grupo | Contra o Maxi somado | Janelas válidas |
|---|---:|---:|
| Votante médio | −0,6% | 28 |
| sAERO Maxi | +0,5% | 28 |
| USDC Maxi | −0,2% | 28 |
| AERO Maxi | −40,7% | 1 |
| "Internal" | −27,1% | 7 |

As duas últimas linhas têm poucas janelas e não sustentam conclusão. O Maxi manteve em média 93% do poder de voto alocado nas três redes. Como comparo por voto **alocado**, o oficial aparece um pouco melhor do que o dono sentiu.

## Conferência
- **Renda:** US$ 14,0 milhões em oito semanas, refeitos dos contratos, contra o mesmo valor na DefiLlama: **99,96%**. Isso também completa a conferência que faltava na Etapa 1. Os preços têm a mesma origem; as quantias, não.
- **Código separado, com outro método de otimização:** teto de +52,7%, contra +52,1% do script; sem os 5 melhores, +55,9% contra +55,2%. Renda e tamanho dos nossos votos bateram.
- **Cobertura:** três redes com 95,7% da renda; 457 pools e 527 mil registros. 59 dos 332 tokens ficaram sem preço confiável e valeram zero.

## Execução
- **Consultas:** 2.247 de até 2.900, sem 403 nem 429. IP diferente do da OCI. v5b, v6 e gravador intocados.
- **Falha minha:** o primeiro pedido de preços passou do limite da API e voltou com erro 400. Dividi em pedidos menores, com teste, e retomei. Nenhuma regra mudou.
- **Dados brutos:** ficam só nesta máquina (`pools.jsonl`, 60 MB).

## Recomendação: encerrar a ideia, sem Etapa 3
O critério não manda PARAR, então a decisão é do fundador. Eu pararia, por três motivos:

1. **A distância é grande.** Falta sair de 0% para 15%. Procurar uma regra melhor em 28 janelas quase garante achar uma que só funciona no passado.
2. **O concorrente é grátis** e já entrega o resultado médio do mercado.
3. **A demanda já parecia o maior obstáculo:** precisaríamos atrair cerca de 26 milhões de sAERO, perto de 28% do que as opções Maxi têm hoje.

**O que me faria reabrir:** o Autopilot passar a cobrar taxa relevante, ou meses de histórico novo para testar uma regra fixada antes.
