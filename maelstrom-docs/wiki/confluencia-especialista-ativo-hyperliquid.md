---
titulo: "Confluência de Alta Convicção e Especialista por Ativo — Hyperliquid"
tipo: wiki
status: draft
atualizado: 2027-01-02
decisoes: [D-057]
supersede: []
---

# Confluência de Alta Convicção e Especialista por Ativo — Hyperliquid

Hipótese: em vez de diluir a carteira copiando dezenas de traders em tempo integral, permanecer em caixa na maior parte do tempo e operar apenas quando ocorre confluência rara de alta convicção entre contas independentes, filtrando cada trader apenas para os ativos em que ele tem histórico positivo.

**Hipótese sugerida pelo assistente e registrada a pedido do fundador em 2026-12-22. Não testada, não é estratégia aprovada e não autoriza coleta, bot ou capital.** Continua dentro de D-009 e não altera a v5b nem a v6.

## Relação com a v6 e com o Sinal Agregado
Esta hipótese é um refinamento seletivo de [Sinal Agregado de Contas Consistentes](sinal-agregado-hyperliquid.md). O [plano da v6](../plans/2026-12-21-hyperliquid-v6-indice-amplo.md) propõe uma soma ponderada contínua de posições com banda de rebalanceamento; a hipótese desta página propõe entradas discretas, sem comprovação de vantagem.

## As quatro peças da ideia
1. **Confluência de contas não correlacionadas:** exigir que um número mínimo de contas filtradas (`perpAllTime` relevante e copiáveis), sem histórico habitual de operar juntas, abra posição na mesma moeda e direção dentro de uma janela curta.
2. **"Pele em jogo" (tamanho relativo ao saldo):** contar apenas entradas em que o trader alocou fração relevante do próprio `accountValue` perp, descartando ordens exploratórias pequenas.
3. **Filtro de especialista por ativo:** usar o histórico por moeda (`coin` nos fills) para que o voto de cada trader conte apenas nos ativos em que ele demonstra desempenho positivo (por exemplo, aceitar o sinal de um especialista em `HYPE` ou `BTC`, ignorando quando opera altcoins fora da sua especialidade).
4. **Filtro contrário opcional (proteção contra manada):** cruzar com [Sinal Contrário das Contas Voláteis](sinal-contrario-volateis-hyperliquid.md) para priorizar confluências em que contas alavancadas/voláteis estejam posicionadas do lado oposto, evitando entrar quando todos estão amontoados no mesmo lado.

## Limites e por que tende a perder para liquidações ou migração
- **Falsa independência:** em agosto/2026, dezenas de contas consistentes estavam vendidas ao mesmo tempo e perderam juntas (−21% na mediana mensal) quando o BTC subiu 25% ([relatório do Gate v5b](../raw/processed/2026-12-21-hyperliquid-gate-v5b-report.md)). Confluência aparente pode ser apenas reação simultânea ao mesmo gráfico ou notícia.
- **Entrada atrasada e *crowding*:** painéis públicos já monitoram grandes carteiras do leaderboard; esperar vários traders entrarem significa pagar preço pior após o movimento inicial.
- **Depende de seleção persistente:** se o filtro histórico tiver poder preditivo fraco ([Sorte e Ruído](sorte-ruido-selecao-hyperliquid.md)), combinar contas com sinal fraco continua gerando sinal fraco.
- **Baixa frequência de eventos:** por disparar apenas em convergências raras, gera poucas operações por mês e exige janelas longas para validação estatística.

## Diagnóstico exploratório temporário nos dados do gravador D-040 (2027-01-01)

**Aviso metodológico:** diagnóstico **estritamente temporário e exploratório**, executado em **`2027-01-01`** a pedido do fundador sobre os primeiros **`4,34` dias** do gravador [D-040](../plans/2026-12-28-v6-gravador.md). Não comprova vantagem, não aprova estratégia e contamina esta fatia inicial de `4,34` dias como recorte exploratório; `v5b`, `v6`, o gravador `D-040` e a leitura oficial de `19–21/01` permanecem intocados.

### Escopo e premissas da medição
- **Data do experimento:** `2027-01-01` (análise 100% offline sobre cópia local só leitura dos `5` arquivos `rec-2026-12-28.jsonl.gz` a `rec-2027-01-01.jsonl.gz`, `28 MB` compactados, `0` chamadas de API e sem alterar a OCI).
- **Janela exata:** `2026-12-28 12:25 UTC` → `2027-01-01 20:35 UTC` (**`4,34` dias**), `1.251` fotos válidas de 5 em 5 minutos (`0` paradas, `0` falhas de preço), `66/66` modos de conta identificados (`62/66` em `unifiedAccount`/`portfolioMargin`, usando saldo corrigido `D-040` sem dupla contagem).
- **Custos simulados:** capital inicial de US$ 10.000, custo base de `19,5 bps` por perna (`39 bps` ida e volta) e *funding* real horário.
- **Mercado (*buy & hold*) na mesma janela de `4,34` dias:** `BTC +1,56%`, `ETH +4,98%`, `SOL +3,34%`, `HYPE +6,42%`, `ZEC +31,67%`, `PUMP +21,78%`, `VVV +18,03%`, `ENA +7,45%`.
- **Referência `v6` oficial na mesma janela de `4,34` dias** *(e acumulado de 10 dias desde `2026-12-22 16:31 UTC`)*:
  - `A|base`: **`−1,05%`** nos `4,34` d *(10 d: `−2,22%`, US$ 9.778, MaxDD `2,39%`)*;
  - `B|base`: **`−2,03%`** nos `4,34` d *(10 d: `−4,11%`, US$ 9.589, MaxDD `4,50%`)*;
  - `C|base` (Controle): **`+0,91%`** nos `4,34` d *(10 d: `+1,19%`, US$ 10.119, MaxDD `0,76%`)*.

