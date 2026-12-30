# LP só com SOL na Meteora: o ganho se repete em dezembro? (D-043, confirmação)

**Status:** **aprovado pelo fundador em 2026-12-29**, da validação ao relatório final. O teto de tráfego subiu de 15 para 20 GB antes de qualquer consulta. **Validação do custo de rede:** a primeira parou em 5 de 6 checagens; a releitura de 10 blocos antigos, aprovada pelo fundador, passou. **Concluído em 2026-12-30: CONFIRMADO, não PASSAR**, com +0,39% líquido por SOL depositado; ver o [relatório](../raw/processed/2026-12-29-meteora-confirmacao-report.md). v5b, v6 e gravador intocados.

**Script:** [`confirm.py`](../../tools/meteora/confirm.py), com [testes](../../tools/meteora/test_confirm.py), publicado antes da primeira consulta.

**Pergunta:** os +0,15% líquidos por SOL depositado do [Passo 2B](../raw/processed/2026-12-29-meteora-custo-de-venda-report.md) se repetem em datas novas, com carteiras nunca lidas e com o custo de rede medido?

**Escopo:** só leitura pública, desta máquina, pelo RPC público da Solana e pela API da Meteora. Nada na OCI. Robô, conta, contrato e capital seguem não autorizados.

## Período: 01/12 a 21/12/2026 (UTC)
Sugestão do fundador, aceita. Esperar até 21/01 não traria ganho relevante.

- **Tempo para fechar:** a posição mais nova terá pelo menos 7 dias. Em outubro e novembro, 97% fecharam em 24 horas e 99,7% em 7 dias. As que seguirem abertas contam pelo valor do dia.
- **Natal fora da amostra:** nenhuma posição aberta a partir de 22/12 entra.
- **Nada de dezembro foi visto.**
- **Limite que não some:** são três semanas coladas em novembro, com o mesmo tipo de mercado. Confirma que não foi acaso daquela amostra, não que vale em qualquer mercado.

## Já visto antes da regra
- **Passo 2B:** +0,15% líquido (intervalo de 95%: +0,06% a +0,26%). Sem as 20 melhores carteiras, −0,03%.
- **Cenário de venda duro na amostra antiga:** 5% nas posições que voltaram com mais de metade do depósito em memecoin e 1% no resto dá **+0,07%, com intervalo que inclui zero** (−0,02% a +0,17%).
- **Recortes na amostra antiga:** ≥ 20 SOL, +0,24%; profundidade > 40%, +0,11%; taxa base ≥ 2%, +0,15%. Foram escolhidos **depois** de ver esses números, e dezembro é o primeiro teste limpo deles.
- **Repetição de carteiras:** em novembro, 19% das carteiras sorteadas já tinham aparecido em outubro. Espero algo parecido em dezembro.
- **Menos atividade:** as criações elegíveis caíram de 120 para 34 por mil blocos entre a primeira e a última semana de outubro e novembro.

## Amostra
- **15 mil blocos** sorteados de forma uniforme no período, com semente `20261229`. São mais que os 10 mil do Passo 2 por causa da queda de atividade. Na frequência do fim de novembro, dariam cerca de 500 sorteios elegíveis e 400 carteiras; pode vir menos.
- **Elegibilidade, sorteio, pesos e corte de 40 pools:** iguais aos do [Passo 2](2026-12-28-meteora-lp-realizado.md), trocando só as datas.
- **Carteira nova:** a que não está entre as 364 lidas antes.
- **Tamanho fixo.** Não amplio a amostra depois de ver o resultado.

**Chance de confirmar:** com cerca de 450 sorteios e dispersão parecida, se o ganho real for +0,15%, a chance de o intervalo ficar acima de zero é de cerca de 80%. Se for +0,10%, cai para perto de metade. **INCONCLUSIVO é um desfecho bem possível.**

## Custo de rede medido
Para **cada criação elegível sorteada**, a API da Meteora lista os eventos da posição com a assinatura de cada transação. A de abertura vem do próprio bloco; as outras são lidas no RPC.

| Parte | Como mede |
|---|---|
| **Taxa base e de prioridade** | taxa total cobrada na transação |
| **Gorjeta** | transferências para as contas oficiais de gorjeta da Jito |
| **Rent não recuperado** | contas do programa DLMM criadas na transação, menos a da própria posição |
| **Venda da memecoin** | mais uma transação, no custo médio das de saque, se voltou mais de 1% do depósito em memecoin |

