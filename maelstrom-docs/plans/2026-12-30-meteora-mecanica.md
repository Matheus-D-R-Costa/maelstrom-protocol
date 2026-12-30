# LP só com SOL na Meteora: a mecânica explica o ganho? (D-046)

**Status:** **aprovado pelo fundador em 2026-12-30**, da cobertura ao relatório final, com zero consultas. **Concluído no mesmo dia: PARAR nas duas hipóteses**; ver o [relatório](../raw/processed/2026-12-30-meteora-mecanica-report.md). Dezembro, janeiro, v5b, v6 e gravador intocados.

**Script:** [`mechanics.py`](../../tools/meteora/mechanics.py), com [testes](../../tools/meteora/test_mechanics.py), publicado antes de qualquer retorno. Detalhes fixados nele:
- o hábito repetido conta só posições de novembro com formato reconhecido;
- uma cadeia iniciada em outubro que entra em novembro fica em outubro inteira;
- a reamostragem sorteia a carteira ou a moeda com tudo o que ela tem dentro e fora da candidata;
- se outubro não escolher ninguém numa hipótese, novembro não é calculado para ela;
- a pedido do fundador, uma linha informativa mostra o efeito de 0,002 SOL de rede por perna, por tamanho de cadeia.

**Pergunta:** o jeito de operar, conhecido **antes** da entrada, separa quem ganha de quem perde? Duas hipóteses:
1. **Formato:** Spot rende diferente de Bid-Ask?
2. **Situação na abertura:** entrar pela primeira vez, reabrir após subida ou reabrir após queda?

**Dados:** as 78.229 posições de outubro e novembro já salvas. Outubro propõe, novembro testa.

## Lista fechada da Meteora
Aprovada pelo fundador. Nada entra nela depois de ver resultado.

| Ordem | Mecânica | Situação |
|---|---|---|
| 1 | Formato e situação na abertura | este plano: **PARAR** |
| 2 | Proteção com short em perpétuo | [porta de tamanho](2026-12-30-meteora-short-porta-de-tamanho.md): **PARAR** |
| 3 | Taxa dinâmica | [taxa recente do pool](2026-12-30-meteora-taxa-dinamica.md): **PARAR** |
| Prova | Janeiro | confirma **uma única** regra |

Um PARAR encerra de vez a mecânica testada. Se a lista toda falhar, a Meteora é encerrada. **Os três itens deram PARAR em 2026-12-30: a Meteora está encerrada, e janeiro não será coletado.**

## A unidade certa: a cadeia
**Cadeia** é a sequência de posições da mesma carteira no mesmo pool em que cada uma abre até 5 minutos depois do fim da anterior, ou enquanto ela está aberta.

- **Capital usado:** o maior depósito simultâneo da cadeia. Seis pernas de 10 SOL seguidas usam 10 SOL, não 60.
- **Retorno da cadeia:** ganho somado de todas as pernas ÷ capital usado.
- **Período:** a cadeia pertence ao mês em que começou. As pernas depois de 30/11 não existem nos dados.
- **Informativo:** retorno por SOL e por dia, porque cadeias longas prendem o capital por mais tempo.

**Na Hipótese 2, a conta é por perna.** Uma mesma cadeia mistura primeira entrada e reaberturas, e a decisão do robô é tomada a cada abertura: vale a pena pôr o capital de novo?

## Primeiro diagnóstico: taxas na mesma moeda e no mesmo dia
Não muda veredito. Vencedoras e perdedoras são definidas por outubro, com ≥ 5 posições fechadas, e medidas em novembro.

- **Compara** taxas e perda de preço, juntando só posições da mesma moeda e do mesmo dia.
- **De dois jeitos:** por SOL depositado e **por SOL e por hora**. Ficar mais tempo rende mais taxa por depósito sem ser mais eficiente.
- **Com e sem** as 5 melhores vencedoras e as 5 piores perdedoras.

## Hipótese 1: formato
### Como o formato é reconhecido
A API não informa o formato, mas ele deixa marca. Quando o preço percorre uma fração `z` da faixa, Spot converte uma fração `z` do SOL em memecoin; Bid-Ask converte `z²`, porque põe mais SOL longe do preço. Se o preço atravessa tudo, o preço médio de compra revela o mesmo.

- **Expoente medido:** Spot perto de 1 (0,8 a 1,25), Bid-Ask perto de 2 (1,6 a 2,5), Curve abaixo de 0,7. O resto fica sem rótulo.
- **Faixa usada:** `z` de 20% a 85%, ou acima de 85% com o SOL todo convertido.
- **Conferido sem olhar retorno:** 11.261 posições permitem a medida, e os valores formam dois picos nítidos, em 1 e em 2.

**Não comparo as posições rotuladas entre si.** Só dá para ver o formato quando o preço cai, e isso escolheria justamente as piores. O rótulo vai para a **carteira**, pelo hábito de outubro, e o teste usa **todas** as cadeias dela em novembro.

**Regra do hábito:** ≥ 3 posições medidas, fechadas em outubro, com ≥ 60% no mesmo formato.

### Cobertura mínima
Medida antes de qualquer retorno:

| | Exigência | Hoje |
|---|---|---|
| Carteiras Spot com novembro | ≥ 30 | **39** |
| Carteiras Bid-Ask com novembro | ≥ 30 | **121** |
| Moedas em cada grupo | ≥ 50 | 224 e 321 |
| Depósitos de novembro cobertos pelos dois | ≥ 50% | **63%** |
| Hábito de outubro repetido em novembro | ≥ 80% | **90% e 91%** |