### Bloco A — Consenso / confluência contínua (voto `1×` igual por conta com `|fração| ≥ 5%`, `5%` por trader líquido, teto `20%`/moeda)

| Variante (rebalanceamento 1 h, exceto onde indicado) | Retorno (4,34 d) | MaxDD | Custo / Funding (US$) | PnL líquido por moeda (US$ sobre US$ 10k) |
|---|---:|---:|---:|---|
| *Referência: `v6 A\|base` oficial (mesmos 4,34 d)* | **`−1,05%`** | — | — | Carregou `SHORT ZEC` durante `+31,67%` |
| **Índice (33): `≥ 3` concordam e `\|L−S\| ≥ 2`** | **`+1,03%`** | `2,14%` | `31,73` / `+2,24` | `HYPE +139,3`, `BTC −23,5`, `ETH −10,5` |
| **Índice (33): `≥ 3` concordam e `\|L−S\| ≥ 3`** | **`+0,55%`** | `1,92%` | `35,67` / `+1,64` | `HYPE +112,7`, `BTC −45,7`, `ETH −10,5` |
| **Índice (33): `≥ 3` concordam e `\|L−S\| ≥ 2` (rebal 5 min)** | **`+0,71%`** | `2,19%` | `39,33` / `+2,18` | `HYPE +115,5`, `BTC −36,6`, `ETH −5,4` |
| **Todas (66): `≥ 4` concordam e `\|L−S\| ≥ 3`** | **`+2,24%`** | `2,55%` | `84,37` / `+4,24` | `HYPE +140,1`, `ZEC +60,2`, `ETH +51,0`, `BTC −23,3` |
| **Todas (66): `≥ 5` concordam e `\|L−S\| ≥ 4`** | **`+2,27%`** | `1,23%` | `83,76` / `+3,30` | `HYPE +236,7`, `ETH +62,7`, `ZEC +19,8`, `BTC −89,0` |
| **Todas (66): `≥ 6` concordam e `\|L−S\| ≥ 5`** | **`+0,18%`** | `1,20%` | `74,58` / `+1,24` | `HYPE +156,1`, `ZEC +27,8`, `BTC −165,1` |

### Bloco B — Confluência discreta de novas aberturas (`0 → ≠ 0`, `|fração| ≥ 10%`, `66` contas, atraso `+5 min`)
Sobre `52` aberturas individuais registradas nos `4,34` dias (regra discutida na §3.2 do [parecer V7](../raw/processed/2026-12-31-v7-copy-e-novos-vetores-defi.md)):
- **`≥ 3` contas em `15 min` (regra literal):** **`0` eventos**.
- **`≥ 3` contas em `1 h`:** **`1` evento** (`LONG HYPE`: `+0,33%` líquido em 4 h; `+0,53%` em 24 h).
- **`≥ 3` contas em `3 h`:** **`4` eventos** (média bruta `+0,81%` / líquida **`+0,42%`** em 4 h, `3/4` ganhos; líquida **`−0,11%`** em 24 h, `2/4` ganhos).
- **`≥ 2` contas em `15 min` / `1 h`:** negativo em 4 h (`−1,64%` [`0/2` ganhos] e `−0,11%` [`3/6` ganhos]); líquido em 24 h `+0,40%` e `+0,26%`.

### Bloco C — Rotação pareada `V7-R` dentro da mesma carteira (`X → Y`, corte `≥ 50%` em `X`, abertura de `Y` do zero, mesma direção, `≥ US$ 25 mil`, razão `0,8–1,25`, persistente no slot seguinte)
Regra proposta na §4.1–4.2 do [parecer V7](../raw/processed/2026-12-31-v7-copy-e-novos-vetores-defi.md) (e posteriormente revista em [tréplica V7-R](../raw/processed/2026-12-31-debate-v7r-sharpe-e-derive.md)):
- **Em `BTC, ETH, SOL, HYPE` (regra original):** **`0` trocas brutas / `0` confirmadas** (projeção `0/mês`, contra piso de `40/mês`).
- **Em todos os perps nativos:** **`1` troca confirmada** (`0x26a23598`: `SHORT NEAR → SHORT XRP`, US$ 134.843; líquido `−2,32%` em 4 h e `+4,28%` em 24 h; projeção `6,9/mês`).

