# Bloco 2 — pós-cascata de liquidações e manada de contas voláteis: protocolo kill-fast (Hyperliquid)

**Status:** **encerrado** em 2026-12-22 por [D-015](../DECISIONS.md): etapa A deu PARAR e a etapa B não será aberta. Histórico: plano em draft, escrito a pedido do fundador em 2026-12-22. Em 2026-12-22 o fundador **aprovou o plano e a execução da etapa A** desta máquina local; a etapa B continua sujeita a autorização própria, depois do relatório de A. **Resultado da etapa A (2026-12-22): PARAR** ([relatório](../raw/processed/2026-12-22-hyperliquid-bloco2-stage-a-report.md)); pela regra abaixo, a etapa B não é aberta. Continua dentro de D-009: somente leitura, R$ 0, sem capital, ordens nem bot. Não altera a v5b nem a v6, que seguem rodando na OCI até a leitura de 30 dias (D-012/D-013).

Hipóteses de origem: [Pós-Cascata de Liquidações e Anti-Copy](../wiki/pos-cascata-liquidacoes-hyperliquid.md) e [Sinal Contrário das Contas Voláteis](../wiki/sinal-contrario-volateis-hyperliquid.md).

## Pergunta
Depois de um movimento brusco de preço, a reversão nas horas seguintes paga os custos? E o mapa público de carteiras (manada de contas voláteis e concentração de `liquidationPx`) escolhe reversões **melhores** do que um gatilho que só olha o preço?

Se nem o gatilho de preço, nem o mesmo gatilho filtrado por *funding* extremo, mostrar reversão bruta acima dos custos, o mapa de carteiras teria que criar a vantagem do nada. Nesse caso o Bloco 2 para na etapa A, sem serviço e sem coleta contínua.

## Etapa A — offline e barata (resposta a (a))
Nada de serviço contínuo. Dados públicos de preço e *funding* e o cache local já baixado.

**A0. O que já está em disco (0 consultas).** O cache `portfolio-perp-pit.json.gz` só tem PnL e saldo, **não tem posições**, então não mede manada nem `liquidationPx`. Serve apenas para a versão fraca já prevista na wiki: o resultado mensal conjunto das contas voláteis antecipa o retorno do BTC no mês seguinte? A definição de "volátil" é fixada antes de olhar o resultado: elegível com ≥ 12 meses, reprovada na consistência da v5b, no terço de maior desvio mensal. Só serve como indício e não decide nada sozinha.

**A1. Estudo de eventos com velas de 1 h e *funding* (~110 consultas, desta máquina local).**
- **Coleta:** para os 10 perps de maior volume no dia da coleta, lista congelada no início:
  - `candleSnapshot` 1 h, 1 consulta por moeda. A API guarda só as últimas ~5.000 velas, cerca de 208 dias.
  - `fundingHistory` do mesmo período, ~10 páginas de 500 linhas por moeda.
- **Peso estimado:** ~1.000 nas velas mais ~4.500 no *funding*, cerca de 5.500 no total. Com teto de 600/min, são ~10 minutos.
- **Corrida piloto primeiro:** 1 moeda, para confirmar limites e peso, antes das outras 9.
- **Choque:** retorno de 1 h com |r| ≥ 3σ, sendo σ o desvio horário dos 30 dias anteriores, calculado só com dados passados.
  - Choques a menos de 6 h de um choque anterior na mesma moeda são ignorados, para não contar duas vezes o mesmo episódio.
- **Operação simulada:** contra o choque, entrando na abertura da vela seguinte. Saída principal em 24 h, secundária em 4 h. *Funding* pago ou recebido no período.
- **Custos (os mesmos da v5b/v6):**
  - base: ida e volta de 2 × (4,5 + 15) = 39 bps;
  - pessimista: 2 × (4,5 + 50) = 109 bps.
- **Baselines:**
  - **B0 (só preço):** reverte todos os choques.
  - **B1 (manada pública):** reverte só os choques em que o *funding* das 8 h anteriores estava no decil extremo dos 30 dias anteriores, do lado que acabou de perder. É o indicador público e barato de manada.
- **Diagnósticos extras (decisão do fundador, 2026-12-22; só descritivos, não mudam o critério):** horizonte de 1 h além de 4 h e 24 h, e resultado separado entre choques de queda (liquidação de comprados) e de alta (*short squeeze*).
- **Estatística:**
  - média líquida por evento;
  - IC 95% por *bootstrap* em blocos por dia, porque choques de moedas diferentes no mesmo dia são correlacionados;
  - resultado separado por metade do período e por moeda.

**Critério pré-registrado da etapa A**
- **PASSAR para a etapa B:** B0 ou B1 com, ao mesmo tempo:
  - ≥ 30 eventos;
  - média líquida positiva no custo base, com o limite inferior do IC 95% acima de −10 bps;
  - média positiva nas duas metades do período;
  - média bruta acima dos 109 bps do cenário pessimista em pelo menos um dos dois horizontes.