O script refaz a contagem por cadeia. **Se qualquer uma falhar, a Hipótese 1 é INCONCLUSIVA** e nenhum retorno dela é calculado. Curve tem uma só carteira e fica fora.

**Candidatas:** Spot e Bid-Ask, uma contra a outra.

## Hipótese 2: situação na abertura
| Situação | Definição | Posições em novembro | Depósitos |
|---|---|---|---|
| **Primeira entrada** | nenhuma posição da carteira no pool aberta ou fechada nos 5 minutos anteriores | 10.136 | 38% |
| **Após subida** | reabre em até 5 minutos, com topo > 1% acima do anterior | 9.809 | 40% |
| **Após queda** | idem, com topo > 1% abaixo | 2.699 | 10% |

- **Tudo é conhecido antes de entrar,** então um robô pode seguir.
- **Fora das candidatas:** reabrir na mesma faixa (8%) e abrir com outra posição ainda aberta (4%). Entram só na tabela informativa e no grupo de comparação.
- **Candidatas:** as três, cada uma contra todas as outras posições.

## Como o resultado é medido
- **Pesos e elegibilidade:** os da D-041.
- **Custos:** 0,005 SOL de rede por perna e 1% da memecoin que voltou.
- **Diluição, três colunas:** pior caso (9,1% das taxas), 3% e nenhuma.
- **Vantagem:** retorno da candidata menos o do grupo de comparação.
- **Vantagem pareada:** a mesma conta dentro da mesma moeda e do mesmo dia.
- **Intervalos de 95%:** por carteira e por moeda, 10 mil reamostragens cada. **Vale o pior.**
- **Sem extremos:** sem as 5 carteiras e, à parte, sem as 5 moedas que mais contribuem.
- **Nossa parte:** 10% dos depósitos, com régua de **340 SOL por mês**. Na Hipótese 2, dos depósitos da situação. Na Hipótese 1, do mercado inteiro, porque o robô pode usar o formato em qualquer pool; é uma projeção otimista. O giro considera as pernas, não o capital da cadeia.

## Regra
### Outubro propõe
Em cada hipótese, com diluição de 3%, a candidata precisa ter:
- ≥ 30 carteiras e ≥ 50 moedas;
- retorno e vantagem > 0;
- retorno > 0 sem as 5 melhores carteiras e sem as 5 melhores moedas;
- nossa parte ≥ 340 SOL por mês.

**Passa no máximo uma por hipótese,** a de maior limite inferior do intervalo. Se nenhuma servir, PARAR naquela hipótese.

### Novembro testa
| Ordem | Veredito | Condição |
|---|---|---|
| 1 | **INCONCLUSIVO** | cobertura ou amostra insuficiente |
| 2 | **PARAR** | com diluição de 3%: retorno ≤ 0, vantagem ≤ 0 ou nossa parte < 340 SOL |
| 3 | **PASSA** | no **pior caso**: os dois intervalos do retorno acima de zero; retorno > 0 sem as 5 carteiras e sem as 5 moedas; vantagem > 0 em ≥ 90% das reamostragens, dos dois jeitos; vantagem pareada > 0; nossa parte ≥ 340 SOL |
| 4 | **SINAL, FALTA MEDIR A DILUIÇÃO** | cumpre tudo isso com 3%, mas não no pior caso |
| 5 | **INCONCLUSIVO** | o resto |

**Por que existe o SINAL:** na D-045, "pool antigo" falhou só pela hipótese de pior caso, e a régua não previa isso. Agora está previsto antes. SINAL não autoriza robô nem janeiro: o passo seguinte seria medir a diluição real, com plano e autorização próprios.

**Nem PASSA autoriza robô ou capital.** Ele só leva a regra à disputa pela única vaga de janeiro.

## O que já foi visto
- **Novembro não é cego.** Já conhecemos o retorno geral, por tamanho, profundidade, taxa, idade do pool, volume e movimento de preço, e que as vencedoras de outubro continuam melhores.
- **Nunca calculado:** retorno por formato, por situação na abertura ou por cadeia.
- **Visto sem retorno:** a frequência desses comportamentos em vencedoras e perdedoras. Reabrir após subida é igualmente comum nas duas (cerca de 70% das reaberturas), o que **enfraquece** a Hipótese 2 como explicação da diferença entre elas. Ela ainda pode mostrar em qual situação o mercado paga.

## Chances e limites
- **A Hipótese 1 tem pouca força:** com 39 carteiras Spot, tirar as 5 melhores remove 13% do grupo. INCONCLUSIVO é bem possível.
- **Formato é da carteira.** Quem usa Spot pode diferir em tamanho, moeda ou saída. A vantagem pareada controla moeda e dia, não o resto. O relatório mostra tamanho e duração de cada grupo.
- **Cinco candidatas,** no máximo duas testadas em novembro. Alguma pode passar por acaso; por isso janeiro.
- **Ponto cego:** só vemos depósitos feitos apenas em SOL. Quem reabre depositando também memecoin some da cadeia.
- **O limite de 5 minutos** foi escolhido por contagem. 1 e 15 minutos são informativos.
- **Mede LPs reais,** não um robô nosso.

## Pontos para o fundador revisar
1. **Cobertura mínima** da Hipótese 1, na tabela acima.
2. **Veredito SINAL,** que separa falta de sinal de falta de medida da diluição.
3. **Hipótese 2 por perna,** e Hipótese 1 por cadeia.

## Execução, depois do ok
1. Script e testes com dados simulados, publicados antes de qualquer retorno.
2. O script confere a cobertura e só então calcula.
3. Outubro é calculado e a escolha é **gravada e publicada** antes de novembro.
4. Novembro, conferência por código separado, relatório e parada.