### Leitura crítica (por que o positivo do Bloco A não prova vantagem)
1. **Efeito real útil observado:** o filtro de consenso impediu que uma conta isolada sequestrasse a carteira — principalmente ao bloquear o `SHORT ZEC` solitário que levou `+31,67%` contra a `v6` oficial.
2. **Viés de regime e concentração em um ativo:** quase todo o lucro do Bloco A veio de ficar comprado em `HYPE` (`+6,42%`) — e `ETH`/`ZEC` nas 66 contas — numa janela de 4 dias em que todo o mercado subiu. Em `BTC`, **todas as variantes perderam dinheiro (`−US$ 23` a `−US$ 165`)**. Sem atravessar uma janela de queda, não há como separar sinal de exposição direcional (*beta*) nem descartar a falsa independência apontada acima.
3. **Baixa frequência confirmada nas regras discretas:** tanto a confluência de aberturas em `15 min` quanto a `V7-R` original tiveram **`0` eventos** em `4,34` dias. Qualquer avaliação séria de `V7` sobre o gravador `D-040` continua dependendo da amostra completa de `19–21/01` e de plano pré-registrado sob [D-057](../DECISIONS.md).

## Hipóteses de melhoria para a V7 por consenso — pauta de debate técnico (2027-01-01)

**Hipóteses em `draft` registradas a pedido do fundador para debate com o desenvolvedor em segunda-feira (`2027-01-04`) e eventual pré-registro somente após a leitura oficial de `19–21/01` ([D-057](../DECISIONS.md)). Não alteram `v5b`, `v6` nem o gravador `D-040`, e não constituem aprovação de código ou estratégia.**

### Fundamento racional e limite central
- **Por que a estrutura corrige falhas da `v5b` e da `v6`:** (a) voto `1×` igual elimina o sequestro por 1–2 contas hiper-alavancadas (`6×–20×`) documentado em [Teto Estrutural da v6](teto-estrutural-copy-perps-hyperliquid.md); (b) o quórum mínimo (`≥ 3–5` contas com saldo líquido `|L−S|`) descarta ruído privado/idiossincrático (tédio, *tilt*, *hedge* externo, aposta solitária como `SHORT ZEC`); e (c) o rebalanceamento espaçado (`1 h+`) derruba custos de execução frente ao ciclo de `5 min`.
- **O limite que não pode ser ignorado:** o ganho estatístico de combinar votos (Teorema do Júri de Condorcet) **depende de independência entre os votantes**. Se 5 traders apenas reagem ao mesmo gráfico ou narrativa, o consenso vira uma única aposta de *momentum*/beta contada 5 vezes — vulnerável a viradas sincronizadas como agosto/2026 (`−21%` na mediana mensal no [Gate v5b](../raw/processed/2026-12-21-hyperliquid-gate-v5b-report.md)). Além disso, escolher `K = 5` apenas olhando `4,34` dias seria *overfitting*; qualquer regra futura precisa mostrar estabilidade em toda uma faixa (`K = 3, 4, 5`).

### Cinco melhorias candidatas e seus *trade-offs*

| # | Melhoria candidata (hipótese) | O que ataca | Consequência / risco se falhar |
|---|---|---|---|
| **M1** | **Consenso Relativo (*Long/Short* entre moedas ou *hedge* parcial de beta)** | Comprar as moedas de maior consenso líquido comprador (ex.: `HYPE`) e vender as de menor consenso / consenso vendedor (ou cobrir o beta líquido em `BTC`, onde o consenso perdeu em todas as variantes). Reduz exposição a quedas gerais de `−15%` do mercado. | Se a habilidade real das contas for *market timing* direcional (e não seleção relativa $\alpha_{\text{rel}}$), neutralizar o beta apaga o retorno e adiciona custo de execução e *funding* da perna de *hedge* (testável via `T2` em `21/01`). |
| **M2** | **Desconto por independência real (anti-clones / anti-manada)** | Medir correlação histórica de variação de posição entre contas (alinhado à §3.2 do [parecer V7](../raw/processed/2026-12-31-v7-copy-e-novos-vetores-defi.md)): contas altamente correlacionadas ou ligadas a um mesmo operador passam a contar como **1 único voto** no quórum. | Reduz o número efetivo de votantes independentes, podendo diminuir a frequência de sinais úteis se o limiar for rígido demais; exige janela mínima limpa para estimar correlação sem ruído. |
| **M3** | **Separar "voto fresco" de "posição velha herdada"** | Na `v6`, parte relevante das perdas veio de copiar posições abertas semanas antes (já com grande lucro acumulado para o trader). Exigir que parte do quórum tenha aberto ou ampliado posição em janela recente (`24–72 h`, compatível com a carteira persistente sugerida na [tréplica V7-R](../raw/processed/2026-12-31-debate-v7r-sharpe-e-derive.md)) sem cair no extremo de `15 min` (`0` eventos). | Pode deixar de capturar tendências longas em que os traders montam posição cedo e apenas carregam por semanas sem mexer. |
| **M4** | **Freio de *crowding* extremo (proteção contra agosto/2026)** | Cruzar o consenso das contas consistentes com o [Sinal Contrário das Contas Voláteis](sinal-contrario-volateis-hyperliquid.md) ou com *funding* extremo: quando o posicionamento alavancado de mercado está saturado no mesmo lado da V7, reduzir o tamanho alvo (ex.: corte de `50%`) para amortecer *squeezes*. | Em ralis parabólicos prolongados, o *funding* fica caro e os alavancados permanecem certos por dias/semanas; cortar tamanho cedo pode podar parte dos maiores ganhos. |
| **M5** | **Execução espaçada + banda larga + `ALO` apenas em rebalanceamentos** | Manter rebalanceamento espaçado (`1 h` ou `4 h`) com banda de inércia ampla (reduzindo o giro da `v6`) e restringir ordens passivas (`ALO`) a ajustes de *hedge* e rebalanceamentos não-urgentes, evitando *maker* passivo em rompimentos direcionais por seleção adversa ([Teto Estrutural da v6](teto-estrutural-copy-perps-hyperliquid.md)). | Maior *tracking error* em reversões rápidas entre ciclos; exige gatilho de risco separado se houver posição alavancada/descoberta. |