- **Transação com várias posições:** o custo é dividido entre elas.
- **Por que só as sorteadas:** cada uma é uma escolha ao acaso entre as posições elegíveis da carteira. A média delas estima o custo com os mesmos pesos do resultado.
- **Piso:** se a média medida ficar abaixo de 0,005 SOL por posição, vale 0,005. A medição só pode endurecer a conta.
- **Não medido:** transações que falharam, contas criadas em transação separada, fechamento separado do saque, taxas de robôs de terceiros e gorjetas a outros serviços. O custo real pode ser maior.

## Regra do veredito
**Retorno líquido:** resultado em SOL, menos o custo de rede medido, menos 1% da memecoin que voltou, dividido pelos depósitos. Intervalo de 95% com 10 mil reamostragens de carteiras, incluindo o custo de rede de cada uma.

| Ordem | Veredito | Condição |
|---|---|---|
| 1 | **INCONCLUSIVO** | qualquer trava falhar |
| 2 | **PARAR** | retorno líquido ≤ 0 |
| 3 | **CONFIRMADO** | intervalo de 95% inteiro acima de zero **e** retorno líquido > 0 só nas carteiras novas |
| 4 | **INCONCLUSIVO** | o resto |

**CONFIRMADO não é PASSAR.** Não abre robô nem capital; devolve a decisão ao fundador. Nenhum recorte reverte um PARAR.

### Travas
1. **Amostra:** ≥ 200 carteiras, ≥ 100 moedas e ≥ 100 carteiras novas.
2. **Custo de rede:** medido por completo em ≥ 90% dos sorteios elegíveis. Os demais recebem a média.
3. **Preço da memecoin:** a mesma checagem do Passo 2B. Se limitar o preço mudar o veredito, a trava falha.

## Sensibilidade e diagnósticos, sem efeito no veredito
Todos já líquidos, com intervalo de 95% e fração em memecoin.

**Cenário duro de venda:** 5% nas posições que voltarem com mais de metade do depósito em memecoin e 1% no resto. Se o veredito for CONFIRMADO e esse intervalo incluir zero, o relatório dirá no título **"CONFIRMADO, sensível ao custo de venda"**.

| Recorte | Comparação |
|---|---|
| Depósito | ≥ 20 SOL × 1–5 SOL |
| Profundidade da faixa | > 40% × 15% a 40% |
| Taxa base do pool | ≥ 2% e ≥ 5% |
| Carteiras | novas × já lidas |

- **Concentração:** resultado sem as 20 carteiras que mais contribuem e a parte do ganho que vem delas. Tirar só as melhores sempre puxa para baixo; serve para comparar com os −0,03% do Passo 2B.
- **Custo de rede:** média, mediana e valor por faixa de depósito. Os recortes usam a média geral, porque nem toda posição tem custo medido.
- **"No azul":** só com ≥ 30 carteiras e intervalo inteiro acima de zero.
- **São oito recortes:** algum pode parecer bom por acaso.

## Limites de coleta
| Fonte | Teto | Ritmo |
|---|---|---|
| **RPC da Solana** | 18 mil consultas e 20 GB, com blocos e transações | 1 conexão, 1 consulta a cada 3 s |
| **Meteora** | 22 mil consultas | até 3 por segundo |

- **Tempo:** cerca de 12,5 horas de blocos, com as carteiras em paralelo, mais cerca de 2 horas de transações. Máximo de 20 horas somadas, com retomada.
- **HTTP 401, 403 ou 429:** tudo para e eu aviso. Nada é contornado, e não há veredito sem falar com o fundador.
- **Teto da Meteora:** se acabar, vale o que foi lido na ordem do sorteio, como no Passo 2.
- **Teto de tráfego:** se acabar, valem os blocos já lidos, que continuam sendo uma amostra ao acaso.
- **Durante a coleta,** acompanho só contagens.

## Execução
1. Fundador revisa este plano.
2. Com ok: script e testes publicados. A leitura do custo de rede é validada em até 20 transações de outubro ou novembro, sem dado de dezembro. **Se não funcionar, paro e aviso.**
3. Coleta, conferência por código separado, relatório e *push*.