- **PARAR o Bloco 2:** B0 e B1 com média líquida ≤ 0 no custo base, ou eventos demais concentrados num único dia ou numa única moeda (> 40% do resultado). Registrar como "sem reversão pública que pague custos" e não abrir a etapa B.
- **INCONCLUSIVO:** qualquer outro caso, por exemplo menos de 30 eventos ou sinal positivo numa só metade. O fundador decide; não se ajusta limiar.

## Etapa B — observação ao vivo do mapa (resposta a (b)); só se a etapa A passar
O histórico público não guarda posições nem `liquidationPx` de terceiros, então o valor do mapa só pode ser medido daqui para frente.

- **Amostra congelada antes de começar (decisão do fundador, 2026-12-22):** até **150 contas voláteis** (definição de A0) mais **150 de controle** sorteadas entre as demais contas do universo, **300 no total**, todas ainda vivas no congelamento (saldo efetivo perp + stablecoins ≥ US$ 10 mil, como na v6), com semente fixa.
- **Leitura:**
  - `clearinghouseState` de cada conta a cada 5 min, espalhado ao longo dos 5 min: ~1 consulta por segundo, peso 2;
  - `allMids` a cada minuto;
  - `metaAndAssetCtxs` a cada 5 min (*funding* e *open interest*).
  - Nada é operado; só se grava a foto.
- **Sinais calculados de cada foto:**
  - **manada:** nocional líquido das voláteis por moeda ÷ saldo conjunto delas, e o número de contas do mesmo lado;
  - **mapa de liquidação:** nocional das voláteis com `liquidationPx` a até 2% do preço atual;
  - **cascata:** choque de preço da etapa A junto com queda ≥ 30% do nocional bruto das voláteis naquela moeda entre duas fotos.
- **Duração:** 21 dias, com leitura intermediária no dia 7, só para checar a operação, sem decidir nada.
- **Peso na API:**
  - ~300 contas × 2 ÷ 5 min ≈ 120/min, mais `allMids` (2/min) e `metaAndAssetCtxs` (~4/min): cerca de **130/min**.
  - Teto do cliente: 300, ou seja, ~180 efetivos depois da reserva de 120 do `ProbeClient`.
  - Pior caso na OCI, somando os tetos efetivos: v5b 220 + v6 300 + Bloco 2 180 = **700/min**, com 500 de folga até 1.200.
  - Para no primeiro HTTP 429, como a v5b e a v6.
  - **Onde roda (decisão do fundador, 2026-12-22):** na OCI, para garantir 21 dias seguidos sem depender da máquina local, se a etapa B for autorizada.

**Critério pré-registrado da etapa B (resposta a (c))**
- A comparação é feita nos mesmos choques da janela ao vivo, com os mesmos custos e saídas da etapa A. Grupos:
  - **M (mapa):** choques com manada extrema (|líquido| ≥ 50% do bruto e ≥ 20 contas do mesmo lado) ou com cascata confirmada;
  - **B0:** todos os choques;
  - **B1:** os choques com *funding* extremo;
  - **controle:** o mesmo filtro M aplicado ao grupo sorteado comum.
- **PASSAR:** só significa ter motivo para um shadow mais longo, não capital. Exige, ao mesmo tempo:
  - M com ≥ 15 eventos em 21 dias;
  - média líquida de M positiva no custo base;
  - M acima de B0 e de B1 em ≥ 30 bps por evento;
  - M acima do controle.
- **PARAR:**
  - menos de 10 eventos de M em 21 dias (raro demais para virar um bloco); ou
  - M sem vantagem sobre B0 ou B1 (o mapa não agrega nada além do preço e do *funding*); ou
  - média líquida de M ≤ 0.
- **INCONCLUSIVO:** os demais casos; decisão na ocasião, sem estender a janela automaticamente (mesmo espírito de D-013).

## Riscos e limites declarados
- **Faca caindo:** choques causados por notícia real não revertem. O estudo mede a média, que inclui esses casos, sem filtrá-los depois.
- **Concorrência:** HLP e robôs de reversão já disputam o repique. Os custos pessimistas cobrem parte disso, não o atraso de execução.
- **Pouco poder estatístico:** 208 dias de velas e 21 dias ao vivo dão poucas dezenas de eventos. Este é um teste para descartar rápido, não para provar.
- **Velas de 1 h escondem o caminho dentro da hora:** stop e preço de liquidação intra-hora não são simulados na etapa A.
- **Definição de "volátil":** é fixada aqui, antes de qualquer dado, para não virar ajuste ao passado.

## Próximos passos (cada um exige autorização)
1. Etapa A0 (0 consultas) e A1 (~110 consultas desta máquina local, com piloto de 1 moeda antes), com script e testes, e relatório com veredito PASSAR, PARAR ou INCONCLUSIVO.
2. Se A passar: congelar a amostra da etapa B e decidir onde roda (OCI com teto 300 ou máquina local).
3. Etapa B por 21 dias e leitura final pelo critério acima.