### Testes destrutivos obrigatórios na leitura de `21/01` (antes de qualquer aprovação)
Para evitar ilusão de regime ou *overfitting* nos `4,34` dias já olhados, qualquer eventual avaliação pós-`21/01` sobre os dados completos do gravador `D-040` (excluindo ou separando a fatia exploratória inicial de `28/12–01/01`) deve exigir que a regra de consenso:
1. **Bata o consenso das contas do Controle** (se o consenso de contas aleatórias empatar ou vencer, o filtro de seleção de traders não agregou valor);
2. **Bata uma regra simples só de preço (*momentum* `24–72 h`)** na mesma janela e com os mesmos custos (se seguir preço fizer igual ou melhor, o consenso de carteiras é apenas um detector caro e atrasado de tendência);
3. **Mostre estabilidade na faixa inteira de quórum** (ex.: `K = 3, 4, 5`) atravessando dias de alta e dias de queda, sem depender de um único ativo (`HYPE`) ou de um limiar escolhido olhando o resultado.

## Diagnóstico exploratório dos pilares V8, *win rate* ao vivo e correlação (2027-01-01)

**Diagnóstico exploratório estritamente temporário** executado em `2027-01-01` (`0` chamadas de API, sobre a cópia local dos mesmos `4,34` dias / `1.251` fotos do gravador [D-040](../plans/2026-12-28-v6-gravador.md)) para testar o que era mensurável dos 4 pilares da hipótese arquitetural `V8` ([Motor Consolidado Multi-Bloco](motor-consolidado-multibloco-hyperliquid.md)) e verificar *win rate* e independência real das `66` contas da `v6`.

### Escopo: o que pôde vs. não pôde ser testado agora
- **Testável nos `4,34` dias:** diagnóstico de independência/clones (`M2`), Pilar 2 (consenso *Long/Short*, *hedge* de beta em `BTC`, *Behavioral Freeze* em *tilt* e freio de *funding*), Pilar 3 (rebalanceamento `4 h / 6 h`, banda `25%` e sensibilidade de custo *maker*) e benchmark bobo *Momentum 24h*.
- **Não testável nos `4,34` dias nem em histórico 2025–2026:** Pilar 1 completo (seleção por *markout* residual de 90 dias e geometria histórica — a API `portfolio` guarda apenas saldo/PnL diário, nunca posições abertas passadas; `userFills` limita aos 10.000 fills mais recentes) e Pilar 4 (empilhamento com Derive `D-058` / HIP-3 `D-050`, que dependem de seus próprios gates).

### Auditoria ao vivo das 66 contas: *win rate*, assimetria e falsa independência
- **Regra de seleção da `v6`:** não selecionou por *win rate*; filtrou `perpAllTime ≥ US$ 50 mil` + copiabilidade (*swing*) e sorteou `33` Índice + `33` Controle (`33/33` com `≥ US$ 50k` em ambos). Na [análise point-in-time](../raw/processed/2026-12-21-hyperliquid-gate-v5b-report.md) (fora da amostra em 3 cortes de 2026), a fração de contas elegíveis positivas em 90 dias foi `38,6%`, `47,3%` e `38,1%`, e na Camada 1 (`≥ US$ 50k`) as medianas futuras foram `−0,66%`, `+5,78%` e `−1,80%`, com `12,3%–13,8%` de quebras por trimestre.
- ***Win rate* ao vivo nos `4,34` dias (`127` episódios `≥ US$ 1.000`):** **`56,7%`** (`72/127`; fechados `38/68 = 55,9%`). Índice: `40/66` (`60,6%`, média `+1,12%`/pos); Controle: `32/61` (`52,5%`, média `+1,59%`/pos). Em **`BTC`**, exatamente **`50,0%`** (`8/16`). Por trader inteiro na janela: `14/25` (`56,0%`) positivos no Índice vs. `13/22` (`59,1%`) no Controle.
- **Exemplo de *win rate* alto com prejuízo:** entre os 10 maiores *win rates* ao vivo (`≥ 3` posições, de `66,7%` a `100%`), `0x3ea004bb` (`69,2%` de meses positivos históricos na `v5b`) acertou `2/3` (`66,7%`) mas fechou negativo (`−0,93%`/pos), ilustrando que perps têm payoff assimétrico (não são aposta binária simétrica).
- **Correlação / manada medida ao vivo:** a maioria das contas ativas ficou na mesma direção em **`84,8%`** das horas em `ETH` (`70,0%` de concordância entre pares), **`69,5%`** em `BTC` (`52,5%` entre pares) e **`68,5%`** em `HYPE` (`55,4%` entre pares).
- **Cluster anti-clones (`M2`, cosseno `≥ 0,5` nos vetores horários):** as `66` contas colapsaram em **`43` clusters independentes** (`5` grupos fundidos, `38` pares `≥ 0,5`), com **um único bloco de `16` contas andando juntas em `HYPE`**.

### Ablação pilar por pilar da `V8` nos `4,34` dias (`US$ 10.000`, custo base `39 bps` RT + *funding* real)

| Variante (mesmos `4,34` dias do `D-040`) | Retorno | MaxDD | Custo (US$) | Giro | Principais moedas (US$) / observação |
|---|---:|---:|---:|---:|---|
| *Benchmark bobo: Momentum 24h (`BTC/ETH/SOL/HYPE`, `4 h`, `19,5 bps`)* | **`−0,17%`** | `3,22%` | `124,6` | — | Perdeu para o consenso e girou caro |
| **V7 Base** (`66` contas, `≥ 5`, `\|L−S\| ≥ 4`, `1 h`, banda `10%`) | **`+2,30%`** | `1,22%` | `83,8` | `4,30×` | `HYPE +237`, `ETH +63`, `ZEC +20`, `BTC −89` |
| **V7 Índice isolado** (`33` contas, `≥ 3`, `\|L−S\| ≥ 2`, `1 h`) | **`+1,05%`** | `2,14%` | `31,7` | `1,63×` | `HYPE +139`, `BTC −24`, `ETH −11` |
| **V7 Controle isolado** (`33` contas, `≥ 3`, `\|L−S\| ≥ 2`, `1 h`) | **`+0,62%`** | `1,86%` | `61,0` | `3,13×` | `ZEC +112`, `HYPE +35`, `ETH +18`, `BTC −103` |
| **+ Pilar 1 (`M2` anti-clones, `66` contas → `43` clusters, `≥ 4`, `\|L−S\| ≥ 3`)** | **`−0,41%`** | `1,15%` | `22,5` | `1,15×` | `BTC −38`, `ZEC −3` (bloco de `16` contas em `HYPE` virou `1` voto) |
| **+ Pilar 2a (*Hedge* de Beta só em `BTC`, `66` contas `≥ 5`, `1 h`)** | **`+0,41%`** | **`1,14%`** | `87,1` | `4,47×` | `HYPE +215`, `ETH +55`, `ZEC +15`, `BTC −244` |
| **+ Pilar 2a (*Long/Short* Relativo puro, `66` contas, `1 h`)** | **`−9,43%`** | `9,67%` | `262,6` | `13,47×` | `ZEC −867`, `BTC −340`, `HYPE +337` (vendeu `ZEC` no *squeeze* `+31,7%`) |
| **+ Pilar 2b (*Behavioral Freeze* em *tilt*, `uPnL < −US$ 500`)** | **`+3,30%`** | `3,16%` | `71,6` | `3,67×` | `HYPE +211`, `ZEC +180`, `ETH +27`, `BTC −88` (`38` bloqueios) |
| **+ Pilar 2c (Freio *funding* `> 25% a.a.`)** | **`+2,30%`** | `1,22%` | `83,8` | `4,30×` | `0` disparos (semana sem *funding* extremo) |
| **+ Pilar 3a (Rebal `4 h` + banda `25%`, `19,5 bps` taker)** | **`+2,76%`** | **`0,96%`** | `59,6` | `3,06×` | `HYPE +214`, `ETH +53`, `ZEC +30`, `BTC −21` |
| **+ Pilar 3b (Rebal `6 h` + banda `25%`, `19,5 bps` taker)** | **`+3,68%`** | `1,22%` | `59,8` | `3,07×` | `HYPE +218`, `ZEC +133`, `ETH +50`, `BTC −32` |
| **+ Pilar 3c (Rebal `4 h` + banda `25%` + sensib. *maker* `5 bps`)** | **`+3,21%`** | **`0,96%`** | **`15,3`** | `3,06×` | `HYPE +227`, `ETH +65`, `ZEC +36`, `BTC −6` *(teto otimista sem `l2Book`)* |
| **Combo V8 c/ *Hedge* Beta (`M2` + *Freeze* + *Hedge* `BTC` + `4 h`)** | **`+0,68%`** | **`0,54%`** | `23,5` | `1,20×` | `ZEC +40`, `BTC +28` (menor DD de todas) |
| **Combo V8 *L/S* Relativo (`M2` + *Freeze* + *L/S* + `4 h`)** | **`−2,63%`** | `3,09%` | `111,9` | `5,74×` | `HYPE −372`, `ZEC +174`, `BTC −75` |
| **Combo V8 Direcional (`M2` + *Freeze* + `4 h`, `19,5 bps`)** | **`+0,40%`** | `0,99%` | `11,8` | `0,61×` | `ZEC +40` (`38` bloqueios) |

### Três conclusões práticas para o debate de segunda-feira (`2027-01-04`)
1. **Não fazer *Long/Short* vendendo altcoin pequena (`−9,43%`):** vender moedas menos consensuais expõe a *short squeezes* violentos (`ZEC +31,7%`). Se houver proteção contra queda geral do mercado, o *hedge* de beta deve usar apenas ativos líquidos (`BTC`/`ETH`), onde o `MaxDD` caiu para `0,54%–1,14%` (e a volatilidade anualizada caiu de `23%–30%` para `8,8%–9,6%`).
2. **Os dois ganhos mecânicos mais limpos foram Pilar 3 (`4 h–6 h` + banda `25%`) e Pilar 2b (*Behavioral Freeze*):** espaçar o rebalanceamento cortou `~29%` do custo e baixou o `MaxDD` para `0,96%` mesmo no cenário *taker*; o *Behavioral Freeze* disparou `38` vezes, calou adições em prejuízo no `SHORT ZEC` e levou o retorno a `+3,30%` (ainda exigindo verificação de `MaxDD` em janela longa).
3. **Alerta de *crowding* em `M2` (`16` contas num único bloco):** o agrupamento por correlação dentro da própria janela de `4,34` dias derrubou o resultado (`−0,41%`) porque condensou as `16` contas compradas em `HYPE` num único voto. Em teste limpo pós-`21/01`, a matriz de correlação precisa ser estimada **antes** da janela de avaliação para distinguir independência real de manada.

### Variantes candidatas consolidadas para pré-registro pós-`21/01`
- **`V8 Recomendada` (equilíbrio retorno × proteção — revista em `2027-01-02` sem *Behavioral Freeze*):** quórum nas `66` contas com rebalanceamento `4 h–6 h` + banda `25%` (`Pilar 3`) + ***hedge* parcial de `50%` do beta líquido em `BTC`** (comparado em `21/01` contra `0%` *hedge*, nunca vendendo altcoin pequena) + `ALO` apenas nos ajustes não-urgentes, deixando `M2` anti-clones para estimação prévia fora da janela. *(Originalmente incluía *Behavioral Freeze* em `01/01`, retirado do desenho principal após falhar na reversão de `02/01` abaixo.)*
- **`V8 Defensiva` (`#6 Combo`, segurança máxima):** adiciona `M2` anti-clones + freio de *funding* + ***hedge* de `100%` do beta líquido em `BTC`** (exposição direcional líquida `0%`, `MaxDD 0,54%–1,31%` e vol anualizada `8,8%`).

### Auditoria anti-*same-bar* (`+5 min` de atraso extra) e concentração de lucro (2027-01-01)
Inspirada no checklist forense contra erro de execução na mesma barra (*same-bar / look-ahead bias*), foi executada checagem com atraso explícito de **`+5 min`** (`+1` slot) após o sinal e inspeção manual dos maiores dias/trades:
- **Zero viés de *same-bar*:** com `+5 min` de atraso extra, `#2` (`6 h + 25%`) foi de `+3,68%` para **`+3,67%`** e `#1` (`4 h + 25%`) foi de `+2,76%` para **`+2,80%`**. Na inspeção manual de `31/12`, `LONG HYPE` já estava aberto desde `29/12 18:25 UTC` (`US$ 64,39 → US$ 71,20`, `+9,14%`), e `LONG ZEC` entrou em `31/12 00:25 UTC` (`US$ 979,8 → US$ 1.049`, `+6,05%`), rendendo apenas a partir do slot seguinte (`00:30 UTC`).
- **Alerta de concentração de lucro:** **`86%`** de todo o lucro da `#2` (`+US$ 317` de `+US$ 368`) ocorreu em **um único dia (`31/12`)**, concentrado entre `00:00` e `05:00 UTC` (nos `5` dias calendário UTC: `3` dias positivos [`31/12`, `28/12`, `30/12`] e `2` negativos [`29/12 −0,54%`, `01/01 −0,23%`]).
- **Regra operacional para todo *replay* futuro (pós-`21/01` e Derive `D-062`):** auditar manualmente os **3 maiores dias/trades de lucro**, conferindo (a) horário exato de disponibilidade total da informação (`t1`, nunca `t0`), (b) preço executável após `t1` e (c) a partir de qual slot o retorno passa a ser contabilizado.

### Atualização com mini-estresse ao vivo de `−4%` e *win rate* das 12 variações `V8` (`4,53` dias, `2027-01-01 22:10 BRT`)
Entre `20:35 UTC` (`01/01`) e `01:10 UTC` (`02/01`, `22:10 BRT`), o mercado caiu `~−4%` (`BTC US$ 48.931 → US$ 46.988`, `ETH −4,0%`, `HYPE −4,2%`, `ZEC −3,4%`), fornecendo o primeiro teste exploratório de estresse em queda sobre `1.266` fotos (`4,53` dias) do gravador `D-040` (custo padrão `19,5 bps`/lado *taker* + *funding* real, exceto onde indicada sensibilidade *maker* `5 bps`/lado):

| Variante `V8` (`4,53` dias · até `01/01 22:10 BRT`) | Retorno | MaxDD | *Win rate* (trades) | Ganho / Perda médios (US$) | Dias `+` |
|---|---:|---:|---:|---:|---:|
| **`V8` Pilar 3a (`4 h + 25%`, `0%` *hedge*)** | `+1,95%` | `1,33%` | **`75,0%`** (`6/8`) | `+51` / `−54` | `3/6` |
| **`V8` Defensiva (`#6`: `M2 + Freeze + Hedge 100%`)** | **`+0,80%`** | **`0,54%`** | **`75,0%`** (`3/4`) | `+51` / `−72` | `2/3` |
| **`V8` Recomendada + sensib. *maker* `5 bps`** | **`+2,52%`** | `1,68%` | **`66,7%`** (`6/9`) | `+53` / `−22` | `3/6` |
| **`V8` Pilar 3b (`6 h + 25%`, `0%` *hedge*)** | **`+2,87%`** | `1,86%` | **`62,5%`** (`5/8`) | `+80` / `−38` | `3/6` |
| **`V8` Recomendada s/ *Freeze* (`4 h + 25% + Hedge 50%`)** | `+1,28%` | **`0,73%`** | **`55,6%`** (`5/9`) | `+59` / `−42` | `3/6` |
| **`V8` Direcional c/ `M2` (`M2 + Freeze`, `0%` *hedge*)** | `−0,28%` | `1,84%` | `50,0%` (`1/2`) | `+44` / `−72` | `1/3` |
| **`V8` *Hedge* `100%` `BTC` (`4 h + Freeze`, s/ `M2`)** | `+1,61%` | `2,26%` | `44,4%` (`4/9`) | `+71` / `−25` | `2/6` |
| **`V8` Pilar 2b (*Behavioral Freeze* `1 h`, `0%` *hedge*)** | `+1,67%` | `3,38%` | `40,0%` (`4/10`) | `+84` / `−28` | `4/6` |
| **`V8` Direcional (`4 h + 25% + Freeze`, `0%` *hedge*)** | `+2,29%` | `2,71%` | `37,5%` (`3/8`) | `+95` / `−11` | `4/6` |
| **`V8` Recomendada (`4 h + 25% + Freeze + Hedge 50%`, taker)** | **`+1,96%`** | `1,68%` | `33,3%` (`3/9`) | `+95` / `−15` | `3/6` |
| **`V8` *Long/Short* Relativo (`M2 + Freeze + L/S`)** | `−2,25%` | `3,09%` | `27,3%` (`3/11`) | `+25` / `−37` | `1/6` |
| **`V8` *Long/Short* Relativo puro (s/ `M2`, `1 h`)** | `−9,43%` | `9,67%` | `37,5%` (`9/24`) | `+57` / `−97` | `1/6` |

- **Comportamento na queda de `−4%`:** variantes sem *hedge* devolveram `−0,8` a `−1,6 p.p.` em 4 h (`Pilar 2b` `+3,30% → +1,67%`; `Pilar 3a` `+2,76% → +1,95%`; `Pilar 3b` `+3,68% → +2,87%`), enquanto **`V8 Defensiva` (`100%` *hedge* `BTC`) subiu durante a queda (`+0,68% → +0,80%`, `MaxDD 0,54%`)** e **`V8 Recomendada` (`50%` *hedge*)** igualou `Pilar 3a` (`+1,96%` vs. `+1,95%`, com assimetria de `+US$ 95` vs. `−US$ 15` por trade; sem *Freeze*, `MaxDD` ficou em `0,73%`).
- **Nota sobre custo *taker* (`19,5 bps`) vs. *maker* (`5 bps`):** todas as variantes usam por padrão o cenário conservador *taker* (`4,5 bps` taxa + `15 bps` *slippage* = `19,5 bps`/lado). A linha de `5 bps`/lado é apenas sensibilidade exploratória para estimar o potencial de ordens passivas (`ALO`), pois o gravador `D-040` não salva `l2Book` para simular preenchimento real. *(Amostra de `4` a `11` trades por variante — estritamente exploratória até `21/01`.)*

### Atualização pós-choque geopolítico e falha do *Behavioral Freeze* (`5,14` dias, `2027-01-02 12:45 BRT`)
A continuação da queda após o choque geopolítico de `01–02/01` (ataques EUA/Israel ao Irã com mercados tradicionais fechados) virou o mercado acumulado dos `5,14` dias (`28/12 12:25 UTC → 02/01 15:45 UTC`, `1.481` fotos do `D-040`) para **negativo**: `BTC −3,90%` (`US$ 48.179 → US$ 46.301`), `ETH −3,61%`, `SOL −3,57%`, `HYPE −0,22%` (`US$ 68,13 → US$ 67,98`), e `ZEC +15,81%` (após cair `−14%` do pico de `US$ 1.049` para `US$ 901`). Na mesma hora (`02/01 15:51 UTC`), a `v6` oficial na OCI marcava `A|base −1,95%` (`US$ 9.805`), `B|base −3,53%` (`US$ 9.647`) e `C|base 0,00%` (`US$ 10.000`).

| Variante (`5,14` dias · até `02/01 12:45 BRT` · custo base `19,5 bps`/lado) | Retorno | MaxDD | *Win rate* | Posição agora |
|---|---:|---:|---:|---|
| **`V7` Pilar 3b (`6 h + 25%`, `0%` *hedge*, s/ *Freeze*)** | **`+2,82%`** | `1,86%` | **`62%`** (`5/8`) | `100% CAIXA` |
| **`V7` Pilar 3a (`4 h + 25%`, `0%` *hedge*, s/ *Freeze*)** | **`+1,99%`** | **`1,33%`** | **`75%`** (`6/8`) | `100% CAIXA` |
| **`V8` s/ *Freeze* (`4 h + 25% + Hedge 50% BTC`)** | **`+1,29%`** | **`0,73%`** | **`56%`** (`5/9`) | `100% CAIXA` |
| **`V7` Base (`66` contas, `1 h + 10%`, s/ *Freeze*)** | **`+1,44%`** | `2,28%` | `54%` (`7/13`) | `100% CAIXA` |
| **`V8` Defensiva (`#6`: `M2 + Freeze + Hedge 100%`)** | **`+0,53%`** | `1,31%` | `43%` (`3/7`) | `100% CAIXA` |
| **`V8` c/ *Freeze* + *Hedge* `50%` + sensib. *maker* `5 bps`** | `−0,13%` | `4,06%` | `56%` (`5/9`) | `100% CAIXA` |
| **`V8` Direcional c/ *Freeze* (`4 h`, `0%` *hedge*)** | `−0,47%` | `5,00%` | `25%` (`2/8`) | `100% CAIXA` |
| **`V8` c/ *Freeze* + *Hedge* `50%` (`4 h`, taker)** | `−0,77%` | `4,09%` | `22%` (`2/9`) | `100% CAIXA` |
| **`V8` *Hedge* `100%` c/ *Freeze* (s/ `M2`)** | `−1,09%` | `3,19%` | `33%` (`3/9`) | `100% CAIXA` |

**Posicionamento revisado para o debate com o desenvolvedor em segunda-feira (`2027-01-04`):**
1. **O consenso puro sem *Behavioral Freeze* sobreviveu ao primeiro choque real de queda:** mesmo com `BTC`, `ETH`, `SOL` e `HYPE` negativos no acumulado dos `5,14` dias, o filtro de quórum levou todas as variantes para **`100%` em caixa** antes da queda mais forte de `02/01`, preservando `+1,99%` a `+2,82%` (`0%` *hedge*) e `+1,29%` com `MaxDD 0,73%` (`50%` *hedge* `BTC`).
2. ***Behavioral Freeze* (`Pilar 2b`) rebaixado / retirado do desenho principal:** todas as quatro variantes com *Freeze* (sem `M2`) viraram negativas (`−0,13%` a `−1,09%`) com `MaxDD` explodindo de `0,73%` para `3,19%–5,00%`, porque bloquear votos *short* em prejuízo em `ZEC` manteve `LONG ZEC` aberto durante a queda de `−12%` (`US$ 1.025 → US$ 901`). Foco principal para pré-registro pós-`21/01`: **consenso limpo `4 h–6 h + banda 25%` comparando `0%` vs. `50%` de *hedge* em `BTC`**, sem *Behavioral Freeze*.

### Regra de reseleção de carteiras (shadow vs. produção futura)
- **Nos *shadows* atuais (`v5b` e `v6`):** a lista permanece **100% congelada por 30 dias** (`SHA-256` fixo; saldo `< US$ 10 mil` apenas zera a exposição daquela conta).
- **Em eventual produção futura:** reseleção mensal por ranking/lucro passado já falhou por *whipsaw* ([Séries](series-promocao-rebaixamento-hyperliquid.md), [Motor de Pesos](motor-pesos-hyperliquid.md)). A única manutenção coerente seria **reseleção periódica (mensal ou trimestral) por higiene/elegibilidade** — mantendo a maior parte da cesta e trocando apenas quem sacou (`< US$ 10k`), parou de operar, mudou de estilo (virou HFT/hedge) ou quebrou disciplina comportamental.

## Como testar sem nova coleta imediata (não autorizado)
Os registros de 5 em 5 minutos do gravador [D-040](../plans/2026-12-28-v6-gravador.md) (iniciado em `2026-12-28`) permitem auditar convergência de posições e aberturas em janela ≥ 5 min quando a coleta fechar em `19–21/01`. Qualquer teste formal futuro continua subordinado às decisões vigentes, incluindo [D-057](../DECISIONS.md) (que revogou a trava "sem v7" de D-012) e D-013, exigindo plano pré-registrado e aprovação explícita do fundador.

## Fonte
- Discussão entre o fundador e o assistente em 2026-12-22, expandindo [Sinal Agregado de Contas Consistentes](sinal-agregado-hyperliquid.md).
- Diagnóstico exploratório temporário executado em 2027-01-01 sobre os `4,34` primeiros dias (`1.251` fotos) do gravador [D-040](../plans/2026-12-28-v6-gravador.md), cruzado com as regras discutidas em [V7 na Hyperliquid e novos vetores DeFi](../raw/processed/2026-12-31-v7-copy-e-novos-vetores-defi.md) e [tréplica V7-R](../raw/processed/2026-12-31-debate-v7r-sharpe-e-derive.md).

## Páginas relacionadas
- [Sinal Agregado de Contas Consistentes — Hyperliquid](sinal-agregado-hyperliquid.md)
- [Sinal Contrário das Contas Voláteis — Hyperliquid](sinal-contrario-volateis-hyperliquid.md)
- [Pós-Cascata de Liquidações e Anti-Copy — Hyperliquid](pos-cascata-liquidacoes-hyperliquid.md)
- [Sorte, Maldição do Vencedor e Ruído na Seleção — Hyperliquid](sorte-ruido-selecao-hyperliquid.md)
- [Motor Consolidado Multi-Bloco e Empilhamento de Yield — Hyperliquid](motor-consolidado-multibloco-hyperliquid.md)
- [Teto Estrutural do Copy Trading de Perps e Contradições da v6 — Hyperliquid](teto-estrutural-copy-perps-hyperliquid.md)
