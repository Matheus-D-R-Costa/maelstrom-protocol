## Atualização pós-choque geopolítico (`5,14` dias) e rebaixamento do *Behavioral Freeze* (2027-01-02)

Registrado em [Confluência de Alta Convicção e Especialista por Ativo](wiki/confluencia-especialista-ativo-hyperliquid.md) e [Motor Consolidado Multi-Bloco](wiki/motor-consolidado-multibloco-hyperliquid.md) (e resumido no [índice](index.md)) o acompanhamento exploratório até `2027-01-02 12:45 BRT` (`1.481` fotos / `5,14` dias do gravador [D-040](plans/2026-12-28-v6-gravador.md)) após a queda desencadeada pelo choque geopolítico EUA/Israel–Irã, que virou o mercado acumulado da janela para negativo (`BTC −3,90%`, `ETH −3,61%`, `SOL −3,57%`, `HYPE −0,22%`, `ZEC −14%` do pico; `v6 A|base −1,95%`, `B|base −3,53%`, `C|base 0,00%`). O consenso limpo **sem *Behavioral Freeze*** (`4 h–6 h + banda 25%`) foi para `100%` caixa antes da queda principal e manteve `+1,99%` a `+2,82%` (`0%` *hedge*) e `+1,29%` com `MaxDD 0,73%` (`50%` *hedge* `BTC`), enquanto todas as 4 variantes com *Behavioral Freeze* (sem `M2`) viraram negativas (`−0,13%` a `−1,09%`, `MaxDD` `3,19%–5,00%`) por prenderem `LONG ZEC` durante `−12%`. Posicionamento revisado para o debate de segunda-feira (`2027-01-04`): retirar *Behavioral Freeze* do desenho principal e concentrar o pré-registro pós-`21/01` em consenso limpo `4 h–6 h + banda 25%` (`0%` vs. `50%` *hedge* `BTC`). Mantido como `draft`; sem alterações em `DECISIONS.md` ou na OCI.

## Mini-estresse ao vivo (`−4%`) e *win rate* das 12 variações `V8` anotados (`4,53` dias, 2027-01-01)

A pedido do fundador, foi registrada em [Confluência de Alta Convicção e Especialista por Ativo](wiki/confluencia-especialista-ativo-hyperliquid.md) a atualização exploratória até `01/01 22:10 BRT` (`02/01 01:10 UTC`, `1.266` fotos, `4,53` dias do gravador [D-040](plans/2026-12-28-v6-gravador.md)), capturando a queda intradiária de `~−4%` do mercado (`BTC US$ 48.931 → US$ 46.988`) e o *win rate* / assimetria média das 12 variações da `V8`: na queda, variantes sem *hedge* devolveram `−0,8` a `−1,6 p.p.` (`Pilar 2b +1,67%`, `Pilar 3a +1,95%`, `Pilar 3b +2,87%`), enquanto `V8 Defensiva` (`100%` *hedge* `BTC`) subiu para `+0,80%` (`MaxDD 0,54%`, *win rate* `75,0%` [`3/4`]) e `V8 Recomendada` (`50%` *hedge* `BTC`) manteve `+1,96%` em *taker* (`33,3%` *win rate* com ganho/perda médios `+US$ 95 / −US$ 15`, e `+2,52%` com `66,7%` *win rate* na sensibilidade *maker* `5 bps`; sem *Freeze*, `MaxDD 0,73%`). Mantido como `draft` exploratório; sem alterações em `DECISIONS.md` ou na OCI.

## Variantes V8 Recomendada/Defensiva e auditoria anti-*same-bar* (`+5 min`) registradas (2027-01-01)

Complementadas [Confluência de Alta Convicção e Especialista por Ativo](wiki/confluencia-especialista-ativo-hyperliquid.md) e [Motor Consolidado Multi-Bloco](wiki/motor-consolidado-multibloco-hyperliquid.md) com: (1) a separação explícita entre `V8 Recomendada` (`4 h / 25%` + *Behavioral Freeze* + *hedge* parcial `50%` em `BTC` + `ALO`) e `V8 Defensiva` (`M2` + *hedge* `100%` em `BTC`, vol anualizada `8,8%`, `MaxDD 0,54%`); (2) a auditoria anti-*same-bar* com atraso explícito de `+5 min` após o sinal (`#2`: `+3,68% → +3,67%`; `#1`: `+2,76% → +2,80%`), confirmando ausência de *look-ahead bias* e registrando a concentração de `86%` do lucro da `#2` em um único dia (`31/12`); e (3) a regra de auditar manualmente os 3 maiores trades/dias em todo *replay* futuro (pós-`21/01` e Derive `D-062`). Mantido como `draft`; sem alterações em `DECISIONS.md` ou na OCI.

## Ablação exploratória dos pilares V8, *win rate* ao vivo e correlação nos 4,34 dias (2027-01-01)

A pedido do fundador, foi executado localmente (`0` chamadas de API, sobre a cópia só leitura dos `4,34` primeiros dias / `1.251` fotos do gravador [D-040](plans/2026-12-28-v6-gravador.md)) e anotado em [Confluência de Alta Convicção e Especialista por Ativo](wiki/confluencia-especialista-ativo-hyperliquid.md) e [Motor Consolidado Multi-Bloco](wiki/motor-consolidado-multibloco-hyperliquid.md) (com resumo no [índice](index.md)) o diagnóstico pilar por pilar da `V8` + auditoria de *win rate* e correlação ao vivo das 66 contas: *win rate* ao vivo `56,7%` (`72/127`; `50,0%` em `BTC`), concordância de maioria `84,8%` em `ETH` e `68,5%–69,5%` em `HYPE`/`BTC`, e `16` contas fundidas num único cluster em `HYPE` sob `M2` (`−0,41%`). Na ablação (custo base `39 bps` RT + *funding* real, contra *Momentum 24h* `−0,17%` e `V7 Base +2,30%`): *Long/Short* puro vendendo altcoin pequena (`ZEC`) quebrou (`−9,43%`, `MaxDD 9,67%`); *hedge* de beta em `BTC` funcionou como escudo (`+0,41%` `MaxDD 1,14%`; Combo `V8` `+0,68%` `MaxDD 0,54%`); *Behavioral Freeze* disparou `38` vezes e elevou o retorno para `+3,30%`; e rebalanceamento `4 h–6 h` com banda `25%` entregou `+2,76%` (`MaxDD 0,96%`) a `+3,68%` (e `+3,21%` na sensibilidade *maker* `5 bps`). Também registrados os limites de dados históricos (`portfolio` não guarda posições passadas), a diferença entre shadow congelado e reseleção por higiene em produção, e a escada de 5 degraus pós-`21/01`. Mantido como `draft` exploratório; não altera `DECISIONS.md`, `v5b`, `v6` ou o gravador `D-040`.

## Hipótese arquitetural "V8" registrada no Motor Consolidado (2027-01-01)

A pedido do fundador, foi anotada em [Motor Consolidado Multi-Bloco e Empilhamento de Yield](wiki/motor-consolidado-multibloco-hyperliquid.md) (e resumida no [índice](index.md)) a hipótese arquitetural `V8` voltada a buscar `> 80%` de anos positivos (Sharpe líquido anual `≥ 0,85–1,30`, distinguindo chance de aprovação de teste inédito vs. consistência anual pós-validação), estruturada em 4 pilares: seleção comportamental + *markout* residual + cluster anti-clones (`M2`), consenso *Long/Short* relativo com escudo de *crowding* e *Behavioral Freeze*, corte de atrito via rebalanceamento `4–6 h` e `ALO` em ajustes, e empilhamento de 2–3 motores independentes aprovados isoladamente + colateral rendendo taxa base. Mantido como `draft`; não altera `DECISIONS.md`, `v5b`, `v6`, `D-040`, `D-050` ou `D-058`.

## Hipóteses de melhoria da V7 por consenso anotadas para debate técnico (2027-01-01)

A pedido do fundador, foram registradas em [Confluência de Alta Convicção e Especialista por Ativo](wiki/confluencia-especialista-ativo-hyperliquid.md) (e resumidas no [índice](index.md)) cinco hipóteses de melhoria (`M1–M5`) para debate com o desenvolvedor em segunda-feira (`2027-01-04`) e eventual pré-registro somente após a leitura oficial de `19–21/01` ([D-057](DECISIONS.md)): consenso relativo *Long/Short* (ou *hedge* parcial de beta), desconto de independência real (anti-clones), separação entre voto fresco (`24–72 h`) e posição velha herdada, freio de *crowding* extremo (contas voláteis/*funding*) e execução espaçada com banda larga (`ALO` só em ajustes não-urgentes), acompanhadas de seus *trade-offs* e de 3 testes destrutivos obrigatórios (bater consenso do Controle, bater *momentum* simples de preço e manter estabilidade na faixa `K = 3, 4, 5` sem depender da fatia exploratória inicial). Mantido como `draft`; não altera `DECISIONS.md`, `v5b`, `v6` ou o gravador `D-040`.

## Diagnóstico exploratório temporário de confluência e V7-R nos dados D-040 (2027-01-01)

A pedido do fundador, foi executado em `2027-01-01` um diagnóstico **estritamente temporário e exploratório** (100% offline, `0` chamadas de API, sobre cópia local só leitura dos 5 arquivos iniciais do gravador [D-040](plans/2026-12-28-v6-gravador.md), sem tocar na OCI) cobrindo `2026-12-28 12:25 UTC` → `2027-01-01 20:35 UTC` (`4,34` dias, `1.251` fotos de 5 min, `66/66` modos de conta identificados, custo base `39 bps` ida+volta + *funding* real). **Resultados registrados em [Confluência de Alta Convicção e Especialista por Ativo](wiki/confluencia-especialista-ativo-hyperliquid.md):** contra `v6 A|base` (`−1,05%`) e `B|base` (`−2,03%`) na mesma janela (`C|base +0,91%`), todas as variantes de consenso contínuo fecharam positivas (`+0,55%` a `+1,03%` no Índice de 33 contas; `+0,18%` a `+2,27%` nas 66 contas), principalmente por bloquearem o `SHORT ZEC` solitário durante `+31,67%` e carregarem `LONG HYPE` (`+6,42%`), enquanto `BTC` fechou negativo em todas as variantes (`−US$ 23` a `−US$ 165`). Nas regras discretas do [parecer V7](raw/processed/2026-12-31-v7-copy-e-novos-vetores-defi.md), tanto a confluência de aberturas em `15 min` (`≥ 3` contas) quanto a rotação pareada `V7-R` em `BTC/ETH/SOL/HYPE` registraram `0` eventos (`1` evento em `1 h`, `4` em `3 h` e `1` rotação `SHORT NEAR → SHORT XRP` no universo amplo). Não comprova vantagem, contamina esta fatia inicial de `4,34` dias apenas como diagnóstico exploratório e não altera `DECISIONS.md`, `D-040`, `D-057`, `v5b`, `v6` ou a leitura oficial de `19–21/01`.

## Segundo braço no plano da Derive (D-062, 2026-12-31)

O fundador publicou a [terceira rodada do quinto cérebro](raw/processed/2026-12-31-quinto-cerebro-derive-skew-e-portfolio-motores.md) e pediu: "Se você concordar com incluir o Strangle como 2º braço pré-registrado no plano (sem coletar nada ainda), pode atualizar o plano e publicar". **Concordei e incluí** ([D-062](DECISIONS.md), [plano](plans/2026-12-31-opcoes-btc-cinco-anos.md)). Conferi nas fotos em disco os preços e a perda em saltos: bateram com o parecer. Acrescentei o que ele não mostrou: num salto de +50%, o braço sem asas perde 35% do Vault, contra 20% com asas. A simulação de retorno não foi reproduzida. No radar, só depois da D-058 e com novo aval: a margem do balcão de cotações privadas, offline. O parecer também diz que um Vault nativo da Hyperliquid não opera HIP-3; não reconferi. Zero consultas.

## Terceira rodada do quinto cérebro arquivada — inclinação da Derive e portfólio de motores (2026-12-31)

O fundador pediu duas respostas: se existe estrutura de opções melhor que o *straddle* com asas de ±30%, dado o custo real das asas, e como fica a conta de um portfólio de motores complementares. Arquivado e indexado o parecer ([Quinto cérebro — inclinação da Derive e portfólio de motores](raw/processed/2026-12-31-quinto-cerebro-derive-skew-e-portfolio-motores.md)), feito com as fotos da Derive já em disco, simulação própria fora do repositório e três páginas de documentação, sem chamadas a APIs de mercado, RPC ou OCI. Ele sugere registrar um segundo braço (*strangle* fora do dinheiro, sem asas) antes da coleta, descarta vender só calls, mostra que o fundador fica com 18% na Derive, 10% num vault nativo da Hyperliquid e 100% em banca própria, e diz que não achou motor novo descorrelacionado; propõe só um teste offline do balcão de cotações privadas da Derive. Nenhum teste foi rodado. Não altera `DECISIONS.md`, a wiki, o plano de cinco anos, `D-050`, `D-058`, `v5b`, `v6` ou o gravador.

## Motor 4 arquivado e leitura de troca de taxas (D-061, 2026-12-31)

O fundador respondeu "Aprovado nos dois pontos": arquivar o Motor 4 sem rodar, porque "o teto real de US$ 4 a 6 mil/mês dependente de uma única ação + baixo poder estatístico não compensa o esforço", e fazer a leitura pública de Boros, Spectra, Exponent e RateX, sem coleta. Manteve a repetição da Derive em 04/01, mesmo com a expectativa menor. **Leitura:** [nenhuma das quatro tem tamanho](raw/processed/2026-12-31-troca-de-taxas-leitura.md); a recomendação foi descartar. **O fundador aprovou:** "Aprovado registrar o descarte de Boros, Spectra, Exponent e RateX por tamanho", com releitura da Boros só se ela passar três meses acima de US$ 400 milhões em aberto.

## Motor 1 encerrado, plano da Derive revisto e checagem do Motor 4 (2026-12-31)

O fundador respondeu: "aprovado registrar o encerramento do Motor 1 da Polymarket, deixando 'tocar em X' apenas na reserva e sem nenhuma coleta" ([D-060](DECISIONS.md)). Contou que o quinto cérebro refez a conta com código próprio, chegou aos mesmos US$ 258 mil e concordou com o PARAR. Trouxe quatro ajustes para o [plano de cinco anos](plans/2026-12-31-opcoes-btc-cinco-anos.md); os quatro entraram, sem mexer na repetição de 04/01. **Achado na revisão:** a asa de baixo custa 82% de volatilidade na Derive, e o ganho esperado cai de 1,06% para cerca de 0,57% ao mês. Pediu também a checagem do Motor 4: MU tem volume e há velas gratuitas, então saiu o [plano curto](plans/2026-12-31-fechamento-nova-york.md), com recomendação de não rodar. Nada foi coletado.

## Porta de tamanho do Motor 1 (D-060, 2026-12-31)

O fundador leu a crítica ao Motor 1 e ao Motor 2 e respondeu: "Autorizo publicar a regra e rodar hoje as até 100 consultas públicas gratuitas à Polymarket para a porta de tamanho do Motor 1", com o corte de US$ 1,7 milhão por mês. Pediu, sem mudar a regra, o volume mensal dos contratos "tocar em X" e dezembro, se viesse junto. Concordou em deixar o Motor 2 para depois de 06/01 e em testar a Derive só com USDC. **Por que não usar os dados da D-025:** só 7 mercados "acima de X" têm negócios gravados, em 3 datas, e as janelas foram escolhidas em torno das carteiras informadas. [Plano](plans/2026-12-31-polymarket-limiar-tamanho.md). **Resultado:** PASSA, com 66 consultas e cobertura de 100%; dezembro não veio, por erro do servidor. [Relatório](raw/processed/2026-12-31-polymarket-limiar-report.md). O fundador autorizou escrever o [plano de comparação contra as opções](plans/2026-12-31-polymarket-bilhetes-contra-opcoes.md), com zero consultas, e pediu dois cuidados: interpolar a variância até a hora exata da resolução e usar a inclinação real das opções. Os dois entraram. Respondeu "Aprovado na íntegra" e autorizou a Etapa 1, com até 300 consultas. **Resultado:** PARAR, com 72 consultas: US$ 258 mil por mês nos bilhetes de até 15¢. [Relatório](raw/processed/2026-12-31-polymarket-bilhetes-report.md).

## Segunda rodada do quinto cérebro arquivada — motores fora da caixa (2026-12-31)

O fundador descartou a ideia de ferramenta do parecer anterior (D-028 é inegociável; a D-059 serve só para atrair depositantes a um motor) e pediu apenas motores de retorno. Arquivado e indexado o novo parecer ([Quinto cérebro — motores de retorno fora da caixa](raw/processed/2026-12-31-quinto-cerebro-motores-fora-da-caixa.md)), feito com leitura pública de artigos e estudos, sem chamadas a APIs de mercado, RPC ou OCI. Ele corrige dois erros do parecer anterior sobre as binárias rápidas (devolução de 20% e hedge inviável em 5 minutos), propõe quatro motores com régua de SEGUE e PARAR ainda não executada e descarta sete ângulos na própria conta. Uma linha de corrigenda foi acrescentada ao parecer anterior. Não altera `DECISIONS.md`, a wiki, `D-058`, `D-050`, `v5b`, `v6` ou o gravador.

## Sexto parecer independente arquivado — memecoins, pedágio e alocação de 12 meses (2026-12-31)

Arquivado e indexado o parecer pedido pelo fundador ([Memecoins, pedágio e os próximos 12 meses](raw/processed/2026-12-31-memecoins-pedagio-e-alocacao-12-meses.md)), feito com leitura pública na web e sem chamadas de API/RPC de mercado. Fecha memecoins nas três caixas com base em estudo publicado da curva da Pump.fun, não propõe motor de Vault novo, sugere uma ferramenta com *builder code* na Hyperliquid com duas portas de demanda ainda não executadas e, em segundo plano, o maker com hedge nas binárias rápidas de cripto. A recomendação de produto diverge do foco fixado em D-028 e depende de decisão explícita do fundador. Não altera `D-058`, `D-050`, `v5b`, `v6` ou o gravador.

# Maelstrom — histórico documental

## Quinto parecer independente arquivado — tréplica V7-R e crítica à Derive (2026-12-31)

Arquivada e indexada a tréplica do quarto cérebro ao Claudinho ([Ao Claudinho — a V7-R paga o risco? E a Derive paga o gestor?](raw/processed/2026-12-31-debate-v7r-sharpe-e-derive.md)), sem chamadas de API/RPC. Concede o ponto do Sharpe e retira a `V7-R` curta de 4 h, apresenta a versão persistente (até 72 h, giro ≤ 4×/mês) para eventual debate pós-21/01, e propõe uma régua severa de backtest com asas ±10% caso a porta `D-058` passe. Não altera `D-058`, `D-050`, `v5b`, `v6` ou o gravador.

## Esclarecimento sobre presença pública vs. vendas B2B (D-059, 2026-12-31)

O fundador esclareceu explicitamente o limite registrado em D-049 ("sem mostrar a cara"): "eu até posso aparecer, mas tipo em twitter, discord e tals, o aparecer que falo seria vender para um b2b no caso com reuniões e tals". Selada [D-059](DECISIONS.md) e atualizadas as páginas [Estratégia de Negócio](wiki/estrategia-negocio-cascata-escolhas.md) e [Captação de TVL](wiki/captacao-tvl-crowdfunding-airdrop.md): presença pública e comunidade em X/Twitter e Discord (*Build in Public*) são permitidas; vendas B2B com reuniões recorrentes e trabalho operacional manual seguem fora do escopo (produto 100% código 24/7). D-058, D-050, v5b, v6 e gravador intocados.

## Quarto parecer independente arquivado — V7-R e novos vetores DeFi (2026-12-31)

Arquivado e indexado o quarto parecer independente ([V7 na Hyperliquid e novos vetores DeFi](raw/processed/2026-12-31-v7-copy-e-novos-vetores-defi.md)), elaborado após D-057 sem consultas de API/RPC. Rebaixa transições de *hedge* a diagnóstico, propõe a **rotação pareada dentro da mesma carteira (`V7-R`)** com porta cega de contagem nos dados `D-040` após 21/01, e não aprova nenhuma vertical DeFi externa na conta adversária. Não constitui decisão selada nem altera `D-058`, `D-050`, `v5b`, `v6` ou o gravador.

## Pontes descartadas e leitura de opções (D-058, 2026-12-31)

O fundador leu a conta das pontes e respondeu: "Concordo em descartar pontes". A conta usou um [estudo de 2025](https://arxiv.org/html/2602.17805v1): na Across, cerca de US$ 130 mil por mês de lucro para 60 operadores; na deBridge, um operador fazia 94% das entregas. Pediu "uma leitura pública rápida (sem coletar nada ainda)" das opções sem KYC e, só se falhassem, da troca de taxas. A Derive passou em tamanho e, com ressalvas, em acesso e margem. O fundador respondeu "Aprovado na íntegra" ao [plano da porta](plans/2026-12-31-opcoes-derive-porta.md) e pediu para anotar a parte da Derive nas taxas do gestor e os prazos de resgate. **Resultado:** INCONCLUSIVO, sem PARAR, com 122 consultas e nenhum bloqueio. [Relatório](raw/processed/2026-12-31-opcoes-derive-report.md). Depois do relatório, o fundador respondeu "Aprovado na íntegra nos dois pontos": a repetição de 04/01 às 9h, com 3 preços de exercício e mais 76 consultas, e o [plano do teste de cinco anos](plans/2026-12-31-opcoes-btc-cinco-anos.md), sem coletar nada. Pediu também para anotar os colaterais que rendem. Boros e semelhantes seguem na reserva.

## Revogação da trava "sem v7" (D-057, 2026-12-31)

Por pedido explícito do fundador ("ajuste a wiki, pois tem um mar de possibilidades para um v7. remova essa decisão"), foi selada [D-057](DECISIONS.md), que **supersede a trava "sem v7" de D-012** (preservando o registro histórico de D-012). A `v5b`, a `v6` e o gravador `D-040` seguem rodando intocados na OCI até 19–21/01, e qualquer eventual `v7` ou nova camada de copy trading continua exigindo plano pré-registrado e aprovação explícita do fundador. Páginas atualizadas: [DECISIONS.md](DECISIONS.md), [index.md](index.md), [Motor Consolidado](wiki/motor-consolidado-multibloco-hyperliquid.md), [Teto Estrutural da v6](wiki/teto-estrutural-copy-perps-hyperliquid.md), [Confluência](wiki/confluencia-especialista-ativo-hyperliquid.md), [Execução e Alpha Skew](wiki/execucao-identidade-carteira-skew-hyperliquid.md) e [Triagem Spot](wiki/triagem-spot-hyperliquid.md).

## Aero encerrada (D-056, 2026-12-31)

O fundador leu o relatório da D-055 e respondeu: "pode encerrar a frente da Aero e registrar como D-056 (por falta de sinal + tamanho pequeno, mantendo D-050, v5b, v6 e gravador intocados)". Próximo compromisso: conferir o primeiro bloco da D-050 no sábado 02/01, depois das 16:10.

## Aero Slipstream reaberta (D-055, 2026-12-30)
O fundador escreveu: "decidi reabrir explicitamente a medição da Aero Slipstream (como decisão nova minha, já que nenhum retorno foi calculado, então não há p-hacking)". Pediu uma leitura de dois caminhos antes do próximo plano, "sem fazer novas consultas ainda".

Leitura só com dados salvos, sem calcular retorno:
- **Donos:** conhecidos em 64 de 159 posições elegíveis, 45 ações e 19 criptos, numa amostra enviesada. O tipo de conta não foi salvo. Cinco carteiras aparecem em 3 a 5 dos 12 momentos.
- **Vaults públicos:** a base da D-053 lista 62 vaults do Beefy em pools da Aero, com US$ 3,7 milhões. São 45 em pares voláteis, 20 deles de ações, com US$ 2,4 milhões. Nenhum outro gestor de liquidez foi identificado nela.
- **Multa:** nos pools de ações, o gauge ainda declarava zero após até 115 blocos; em AERO/USDC, já pagava aos 12. O prazo muda por gauge, e o contrato tem leitura pública para isso.
- **Preço do AERO:** no mesmo bloco, outros pools da rede ficaram de 1,0% abaixo a 0,6% acima do pool de referência.

O fundador autorizou "escrever e publicar o plano da D-055 com essas duas medidas (cota do Beefy + pool inteiro, ações e criptos separadas)", com "zero consultas até minha revisão". Pediu para tratar a taxa do Beefy e anotar outros gestores. A leitura do código mostrou 94 vaults, dos quais só 20 distribuem AERO. Plano, script e testes foram publicados.

O fundador propôs trocar a trava de margem de 1 ponto por "deixar o próprio intervalo de 97,5% (t de Student) decidir" e autorizou a execução, com a ressalva: "Se você enxergar algum furo estatístico nessa troca, me avisa antes de coletar!". A troca está correta. Ao testá-la, apareceu um furo anterior: a margem não somava os efeitos de vault e de semana. Outro furo veio junto: a média simples das semanas inflava o ganho de cotas que oscilam. Os dois foram corrigidos. O fundador respondeu "Aprovado na íntegra" e mandou rodar a Etapa 0 e, só se ela passar em tudo, a coleta e o relatório.

**Resultado:** Etapa 0 passou em tudo; coleta com 1.350 consultas no total e nenhum bloqueio. **INCONCLUSIVO** para ações (cota líquida −1,5% por 30 dias, de −5,7 a +2,7) e criptos (−0,8%, de −3,5 a +1,9). A conferência independente bateu. [Relatório](raw/processed/2026-12-30-aero-cota-report.md).

## Aero Slipstream: plano do resultado real dos LPs (D-054, 2026-12-30)

O fundador respondeu "Aprovo 100% sua recomendação": registrar "as outras cinco DEXs como encerradas (PancakeSwap V3, LFJ, nest CL, Uniswap V4 e Project X, sem gastar mais consultas)" e "escrever e publicar o plano do teste de retorno realizado dos LPs na Aero Slipstream (Base) — ainda sem coletar nenhum dado". Sugeriu a Etapa 0 de acesso sem KYC, a atenção ao fim de semana nas ações e a checagem de quem lucra, LP comum ou ALM. O agente propôs a comparação contra segurar os tokens e o corte de 1% por 30 dias, que aguardavam revisão. [Plano](plans/2026-12-30-aero-slipstream-lp-realizado.md).

O fundador respondeu "Aprovo integralmente as duas escolhas" e autorizou a Etapa 0, o piloto e, "somente se ambos passarem", a coleta completa. Script e testes foram publicados antes da primeira consulta.

**A Etapa 0 passou** (38 de 38 ações abertas a qualquer endereço). **O piloto parou na primeira verificação:** o script supunha blocos de 2 segundos, e a Base passou a 0,2 segundo no começo de novembro. Nenhum resultado foi visto. O fundador autorizou corrigir o relógio, refazer o piloto nas mesmas 400 consultas e subir o teto total para 25 mil, sem mudar a regra de decisão. **A segunda tentativa parou por HTTP 429** na primeira busca de eventos; relógio e histórico passaram. Nenhum resultado foi visto.

O fundador aprovou "escrever e publicar o plano revisado da D-054 (Caminho A)", com fotos do estado no mesmo nó, "sem fazer nenhuma consulta ainda". Pediu uma trava no piloto para a fração de posições que nascem e morrem entre duas fotos. Plano, script e testes foram publicados para revisão. O fundador respondeu "Aprovado na íntegra" e autorizou arquivar o registro do 429, rodar o piloto e, "somente se o piloto passar em todas as checagens", a coleta completa.

O piloto rodou sem bloqueio e falhou em três itens: 29,9% de posições invisíveis, AERO certo em 7 de 10 e preço em 8 de 10. A projeção também revelou uma amostra concentrada em 6 momentos. A coleta não começou, e nenhum resultado de LP foi calculado.

O fundador autorizou a "última revisão do plano da D-054", com "zero consultas até minha revisão" e "a regra firme de que, se este piloto também falhar, a D-054 encerra como INCONCLUSIVO sem quarta versão". Pediu boa cobertura de pregão e fim de semana e a separação das posições que nascem e morrem no mesmo bloco. Plano, script e testes foram publicados. O fundador respondeu "Aprovado na íntegra" e autorizou o piloto e, "somente se o piloto passar em tudo", a coleta completa.

**Encerrada como INCONCLUSIVA.** O piloto final falhou em AERO (17 de 30) e preço (9 de 10, com 1,0007% em uma data). A coleta não começou e nenhum resultado de LP foi calculado. Das 159 posições elegíveis do piloto, só 2 ficaram mais de 1 dia no gauge.

## Terceiro parecer independente: restrições, spread P2P de crédito e Pump.fun (2026-12-30)

Arquivado e versionado em `raw/processed/` o terceiro parecer independente recebido em 2026-12-30 ([restrições, vaults e Pump.fun](raw/processed/2026-12-30-maelstrom-restricoes-vaults-pumpfun.md)), indexado em [index.md](index.md). Material estritamente exploratório: não cria decisão `D-NNN` e não altera `D-050`, `D-053`, `v5b`, `v6` nem o gravador (D-040).

## Reversão encerrada e plano dos primos da Meteora (D-053, 2026-12-30)

O fundador respondeu "Aprovo aceitar o PARAR e encerrar a reversão curta, sem minerar mais esse dataset diário". Depois autorizou "escrever e publicar um plano curto e objetivo dessa Porta 0 de tamanho", ainda "sem coletar nenhum dado". Ele sugeriu um corte de US$ 1 milhão por mês; o agente propôs mantê-lo como piso e exigir US$ 3,4 milhões para seguir, porque na Meteora só 12% a 30% das taxas viraram lucro.

O fundador respondeu "Aprovo integralmente o plano e os dois cortes". Script e testes foram publicados antes de qualquer dado.

**Nenhuma DEX deu SEGUE.** PancakeSwap V3, LFJ e nest CL deram PARAR; Uniswap V4, Project X e Aero Slipstream ficaram INCONCLUSIVAS, porque o GeckoTerminal respondeu 429 na 21ª de 60 consultas. A Aero paga cerca de US$ 4,7 milhões por mês em incentivos a pares voláteis, mas parte só repõe as taxas que o LP cede. [Relatório](raw/processed/2026-12-30-primos-meteora-report.md).

## Liquity encerrada e plano da reversão curta (D-052, 2026-12-30)

O fundador aprovou "registrar a Liquity V2 como encerrada (com resultado INCONCLUSIVO), sem gastar mais nenhuma consulta". Em seguida propôs testar offline a reversão de 3 a 5 dias entre perps e autorizou publicar um plano "com no máximo 1 ou 2 regras clássicas simples, sem busca em grade e sem calcular nenhum retorno ainda". A conferência dos dados mostrou o Top 20 com 1,4% de *funding* faltante e o Top 30 com 26%, por isso o plano usa só o Top 20.

O fundador leu o plano e respondeu "Aprovo o plano integralmente", autorizando o cálculo offline até o relatório. Script e testes foram publicados antes de qualquer retorno.

O resultado foi **PARAR**: a regra de 5 dias perdeu 19% ao ano e a de 3 dias, 42%, no custo taker. Sem custo, a primeira renderia 0,5% ao ano e a segunda perderia 16,5%. A conferência independente bateu. [Relatório](raw/processed/2026-12-30-hyperliquid-reversao-report.md).

## Porta de tamanho da Liquity V2 (D-051, 2026-12-30)

O fundador leu a análise dos dois pareceres e respondeu "Aprovo 100% essa checagem rápida da Liquity V2 (BOLD)", com até 20 consultas gratuitas na Ethereum e "o corte duro de PARAR se a média ficar abaixo de US$ 1 milhão/mês (ou só passar por causa de um único mês)". Descartou os leilões da Yearn, cujo volume num exemplo generoso ficou 24 vezes abaixo do necessário; deixou Liquidador e Solver "fora por enquanto"; e guardou a cópia de transições de *hedge* para depois de 21/01. Se der PARAR, "descansamos a fila sem abrir nada novo até sábado 02/01". Regra, script e testes foram publicados antes de qualquer consulta.

A coleta terminou **INCONCLUSIVA**: o nó público falhou cinco vezes e o servidor dos registros de liquidação recusou com HTTP 403, com 15 das 20 consultas usadas. A estimativa favorável, escrita depois dos dados e sem valor de veredito, é de US$ 0,26 milhão por mês contra US$ 1 milhão. [Relatório](raw/processed/2026-12-30-liquity-porta-tamanho-report.md).

## Pareceres independentes (quarta visão sobre Meteora, Copy Trading e Vaults DeFi, 2026-12-30)

A pedido do fundador, foram arquivados e versionados em `raw/processed/` os dois pareceres independentes produzidos em 2026-12-30: [quarta visão sobre a Meteora DLMM](raw/processed/2026-12-30-meteora-quarta-visao.md) e [motores de Vault — Jupiter, Copy Trading e oportunidades estruturais em DeFi](raw/processed/2026-12-30-motores-vault-jupiter-copy-defi.md), indexados em [index.md](index.md). Ambos são material exploratório de discussão: não reabrem D-048 (Meteora segue encerrada), não criam decisão `D-NNN` e não alteram `v5b`, `v6`, gravador (D-040) nem os blocos agendados da D-050.

## Aero encerrada e plano da foto do HIP-3 (D-050, 2026-12-30)

O fundador aprovou "encerrar a ideia da Aero sem Etapa 3 (mantendo aberta a nota de reabertura só se o Autopilot passar a cobrar taxa relevante ou surgir muito histórico novo)". Informou duas conferências próprias nos dados em disco: 98,1% da renda são taxas de negociação, o que o agente refez e confirmou (98,05%); e votos atuais com janelas de 6 a 48 horas ficam entre −14,6% e +0,6%, número que o agente não refez.

Autorizou escrever e publicar o [plano da foto do HIP-3 Growth Mode](plans/2026-12-30-hip3-growth-mode-foto.md), "incluindo checagem de taxas maker Tier 0, spread e volume — ainda sem coletar nenhum dado". Os brutos de 23/12 já em disco mostram que, nos dois maiores índices, meio spread no topo do livro é menor que a taxa de 0,30 bp de um maker novo.

O fundador aprovou os quatro pontos e a execução, com conferência independente no final, e deixará o computador "ligado e sem suspender nesses horários". Script e testes foram publicados antes de qualquer consulta. A Parte 1 deu SEGUE com 71 consultas: US$ 129 mil por mês na conta generosa da regra, contra US$ 20 mil exigidos.

## Plano do gestor de alocação na Aero (D-049, 2026-12-30)

Com a Meteora encerrada, o fundador e o agente discutiram quem paga um motor de retorno: quem erra o preço, quem transfere risco, quem paga por conveniência e quem subsidia. O fundador aceitou um motor "que vive de gerir renda de terceiros", com a condição de ser "100% código/contrato rodando 24/7, sem KYC, sem precisar mostrar a cara e sem trabalho manual recorrente". Aprovou a ordem "1º Ideia A (Etapas 0 a 2) → 2º foto barata do HIP-3 Growth Mode → 3º Spoke da Polymarket pós-21/01 (e C guardada na reserva)" e autorizou publicar o plano com "zero coleta de dados de mercado por enquanto". Pediu que um escrow imutável sem saque pelo operador não fosse motivo de PARAR e que a margem contra o votante médio fosse informativa.

Ao ler as fontes para o desenho, o agente descobriu que a premissa estava velha: a Aerodrome virou Aero em 21/10/2026, a votação semanal deu lugar à alocação contínua, e o Autopilot oficial já paga em USDC. Há concorrentes, um deles com o mesmo produto e a mesma taxa de 10%. O [plano](plans/2026-12-30-aero-gestor-de-alocacao.md) foi refeito sobre o sistema atual, com expectativa menor.

O fundador aprovou os cinco pontos e a execução: "concordo com a sua leitura honesta de que as chances caíram, mas que por até 300 consultas gratuitas vale totalmente medir em vez de chutar". Pediu parada "no primeiro PARAR, bloqueio ou ao fim do piloto". Script e testes foram publicados antes de qualquer consulta de mercado.

Com 212 consultas e sem bloqueio, as Etapas 0 e 1 deram SEGUE. A conferência on-chain da Etapa 1 não terminou, pelo teto de 40 consultas. O piloto respondeu primeiro "não reconstruível" por erro do agente na conta de taxas; corrigido, com o mesmo corte, deu 97,4% de renda legível. O [relatório](raw/processed/2026-12-30-aero-gestor-report.md) propõe comparar com as opções "Maxi" do Autopilot, e não com as "Internal", antes de calcular qualquer margem.

O fundador aprovou as duas propostas: comparar "contra as três opções públicas \"Maxi\"" e "rodar a versão exata com até 2.900 consultas públicas gratuitas", com conferência independente. Script e testes foram publicados antes da coleta.

Com 2.247 consultas e sem bloqueio, a Etapa 2 deu INCONCLUSIVO: saber o futuro renderia 52,1% a mais que o Maxi, mas a regra de 48 horas empatou (−0,3%). A conferência independente deu +0,05% nesse item, o que inverteria o veredito ao pé da letra; prevaleceu o script publicado, e a diferença é ruído. A renda refeita dos contratos bateu com a DefiLlama em 99,96%. O agente recomendou encerrar a ideia; a decisão é do fundador: [relatório](raw/processed/2026-12-30-aero-gestor-etapa2-report.md).

## Plano da taxa dinâmica na Meteora (D-048, 2026-12-30)

O fundador concordou "100% em aceitar o PARAR e encerrar o item 2 sem reabrir pela soma dos grupos" e aprovou "seguir para o último item da lista fechada: taxa dinâmica, começando primeiro só por verificar o que os dados já em disco permitem testar (sem coleta, sem calcular retornos ainda e mantendo dezembro, janeiro, v5b, v6 e o gravador intocados)". Reafirmou: "se esse último item também falhar, encerramos a Meteora com tranquilidade".

A taxa dinâmica no momento da entrada não está em disco. O agente propôs no [plano](plans/2026-12-30-meteora-taxa-dinamica.md) um substituto conhecido antes da entrada: quanto o pool pagou, por SOL e por hora, às posições da amostra fechadas nos 60 minutos anteriores. Ele cobre 88% e 87% dos depósitos, e carteiras diferentes concordam em 76% deles. Há uma só candidata, a metade alta. Nenhum retorno foi calculado e nenhum dado de mercado foi consultado.

**Plano aprovado (mesmo dia):** o fundador aprovou "integralmente os três pontos", entre eles "PARAR encerra a Meteora de vez (fechando a lista combinada, sem gastar as 7.800 consultas)". Autorizou "publicar o script com testes simulados, calcular outubro, publicar o resultado antes de novembro, rodar novembro se outubro permitir e seguir até o relatório final com conferência independente, commit e push", com zero consultas. Script e testes publicados antes de qualquer retorno.

**Teste concluído: PARAR, e a Meteora se encerra (mesmo dia):** em outubro, a taxa recente alta rendeu +0,10%, mas caiu para −0,002% sem 5 carteiras e −0,004% sem 5 moedas, com 296 SOL por mês contra 340 exigidos. Novembro não foi calculado. O pool que paga mais taxa também perde mais no preço. Com rede de 0,002 SOL ela teria passado em outubro; a regra fixou 0,005 antes. Os três itens da lista fechada deram PARAR, e a decisão do fundador era encerrar a Meteora nesse caso. Janeiro não será coletado. Ver o [relatório e o balanço](raw/processed/2026-12-30-meteora-taxa-recente-report.md).

## Porta de tamanho do short na Meteora (D-047, 2026-12-30)

O fundador concordou "100% em respeitar o PARAR e encerrar de vez formato dos bins e situação na abertura (sem reabrir 'após subida' nem combinações vistas depois)" e aprovou "seguir para o próximo item da lista fechada: proteção com short em perpétuo, começando pela porta barata de tamanho". Perguntou se a porta deveria incluir pools SOL/USDC e TOKEN/USDC, com proteção de uma perna só, e lembrou que o short precisa ser rebalanceado. Autorizou publicar o plano com essa distinção, se fizesse sentido, com "Zero consultas e zero mexida na OCI por enquanto".

O agente concordou e separou quatro grupos no [plano](plans/2026-12-30-meteora-short-porta-de-tamanho.md). Apontou que a [D-029](DECISIONS.md) havia descartado LP concentrado com hedge: o argumento sobre concentração continua valendo, mas a comparação entre taxas e perda por pool nunca foi medida. O corte de 25% usa como referência a amostra em disco, em que sobraram 20% das taxas depois da perda de preço. Só documentação pública foi lida; nenhum dado de mercado foi consultado.

**Plano aprovado (mesmo dia):** o fundador aprovou o corte de 25%, só perpétuos do mercado principal da Hyperliquid, os quatro grupos separados e a "reabertura parcial da D-029 limitada estritamente a esta pergunta empírica". Autorizou publicar o script, conferir o IP e "rodar as até 442 consultas públicas gratuitas (parando em qualquer 429/403 ou se passar de 400 pools) e seguir até o relatório final", com conferência independente, commit e push. Script e testes publicados antes da primeira consulta.

**Porta concluída: PARAR nos quatro grupos (mesmo dia):** com 139 consultas e nenhum bloqueio, SOL/USDC, TOKEN/USDC e TOKEN/SOL pagaram US$ 406 mil, US$ 335 mil e US$ 483 mil aos LPs em novembro, contra US$ 800 mil exigidos. Na amostra antiga, só 5 de 529 moedas têm perpétuo. Visto depois e sem efeito no veredito: somados, os três grupos caberiam, mas com cerca de US$ 4 milhões de capital e perto de 6% ao ano na régua. O item 2 da lista se encerra; resta taxa dinâmica, só com nova autorização. Ver o [relatório](raw/processed/2026-12-30-meteora-short-tamanho-report.md).

## Plano da mecânica na Meteora (D-046, 2026-12-30)

Com os filtros da [D-045](DECISIONS.md) encerrados, o fundador e o agente discutiram o que faltava testar. O fundador aprovou duas hipóteses com dados em disco (formato dos bins e situação na abertura) e uma lista fechada: "depois, no máximo proteção com short em perpétuo e taxa dinâmica (cada uma com plano próprio se chegarmos lá); e janeiro reservado para confirmar uma única regra limpa. Se essa lista fechada falhar, encerramos a Meteora em paz". Pediu contabilidade por cadeia inteira, um primeiro diagnóstico de taxas na mesma moeda e dia, e cobertura mínima de carteiras por formato. Ver o [plano](plans/2026-12-30-meteora-mecanica.md).

Para o desenho, o agente contou frequências nos dados de outubro e novembro, sem calcular retorno por formato, situação ou cadeia. O formato aparece em dois picos nítidos em 11.261 posições; 39 carteiras Spot e 121 Bid-Ask cobrem 63% dos depósitos de novembro. Reabrir após subida é igualmente comum em vencedoras e perdedoras. Nenhuma consulta foi feita e dezembro não foi tocado.

**Plano aprovado (mesmo dia):** o fundador aprovou os mínimos de cobertura, o veredito SINAL e as unidades de conta, e autorizou "publicar o script com os testes, checar a cobertura, gravar/publicar a escolha de outubro antes de calcular novembro e rodar a checagem offline completa até o relatório final (com conferência independente, commit e push), com zero consultas de API". Pediu uma linha informativa com 0,002 SOL de rede por perna. Script e testes publicados antes de qualquer retorno.

**Checagem concluída: PARAR nas duas hipóteses (mesmo dia):** a cobertura passou, mas nenhuma das cinco candidatas cumpriu as condições de outubro, e novembro não foi calculado para elas. Spot rendeu mais que Bid-Ask, mas o ganho some sem 5 carteiras. "Após subida" ficou em 299 SOL por mês, contra 340 exigidos; com rede de 0,002 SOL iria a novembro, mas a vantagem na mesma moeda e dia é quase zero. No diagnóstico, a vantagem em taxas das vencedoras some por SOL e por hora. Zero consultas; dezembro intocado. Ver o [relatório](raw/processed/2026-12-30-meteora-mecanica-report.md). Próximo item da lista fechada: proteção com short em perpétuo, só com nova autorização.

## Diretriz de pesquisa: kill-fast por variante e esgotamento por ângulos (2026-12-30)

A pedido explícito do fundador ("anote que toda hipotese que olharmos temos que analisar de todos os angulos e visões até esgotar ela! anote onde falamos do kill-fast e tals"), foram atualizadas [Critérios de Avanço e Interrupção](wiki/criterios-avanco-interrupcao.md), [Estratégia de Negócio — Cascata de Escolhas e Monopólio](wiki/estrategia-negocio-cascata-escolhas.md) e [index.md](index.md) para explicitar a distinção entre *kill-fast* estrito sobre cada variante pré-registrada e análise exaustiva de todos os ângulos/visões antes de encerrar uma fonte inteira, preservando a fronteira anti-*p-hacking* (novo pré-registro e dado limpo fora da amostra a cada ângulo). Nenhuma decisão `D-NNN` foi aberta ou alterada; `v5b`, `v6` e gravador (D-040) seguem intocados.

## Draft de captação de TVL, crowdfunding, pontos e airdrop (2026-12-30)

A pedido explícito do fundador ("Anote isso na wiki como draft por favor"), foi criada a página hub em `status: draft` [Captação de TVL, Crowdfunding, Pontos e Airdrop — Estratégia de Go-to-Market](wiki/captacao-tvl-crowdfunding-airdrop.md), registrando o sequenciamento exploratório de aquisição de usuários/TVL (*cap* progressivo, pontos/desconto vitalício de *performance fee*, *Syndicate* com *rev-share* em `USDC` real e *Build in Public* técnico) e financiamento de auditoria/desenvolvimento sem dívida bancária (*grants* de ecossistema e *crowdfunding* Web3 condicionado a parecer jurídico *offshore*), mantendo a proibição de lançar token ou *airdrop* antes de motor provado + TVL real. Atualizados [index.md](index.md) (50 páginas) e as referências cruzadas em [Estratégia de Negócio](wiki/estrategia-negocio-cascata-escolhas.md). Nenhuma decisão `D-NNN` foi criada ou reaberta; `v5b`, `v6`, gravador (D-040) e a coleta da Etapa 1 da D-045 seguem intocados.

## Plano da escolha de moeda na Meteora (D-045, 2026-12-30)

Depois da Etapa 1 da [D-044](DECISIONS.md), o fundador escreveu: "vamos ENCERRAR de vez a frente de cópia de carteiras (Etapa 2 cancelada) e também não perseguir a faixa < 15% com taxa ≥ 5%". Não quis deixar a Meteora parada até 19–21/01 e pediu: "Pode escrever e publicar agora o plano da hipótese de escolha de moeda (sem coletar nada ainda e sem mexer na OCI), para eu revisar." Sugeriu poucas variáveis pré-definidas, dados novos fora do Natal e do Ano-Novo e uma estimativa mínima de capacidade em SOL por mês. Ver o [plano](plans/2026-12-30-meteora-escolha-de-moeda.md).

Para o desenho, o agente leu a documentação pública da API e usou só dados salvos. Somou o tamanho do mercado inteiro: com 10% de todos os depósitos e o pior caso de diluição, nossa parte seria de cerca de 150 SOL por mês em outubro e novembro e de 750 em dezembro, contra cerca de 340 SOL para US$ 20 mil. Idade, volume e movimento de preço não foram ligados a nenhum resultado. Nada foi coletado.

**Piloto aprovado (mesmo dia):** o fundador aprovou os quatro pontos, inclusive que PARAR em qualquer etapa encerra a frente da Meteora de vez, e escreveu: "Autorizo publicar o script com testes e rodar SOMENTE o piloto (até 200 consultas à API da Meteora, zero RPC da Solana), parando para me avisar antes da Etapa 1." Script e testes publicados antes da primeira consulta.

**Piloto parado (mesmo dia):** nenhum dos 40 pools devolveu velas de 5 minutos. Todas essas consultas voltaram com HTTP 400, sem bloqueio. O agente usou seis consultas de diagnóstico, dentro das 200 autorizadas, para ler a mensagem que o script descartava: "time range too large". O erro foi do agente, que pediu 300 velas por vez sem saber o limite; 100 funcionam e 144 não. As velas de outubro existem no pool testado. O volume bateu com o acumulado em 35 de 40 pools, em dólar; os outros cinco falharam pelo mesmo limite. A checagem de preço não chegou a rodar.

Com 100 velas por resposta, a Etapa 1 precisa de cerca de 9.410 consultas, acima do teto de 9 mil. Foram usadas 136 das 200 consultas. Nenhum critério foi afrouxado e nenhum retorno foi calculado. Ver o [piloto](raw/processed/2026-12-30-meteora-moeda-piloto/pilot.json) e o [diagnóstico](raw/processed/2026-12-30-meteora-moeda-piloto/diagnostico.json).

**Repetição e ajustes aprovados (mesmo dia):** o fundador aprovou "repetir o piloto com o pedido corrigido (até 100 velas por consulta, dentro das 64 consultas restantes) e subir o teto da Etapa 1 para 10 mil consultas, parando para me avisar antes de começar a Etapa 1". Antes de qualquer retorno, pediu dois ajustes: colunas informativas com diluição de 3% e sem diluição, sem mudar a regra dos 340 SOL; e que um PARAR encerre de vez os filtros simples de uma hora, mas deixe para ele a decisão sobre a Meteora inteira. O piloto repete os mesmos pools, posições e critérios, e reaproveita o volume já conferido em 35 deles.

**Piloto: PASSOU nas quatro checagens (mesmo dia):** com 60 consultas, todas aceitas (196 das 200 no total). Os 40 pools devolveram velas de 5 minutos da época da entrada, inclusive os 35 sem volume nas últimas 24 horas. O topo da faixa bateu com o preço em 40 de 40 posições. O volume bateu em dólar em 39 de 40; o outro, com mais de um ano, somou 51% a mais que o acumulado. A Etapa 1 precisa de cerca de 9.410 consultas, dentro do teto de 10 mil.

Ponto de atenção: em 3 das 40 posições, o pool tinha menos de cinco minutos e não havia vela fechada antes da entrada. Volume e movimento de preço podem falhar na trava de 90% dos depósitos se isso for comum entre as posições grandes. A trava não muda. Nenhum retorno foi calculado. Ver o [resultado](raw/processed/2026-12-30-meteora-moeda-piloto/pilot-2.json).

**Etapa 1 aprovada (mesmo dia):** o fundador escreveu: "pode publicar o código e os testes da Etapa 1 e rodar a coleta de outubro e novembro (até 10 mil consultas à API da Meteora, zero RPC da Solana, parada imediata em 401/403/429), gravando os cortes antes de calcular e parando no relatório completo das nove candidatas (mantendo dezembro intocado até minha revisão)." Código e testes publicados antes da coleta.

**Etapa 1 concluída: PARAR (mesmo dia, 10:43):** 9.410 consultas, todas aceitas, e cortes publicados antes de qualquer retorno. Nenhuma das nove candidatas cumpriu todas as condições; oito não chegariam a 340 SOL por mês nem sem diluição. Pool com mais de 4,5 dias ficou em 257 SOL no pior caso e em −0,001% sem as 5 melhores carteiras. Com diluição de 3%, teria passado, mas uma vantagem desse tamanho aparece por acaso em cerca de 41% das vezes ao testar nove candidatas. Dezembro não foi usado. Ver o [relatório](raw/processed/2026-12-30-meteora-moeda-etapa1-report.md). A linha de filtros simples de uma hora se encerra pela regra; a decisão sobre a Meteora inteira é do fundador.

**Linha encerrada e Meteora pausada (mesmo dia):** o fundador escreveu: "Concordo 100% em respeitar o PARAR e encerrar de vez essa linha de filtros simples de 1 hora (não vamos levar 'pool > 4,5 dias' para dezembro nem mexer na régua)" e pediu para "manter a Meteora em aberto/pausada até fecharmos essa conversa". Trouxe uma leitura própria de outubro para novembro e pediu opinião, só em discussão. O agente a conferiu com cálculo avulso nos dados salvos, sem consultas, sem código no repositório e sem tocar em dezembro. O relatório da Etapa 1 recebeu uma correção: o limite de US$ 5 mil vale só para "pool antigo".

## Plano de cópia ou regra própria na Meteora (D-044, 2026-12-30)

Depois do CONFIRMADO da [D-043](DECISIONS.md), o fundador decidiu continuar a frente em vez de esperar as leituras de janeiro e escreveu: "Pode escrever e publicar o plano desse próximo teste (selecionar carteiras só pelo passado e medir quanto sobra para quem copia com atraso), sem coleta e sem robô ainda, para eu revisar." Pediu um filtro de duração mínima antes do sinal, a medição ou o limite da diluição do nosso capital e uma primeira checagem com os dados em disco, para separar "qual carteira copiar" de regras que um robô próprio repetiria. Ver o [plano](plans/2026-12-30-meteora-copia-ou-regra.md).

Para desenhar a regra, o agente olhou só campos, contagens, durações e tamanhos das posições salvas, e a documentação pública da API. Nenhum retorno foi calculado e nenhum dado foi coletado.

**Etapa 1 aprovada (mesmo dia):** o fundador aprovou os quatro pontos (atraso de 30 segundos, cópia de 10% em posições de ≥ 20 SOL, rede de 0,002 SOL e duração mediana de ≥ 10 minutos) e pediu uma linha informativa com ≥ 10 SOL. Escreveu: "Autorizo publicar o script e os testes da Etapa 1 e rodar SOMENTE a Etapa 1 (zero consultas de API), parando no relatório com a conferência independente." Script e testes publicados antes de calcular qualquer retorno.

**Etapa 1 concluída: VALE COLETAR, por pouco (mesmo dia):** de 11 a 21/12, as carteiras que ganhavam antes renderam +0,20% e as que perdiam, −0,27%. A cópia ideal de 10% ficou em +0,13%, com intervalo que inclui zero, e perder 10,6% das taxas por atraso zera o ganho. A vantagem não vem de profundidade, taxa base e depósito; cerca de metade parece vir da moeda e do dia. A conferência posterior mostrou que nem a cópia sem atraso e sem diluição passaria na régua da Etapa 2, e por isso o agente não a recomenda como está. Zero consultas. Ver o [relatório](raw/processed/2026-12-30-meteora-persistencia-report.md). A decisão volta ao fundador.

## Plano da confirmação na Meteora (D-043, 2026-12-29)

O fundador questionou esperar até 19–21/01, já que quase todas as posições fecham em 7 dias, e escreveu: "Se você não vir nenhum furo metodológico em usar 01/12 a 21/12 agora, pode já escrever e publicar o plano desse teste de confirmação (sem coletar nada ainda) para eu revisar". Pediu custo real de rede, um cenário de venda mais duro e diagnósticos pré-registrados. O agente concordou com o período. Ver o [plano](plans/2026-12-29-meteora-confirmacao-dezembro.md).

Só foram usados dados já salvos: 19% das carteiras de novembro já tinham aparecido em outubro; as criações elegíveis caíram de 120 para 34 por mil blocos, o que levou a amostra a 15 mil blocos; e o cenário de venda duro, na amostra antiga, dá +0,07% com intervalo que inclui zero. Nenhuma consulta foi feita.

**Plano aprovado (mesmo dia):** o fundador concordou com os quatro pontos e autorizou "publicar o script e os testes, validar a leitura do custo de rede em até 20 transações de outubro ou novembro e, passando na validação, tocar a coleta de dezembro (01/12 a 21/12) até o relatório final com commit e push". Permitiu subir o teto de tráfego: 15 mil blocos dariam cerca de 13,8 GB, perto demais dos 15 GB, e o teto passou a 20 GB. Script e testes publicados antes da primeira consulta.

**Parada na validação (mesmo dia):** com 19 transações de cinco posições antigas, cinco das seis checagens passaram. Falhou a que exigia ver a criação da posição no histórico da API: em duas posições, a criação foi feita em transação separada do primeiro depósito, e a API não lista essa transação. Na coleta, a criação viria do próprio bloco sorteado, então o critério parece mal desenhado pelo agente, mas não foi relaxado. Também não apareceu nenhum rent não recuperado para testar essa leitura. Nenhum dado de dezembro foi consultado. Ver a [validação](raw/processed/2026-12-29-meteora-validacao-custo-rede/validation.json).

**Releitura aprovada (mesmo dia):** o fundador aprovou reler 10 blocos antigos já sorteados, incluindo os das duas criações que faltaram. Se todas as criações elegíveis forem reconhecidas com transação e custo, a coleta de dezembro segue até o relatório final. Um eventual rent é conferido à mão; se não aparecer, isso é declarado no relatório.

**Validação passou e coleta iniciada (mesmo dia):** as 12 criações elegíveis dos 10 blocos foram reconhecidas com transação e custo. Nenhum rent não recuperado apareceu, então essa parte só foi testada com dados simulados. Ver a [releitura](raw/processed/2026-12-29-meteora-validacao-custo-rede/revalidation.json).

**Confirmação concluída: CONFIRMADO (2026-12-30, 01:24):** 15 mil blocos, 323 carteiras (257 novas) e 34.039 consultas, sem bloqueio. O líquido foi de +0,39% por SOL depositado (intervalo de 95%: +0,17% a +0,67%) e de +0,44% só nas carteiras novas. As três travas passaram, e o cenário duro de venda também fica acima de zero. A concentração continua: sem as 20 carteiras que mais contribuem, sobra +0,04%, com intervalo que inclui zero. Conta refeita com código separado. Ver o [relatório](raw/processed/2026-12-29-meteora-confirmacao-report.md). CONFIRMADO não é PASSAR; a decisão volta ao fundador.

## Plano do Passo 2B na Meteora (D-042, 2026-12-29)

Depois do SEGUE da [D-041](DECISIONS.md), o fundador concordou que o próximo teste é medir quanto volta em memecoin e descontar a venda. Escreveu: "Pode escrever e publicar o plano do Passo 2B no repositório (sem rodar o offline nem a coleta ainda) para eu revisar, com essa regra principal (0,005 SOL/posição + venda a 1%, e 0,5%/2% informativos; nenhum recorte reverte um PARAR)." Pediu o retorno líquido e a fração em memecoin em cada recorte, e a checagem de colisão dos endereços cortados no registro de consultas. Ver o [plano](plans/2026-12-29-meteora-custo-de-venda.md).

Só foram lidos dados já salvos, para conferir as unidades de preço no piloto e a colisão de prefixos (nenhuma). Nenhuma consulta foi feita, e o offline não rodou.

**Plano aprovado (mesmo dia):** o fundador concordou com a regra e com os quatro pontos definidos na escrita, e autorizou "publicar o script e os testes da Parte 1 e rodar SOMENTE o offline (zero consultas de API), parando no relatório curto". A Parte 2 só depois de ver o relatório.

**Offline concluído (mesmo dia):** a parada não foi acionada. Com 0,005 SOL por posição, o retorno é de +0,20%; depósitos de 1 a 5 SOL empatam. As 20 maiores carteiras de outubro renderam +0,24% em novembro, parecido com o geral. O teto planejado para a fração em memecoin (39,6%) se mostrou pouco confiável, porque depende da margem escolhida pelo agente. Ver o [relatório](raw/processed/2026-12-29-meteora-custo-de-venda-offline-report.md). A Parte 2 aguarda autorização.

**Parte 2 autorizada (mesmo dia):** o fundador autorizou "publicar o script e os testes da Parte 2 e rodar a coleta nas 364 carteiras (só API da Meteora, teto de 19 mil consultas, parada imediata em 401/403/429, sem mexer na regra principal), até o relatório final com commit e push". Script e testes publicados antes da coleta; a checagem de prefixos não achou colisão nos 13.946 pares.

**Passo 2B concluído: SEGUE líquido (mesmo dia, 10:46):** as 78.229 posições foram relidas com 15.831 consultas, sem falhas. Depois de 0,005 SOL por posição e venda a 1%, sobram +0,15% por SOL depositado (intervalo de 95%: +0,06% a +0,26%). Só 5,4% do depósito voltou em memecoin. As três travas passaram. A folga é fina: sem as 20 carteiras que mais contribuem, o resultado fica em −0,03%, e a faixa de 15% a 40% da tese original não ficou no azul. Ver o [relatório](raw/processed/2026-12-29-meteora-custo-de-venda-report.md). A decisão volta ao fundador.

## Arquitetura exploratória — Prop Firm *A-Book* On-Chain na Hyperliquid: registrada e refutada tecnicamente (hub draft, 2026-12-28)

A pedido do fundador, criada e atualizada a página hub `draft` [Prop Firm A-Book On-Chain na Hyperliquid](wiki/prop-firm-abook-onchain-hyperliquid.md) (49 páginas no [índice](index.md)), registrando o ciclo completo em 2026-12-28: (1) duas rodadas técnicas do Maximus (*Pot-Seeded A-Book* no Lote Gênese → Vault `ERC-7540`, prova anti-*Sybil* em 2 Fases a US$ 109, *Risk-Parity Notional Caps*, *Co-Funded Scaling* e planilha de *unit economics*); (2) auditoria independente; e (3) **revisão adversarial do Claudinho + concessão verificada em Python pelo próprio Maximus**, descartando tecnicamente a *prop firm* sem KYC na Hyperliquid por cinco furos objetivos (pinça estrutural *A-Book* US$ 476 vs. *B-Book* US$ 256 frente a Breakout/Propr/Hypernova, quebra do anti-*Sybil* sob *news-gap* com folga de apenas US$ 58–63, teto de subcontas nativas e ETH a `25×` liquidando antes do Keeper, taxa de `9,5 bps` comendo 76% do *drawdown* e Vault `ERC-7540` a 257% a.a. de custo de capital). Registradas ao final as duas únicas rotas remanescentes sob `On-Chain + Sem KYC + Solidity + zero balanço` apontadas pelo Maximus (automação não-custodial de proteção/refinanciamento de dívida — frente já tocada em [D-034](DECISIONS.md) — e *escrow* colateralizado P2P para OTC/*vestings*). Estritamente em `draft`: nenhuma decisão `D-NNN` criada; `v5b`, `v6`, gravador ([D-040](DECISIONS.md)) e Meteora ([D-041](DECISIONS.md)) seguem intocados.

## Plano do LP só com SOL na Meteora (D-041, 2026-12-28)

O fundador propôs LP ativo em pools de memecoins da Meteora, com entrada só em SOL e saída automática. A leitura fria, só com documentação e fontes publicadas, não achou furo fatal, mas pesou contra: um robô aberto com quase a mesma estratégia teve 78% de acerto e saldo negativo. O fundador pediu: "pode escrever o plano pré-registrado apenas dos Passos 1 e 2 (sem coletar nada ainda, e mantendo v5b, v6 e o gravador intocados) para eu revisar antes da coleta." Sugeriu reportar à parte os LPs recorrentes e de saída rápida, e parar se o piloto mostrar viés. Reforçou que nenhuma operação seria feita do Brasil. Ver o [plano](plans/2026-12-28-meteora-lp-realizado.md). Nenhum dado foi coletado.

**Aprovação (mesmo dia):** o fundador aprovou publicar o script com testes e rodar "apenas o piloto (até 250 consultas públicas, desta máquina, mantendo v5b, v6 e o gravador intocados), parando no fim do piloto". Pediu para confirmar que só criações elegíveis disparam o sorteio; o plano foi explicitado.

**Piloto: PASSOU nas cinco verificações,** com 237 consultas. Pools mortos continuam na API. A projeção para o Passo 2 cabe nos limites, mas com pouca folga. Nenhum resultado de LP foi somado. Ver o [relatório](raw/processed/2026-12-28-meteora-piloto-report.md). O Passo 2 aguardava aprovação.

**Passo 2 aprovado (mesmo dia):** o fundador aprovou "o ajuste do teto da Meteora para até 20 mil consultas (mantendo 3/s, os mesmos critérios, período e amostra mínima, até 10 mil blocos da Solana, só leitura desta máquina, e v5b, v6 e gravador intocados)". Script e testes publicados antes da coleta.

**Coleta parada por HTTP 429 (mesmo dia):** o RPC público da Solana recusou o sétimo bloco. O agente tinha passado de 1 para 3 conexões simultâneas, sem submeter isso ao fundador; o piloto, com uma, leu 141 blocos sem recusa. A relação é provável, não provada. As duas coletas foram encerradas e o script voltou a uma conexão. Nenhum resultado foi somado ou lido. O fundador aprovou retomar após 30 minutos, "com uma única conexão sequencial ao RPC público da Solana" e "com parada definitiva se aparecer outro 429 (aí a gente decide se reduz blocos ou avalia outra rota)".

**Segundo 429 (mesmo dia, 11:28):** parada definitiva no sétimo bloco da retomada, com 153 blocos no total. A retomada usou uma conexão, mas não o ritmo do piloto: uma mudança do agente no controle de tempo trocou a pausa de 1 segundo *entre* blocos por 1 segundo entre *inícios*, e a leitura ficou quase duas vezes mais rápida. O piloto nunca passou de 5 blocos em 10 segundos; as duas recusas vieram no sétimo bloco em até 10 segundos. Isso sugere um limite perto de 6 por 10 segundos, não confirmado em documentação. O script foi ajustado para 1 bloco a cada 3 segundos, sem nenhuma consulta nova. Nenhum resultado foi lido. O fundador aprovou a rota A: "essa última tentativa no RPC público da Solana a 1 bloco a cada 3 segundos (mantendo os mesmos 10 mil blocos, critérios, só desta máquina, e v5b, v6 e gravador intocados)". Um terceiro 429 descarta essa fonte.

**Passo 2 concluído: SEGUE (mesmo dia, 19:11):** a última tentativa terminou sem novo 429, ao atingir o teto de 20 mil consultas à Meteora. Com 364 carteiras e 1.200 moedas, o resultado foi de +0,26% por SOL depositado (intervalo de 95%: +0,17% a +0,38%). As taxas renderam 1,29% e o preço tirou 1,03%. No diagnóstico, G1 e G2 ficaram no azul em novembro. A medida não desconta a venda da memecoin sacada nem as taxas de rede, e a margem é pequena o bastante para sumir com esses custos. Ver o [relatório](raw/processed/2026-12-28-meteora-lp-realizado-report.md). O Passo 3 não está autorizado; a decisão volta ao fundador.

## Gravador separado da v6 (D-040, 2026-12-28)

O fundador concordou em não reiniciar a v6 e escreveu: "Autorizado criar e ligar o gravador separado só leitura na OCI, sem tocar na v5b nem na v6, com exatamente a regra pré-registrada que você propôs". Pediu saldos completos do *spot*, parada imediata no primeiro 429 e arquivos diários compactados. Ver o [plano e a regra](plans/2026-12-28-v6-gravador.md), publicados antes da primeira gravação.

**Em operação:** gravando desde 2026-12-28 12:25 UTC. O replay só roda depois de 66 ciclos, quando o modo de todas as contas é conhecido.

**Memória da OCI (mesmo dia):** a v5b guarda na RAM o registro de todas as consultas, sem limite (~28 MB por dia, estimado), e a máquina não tinha *swap*. Com autorização do fundador, foi criado `/swapfile` de 2 GB, persistido em `/etc/fstab`, com `vm.swappiness=10` em `/etc/sysctl.d/99-maelstrom-swap.conf`. Nenhum serviço foi reiniciado.

## *Market making* na Polymarket encerrado (D-039) e revisão dos 7 itens da v6 (2026-12-28)

O fundador escreveu: "Confirmado: pode registrar a decisão de encerramento da frente de market making na Polymarket (D-036)."

**Ajuste do fundador (mesmo dia):** "D-036 encerrada (PARAR) como Vault isolado de US$ 1M+, mantendo a hipótese de Spoke limitado de US$ 50–100 mil em pausa/reserva (sem abrir coleta agora) para eventual plano pré-registrado próprio numa semana normal de janeiro". O recálculo offline dele com US$ 100 mil foi reproduzido (conta conservadora, mediana dos seis retratos, preço entre 10¢ e 90¢ e pelo menos um rival; a perda continua sendo a de 2,93% ao dia, medida só em mercados grandes):

| Mercados mantidos | Usados | Recompensa por dia | Recompensa ÷ perda |
|---|---|---|---|
| Volume em 24 h acima de zero | 646 | US$ 7.215 | 2,46× |
| Volume ≥ US$ 1 mil | 294 | US$ 5.092 | 1,74× |
| Volume ≥ US$ 10 mil | 49 | US$ 3.006 | 1,02× |

Pediu também uma conferência independente dos 7 itens da auditoria da v6 e uma recomendação entre deixar rodar ou corrigir e reiniciar. A [revisão](wiki/teto-estrutural-copy-perps-hyperliquid.md#revisão-independente-dos-7-itens-2026-12-28) confirmou a dupla contagem, com efeito menor que o descrito: a carteira do Índice ficaria ~23% maior, na mesma direção. Foram 333 consultas públicas desta máquina, todas aceitas, e uma cópia só leitura dos logs da OCI. v5b e v6 seguem intocadas; a escolha é do fundador e ainda não foi feita.

## Auditoria completa da `v6` (dia 3, 66 contas e linha a linha de `v6_index.py`, 2026-12-25)

A pedido explícito do fundador, foram auditados linha a linha `tools/hyperliquid/v6_index.py`, `test_v6_index.py`, `gate1_probe.py`, os logs/estado ao vivo na OCI e todas as **66 contas** da `v6` via consultas locais públicas gratuitas (`134` chamadas, `0` erros `429`, sem tocar na OCI), registrando os achados na Seção 8 de [Teto Estrutural do Copy Trading de Perps e Contradições da v6](wiki/teto-estrutural-copy-perps-hyperliquid.md) (`draft`): (1) **dupla contagem sistêmica de `USDC.hold` na conta unificada em 39/66 contas** (`24/33` no Índice = `73%`, `15/33` no Controle = `45%`), encolhendo o peso de traders conservadores frente aos alavancados; (2) **`0/66` contas com *hedge* relevante de `UBTC`/`UETH`/`HYPE`/`ZEC` no spot da Hyperliquid** (os *shorts* de BTC em `0x169282af…` e `0x56f804f3…` eram `20×` isolada / `25×` *cross*, e `0xc68eed4e…` carregava `SHORT ZEC` antigo aberto em `US$ 952,79` com `+US$ 161,5 mil` de `uPnl`); e (3) mais **6 bugs técnicos** catalogados para o desenvolvedor (`0xc201f6eb…` zerado por empréstimo negativo no spot, posições zumbi `≤ US$ 50` quando `target == 0`, ausência de `break` em `HTTP 429`/`502`, derrapagem do ciclo para `365 s` e de *funding* em quedas, falta de filtro `:`/`#` em `trader_exposures` e limitações de log/`SIGTERM`/sinal de `funding`), confirmando a correção matemática de `Book.trade()`/`equity()`/`pay_funding()`. `v5b`, `v6` e `D-012` seguem intocadas.

## Auditoria documental de D-036, hipótese de US$ 100 mil e *Spoke* inicial no motor (2026-12-25)

A pedido do fundador, registrada em [Mercados de Previsão (Polymarket) e Visão Multichain de Motores](wiki/mercados-predicao-multichain.md) (`draft`) a leitura forense de dois lados do **PARAR** de [D-036](DECISIONS.md) (`maker_gate.py` e `audit.json`): onde a Etapa 4 foi conservadora (robô de 1 min, *spread* zerado, perda medida em mercados grandes de D-025) vs. onde a Etapa 3 foi otimista (1.365 livros sem rivais na véspera de Natal, reação zero dos bots e subsídio revogável). Documentados os motivos pelos quais o `4,35×` em US$ 100 mil não é achado aprovado (efeito Natal, perda/inventário preso não medidos em micromercados, inviabilidade de escala como Vault isolado), o checklist detalhado de checagens/melhorias offline possíveis nos brutos de D-036 e D-025 (autópsia dos 1.365 livros vazios, recálculo sem livros zerados/extremos, ablação por categoria, inclusão de *spread* e cancelamento rápido) frente ao que só pode ser verificado em semana útil de janeiro (~05/01), e a hipótese de usar uma manga com teto rígido como acelerador inicial no conceito *Hub-and-Spoke* caso `v6` e cauda longa venham a ser validados. Apenas hipótese documental: `D-036` permanece em `PARAR`, `v5b` e `v6` seguem intocadas, sem coleta ou capital.

## Hipóteses de ajuste de giro e ruído na `v6` com trade-offs (2026-12-24)

A pedido do fundador, registrada em [Teto Estrutural do Copy Trading de Perps e Contradições da v6](wiki/teto-estrutural-copy-perps-hyperliquid.md) (Seção 7, `draft`) a análise dos ajustes arquiteturais candidatos para reduzir giro (`A1–A3`: espaçamento de rebalanceamento, banda de inércia alargada e rebalanceamento só em mudança de `szi`) e ruído (`B1–B4`: correção `spot + perp`, neutralização condicional de beta, ampliação para 60–100 contas e janela de 90–180 d), detalhando em cada item onde o ajuste pode reduzir o rendimento, diluir o sinal ou introduzir risco novo. Apenas hipótese documental: `v5b`, `v6`, `D-012` e `D-036` seguem intocadas.

## Etapa 2 — sonda forense de blocos em Ink e Monad (D-038, 2026-12-24)

Por autorização explícita do fundador (“roda a etapa 2”), foi registrado o [plano pré-registrado](plans/2026-12-24-mev-etapa2-blocos.md), implementado `tools/mev/block_probe.py` (7 testes unitários novos; 13/13 verdes em `tools/mev`) e executada a sonda só leitura via RPCs públicos gratuitos em **Ink**, **Monad** e **X Layer** (reserva acionada por exceção local em log ERC-721 `"0x"` na Ink; 0 erros `429`). Após correção offline auditada de 3 bugs do classificador (ERC-721 `"0x"`, dupla contagem de `Withdrawal` e falsos positivos de entrada nativa na Uniswap V4): **Ink** deu **PARAR** (`0` arbs ERC-20 confirmadas em 60 recibos, `0` liquidações); **Monad** (`5` arbs `WMON` + `16` ciclos de tesouraria) e **X Layer** (`2` + `1`) passaram nos critérios estruturais de fluxo/competição, **mas a auditoria econômica em dólar revelou lucros líquidos de frações de centavo a 6 centavos** (maior arb líquida na Monad: `+0,564 MON ≈ US$ 0,0048`, com lance de `560 gwei`; maior na X Layer: `+US$ 0,062`), com `0` liquidações em `2.500` blocos por chain. Ver [relatório](raw/processed/2026-12-24-mev-etapa2-blocos-report.md). Sem bot, sem capital; `v5b`, `v6` e `D-036` intocadas.

## Radar *kill-fast* de chains EVM para arbitragem e liquidações (D-037, 2026-12-24)

Por autorização explícita do fundador (exceção exploratória só leitura à exclusão de MEV em [D-001](DECISIONS.md), sem revogá-la e sem reabrir D-007/D-009), foi pré-registrado o [plano da Etapa 1](plans/2026-12-24-mev-radar-chains-porta.md), implementado `tools/mev/chain_radar.py` com 6 testes unitários e executada coleta única gratuita desta máquina local (**7 consultas**, 0 erros `429`: DefiLlama `/v2/chains`, `/protocols`, `/overview/dexs`, DexScreener em 3 chains e L2Beat retornando HTTP 410). Resultado pré-registrado: **PASSAR (Etapa 1 — apenas mapa estrutural)** com **5 chains EVM emergentes aprovadas** (`Robinhood Chain`, `Ink`, `X Layer`, `Monad` e `Arc`; 3 já passavam antes da correção offline de apelidos entre endpoints da DefiLlama), além de `Hyperliquid L1 / HyperEVM` acima do teto de US$ 2 bi. Ver [relatório](raw/processed/2026-12-24-mev-radar-chains-report.md). Sem bot, sem Etapa 2, sem capital; `v5b`, `v6` e `D-036` intocadas.

## Hipóteses de melhorias para *market making* na Polymarket (2026-12-24)

A pedido do fundador, registradas em [Mercados de Previsão (Polymarket) e Visão Multichain de Motores](wiki/mercados-predicao-multichain.md) (`draft`) quatro variantes técnicas candidatas para um *maker* na Polymarket — cancelamento em sub-segundo com pausa em eventos marcados, captura de *spread* + *inventory skew*, seleção de mercados lentos e *merge* on-chain de `YES + NO` — junto com os limites estruturais preservados (competição/diluição de bolo fixo, dependência de subsídio, teto de capacidade e restrição Web2 de Kalshi/Robinhood). Apenas registro de hipótese: sem alterar critérios ou coleta de `D-036`, sem nova decisão `D-NNN` e com `v5b`/`v6` intocadas.

## Bateria forense `T1–T4` e avaliação do “Pod Shop sintético” para 21/01 (2026-12-24)

A pedido do fundador, registrada em [Teto Estrutural do Copy Trading de Perps e Contradições da v6](wiki/teto-estrutural-copy-perps-hyperliquid.md) a segunda análise técnica do Maximus sobre a hipótese “Pod Shop sintético” (solução estrutural para o problema das quebras de `−100%` de D-024): *notional* travado (`≤ 1×`/pod), *Behavioral Freeze* em `reduce-only` sobre alavancagem ativa ($\Delta L_{\text{ativo}}$), distância normalizada à liquidação ($Z_{\text{liq}}$), limite do Teorema da Parada Opcional / Acoplamento das Caudas e a bateria forense 100% offline `T1–T4` para 21/01 (com ressalva de que a anatomia de alavancagem/*averaging down* de T1 depende dos logs ao vivo de `v5b`/`v6`, e não do `portfolio-perp-pit.json.gz`). Apenas documentação `draft`: sem nova coleta, sem decisão `D-NNN` e com `D-012`, `D-029`, `D-036`, `v5b` e `v6` intocados.

## Hipóteses de execução com identidade de carteira e *alpha skew* na Hyperliquid (2026-12-24)

A pedido do fundador, registrada em [Execução com Identidade de Carteira e Alpha Skew — Hyperliquid](wiki/execucao-identidade-carteira-skew-hyperliquid.md) (página *hub* `draft`, `decisoes: []`) a síntese de quatro mecanismos candidatos para tentar contornar o bloqueio de taxa taker apontado em Ding & Zhai (2026, `arXiv:2608.04373`) — *Alpha-Skewed Market Making* (`ALO` + prioridade L1 de cancelamento), aplicação em *HIP-3 Growth Mode* (taxa 90% menor), filtro de rajadas extremas do Top 1%–5% e camada de execução passiva inteligente para reduzir custos da `v6` — junto com faixas hipotéticas de retorno e pré-requisitos de captura L4 (`100–300 ms`). Conectada a [literatura](wiki/literatura-vetores-2026-12.md), [teto estrutural da v6](wiki/teto-estrutural-copy-perps-hyperliquid.md) e [index.md](index.md) (48 páginas). Apenas hipótese documental: não abre coleta, não cria decisão `D-NNN` e mantém `D-012`, `D-029`, `D-036`, `v5b` e `v6` intocados.

## Plano do Vault de *market making* na Polymarket (D-036, 2026-12-24)

O fundador propôs olhar o lado *maker*, com recompensas, *rebates* e *spread* fora de cripto. A leitura da documentação mostrou o Brasil na lista de restrição da Polymarket e o *rebate* agora por faixas de volume. O fundador respondeu que não opera do Brasil, que qualquer estrutura seria fora do país e que haverá validação jurídica antes de capital. Autorizou registrar a decisão e escrever o [plano](plans/2026-12-24-polymarket-maker-porta.md), para revisar antes da coleta. Nenhum dado de recompensas ou de livro foi consultado.

**Aprovação do plano (mesmo dia):** o fundador aprovou piloto, script com testes e coleta de 24 horas, e corrigiu o mínimo da concorrência na conta favorável: `max((A + B) ÷ 4, maior ÷ 3)` no lugar de `(A + B) ÷ 6`. Pediu *commit* e *push* de tudo ao fim da coleta.

**Resultado (2026-12-25): PARAR.** Bolo de US$ 69.132 por dia fora de cripto e recompensa bruta de 895% ao ano com US$ 1 milhão: as duas etapas passaram. Nos saltos, a perda estimada (2,93% do capital por dia) supera a recompensa (2,45%); a regra pedia o dobro. Com US$ 100 mil a relação seria outra, mas a perda nos mercados pequenos não foi medida. Ver o [relatório](raw/processed/2026-12-24-polymarket-maker-porta-report.md).

## D-034 encerrada e plano de CLV na Polymarket (D-035, 2026-12-24)

O fundador encerrou a D-034 por foco, sem veredito: a BSC passou no critério 1 (US$ 548 mi em dívida) e a coleta parou antes de medir o volume de liquidações. Aprovou também escrever o [plano de CLV](plans/2026-12-24-polymarket-clv.md), offline, para revisar antes de qualquer resultado, e sugeriu pontuar pelo preço do seguidor, conferir o início do jogo e separar carteiras por tamanho de aposta. Combinado: se der PARAR, a tese de índice de especialistas na Polymarket acaba. Só contagens, horários e oscilação por mercado foram conferidos; nenhum CLV de carteira foi calculado.

**Aprovação do plano (mesmo dia):** o fundador aprovou com um ajuste: a nota de seleção usa o CLV bruto, para não premiar quem aposta perto dos extremos, onde a taxa é menor. O veredito continua no CLV líquido. Autorizou publicar script e testes e executar uma única vez.

**Resultado: PARAR.** O seguidor perdeu 1,41¢ por cota (IC 95% −1,65¢ a −1,19¢); antes dos custos, +0,06¢. Carteiras sorteadas foram tão bem quanto as escolhidas. Pelo combinado, a tese de índice de especialistas na Polymarket está encerrada. Ver o [relatório](raw/processed/2026-12-24-polymarket-clv-report.md).

## Porta de entrada da proteção contra liquidação (D-034, 2026-12-24)

O fundador escreveu: "Aprovo registrar como D-034 e executar esta porta de entrada com exatamente esses critérios, usando só dados públicos gratuitos desta máquina local, sem escrever nenhum contrato e mantendo v5b e v6 intocadas na OCI." Pediu dois itens só descritivos: uso real da Amphora Markets e sinais de *looping* ou refinanciamento. A [regra](plans/2026-12-24-antiliquidacao-porta.md) foi registrada antes da contagem.

## Pendle e looping pausados; deságio de fila encerrado (D-033, 2026-12-24)

O fundador escreveu: "Aprovo registrar na D-033 a pausa da Pendle/looping E o encerramento direto da Ideia 1 (deságio de fila) com base nesses dados ao vivo, sem executar aquela coleta. A v5b e a v6 seguem intocadas na OCI." Ver [Deságio de ativos com fila de resgate](wiki/desagio-fila-resgate.md).

Pediu em seguida a leitura crítica e a proposta de porta de entrada para automação de proteção contra liquidação. Está só em discussão.

## Porta de entrada PT/YT na Pendle (D-032, 2026-12-24)

O fundador deixou a Boros na reserva e escreveu: "Aprovo registrar e executar a porta de entrada D-032 para PT/YT na Pendle (1 dia, dados públicos gratuitos desta máquina local, sem olhar retornos ainda […])". Pediu também, de carona, a checagem de existência das taxas de empréstimo na Aave e na Morpho. A [regra](plans/2026-12-24-pendle-pt-porta.md) foi registrada antes da contagem.

**Resultado:** [INCONCLUSIVO](raw/processed/2026-12-24-pendle-porta-report.md). A amostra passa; faltam na lista pública mercados que quebraram, e a capacidade é de US$ 1,08 mi contra os US$ 5 mi exigidos. A decisão sobre a frente cabe ao fundador.

## Tendência diversificada e xyz × io encerradas (D-031, 2026-12-24)

O fundador encerrou as duas frentes de D-030 ([D-031](DECISIONS.md)). Na mesma resposta, pediu uma discussão técnica, sem coleta, sobre um prêmio estrutural na Boros (Pendle, Arbitrum) e alternativas em outras chains, com a condição de não ser arbitragem temporária nem MEV. v5b e v6 intocadas até 19–21/01.

## Duas frentes offline (D-030, 2026-12-24)

O fundador aprovou o commit da pesquisa de literatura e autorizou duas frentes enquanto v5b e v6 seguem intocadas ([D-030](DECISIONS.md)): a rechecagem offline de xyz × io, com [regra](plans/2026-12-24-hip3-xyz-io.md) registrada antes da conta, e a checagem de fonte com o plano de tendência diversificada, que só roda com nova aprovação.

**xyz × io: MORRE.** O io também está em *growth mode* (0,9 bp), mas a diferença capturada uma hora depois é ~0 bp antes de custos; o líquido é −11,4 bps por operação na base ([relatório](raw/processed/2026-12-24-hip3-xyz-io-report.md)). Um desdobramento de SNDK gerou um lucro falso na primeira rodada; corrigido, sem mudar o veredito.

**Tendência diversificada:** há fonte gratuita de futuros com rolagem até mar/2024, conferida contra FRED e EIA. O [plano](plans/2026-12-24-tendencia-diversificada.md) foi escrito sem calcular nenhum retorno.

**Aprovação do teste:** no mesmo dia, o fundador aprovou o plano como está, com até 130 consultas gratuitas desta máquina e a execução em seguida. Pediu uma linha só descritiva com 0% de juro no caixa, sem mudar critério.

**Tendência diversificada: PARAR.** Falha nos quatro critérios: Sharpe 0,01 acima do caixa em 33 anos e queda máxima de 47%. O *funding* medido no xyz consome quase todo o ganho. Nem sem custo algum passaria, porque a queda ainda seria de 31% e o DBMF ganharia de 2020 a 2023. Com 0% de juro no caixa, 0,3% a.a. ([relatório](raw/processed/2026-12-24-tendencia-report.md)).

## Pesquisa de literatura sobre vetores (2026-12-24)

A pedido do fundador, pesquisa na internet, sem MEV, sem teste e sem frente nova. Resultado em [O Que a Literatura Diz Sobre os Vetores](wiki/literatura-vetores-2026-12.md). No caminho apareceu um erro nosso na sonda [HIP-3](wiki/hip3-mercados-hyperliquid.md): a taxa usada era 10× maior que a real na maioria dos mercados do xyz; a tese de diferença de preço entre criadores precisa ser refeita antes de ser citada como descartada.

## Análise do Maximus sobre o teto estrutural da v6 e checklist para 21/01 (2026-12-24)

A pedido do fundador, registrada em [Teto Estrutural do Copy Trading de Perps e Contradições da v6](wiki/teto-estrutural-copy-perps-hyperliquid.md) a análise recebida do Maximus em 2026-12-24: limites de SNR, seleção adversa (`48.354 → 66`) e variância em cauda pesada (`N = 33`); duas contradições da v6 (paradoxo do corte de cauda direita por `1/vol` + travas; e risco de *spot* volátil contra *short* perp em conta unificada, conferido em `v6_index.py`); quatro hipóteses comportamentais alternativas (*markout* residual por fill, posição líquida `spot + perp` / *beta-neutral*, replicação assimétrica e dispersão/convicção); inventário do que é testável offline hoje vs. em 21/01 nos logs da OCI; e ressalvas já verificadas sobre V1, V3, V4 e HLP. Índice atualizado para 45 páginas; nenhuma consulta de API nem alteração em v5b/v6 ou na pausa de pesquisa até 19–21/01.

## Porta de entrada do V4: encerrado (2026-12-24)

Pela regra de [D-029](DECISIONS.md), o V4 está encerrado: 22 *cliffs* de ≥ 2% conhecidos 14 dias antes, contra 200 exigidos. A fonte da época existe, nas capturas da DefiLlama na Wayback Machine, mas falta para ago e set/2024. Somando lotes mensais seriam 227, mas isso trocaria a definição depois do resultado e viraria um fator de diluição. Nenhum retorno foi olhado. Pesquisa pausada até as leituras de v5b e v6 em 19–21/01. [Relatório](raw/processed/2026-12-24-unlocks-porta-report.md).

## Porta de entrada do V4, *token unlocks* (D-029) (2026-12-24)

Depois de discutir os vetores propostos pelo Maximus, o fundador descartou V1 e V3 e autorizou só a porta de entrada do V4 ([D-029](DECISIONS.md)). A [regra de contagem](plans/2026-12-24-unlocks-porta-entrada.md) foi registrada antes de contar. A fonte são as capturas da página pública de *unlocks* da DefiLlama na Wayback Machine.

## Previsão de quebra e Frente B encerradas (D-028) (2026-12-24)

O fundador encerrou a previsão de quebra de vaults e, na mesma resposta, a Frente B inteira (risco, sobrevivência e transparência de vaults e HIP-3), sem validação de demanda ([D-028](DECISIONS.md)). O foco segue em um motor de geração de retorno, não em produto de relatórios. v5b e v6 intocadas até 19–21/01.

## Sobrevivência de vaults: PARAR (2026-12-24)

Executado o teste de [D-027](DECISIONS.md), com zero consultas. O modelo captura 42,4% das quebras em 12 semanas com 20% de alertas (exigido ≥ 50%) e ganha só +2,3 pp da regra "queda > 30%" (exigido ≥ 10 pp; IC −11,3 a +15,4). Quase um terço das quebras parte de vaults a menos de 10% do pico. Notas à parte: os *makers* de 2025 parecem em maioria no azul em 2026, sem estabilidade demonstrada; a maior queda do HLP foi de −5,9% em 2023, e a série quinzenal não mede a cauda. A frente aguarda a decisão do fundador. [Relatório](raw/processed/2026-12-24-vaults-sobrevivencia-report.md).

## Sobrevivência de vaults: plano pré-registrado (D-027) (2026-12-24)

O fundador aprovou o teste de antecipação de quebra dos *User Vaults* e a nota descritiva de *makers* da Polymarket e cauda do HLP, tudo offline ([D-027](DECISIONS.md)). Ele pediu para conferir se a queda seria medida na cota do depositante; a proposta falava em pico do PnL, e o [plano](plans/2026-12-24-vaults-sobrevivencia.md) passou a usar a cota por Modified Dietz nos sinais e no desfecho. Plano, código e testes commitados antes de rodar nos dados.

## Polymarket: sonda de carteiras informadas encerrada (D-026) (2026-12-24)

O fundador aprovou encerrar a D-025 como PARAR ([D-026](DECISIONS.md)), depois de uma rodada de discussão com checagem 100% offline. O [relatório](raw/processed/2026-12-23-polymarket-carteiras-report.md) ganhou uma revisão datada: a leitura de que o atraso custa caro foi corrigida (com trava de 5¢–95¢, +7,6% a +1 min e +6,3% a +5 min), a sugestão de *shadow* a +30 s foi retirada e as lacunas técnicas foram anotadas. O viés de `NO` fora de esportes perde dinheiro quando ponderado por dólar em 4 de 5 períodos. Nenhuma consulta, coleta ou plano novo; v5b e v6 intocadas.

## Polymarket: coleta e veredito da sonda de carteiras informadas (D-025) — PARAR (2026-12-23)

Foram 11.020 consultas de só leitura: 87 deram 503 de tempo esgotado, nenhuma deu 429, e 3 mercados e 4 carteiras foram pulados como falhos. A coleta começou na OCI, que travou por falta de memória na etapa de histórico e foi reiniciada; a v5b e a v6 voltaram ativas. Com a aprovação do fundador, terminou na máquina local com 3 *workers* (Emendas 3–4).

De 851 carteiras ranqueadas, o filtro de *market maker* excluiu ~2/3 do topo. Ficaram 48 informadas e 34 no controle. No teste de 2026, o seguidor a +5 min das informadas ganhou +4,5% por aposta, com intervalo de 95% de −4,9% a +14,9%, contra −7,9% do controle. Pelo critério pré-registrado, o veredito é **PARAR**. A frente aguarda a decisão do fundador. [Relatório](raw/processed/2026-12-23-polymarket-carteiras-report.md).

## Hipótese de monopólio em duas camadas para vaults de mercados de previsão (2026-12-23)

A pedido do fundador, registrada em [Vaults e Índices de Especialistas em Mercados de Previsão](wiki/vaults-especialistas-mercados-previsao.md) a hipótese estratégica em duas camadas sobre a Polymarket V2 (Polygon EVM): (1) um Vault-Bandeira único `ERC-7540` com token líquido (efeito de rede de liquidez, yield descorrelacionado, proteção anti-*front-running* de NAV e `depositCap` escalonado); e (2) extensão futura opcional de *User Vaults* dos próprios usuários (modelo dual análogo a `HLP` + *User Vaults*), com separação estrita do token-bandeira e transparência radical de sobrevivência herdada da lição empírica de D-023/D-024. Hipótese pura, condicionada ao resultado da sonda D-025 e de eventual *shadow* ao vivo; sem nova decisão selada, contrato ou capital.

## Referências — vaults de especialistas em mercados de previsão (2026-12-23)

A pedido do fundador, salvo em [Vaults e Índices de Especialistas em Mercados de Previsão](wiki/vaults-especialistas-mercados-previsao.md) o levantamento das ofertas ZEIT, Polythemes, Gizmolab e Polymarket Analytics, com fontes dos provedores, especificação ERC-7540 e limitações. Nenhuma combinação completa de índice de especialistas, ERC-7540 e liquidez secundária foi verificada; não há decisão de produto ou autorização de capital decorrente do registro.

## Polymarket: Etapa 0 e Emenda 1 (2026-12-23)

A Etapa 0 usou 52 de 60 consultas, desta máquina local: 49 OK, 2 erros de parâmetro meus e 1 erro do servidor. Houve um desvio, relatado: segui depois do primeiro 422. A regra de parada foi refeita com o fundador. Achados:
- há muito mais mercados que o previsto (com volume ≥ US$ 500 mil, ~7.800 em 2025 e ~33.000 em 2026, quase tudo esportes);
- a lista `CLOSED` deixa de fora as perdedoras não resgatadas (num mercado, 39 posições e US$ 16 mil de custo), então o ranking precisa juntar `CLOSED` e `REDEEMABLE`;
- os negócios de um mercado levam de 1 a ~350 páginas (mediana ~5);
- preços fora de 5¢–95¢ somam ~11% das posições.

A [Emenda 1](plans/2026-12-23-polymarket-carteiras-informadas.md) fixa, antes de qualquer ranking:
- volume ≥ US$ 500 mil;
- amostra de 1.000 mercados de 2025, depois histórico por carteira;
- ranking por retorno de segurar até o fim, só entre 5¢ e 95¢;
- seguidor no primeiro BUY *taker*.

Nova estimativa: ~11–13 mil consultas, que pedem aprovação.

## Polymarket: plano da sonda de carteiras informadas (D-025) (2026-12-23)

O fundador descartou o teste de recém-listadas (a resposta já estava dada pelo fator tamanho e pelo pré-lançamento) e aprovou o plano de uma sonda de só leitura na Polymarket ([D-025](DECISIONS.md)), com três cuidados: separar *market makers* e bots de liquidez, focar em carteiras recorrentes (as novas só anotadas como possível *insider*) e medir o preço do seguidor de 1 a 5 minutos depois. O [plano](plans/2026-12-23-polymarket-carteiras-informadas.md) foi pré-registrado antes de qualquer consulta, a partir da documentação oficial da API: `taker_only` permite medir a fração *maker*; o histórico de preço de 1 a 5 minutos não fica guardado, então o preço do seguidor sai dos negócios seguintes; e há posições encerradas por mercado. Estimativa a priori: 5 mil a 15 mil consultas. A Etapa 0 (≤ 60 consultas) refaz a conta e pede aprovação. A frente de risco e sobrevivência de vaults e HIP-3 fica no radar.

## Sonda exploratória dos mercados HIP-3 (2026-12-23)

A pedido do fundador, sem plano pré-registrado e sem decisão nova: 93 consultas gratuitas `/info` desta máquina local, todas 200, peso 5.142. Os brutos ficam fora do git, com `manifest.json`. Resultado em [Mercados HIP-3](wiki/hip3-mercados-hyperliquid.md): 6 de 10 criadores mortos; o xyz domina (US$ 2,5 bi por dia, spread de 0,1 a 0,7 bps); a taxa é ~2× e a margem é separada por criador. As três teses (*funding* torto, mesmo ativo entre criadores, bolsa fechada) não deixam ineficiência que pague custo e liquidez. O efeito de fim de semana se inverteu fora da amostra. Na mesma rodada, com zero consultas, foram descartados os picos de *funding* por hora (lado negativo já precificado, lado positivo pequeno) e o pré-lançamento.

## Índice curado de *User Vaults* encerrado (D-024) (2026-12-23)

O fundador aceitou o PARAR do [índice curado de vaults](raw/processed/2026-12-23-hyperliquid-vault-index-report.md) e encerrou a frente ([D-024](DECISIONS.md)). Os brutos (52,2 MB) seguem fora do git, com `manifest.json`. Na mesma resposta, autorizou uma sonda exploratória de só leitura dos mercados HIP-3 (~50–100 consultas desta máquina local), depois da checagem em disco que descartou os picos de *funding* por hora (lado negativo já precificado, lado positivo pequeno demais) e a sondagem de pré-lançamento.

## Índice curado de *User Vaults*: PARAR (2026-12-23)

Executado o teste de [D-023](DECISIONS.md) desta máquina local: 1 GET da lista de vaults e 1.255 consultas `vaultDetails` (piloto de 2), todas 200, nenhum 429. Os brutos (52,2 MB) ficam fora do git, com `manifest.json`. Duas emendas antes da simulação: a contagem de coleta (1.254 vaults, 623 fechados) e o tratamento dos vaults fechados, que seguem com pontos de valor 0. De abr/2024 a nov/2026, depois de 10% para o líder e 1% + 5% do Meta-Vault: V0 −76,2%, V1 −29,6% e V2 −24,9% a.a., contra +17,2% a.a. do HLP (Sharpe 2,48). **PARAR**. O diagnóstico com `allowDeposits` e o recálculo por Modified Dietz semanal (−14% a −56%) confirmam; um terceiro método (Δ PnL semanal / valor inicial) deu artefato por depósitos sobre contas quase vazias e foi documentado. [Relatório](raw/processed/2026-12-23-hyperliquid-vault-index-report.md).

## Índice curado de *User Vaults* autorizado (D-023) (2026-12-23)

O fundador abriu uma frente nova *kill-fast* ([D-023](DECISIONS.md)): testar se um Meta-Vault na HyperEVM, escolhendo *User Vaults* por regras point-in-time (V0/V1/V2) e pagando taxa dupla, bate 100% no HLP. O [plano](plans/2026-12-23-hyperliquid-vault-index.md) foi pré-registrado antes de baixar qualquer dado. Fixa o retorno mensal por Δ PnL / valor médio, o *high-water mark* aproximado, a elegibilidade e a leitura do critério. Como `allowDeposits` só mostra o estado de hoje, a rodada que decide não usa esse filtro, para não excluir os vaults que fecharam; a versão com filtro sai como diagnóstico.

## Arbitragem de *funding* entre exchanges encerrada (D-022) (2026-12-23)

O fundador leu a queda do *spread* entre Hyperliquid e Binance (|*spread*| mediano de 25,7% a.a. em 2023 para 5,3% em 2026) como sinal de que o prêmio já foi arbitrado por operadores profissionais. Encerrou a frente de D-021 ([D-022](DECISIONS.md)), sem Etapa B nem ajustes, a partir do [relatório](raw/processed/2026-12-23-funding-cross-exchange-report.md) INCONCLUSIVO. Os brutos da Binance (23,1 MB) seguem fora do git, com `manifest.json`. v5b e v6 seguem intocadas na OCI.

## Arbitragem de *funding* Hyperliquid × Binance: INCONCLUSIVO (2026-12-23)

Executada a Etapa A de [D-021](DECISIONS.md), com o script `tools/hyperliquid/funding_xex.py` e os testes commitados antes da coleta. Hyperliquid: zero consultas. Binance, desta máquina local: piloto BTC (5 consultas; taxas de 8 h), 153 consultas de velas e 687 de *funding*, total de 845 (838 com 200 e 7 símbolos inexistentes), sem 429. Os brutos ficam fora do git, com `manifest.json`. Das 154 moedas do Top 30, 146 passaram na identidade por preço. De 2023-05-14 a 2026-12-21, em 1,0×: X1 maker +17,0% a.a. e X2 maker +15,1%, com metades e anos positivos; X1 taker +7,1% e X2 taker +8,8%, com a segunda metade negativa. Nada passou dos 20% (maker) nem dos 15% (taker), e o maker ficou acima do piso de PARAR: **INCONCLUSIVO**. O |*spread*| mediano caiu de 25,7% a.a. (2023) para 5,3% (2026), e 2025–2026 ficaram perto de zero no maker. A Etapa B não é justificada sem PASSAR. [Relatório](raw/processed/2026-12-23-funding-cross-exchange-report.md).

## Arbitragem de *funding* entre exchanges autorizada (D-021) (2026-12-23)

Junto com o encerramento do fator tamanho (D-020), o fundador abriu uma frente nova *kill-fast* ([D-021](DECISIONS.md)): medir de 2023 a 2026 o *spread* de *funding* perp × perp entre a Hyperliquid (cache em disco, zero consultas novas) e a Binance Futures (Bybit se houver bloqueio), com as regras X1/X2, custos de 12 e 40 bps nas 4 pernas e eficiência de 0,67× e 1,0×. O [plano](plans/2026-12-23-funding-cross-exchange.md) foi pré-registrado antes de baixar qualquer dado da 2ª exchange. Fixa o mapeamento de símbolos, a conferência de identidade por preço (mediana ≤ 2%) e a leitura do critério. Medido antes, só na estrutura do cache: o Top 30 point-in-time teve 154 moedas, e o cache da Hyperliquid cobre ~74% dos dias-moeda do Top 30 em 2024–2026 e ~50% em 2023.

## Hyperliquid — fator tamanho encerrado (D-020) (2026-12-23)

O fundador aceitou o veredito PARAR do [fator tamanho G1/G2](raw/processed/2026-12-23-hyperliquid-fator-tamanho-report.md), sem usar o recorte 2024–2026 escolhido depois do resultado, e encerrou a frente ([D-020](DECISIONS.md)). Os 216 arquivos brutos de *funding* (35,3 MB) seguem fora do git; o `manifest.json` guarda contagem e SHA-256 (agregado `7136e718…`). Nenhuma frente nova abre sem aval do fundador. v5b e v6 seguem intocadas na OCI.

## Hyperliquid — fator tamanho G1/G2: PARAR por margem estreita (2026-12-23)

Coleta aprovada pelo fundador, desta máquina local, com teto de 960 de peso por minuto: 2.679 consultas de *funding* (piloto de 17 e mais 2.662), todas HTTP 200, de 09:24 a 11:37 de Brasília. Os 216 arquivos brutos novos ficam fora do git, com `manifest.json` (SHA-256). Análise de jun/2023 a dez/2026 (1.299 dias, 44 trocas, 214 moedas na faixa 31–70). No custo base, G1 e G2 deram +10,4% a.a. com Sharpe 0,55, queda máxima de −24% e 2 de 4 anos positivos (2023 −17%, 2026 −2% a −5%): **PARAR** pelo Sharpe < 0,6. A ponta vendida rendeu +36 pp, e as referências BTC e 25/25 ficaram perto de zero com quedas de −68% e −42%. Achado: 51 moedas da faixa não têm *funding* na API em parte de 2023, apesar de terem velas (4.982 posição-dias contados como zero). Preenchendo essa lacuna, a G2 iria no máximo a INCONCLUSIVO, nunca a PASSAR. A emenda do plano foi corrigida. [Relatório](raw/processed/2026-12-23-hyperliquid-fator-tamanho-report.md).

## Camada DeFi realtime na HyperEVM — Wrapper Líquido vs. Splitter Contínuo (2026-12-23)

A pedido do fundador, criada a página atômica draft [Camada DeFi Realtime na HyperEVM — Wrapper Líquido vs. Splitter Contínuo](wiki/camada-defi-realtime-hyperliquid.md), atualizados [estrategia-negocio-cascata-escolhas.md](wiki/estrategia-negocio-cascata-escolhas.md), [index.md](index.md) (42 páginas) e este log. Detalha mecânica, vantagens e riscos dos dois modelos contínuos (*realtime*, sem vencimento) para Vaults perpétuos — preferindo o Modelo 1 (Wrapper `ERC-4626/7540` + crédito/*looping*) ao Modelo 2 (splitter estilo *f(x) Protocol*) por menor risco de contrato, valor imediato sem equilíbrio bilateral artificial e maior efeito de rede de composabilidade.

## Estratégia de negócio — Cascata de Escolhas e Monopólio (2026-12-23)

A pedido do fundador, criada a página draft [Estratégia de Negócio — Cascata de Escolhas e Monopólio](wiki/estrategia-negocio-cascata-escolhas.md) com as imagens de referência salvas em `maelstrom-docs/wiki/assets/` (`cascade-of-choices.jpg` e `thiel-monopolies-narratives.png`), atualizados [index.md](index.md) (41 páginas) e este log. Registra como hipótese empresarial (sem alterar D-007/D-009 nem autorizar capital ou lançamento) a aspiração de ≥ US$ 20k/mês *on-chain*, a escolha de nicho em cofres quantitativos auditáveis (Hyperliquid/HyperEVM), a vantagem competitiva combinando pesquisa quantitativa + *smart contracts*/auditoria + transparência radical, as 5 competências críticas, o *scorecard* semanal e a seção de evolução para infraestrutura DeFi (contrastando lastro produtivo de RWA com subjacente perpétuo/especulativo, preferindo modelos *realtime* sem vencimento — cota líquida `ERC-4626` + *looping* ou splitter contínuo estilo *f(x) Protocol* — sobre `PT/YT` por temporada).

## Hyperliquid — fator tamanho: emenda antes da coleta e correção no *funding* (2026-12-23)

Ao estimar o *funding* faltante para o [fator tamanho](plans/2026-12-23-hyperliquid-fator-tamanho.md), sem simular nada, apareceram três fatos. A API só tem *funding* a partir de 2023-05-12. Até 2023-06-07, guarda taxas de 8 h. O coletor deixava de fora a taxa da última hora no último dia de cada intervalo, porque ela vence alguns milissegundos depois das 00:00; isso foi corrigido em `fetch_days`. Os relatórios de [momentum fora da amostra](raw/processed/2026-12-22-hyperliquid-momentum-oos-report.md) e [momentum lento](raw/processed/2026-12-23-hyperliquid-momentum-lento-report.md) ganharam uma nota de correção: de 2023-01-30 a 2023-05-11 o *funding* contou como zero. O efeito estimado vai de ~3 pp a ~17 pp no extremo, e os vereditos não mudam. Orçamento da coleta do fator tamanho: 214 moedas na faixa 31–70 (50 delistadas), ~2.917 consultas, ~124.600 de peso, ~4 h; aguarda aprovação do fundador.

## Hyperliquid — fator tamanho aberto (D-019) (2026-12-23)

O fundador abriu uma frente nova e separada ([D-019](DECISIONS.md)), sem alterar D-012 nem D-018: testar de 2023 a 2026 a compra de BTC e ETH contra a venda de uma cesta igual das altcoins nas posições 31–70 por volume de 30 dias (G1), e a mesma carteira sem vendidos com *funding* de 7 dias abaixo de −20% a.a. (G2), trocando a cada 30 dias. O [plano](plans/2026-12-23-hyperliquid-fator-tamanho.md) foi pré-registrado antes de baixar o *funding* faltante. Medido só na estrutura das velas: a faixa 31–70 fica completa a partir de 2023-06-01, primeiro dia com 70 moedas elegíveis.

## Hyperliquid — momentum lento S1/S2: PARAR, frente de momentum encerrada (2026-12-23)

Executado o teste final offline de [D-018](DECISIONS.md), com zero consultas, depois de conferir os 355 arquivos brutos contra o `manifest.json`. O script `tools/hyperliquid/momentum_slow.py` e os testes foram commitados antes da execução, e as análises anteriores ficaram idênticas byte a byte após a generalização de `momentum.py`. De 2023-01-31 a 2026-12-21 (1.420 dias), no custo base: S1 +5,4% a.a., Sharpe 0,32, 2 de 4 anos positivos, FARTCOIN com 79% do ganho; S2 +6,2% a.a., Sharpe 0,35, 2 de 4 anos positivos. No maker, S1 +11,3% e S2 +12,2% (Sharpe ≤ 0,52). Giro ~146× em 4 anos. Nenhuma rota passou e S2 não ficou candidata a shadow: **PARAR**, e a frente de momentum fica encerrada. *Funding* faltante (857 posição-dias na S2) foi contado como 0, e o pior caso estimado não muda o veredito. [Relatório](raw/processed/2026-12-23-hyperliquid-momentum-lento-report.md).

## Hyperliquid — momentum lento autorizado (D-018) (2026-12-23)

O fundador autorizou um único teste final offline de momentum lento ([D-018](DECISIONS.md)), com zero consultas e sobre os 27,2 MB já coletados: S1 (M2 no Top 10 com retorno de 30 dias e troca a cada 14 dias) e S2 (3 compradas no Top 10 contra 5 vendidas nas posições 11–20, marcada como hipótese pós-diagnóstico, que no máximo aprova um shadow futuro). Sem busca em grade. Se S1 não passar e S2 não for candidata, a frente de momentum é encerrada. O [plano](plans/2026-12-23-hyperliquid-momentum-lento.md) foi pré-registrado antes de qualquer simulação.

## Registro exploratório — Mapa de caminhos alternativos pós-`v6` (2026-12-22)

A pedido do fundador, adicionada a seção de hipóteses conceituais pós-`v6` em [Motor Consolidado Multi-Bloco](wiki/motor-consolidado-multibloco-hyperliquid.md) sem alterar `D-012` nem `D-015`: caso `v5b` e `v6` falhem nos 30 dias, evita-se uma `v7` incremental de copy contínuo e mapeiam-se três rupturas distintas para eventual decisão explícita futura — (1) Força Relativa Assimétrica Lenta + execução *maker* (testável *offline* nos 27,2 MB de 2023–2026 já coletados), (2) Sniper de Confluência Rara + Alta Convicção (avaliável nos logs de 30 dias de `v5b`/`v6`) e (3) mudança de arena para [Mercados de Previsão (Polymarket)](wiki/mercados-predicao-multichain.md) ou produto/infraestrutura via [Builder Code](wiki/monetizacao-hyperliquid.md). Nenhuma coleta, código ou reabertura autorizada.

## Registro exploratório — Mercados de previsão (Polymarket) e visão multichain de motores (2026-12-22)

A pedido do fundador, criada a página hub draft [Mercados de Previsão (Polymarket) e Visão Multichain de Motores](wiki/mercados-predicao-multichain.md) e atualizados [Motor Consolidado Multi-Bloco](wiki/motor-consolidado-multibloco-hyperliquid.md), [Arquitetura do Sistema](wiki/arquitetura-sistema.md) e [index.md](index.md) (40 páginas). Documentadas estritamente como hipóteses (sem nova coleta, código, teste ou capital): priorização de concluir primeiro a tese de perpétuos na Hyperliquid (`v5b`, `v6` e eventual teste offline de M2 lenta / força relativa assimétrica se autorizado); eventual Motor 2 futuro em mercados de previsão *on-chain* (Polymarket/Polygon via *capped vault* `ERC-4626`/`ERC-7540`, `ERC-1271` e arbitragem/*market making* de baixa capacidade, diferenciando de Kalshi e de apostas direcionais); evolução arquitetural *Hub-and-Spoke* (Meta-Vault único roteando capacidade sobre cofres isolados em 3 fases, além da alternativa sem *bridge* via mercados `#` nativos da HyperCore); e a distinção entre alavancagem de mercado e o multiplicador de negócio de Vaults (`5%` *skin in the game* + `10%` fee = `2,9×`) e *Builder Codes*. D-007, D-009, D-012, D-015 e D-017 permanecem seladas e inalteradas.

## Hyperliquid — momentum fora da amostra: relatório completo com Top 20 (2026-12-22)

Coletado o complemento de *funding* do Top 20 (929 consultas, todas HTTP 200, sem 429; 120 moedas sem dia faltante) e fechado o [relatório](raw/processed/2026-12-22-hyperliquid-momentum-oos-report.md). O veredito oficial do Top 10 não mudou: **PARAR** (M1 −5,7% a.a., M2 +1,1% a.a. no custo base). No Top 20 (diagnóstico), M1 −13,1% e M2 −26,1% a.a.; a ponta vendida da M2 passa a render +14,4 pp em 4 anos, enquanto a comprada perde −22,6 pp, ambas antes dos custos. Dados brutos (235 velas e 120 *funding*, 27,2 MB) fora do git; `manifest.json` registra SHA-256 por arquivo. Nenhum ajuste rodado; momentum lento aguarda decisão do fundador. Total de consultas do teste: 1.927 (1 + 2 + 233 + 762 + 929).

## Hyperliquid — momentum fora da amostra: veredito oficial PARAR (2026-12-22)

Coleta desta máquina local, toda com HTTP 200 e sem 429: `meta` (1 consulta), velas diárias de 235 perps (2 no piloto e 233 no restante; as 58 delistadas devolveram histórico) e *funding* do Top 10 (762 consultas, de ~812 páginas estimadas para 76 moedas). Universo point-in-time a partir de 2023-01-30, avaliado em 1.421 dias. No custo base: M1 −5,7% a.a. (Sharpe 0,07), M2 +1,1% a.a. (Sharpe 0,20). **PARAR.** No diagnóstico com custo maker, a M2 deu +14,8% a.a. (Sharpe 0,57), positiva nos 4 anos. O complemento do Top 20 (diagnóstico, ~800 páginas estimadas) está em coleta; o relatório sai depois dele. Por decisão do fundador, os dados brutos (`candles/`, `funding/`) ficam fora do git, rastreados por `manifest.json`.

## Hyperliquid — panorama ao vivo dos Vaults de referência (2026-12-22)

A pedido do fundador, registrada em [Vaults de Referência na Hyperliquid](wiki/vaults-referencia-hyperliquid.md) a radiografia somente leitura dos vaults públicos em 2026-12-22 (`stats-data.hyperliquid.xyz/Mainnet/vaults` + `vaultDetails`/`clearinghouseState` dos 4 maiores independentes positivos): 9.482 criados, 3.013 abertos, 66 com TVL ≥ US$ 100 mil (mediana de APR +0,9%, metade ≤ 0%, HLP a +8,4%). Os maiores independentes lucrativos operam com alavancagem bruta baixa (0,01×–1,41×), combinando força relativa *long/short* (líderes comprados contra cesta pulverizada de 35–40 altcoins fracas em *short*) ou tendência *long/short* em BTC.

## Hyperliquid — momentum fora da amostra autorizado (D-017) (2026-12-22)

O fundador autorizou reabrir a pesquisa só para testar as mesmas M1/M2 de 2023 a 2026 com universo point-in-time ([D-017](DECISIONS.md)). O [plano](plans/2026-12-22-hyperliquid-momentum-oos.md) foi pré-registrado antes da coleta, que roda desta máquina local. Para reaproveitar a simulação, `tools/hyperliquid/momentum.py` passou a aceitar universo por dia; refeita a análise dos 192 dias, os números ficaram idênticos (zero diferenças), só com o detalhamento por ano acrescentado.

## Hyperliquid — tendência e momentum: PASSAR pela M2, com ressalvas (2026-12-22)

Último teste kill-fast offline pedido pelo fundador (zero consultas, OCI intocada). Plano pré-registrado (`e888f6e`), script e testes commitados antes da rodada (`e1e729b`): `tools/hyperliquid/momentum.py` (7 testes). Janela de 192 dias (2026-06-13 a 2026-12-21, depois de 14 dias de aquecimento), custo base.
- **M2 (força relativa):** +62,9% a.a. (+29,3% no período), Sharpe 1,53, metades +9,9% / +141,5%, maior moeda 28%. **PASSAR.**
- **M1 (tendência por moeda):** +77,6% a.a., mas a primeira metade foi −14,0%; não passa.
- **Referências:** BTC −54,7% a.a.; cesta das 10 +37,5% (metades +238,8% / −44,2%).
- **Ressalvas:** o ganho está concentrado na segunda metade e, na M2, na ponta comprada (+40,4 contra −3,2). O custo pessimista derruba a M2 para Sharpe 0,77. O universo tem viés de sobrevivência e a janela é curta. Com 1 dia de atraso o resultado não piora, o que pesa contra informação do futuro no teste.

PASSAR, pelo plano, só justifica um teste fora da amostra numa janela maior ou em shadow, que exige autorização. Ver [relatório](raw/processed/2026-12-22-hyperliquid-momentum-report.md).

## Hyperliquid — carry de funding encerrado (D-016) e plano de momentum (2026-12-22)

O fundador registrou o encerramento do carry de *funding* delta-neutro neste regime como [D-016](DECISIONS.md). Também pediu um último teste kill-fast 100% offline, de tendência e momentum nos mesmos 10 perps já salvos. O [plano](plans/2026-12-22-hyperliquid-momentum.md) foi pré-registrado antes da análise, com zero consultas à API; v5b e v6 intocadas.

## Hyperliquid — carry de funding delta-neutro: PARAR (2026-12-22)

A pedido do fundador, depois de D-015, foi feito um teste kill-fast 100% offline (zero consultas, OCI intocada) sobre o *funding* já salvo das 10 moedas da etapa A do Bloco 2. O plano foi pré-registrado (`94b1a9c`); a emenda ao F1 contra o vaivém foi feita antes da rodada (`ad6e018`). Script `tools/hyperliquid/funding_carry.py` (5 testes).
- **Resultado no custo maker, sobre o capital total:** melhor de 5,9% a.a. (F2 nas 10 moedas, 0,67×) e 5,0% no Core 4 (F0, 0,67×). Nenhuma combinação passou de 8%. **PARAR.**
- **Leitura:** o *funding* médio das moedas principais ficou entre 5% e 11% a.a. sobre o nocional, e a eficiência de capital de 0,50 a 0,67× derruba esse valor. O custo de giro pesa pouco no F0. O INIT (−102% a.a.) mostra o risco de cauda.

Ver [relatório](raw/processed/2026-12-22-hyperliquid-funding-carry-report.md). Por D-015, as demais frentes seguem pausadas; v5b e v6 intocadas.

## Hyperliquid — Bloco 2 encerrado e pesquisa pausada (2026-12-22)

O fundador aprovou o encerramento formal do Bloco 2 sem abrir a etapa B, registrado em [D-015](DECISIONS.md), e pausou novas frentes de pesquisa: com o Bloco 3 (D-014) e o Bloco 2 (D-015) encerrados, só a v5b e a v6 seguem rodando, intactas, na OCI até as leituras programadas (D-012/D-013).

## Hyperliquid — Bloco 2, etapa A: PARAR (2026-12-22)

O fundador aprovou o plano do Bloco 2 e a etapa A desta máquina local (IPv4 distinto da OCI), com dois diagnósticos descritivos extras: horizonte de 1 h e separação entre choques de queda e de alta. Também fixou a etapa B, se viesse, em 150 voláteis + 150 de controle, na OCI. Script `tools/hyperliquid/bloco2_events.py` (5 testes).
- **A0** (0 consultas): voláteis × BTC do mês seguinte com correlação +0,17 em 18 meses; sem sinal contrário.
- **A1** (121 consultas, todas 200, sem 429, R$ 0): choques de 1 h ≥ 3σ em 10 perps de 2026-06-27 a 2026-12-22. Média líquida base em 24 h de −49 bps (B0, 529 eventos) e −92 bps (B1, 137 eventos). **Veredito PARAR.** A etapa B não é aberta.
- **Diagnóstico:** queda +83 bps (IC com zero, um dia = 53% do ganho), alta −159 bps (IC abaixo de zero).

Ver [relatório](raw/processed/2026-12-22-hyperliquid-bloco2-stage-a-report.md). v5b e v6 intocadas.

## Hyperliquid — Bloco 2: protocolo kill-fast em draft (2026-12-22)

A pedido do fundador, desenhado sem coleta o [plano do Bloco 2](plans/2026-12-22-hyperliquid-bloco2-pos-cascata.md) (pós-cascata de liquidações e manada de contas voláteis). Etapa A offline e barata: estudo de eventos de choques de 1 h em 10 perps com velas e *funding* (~110 consultas locais), contra B0 (só preço) e B1 (*funding* extremo), com PASSAR/PARAR pré-registrado. Etapa B, só se A passar: 21 dias de fotos de `clearinghouseState` de até 300 contas voláteis (~130 de peso/min; pior caso somado com v5b e v6 ~700/min). Nada foi coletado; aguarda aprovação.

## Hyperliquid — Bloco 3 encerrado: faixa média da sonda de migração (2026-12-22)

A pedido do fundador, a mesma sonda *kill-fast* rodou desta máquina local (IPv4 distinto da OCI) em 20 contas sorteadas (semente `20261222`) de 123 com PnL perp entre US$ 200 mil e US$ 1 milhão que saíram no lucro; 73 consultas, todas HTTP 200, sem 429, R$ 0, v5b e v6 intocadas. 12/20 transferiram internamente, mas dos 15 maiores destinos (90% do valor) só 2 estão ativos e lucrativos, ambos já no leaderboard, e 0/2 passaram na copiabilidade da v5b. Com 0 aprovados nas duas faixas, o Bloco 3 foi encerrado como "rastreável mas sem *swing* copiável", conforme regra do fundador. Script `tools/hyperliquid/migration_probe.py`; dados em [probe-mid20.json](raw/processed/2026-12-22-hyperliquid-migration-probe/probe-mid20.json); ver [Troca de Carteiras](wiki/troca-carteiras-hyperliquid.md).

## Hyperliquid — sonda *kill-fast* do grafo de migração (2026-12-22)

Autorizada pelo fundador e executada desta máquina local (IPv4 distinto da OCI; 107 consultas, todas HTTP 200, zero 429, R$ 0; v5b e v6 intocadas):
- Selecionadas as top 20 entre 155 contas do cache local com lucro perp ≥ US$ 200 mil que zeraram o saldo perp sem quebrar.
- **9 de 20 (45%)** enviaram capital diretamente para outras carteiras internas da Hyperliquid (`send`, `subAccountTransfer`, `spotTransfer`); 3 foram para a bridge HyperEVM (`0x2000…`); 8 fizeram saque externo (`withdraw`).
- Entre 15 destinos checados (fora o HLP Vault), **6 estavam ativos e lucrativos**, sendo **5 fora do leaderboard público (`inLB = False`)** — destaque para `0xa3b4d5d5…` (US$ 1,76 mi, +US$ 1,58 mi) e `0xc1da911d…` (US$ 1,58 mi, +US$ 345 mil), ambas financiadas por `0x6df99d59…` em dezembro/2026.
- Na checagem de copiabilidade da v5b, **0 de 6 passaram** (sem ciclos fechados de *swing* em 30 dias; as posições abertas relevantes eram 100% *short*, ~US$ 31,4 mi em BTC/ETH/HYPE/BCH, sugerindo *position trading* longo ou *hedge/basis* externo).
- Ver detalhes em [Troca de Carteiras e Traders que Somem](wiki/troca-carteiras-hyperliquid.md) e dados brutos em [probe-top20.json](raw/processed/2026-12-22-hyperliquid-migration-probe/probe-top20.json).

## Hyperliquid v6 — serviço no ar (2026-12-22)

Com autorização do fundador, `maelstrom-shadow-v6.service` foi instalado e habilitado na OCI (`~/maelstrom-v6`, `python3 -m tools.hyperliquid.v6_index run`, `Restart=always`), iniciando às 16:29 UTC com a [watchlist](plans/2026-12-22-hyperliquid-v6-watchlist.json) `8d0f502e…` (66 traders). Antes de subir, o log de requisições em memória do motor passou a ter limite de 2.000 entradas, para não crescer em 30 dias. Primeiro ciclo: spot lido às 16:30, 38 trades simulados, primeiro rebalanceamento e `mark` às 16:31; segundo ciclo (spot 16:36, rebalanceamento e `mark` 16:37) sem trades por estar dentro dos limiares. Sem erros nem HTTP 429. Exposição inicial 50% (aquecimento): bruto/líquido de US$ 934/−564 (A), US$ 1.922/−740 (B) e US$ 1.560/+813 (C) sobre US$ 10 mil. v5b intacta (mesmo PID, 0 reinícios, sem eventos de erro).

## Hyperliquid v6 — saldo efetivo e lista congelada (2026-12-22)

O fundador escolheu medir o saldo de cada trader como `accountValue` perp + stablecoins USD do spot (USDC, USDT0, USDE, USDH; com sinal, empréstimo reduz) no corte de US$ 10 mil e na exposição do motor, mantendo o teto de 3× sobre esse saldo. O motor relê o spot a cada 5 minutos, com cache entre leituras; teto do cliente da v6 subiu de 360 para 420 (v5b + v6 longe de 1.200). O peso de `spotClearinghouseState` no `ProbeClient` foi corrigido para 2. Segundo `freeze` às 16:26 UTC, 142 consultas sem erro: 67 de 71 mantidas, **33 no índice e 33 no controle**, [watchlist](plans/2026-12-22-hyperliquid-v6-watchlist.json) selada (`8d0f502e…`). O serviço da v6 não foi iniciado; v5b intacta.

## Hyperliquid v6 — triagem completa, congelamento pausado (2026-12-22)

Triagem na OCI terminou às 16:09 UTC: 1.084/1.084 contas avaliadas, **71 aprovadas**, 2.606 chamadas, todas HTTP 200, sem 429 ([evaluated.json](raw/processed/2026-12-22-hyperliquid-v6-triage/evaluated.json), [requests.json](raw/processed/2026-12-22-hyperliquid-v6-triage/requests.json)). O `freeze` (71 consultas `clearinghouseState`) manteve só **35** com saldo perp ≥ US$ 10 mil, abaixo do mínimo de 50; pela regra, **nenhuma lista foi congelada** e a decisão volta ao fundador.

Diagnóstico somente leitura logo depois (71 `clearinghouseState` + 36 `spotClearinghouseState`, todas 200): das 36 excluídas, **32 têm ≥ US$ 10 mil em stablecoins no saldo spot** (de US$ 32 mil a US$ 3,6 mi); 30 estão sem posição perp aberta e 6 operam perps com saldo perp pequeno e colateral em spot (conta unificada). Só 4 parecem realmente sem saldo (uma com saldo spot negativo, sinal de empréstimo). O corte por `marginSummary.accountValue` mede a conta errada nessas contas, e o motor (`trader_exposures`) dividiria a posição pelo saldo perp, superestimando a alavancagem delas. Nada foi alterado no código; ver [plano v6](plans/2026-12-21-hyperliquid-v6-indice-amplo.md). v5b intacta.

## Revisão documental e interpretação de D-012 (2026-12-22)

O fundador solicitou resolver os achados do lint e esclarecer dúvidas. Perguntado sobre resultado inconclusivo da v5b ou v6 após 30 dias por poucos sinais ou dados incompletos, escolheu **“Decidir na ocasião”**: não classificar automaticamente como falha nem autorizar extensão ou v7. Registrado em [D-013](DECISIONS.md), sem alterar D-012. A revisão atualiza status históricos, separa proposta de evidência e preserva lacunas; não modifica os experimentos ou seus dados.

Leitura somente de status na OCI às 14:59 UTC: v4 inativa, v5b ativa, unidade `maelstrom-shadow-v6.service` não encontrada; o andamento da triagem v6 não foi consultado. No estado v5b salvo às 14:59:56 UTC, Principal sem posições e Controle com três posições abertas, sem saídas registradas. Sem ordem, alteração de serviço ou consulta de preços.

Na conversa desta revisão, o fundador relatou que uma busca offline do Claudinho em 434 contas locais não identificou candidata com evidência suficiente de compras antecipadas recorrentes e saídas. É relato não verificado independentemente, limitado ao conjunto e à cobertura declarados; ver [Triagem Spot Hyperliquid](wiki/triagem-spot-hyperliquid.md). A investigação foi encerrada nesta rota, sem concluir sobre outras populações.

## Hyperliquid — hipóteses fora da caixa e visão multi-bloco (2026-12-22)

A pedido do fundador, registradas como hipóteses `draft` na wiki (sem aprovar estratégia, coleta nova, bot ou capital; dentro de D-009 e D-012):
- [Pós-Cascata de Liquidações e Anti-Copy — Hyperliquid](wiki/pos-cascata-liquidacoes-hyperliquid.md): por que o anti-copy ingênuo 1:1 perde em taxas e tendências, e como explorar *crowding* alavancado e reversão pós-cascata usando `liquidationPx` público.
- [Confluência de Alta Convicção e Especialista por Ativo — Hyperliquid](wiki/confluencia-especialista-ativo-hyperliquid.md): foco em convergências raras de contas independentes com "pele em jogo" e filtro de especialista por moeda (`coin`), comparando limites frente a liquidações e migração.
- [Motor Consolidado Multi-Bloco e Empilhamento de Yield — Hyperliquid](wiki/motor-consolidado-multibloco-hyperliquid.md): arquitetura quantitativa de validar cada bloco isoladamente (Bloco 1: v5b/v6; Bloco 2: *crowding*/liquidações; Bloco 3: grafo de migração; base mecânica opcional de *funding*/HLP), unificar só os aprovados em livro consolidado com *netting* global e calibração realista de expectativas (+10%/mês histórico vs retorno futuro e rotação comportamental vs PnL).
- Atualizada [Troca de Carteiras e Traders que Somem — Hyperliquid](wiki/troca-carteiras-hyperliquid.md) com a hipótese da sonda *kill-fast* do grafo de migração (Bloco 3: verificar transferências internas vs saída via ponte/CEX em ~20 contas lucrativas que zeraram).

## Hyperliquid — decisões D-010 a D-012, v4 aposentada e motor da v6 (2026-12-22)

Decisões explícitas do fundador, registradas em [DECISIONS.md](DECISIONS.md):
- **D-010:** a v6 sorteia só contas do universo congelado com `perpAllTime` ≥ US$ 50 mil (1.084, sem consultas), não `allTime`, apesar do teste "como era na data" INCONCLUSIVO.
- **D-011:** v4 aposentada. `maelstrom-shadow.service` desabilitado (`disabled`, `inactive`). `~/maelstrom-gate` apagado depois de conferir o cache local (SHA-256 igual ao remoto; 4.619 de 4.619 contas). Backups mantidos em `~/backups`. v5b intacta: mesmo processo, 0 reinícios.
- **D-012:** v6 e v5b são o último teste estrutural de copy trading direcional na Hyperliquid dentro de D-009.

Também:
- **Sensibilidade da média do teste "como era na data"**, pedida pelo fundador: com ganho limitado a +100%, a média fica negativa nos três cortes (−4,9%, −1,3%, −12,6%). Ver [relatório](raw/processed/2026-12-21-hyperliquid-gate-v5b-report.md).
- **Motor da v6** implementado localmente (`tools/hyperliquid/v6_index.py`, com testes), sem consultas. Ver [plano](plans/2026-12-21-hyperliquid-v6-indice-amplo.md).
- **Ponto em aberto:** 1.084 contas talvez não rendam 100 aprovadas na triagem.

## Hyperliquid — universo "como era na data": camada 1 INCONCLUSIVO (2026-12-21)

Coleta de 4.619 consultas `portfolio` na OCI (todas HTTP 200, 18:50–22:26 UTC; v5b intacta, v4 segue parada) e análise pré-registrada em amostra de 5.000 contas do leaderboard completo, sem viés de sobrevivência:
- Camada 1: **INCONCLUSIVO** (+3,7 p.p. em 3 meses, p = 0,060, 2 de 3 cortes); contas com lucro acumulado ≥ US$ 50 mil quebraram menos (12–14% × 17–19%).
- Consistência: INCONCLUSIVO por falta de aprovados (< 30 por corte).
- Trader elegível típico: mediana em 3 meses de −0,3%, 0,0% e −5,0%; ~1 em 6 quebrou; das contas mortas, ~1/3 quebrou e ~2/3 sacou (diagnóstico acrescentado depois do desenho).
- O [plano da v6](plans/2026-12-21-hyperliquid-v6-indice-amplo.md) não previu INCONCLUSIVO: o universo do sorteio fica pendente de decisão do fundador. Ver [relatório](raw/processed/2026-12-21-hyperliquid-gate-v5b-report.md).

## Hyperliquid — camada 1 do Gate v5b: PASSAR (2026-12-21)

Coleta de 2.906 consultas `portfolio` desta máquina (todas HTTP 200) e análise pré-registrada: contas com PnL perp acumulado ≥ US$ 50 mil na data do corte tiveram mediana mensal futura +1,55 p.p. acima das demais (p = 0,014, 3 de 3 cortes positivos), **PASSAR**, e a vantagem sobrevive a um controle de tamanho. O mesmo filtro com dados de hoje exagera a vantagem para +6,7 p.p. O universo ainda tem viés de sobrevivência; o teste "como era na data" confirma ou não. Pela regra decidida antes, a v6 passa a sortear só contas com `allTime` ≥ US$ 50 mil. Ver [relatório](raw/processed/2026-12-21-hyperliquid-gate-v5b-report.md).

## Hyperliquid — hipótese de troca de carteiras (2026-12-21)

A pedido do fundador, registrada como hipótese em [Troca de Carteiras e Traders que Somem](wiki/troca-carteiras-hyperliquid.md): quem saca e migra de carteira escapa da regra de 12 meses e some do *shadow* sem aviso. Diagnóstico barato (separar quebra de saque nas contas "mortas") previsto para o relatório do universo "como era na data".

## Hyperliquid — hipótese sobre o que é previsível (2026-12-21)

A pedido do fundador, registrada como hipótese em [O Que É Previsível na Cópia de Traders](wiki/o-que-e-previsivel-hyperliquid.md): risco, custos e quebras são previsíveis; vencedores, só fracamente. Referências acadêmicas citadas de memória, marcadas para conferência.

## Hyperliquid — v4 parada e coleta do universo "como era na data" na OCI (2026-12-21)

Com autorização explícita do fundador ("se tiveres que parar a v4 para rodar o script de 3.5h pode fazer. só não derrube a v5"):
- Backup da v4 (dados do *shadow*, watchlist e journal) em `~/backups` na OCI e em [2026-12-21-hyperliquid-v4-backup](raw/processed/2026-12-21-hyperliquid-v4-backup/).
- `maelstrom-shadow.service` (v4) **parado às 18:49:25 UTC**, sem desabilitar, para liberar orçamento de IP; o experimento de 14 dias da v4 termina antes do previsto (iniciado em 2026-12-19).
- v5b intacta: mesmo processo, 0 reinícios, antes e depois.
- Iniciada em `~/maelstrom-gate`, diretório separado dos *shadows*, a coleta de 4.619 consultas `portfolio` da [extensão "como era na data"](plans/2026-12-21-hyperliquid-gate-v5b.md), com ≤ 600 de peso por minuto e parada no primeiro erro.
- O cache do Gate passou a ser gravado de forma atômica.

## Hyperliquid — leaderboard guarda contas que quebraram (2026-12-21)

A pedido do fundador, 1 download do leaderboard público: 22.297 das 48.354 contas estão sem saldo e sem operar no mês, 6.093 delas com prejuízo ≤ −US$ 50 mil. O viés de sobrevivência dos testes de hoje veio do filtro de saldo atual, e um universo "como era na data" parece viável com dados gratuitos. Ver diagnóstico no [relatório](raw/processed/2026-12-21-hyperliquid-gate-v5b-report.md).

## Hyperliquid — universo congelado e plano da v6 (2026-12-21)

A pedido do fundador, congelado o [universo de 2026-12-21](plans/2026-12-21-hyperliquid-universe-frozen.json) (4.827 contas do filtro de tamanho e atividade, do leaderboard baixado às 17:37 UTC; SHA-256 `25bd83a3e6e394934cd365985f8d75a44a323c7603defc6160c1e3c233eeb645`), e escrito o [plano da v6 — índice amplo](plans/2026-12-21-hyperliquid-v6-indice-amplo.md) em draft. Nada implementado, nenhuma consulta nova, OCI intocada.

## Hyperliquid — motor de pesos: hipótese e simulação (2026-12-21)

A pedido do fundador, registrada como hipótese em [Motor de Pesos do Índice de Traders](wiki/motor-pesos-hyperliquid.md), com regras fixadas antes de rodar, e simuladas as peças 1 (peso por evidência) e 2 (pesos multiplicativos) em `tools/hyperliquid/weight_sim.py` (5 testes), sem consultas novas. Nenhuma variante foi promissora: carteiras sorteadas do mesmo tamanho foram melhores, a diversificação explicou quase toda a estabilidade, o peso por evidência reduziu muito a queda máxima ao custo de retorno e a atualização multiplicativa ficou abaixo dos pesos iguais.

## Hyperliquid — hipótese do sinal contrário das contas voláteis (2026-12-21)

A pedido do fundador, registrada como hipótese em [Sinal Contrário das Contas Voláteis](wiki/sinal-contrario-volateis-hyperliquid.md): usar o amontoado de contas voláteis e alavancadas numa direção como sinal de excesso. Não testada; nenhuma coleta.

## Hyperliquid — mercado ou habilidade (2026-12-21)

Com autorização do fundador e desenho registrado antes no [protocolo](plans/2026-12-21-hyperliquid-gate-v5b.md), 1 consulta `candleSnapshot` do BTC desta máquina e regressão do retorno mensal de 726 contas contra o BTC. As aprovadas na consistência têm beta mediano −0,29 e R² 0,07: o retorno delas não é acompanhar o mercado, e anda contra o BTC (Spearman −0,67). A perda comum de agosto/2026 coincide com alta de 25% do BTC. O alfa alto das aprovadas é circular (selecionadas nos mesmos meses). Ver extensão no [relatório](raw/processed/2026-12-21-hyperliquid-gate-v5b-report.md).

## Hyperliquid — séries de promoção e rebaixamento: hipótese e simulação (2026-12-21)

A pedido do fundador, registrada como hipótese em [Séries de Promoção e Rebaixamento de Carteiras](wiki/series-promocao-rebaixamento-hyperliquid.md), com refinamentos do assistente e regras fixadas antes de rodar. Simulação em `tools/hyperliquid/tier_sim.py` (9 testes), sem consultas novas. A primeira execução revelou um artefato (contas sem saldo perp no mês da decisão); corrigido com o piso de US$ 10 mil, registrado como emenda posterior. Nenhuma variante foi promissora; o rebaixamento por perda piorou o resultado e o peso por risco reduziu o pior mês.

## Hyperliquid — Gate v5b: reseleção mensal, PARAR (2026-12-21)

Com autorização do fundador e desenho registrado antes no [protocolo](plans/2026-12-21-hyperliquid-gate-v5b.md), reaplicada a regra de consistência no fim de cada mês de jan a out/2026 e comparado só o mês seguinte, sem consultas novas. Aprovados à frente em 8 de 10 meses, mas com perdas grandes em agosto (−31 p.p.) e novembro (−14 p.p.); diferença agregada −1,72 p.p., p = 0,90; veredito pré-registrado **PARAR**. Ver extensão no [relatório](raw/processed/2026-12-21-hyperliquid-gate-v5b-report.md).

## Hyperliquid — expectativa da v5b, hipótese do agregado e teste da camada 1 (2026-12-21)

A pedido do fundador: registradas em [Rotação Contínua e Filtros Anti-Hedge](wiki/rotacao-filtros-hyperliquid.md) a expectativa prévia para o *shadow* (Principal − Controle ≈ 0) e os critérios de avaliação da v5b (leitura em 2027-01-04, avaliação em 2027-01-20), substituindo os critérios sugeridos anteriores; criada a hipótese [Sinal Agregado de Contas Consistentes](wiki/sinal-agregado-hyperliquid.md). Autorizado e iniciado o teste da camada 1 (pré-filtro de PnL), com desenho registrado no [protocolo](plans/2026-12-21-hyperliquid-gate-v5b.md) antes da coleta: leaderboard baixado e ~2.900 consultas `portfolio` desta máquina. *Shadows* intocados.

## Hyperliquid — Gate v5b: varredura completa, INCONCLUSIVO (2026-12-21)

Com autorização do fundador, executada a fase 2 do [protocolo](plans/2026-12-21-hyperliquid-gate-v5b.md): 1.870 consultas `portfolio` (1.970 no total com o piloto), todas HTTP 200, pico de 483 de peso por minuto, desta máquina. A regra de consistência da v5b não mostrou vantagem confiável sobre as contas reprovadas (+2,5 / +2,4 / −4,0 p.p. por mês nos três cortes; p = 0,54) e o `consistency_score` não previu o resultado futuro. Veredito pré-registrado **INCONCLUSIVO**; ver [relatório](raw/processed/2026-12-21-hyperliquid-gate-v5b-report.md). Hipóteses atualizadas em [Sorte, Maldição do Vencedor e Ruído na Seleção](wiki/sorte-ruido-selecao-hyperliquid.md). *Shadows* intocados.

## Hyperliquid — Gate v5b: script e piloto (2026-12-21)

Com aprovação do fundador, criado `tools/hyperliquid/gate_v5b.py` com 12 testes e executado só o piloto do [protocolo](plans/2026-12-21-hyperliquid-gate-v5b.md): 100 consultas `portfolio` desta máquina (IP de saída reconferido como diferente do da OCI), todas HTTP 200, pico de 483 de peso por minuto. Pela regra pré-registrada o piloto manda seguir para a fase 2, com risco registrado de veredito INCONCLUSIVO por cortes com poucos aprovados. Ver [relatório do piloto](raw/processed/2026-12-21-hyperliquid-gate-v5b-pilot-report.md). Fase 2 não autorizada; *shadows* intocados.

## Hyperliquid — hipóteses sobre sorte na seleção e protocolo do Gate v5b (2026-12-21)

A pedido do fundador, registradas como hipóteses em [Sorte, Maldição do Vencedor e Ruído na Seleção — Hyperliquid](wiki/sorte-ruido-selecao-hyperliquid.md) as explicações dadas sobre comparações múltiplas, limites da analogia com o S&P 500, maldição do vencedor, meses negativos esperados (≈ 3,2 contra 4 observados) e ruído do `consistency_score`. Redigido o [protocolo draft do Gate v5b](plans/2026-12-21-hyperliquid-gate-v5b.md), que testa a persistência da regra de consistência em três cortes de 2026; aguarda aprovação, sem consultas, script ou alteração nos *shadows*.

## Hyperliquid — v6 de latência e aposentadoria da v4: proposta registrada (2026-12-21)

A pedido do fundador, registrada em [Rotação Contínua e Filtros Anti-Hedge](wiki/rotacao-filtros-hyperliquid.md#proposta-em-avaliação-v6-de-latência-e-aposentadoria-da-v4-2026-12-21) a recomendação de IA (não decisão) de abrir uma v6 com a mesma watchlist da v5b e detecção mais rápida, sem reselecionar, e de aposentar a v4 depois de backup e com data. Inclui a fotografia somente leitura dos dois shadows e a divergência exposta: a primeira resposta sugeria esperar, e foi revista após questionamento do fundador. Nenhum serviço, watchlist ou dado foi alterado; nenhuma decisão `D-NNN` criada.

## Alerta de latência do shadow Hyperliquid (2026-12-21)

A pedido do fundador, registrado em [Rotação Contínua e Filtros Anti-Hedge](wiki/rotacao-filtros-hyperliquid.md#atenção-à-latência-de-ponta-a-ponta) que os atrasos de 3 s/5 s se somam à detecção e que três sinais observados levaram cerca de 29–42 s até serem detectados. Registrar a necessidade de medir a distribuição completa, sinais perdidos, execução e custos; sem alterar a watchlist ou os serviços.

## Hyperliquid — Forward shadow v5 (parada honesta) → v5b congelada e deploy paralelo na OCI (2026-12-20)

Para não aguardar sequencialmente 30 dias da v4 antes de testar as correções estruturais identificadas ao vivo, foram implementados com TDD (`74` testes unitários passando em `tools/hyperliquid`):
- **Seleção (`shadow_select.py`):** uso exclusivo de `perpAllTime` (`portfolio`, separando *spot* de perpétuos), exigindo ≥ 12 meses completos com saldo perp médio ≥ US$ 10 mil, ≥ 60% de meses positivos, mediana mensal > 0, PnL 12m > 0 e melhor mês ≤ 50% do PnL de 12m, ranqueando por `consistency_score = mediana / max(desvio, 0.005)`; filtros apertados (`MAX_OPEN_POSITIONS = 3`, `MIN_CLOSED_CYCLES = 5`, exclusão de `long_short_now` e `opposite_overlap > 10%`); e Controle pareado 1-para-1 em `[0,5×, 2,0×]` do `accountValue` do Principal.
- **Execução (`forward_shadow.py`):** 12 livros (`principal/control × {1x_stop, 1x_mirror sem stop fixo, 2x_stop} × {3s, 5s}`), guarda em tempo real via `clearinghouseState` (`> 3` posições, *long/short* simultâneo ou perna `< 12%` do livro bruto), *netting* oposto (`netting_opposite`), teto de 2 posições por moeda/direção (`coin_crowded`), polling primário por estado (peso 2 a cada 45 s; `userFillsByTime` apenas em mudança de posição, partida ou a cada 10 min), teto de `220` peso/min efetivos no `ProbeClient` (mantendo `v4 + v5b < 1.200/min` no mesmo IP) e *backoff* de 65 s em HTTP 429 sem derrubar o processo.

**Histórico das duas execuções e deploy:**
1. **Tentativa v5 ([relatório v5](raw/processed/2026-12-20-hyperliquid-shadow-select-report-v5.md)):** com `MAX_PORTFOLIO_CANDIDATES = 400` (20,3% de `stage1_perf`, 477 chamadas, 0 429), 30 contas passaram em consistência perp e **5** passaram em copiabilidade (< `MIN_PRINCIPAL_ACCEPT = 6`) → parada honesta sem relaxar limiares. A auditoria revelou que **8 dos 10 traders do Principal da v4 reprovam** quando *spot* e carteiras *long/short* são removidos (6 reprovaram em consistência pura de perps, 1 reprovou nos 3 filtros anti-hedge e 1 excedeu US$ 5 mi pelo saldo *spot*).
2. **Execução v5b autorizada pelo fundador ([relatório v5b](raw/processed/2026-12-20-hyperliquid-shadow-select-report-v5b.md)):** ampliado apenas o alcance `MAX_PORTFOLIO_CANDIDATES` de 400 para 2.000 (varrendo 100% das `1.970` contas elegíveis sem relaxar nenhum critério de qualidade; 2.455 chamadas, 0 429). Aprovadas 93 contas em consistência perp e congelados **10 Principal + 10 Controle pareados** em [watchlist v5b](plans/2026-12-20-hyperliquid-shadow-watchlist-v5b.json) (`SHA-256 847387df72d1cfac0054d84fb5ccccfd356c5308730a63495a63ba4a2e4c3d61`), com correlação mensal média de `+0,096`, `HYPE` reduzido de 90% para 50% e 159 ciclos/30d.
3. **Deploy isolado na OCI (`ubuntu@llm-infinita.duckdns.org:42918`):** código e watchlist v5b implantados em `~/maelstrom-v5` sob o serviço `maelstrom-shadow-v5.service` (ativo desde `2026-12-21T00:52:00Z`), sem tocar em `~/maelstrom` nem reiniciar `maelstrom-shadow.service` (v4 segue ativa há > 48 h no mesmo PID). Comandos operacionais consolidados em [guia OCI](plans/2026-12-18-hyperliquid-shadow-oci-deploy.md) e backlog futuro (`v6`: piso `perp_pnl/perp_volume` anti-fricção *taker*, saídas parciais e `accountValue` perp puro no `stage1`, aguardando 7–14 dias de dados da `v5b` para respeitar o orçamento de 1.200/min do IP e evitar *overfitting*) registrado em [Rotação Contínua e Filtros Anti-Hedge — Hyperliquid](wiki/rotacao-filtros-hyperliquid.md). Somente leitura; D-007 e D-009 permanecem intactas; zero capital liberado.

## Ingestão — Hyperliquid: escada sem capital, DeFi/Tranches e rotação contínua (2026-12-20)

A pedido do fundador, registrada em [síntese da conversa](raw/processed/2026-12-20-conversa-hyperliquid-vault-defi-rotacao.md) a evolução das hipóteses de produto e observações dos dois primeiros dias do *forward shadow* v4 na OCI (`maelstrom-shadow.service`, somente leitura, watchlist v4 congelada). Atualizada [Monetização e Oportunidades — Hyperliquid](wiki/monetizacao-hyperliquid.md) com a escada a partir de capital zero (Shadow → Web App com *Builder Code* + alavancagem configurável → Vault nativo HyperCore sem upgrade de contrato → camada DeFi na HyperEVM com *Tranches* Senior/Junior em vez de `PT/YT`) e criada a página hub draft [Rotação Contínua e Filtros Anti-Hedge — Hyperliquid](wiki/rotacao-filtros-hyperliquid.md) (filtros `≤ 2–3` posições, guarda em tempo real via `clearinghouseState`, *netting*, diagnóstico `portfolio` de 1–3 anos dos 10 do Principal e rotação estilo índice). Índice atualizado para 27 páginas. D-007 e D-009 permanecem intactos; watchlist v4 inalterada; zero capital liberado.

## Registro de possibilidades de monetização na Hyperliquid — 2026-12-18

A pedido do fundador (“Anote isso na wiki por favor, sobre essas possibilidades e oportunidades”), criada a página draft [Monetização e Oportunidades — Hyperliquid](wiki/monetizacao-hyperliquid.md) e atualizados [Escala e Monetização](wiki/escala-monetizacao.md) e [index.md](index.md) (26 páginas).

Documentadas como hipóteses exploratórias (condicionadas à aprovação do Gate 2 fora da amostra e *forward shadow* ao vivo): Vault nativo (*performance fee* on-chain e requisito de *skin in the game*), interface/bot autocustodiado com *Builder Codes* (*Builder Fee* nativa por volume via Agent Wallet sem permissão de saque), camada SaaS de inteligência e rota híbrida em três fases, junto com pendências de verificação oficial de parâmetros e compliance. D-007 e D-009 permanecem seladas e inalteradas; nenhum código comercial ou capital foi autorizado.

## Hyperliquid — Forward shadow, Etapa 1 v4 (2026-12-18)

Por pedido do fundador, só o teto de candidatos do Principal subiu (100 → 300); filtros e faixa iguais à v3. 133 avaliados → 10 aprovados; Controle de 10 disjunto. Congelado em  (v1–v3 preservadas). Daemon não iniciado. Ver [relatório v4](raw/processed/2026-12-18-hyperliquid-shadow-select-report-v4.md).

## Hyperliquid — Forward shadow, Etapa 1 v3 (2026-12-18)

Faixa de swing traders aprovada pelo fundador (US$ 25 mil–5 mi, giro 0,5–30×, ≤ 10 posições abertas, `allTime` PnL ≥ US$ 50 mil, teto 100 candidatos, controle disjunto). Resultado: 4 aprovados no Principal (meta 10) e 10 no Controle, congelados em `plans/2026-12-18-hyperliquid-shadow-watchlist-v3.json`; v1/v2 preservadas. Gargalo: ≥ 3 ciclos fechados em 30 dias. Daemon não iniciado. Ver [relatório v3](raw/processed/2026-12-18-hyperliquid-shadow-select-report-v3.md).

## Hyperliquid — Forward shadow, Etapa 1 v2 (2026-12-18)

Opção 2 aprovada pelo fundador: giro 0,5–30×, ranking por `allTime` PnL absoluto, teto de 120 candidatos, controle disjunto. Resultado: 4 aprovados (meta 10) + controle de 10, congelados em `plans/2026-12-18-hyperliquid-shadow-watchlist-v2.json` (v1 preservada). `forward_shadow.py` agora persiste os últimos 5.000 `tid` vistos. Daemon não iniciado. Ver [relatório v2](raw/processed/2026-12-18-hyperliquid-shadow-select-report-v2.md).

## Hyperliquid — Forward shadow, Etapa 1 (2026-12-18)

A pedido do fundador, triagem de longo prazo (matriz tamanho × `allTime` PnL) sobre o leaderboard completo: 48.300 → 1.705 → top 60 por PnL/volume → 2 copiáveis nos 30 dias; controle aleatório de 10. Watchlist congelada em `plans/2026-12-18-hyperliquid-shadow-watchlist.json` (SHA-256 no arquivo). Principal ficou abaixo da meta de 8–10; sem relaxar regras, decisão pendente. `forward_shadow.py` implementado, não executado como daemon. Ver [relatório](raw/processed/2026-12-18-hyperliquid-shadow-select-report.md).

## Hyperliquid — Gate 2 v2 (2026-12-18)

Auditoria apontou bug em `perp_fills()` (ordenação por `(time, tid)`; `tid` não é sequencial): 559 ciclos `pre=True` falsos. Corrigido (ordem estável por `time` + cadeia `startPosition`), sem alterar nenhum parâmetro congelado; excedentes caíram para 30 (gaps reais de fills). Reexecução: **PARAR**, Top 5/10 −US$ 13,54 base e −US$ 23,92 pessimista. v1 preservada como histórico corrompido. Ver [relatório v2](raw/processed/2026-12-18-hyperliquid-gate2-report-v2.md).

## Hyperliquid — Gate 1 corrigido e Gate 2 (2026-12-18)

O fundador apontou que o Gate 1 v2 confundiu cobertura completa da API com atividade em ≥ 29 dias. O veredito do Gate 1 foi corrigido para **PASSAR** (41/50 contas completas; ressalva de viés do leaderboard) e o Gate 2 gratuito/offline foi executado: seleção nos dias 1–15, simulação do seguidor (US$ 100, margem US$ 20, 4 posições, stop −10%, 39 bps round-trip + funding) nos dias 16–30. Resultado **PARAR**: Top 5 = Top 10 (só 5 elegíveis), −US$ 7,78 base e −US$ 14,28 pessimista, sem superar ETH nem a mediana aleatória; nenhum dos 12 cenários positivo. Sem capital, bot ou custo; D-007/D-009 intactos. Ver [relatório Gate 2](raw/processed/2026-12-18-hyperliquid-gate2-report.md).

## Hyperliquid — Gate 1 v2 (2026-12-18)

O fundador pediu uma conclusão real do Gate 1 em um único script, após a primeira sonda ter ficado INCONCLUSIVO. Criado [gate1_probe.py](../tools/hyperliquid/gate1_probe.py), com [testes](../tools/hyperliquid/test_gate1_probe.py); executadas 50 contas estratificadas/aleatórias do leaderboard de 48.264 linhas, com 17 positivas, 17 negativas e 16 neutras.

**Resultado: PARAR.** A execução v2 consumiu 80 requisições iniciais e 3 adicionais de candles 5m (total 83; máximo 100; sem 429, sem retry e sem custo). Das 50 contas, 47 tiveram consulta de 30 dias completa, 41 com fills perp; 6 não tinham fills perp e 3 ficaram incompletas após 3 páginas. Com a definição estrita de histórico de 30 dias (consulta completa + fills + atividade observada ≥29 dias), apenas **8 contas** ficaram limpas e **7 passaram aos filtros estruturais** (HFT 4, martingale 1, proxy hedger/funding 3, ordem compatível 43, hold ≥30 min 35). Com ≥14 dias observados, 27/19; não atingiu ≥30/10. O teto de 10.000 fills não foi observado diretamente em 3 páginas.

Mercado: `l2Book` e `clearinghouseState` responderam; `userFills` retornou 2.000; 15m cobriu 30 dias para BTC/ETH/SOL; funding com 2 páginas cobriu 30 dias (720 registros/ativo); 5m só cobriu ~17 dias, e as 3 chamadas de página anterior retornaram 39/39/37 candles sem alcançar 30 dias. Gate 2 não foi executado; D-007/D-009 permanecem intactos. Relatórios: [v2](raw/processed/2026-12-18-hyperliquid-gate1-report-v2.md) e [v1 histórico](raw/processed/2026-12-18-hyperliquid-gate1-report.md).

## Triagem kill-fast sem reabertura formal — D-009

Em 2026-12-18, após a reabertura D-008, o fundador pediu explicitamente: **“Mantenha D-007 selada (isto é apenas uma triagem exploratória sem reabrir o projeto formalmente, sem custo pago, sem bot e sem capital)”**, e solicitou reescrever o draft com três gates, atrasos +3/+5/+10 s, custos, análise de OPEX e grafo fora da fase.

D-009 supersede a reabertura geral de D-008 e restabelece D-007 selada; o episódio D-008 permanece como histórico. O [plano kill-fast](plans/2026-12-18-copy-carteiras-candidatas.md) fixa os limiares operacionais solicitados, com PASSAR/PARAR/INCONCLUSIVO, e não declara que eles são empiricamente ótimos. D-006 e D-005 continuam vigentes.

### Execução do Gate 1 — 2026-12-18

Após o pedido “Execute então!”, foram feitas **11 chamadas gratuitas** ao RPC público, sem 429, sem retries e sem custo: 8 `getSignaturesForAddress` e 3 `getTransaction`. A primeira candidata mostrou duas páginas (1.000 + 135 assinaturas) e uma página anterior vazia, cobrindo ~11 dias; as outras duas tiveram páginas iniciais de 1.000 e 804 assinaturas, mas apenas amostras de transação. Não havia universo point-in-time de ≥10 carteiras nem transferências/saldos/liquidez para medir hold e impacto; a amostra de 30 assinaturas contra transações não foi atingida.
Resultado: **INCONCLUSIVO**, com parada antes do Gate 2. [Relatório do Gate 1](raw/processed/2026-12-18-gate1-report.md), chamadas em [initial-rpc](raw/processed/2026-12-18-gate1/initial-rpc.json), [primary-probe](raw/processed/2026-12-18-gate1/primary-probe.json) e [página anterior](raw/processed/2026-12-18-gate1/first-anterior-page.json). Nenhum capital, bot, coleta paga ou Gate 2 foi iniciado.

## Reabertura do Maelstrom — D-008

Em 2026-12-18, após examinar carteiras candidatas e seus riscos, o fundador pediu literalmente: **“Faça a reabertura! qual seria o proximo passo! o que devemos considerar do projeto? vamos reabrir e procurar a estrategia milionaria que tenho certeza que ela existe!”**

D-008 registra a reabertura do projeto para investigação, substituindo apenas o encerramento geral de D-007, que permanece preservada como histórico. A busca por uma estratégia muito lucrativa expressa ambição do fundador, não resultado ou promessa. D-001–D-006 seguem seladas; D-006 não é autorização para retomar a campanha antiga e D-004/D-005 não liberam gastos, capital ou transações.

Reconciliados índice, página de produto, seleção de carteiras e desenho das candidatas. Próximo passo recomendado pelo assistente, ainda não aprovado como desenho definitivo: verificar a proveniência e a viabilidade de obter histórico, reconciliar uma carteira e validar execução em dados primários, antes de implementar seletor ou operar. Dois episódios retrospectivos são insuficientes para aprovar cópia ou inferir PnL futuro.

## Candidatas de copy e riscos — 2026-12-18

O fundador contestou a interpretação de inviabilidade geral, apresentou uma captura GMGN de `2Mpbv…7Fuzv` com PnL realizado de 7 dias de +167,89% e apontou também `Bwdh1…zHuNc` e `35oQz…UqgCo`. Pediu analisar, anotar e considerar riscos de rug/token. A captura local foi lida, não copiada nem tratada como confirmação independente de PnL.

Investigação somente leitura sobre W02–W08: 53 eventos decodificados da primeira carteira em duas pools, nenhum das outras no recorte. Dois exercícios retrospectivos e otimistas de saída integral após primeira venda do alvo foram contrastados com saída fixa em cinco minutos; a pequena amostra e as limitações de execução impedem conclusão de lucro. Nenhuma nova conexão de rede, campanha, ordem ou capital foi usada. A análise e hashes estão em [candidatas](raw/processed/2026-12-18-carteiras-candidatas-copy.md) e `tools/p0_pumpswap/wallet_observation.py`.

Os eventos da primeira carteira indicam entradas de ~201,79 SOL em cada uma das duas pools e somas de saídas observadas de ~549,99 e ~451,99 SOL. São campos ainda não reconciliados, não PnL comprovado; os dois eventos de compra têm valores numéricos/reservas exatamente iguais em tokens distintos, o que requer conferência primária sem inferir fraude. Isso oferece hipótese de escala para os ganhos exibidos, não garante retorno copiável.

Também iniciado, a pedido anterior do fundador, o [diagnóstico matemático e de perdas](raw/processed/2026-12-18-diagnostico-execucao-perdas.md): distribuição de 586 operações A0 precificadas, identidades de fee e discrepâncias por formato de BuyEvent. É comparação com os próprios eventos, não validação de valores em transações independentes. Permanecem sem prova o modelo de custos completo e a viabilidade econômica.

Foi preparado [desenho draft de seleção/cópia](plans/2026-12-18-copy-carteiras-candidatas.md), com controles, histórico point-in-time e risco de token. B1 anterior era seleção por atividade no warmup, não por PnL histórico; não há base para declarar que falha de A0 refuta toda seleção de carteiras. D-007 permanece selada; esta investigação limitada não registra reabertura formal nem revoga D-004–D-006.

## Encerramento oficial do Maelstrom (D-007) — 2026-12-14

Após revisar a síntese das quatro frentes de auditoria offline sobre W02–W08 e avaliar o custo de oportunidade frente à construção de produtos de software (como a Adrix Finance), o fundador determinou: **“Faça isso, registre o fim do maelstrom”**.

Registrada **D-007** em [DECISIONS.md](DECISIONS.md), encerrando e arquivando o projeto Maelstrom no estado de pesquisa concluída:
- **Motivos documentados:** rejeição técnica do ramo micro-fluxo ([2026-12-09-microflow-audit.md](raw/processed/2026-12-09-microflow-audit.md)); 0/60 cenários positivos no portfólio cronológico A0 de R$500 a R$50.000; pinça estrutural OPEX × *price impact* incompatível com o capital inicial; lacunas de execução/taxas e rugs dispersos em carteiras descartáveis; e custo de oportunidade de engenharia frente a projetos com retorno econômico mais favorável ([síntese das 4 frentes](raw/processed/2026-12-14-capacity-audit.md)).
- **Balanço da pesquisa:** zero reais de capital arriscados ou perdidos; zero infraestrutura paga contratada; base integral preservada (D-001 a D-007, 25 páginas de wiki, dados brutos, W09 preservada, relatórios de auditoria e 115 testes automatizados).
- **Alcance:** nenhuma ação automática futura; pendências abertas ficam congeladas salvo reabertura explícita pelo fundador.

## Auditoria de capacidade econômica (Frente 4) e fechamento do diagnóstico W02–W08 — 2026-12-14

Após autorização do fundador (“Rode! e não esqueça de anotar tudo ai”), foi executada a auditoria offline da Frente 4 (`tools/p0_pumpswap/capacity_audit.py`) sobre as 672 operações A0 em W02–W08, avaliando impacto por tamanho de posição (R$50 a R$5.000), peso de custos de rede, break-even mensal de OPEX e replay cronológico em 5 escalas proporcionais a D-005 (60 combinações), sem chamadas RPC, coleta nova ou capital. Artefatos: [2026-12-14-capacity-audit.json](raw/processed/2026-12-14-capacity-audit.json) e [relatório consolidado das 4 frentes](raw/processed/2026-12-14-capacity-audit.md).

Achados principais:
- **Pinça OPEX × Impacto:** em R$500 de banca (posição R$50), 99,0% cabem em ≤1% da reserva quote (arrasto mediano 0,66%), mas rede de R$1,80/ciclo consome 3,60% por operação e OPEX de R$100–R$600/mês exige +20% a +120%/mês só para empatar. Ao escalar para posição R$1.500 (banca R$15.000), a cobertura ≤1% cai para 55,7%, o arrasto sobe para 2,25% e a mediana geral vira negativa (−0,21%); em R$5.000/posição cai para 13,7%, arrasto 5,80% e mediana −3,01%.
- **Replay em escalas:** **0 de 60 cenários** terminaram positivos (D-005 estresse 100%, rede zero: −R$130,31 em R$500 até −R$4.561,13 em R$50.000). Mais capital não corrige sinal perdedor e amplia a perda em reais.
- **Conclusão das 4 frentes:** nenhuma autorização de capital ou shadow; D-005 e D-006 permanecem seladas e inalteradas. Próximo passo depende de decisão explícita do fundador: encerrar/congelar esta linha ou pré-registrar um único experimento fora da amostra após corrigir decodificador/taxas.

## Diagnóstico point-in-time de perfis de carteira e pools W02–W08 — 2026-12-14

Após autorização do fundador (“SIm!”), foi executado o diagnóstico offline da Frente 3 (`tools/p0_pumpswap/wallet_audit.py`) sobre os 672 sinais A0 em W02–W08 (`471` carteiras e `413` pools), usando apenas eventos anteriores a cada sinal na janela local, sem chamadas RPC, coleta nova ou capital. Artefatos: [2026-12-14-wallet-profile-audit.json](raw/processed/2026-12-14-wallet-profile-audit.json) e [relatório](raw/processed/2026-12-14-wallet-profile-audit.md).

Achados principais:
- **Poluição por *spray bots*:** top 10 carteiras geraram 24,9% (167/672) dos sinais operando 8–128 pools pré-sinal, com retornos negativos/nulos (`ARu4n5mF...`: 71 sinais nas 7 janelas, mediana −0,58%). Sinais de carteiras em ≥3 pools pré-sinal tiveram mediana negativa em todas as faixas (−0,33% a −0,78%), enquanto carteiras focadas em 1–2 pools (420 sinais) tiveram mediana +3,12%.
- **Pools rasas e recém-criadas:** reserva `< 50 SOL` (79 sinais) teve 30,4% de `last_known` e mediana −3,27% (`priced` −7,05%). Pools criadas na janela (< 20 min, 96 sinais) concentraram 42,6% de todas as perdas severas (20/47; taxa de 20,8% vs. 4,7% em pré-existentes).
- **Dispersão de rugs e criadores:** 0/672 sinais vieram do `creator`/`coin_creator` do `CreatePoolEvent`; 47 perdas severas espalharam-se por 46 carteiras distintas (quase todas de 1 sinal/1 pool).
- **Hold curto pré-sinal:** `flip < 15 s` teve 91,0% de venda pós-entrada e 10,4% de perdas severas, mas mediana +2,78% (`priced` +6,18%), contradizendo a premissa intuitiva de que banir hold curto sempre melhora o resultado.

Cortes exploratórios na mesma amostra não validam filtros; D-005 e D-006 permanecem inalteradas.

## Diagnóstico de trajetórias intraposição (MFE/MAE) W02–W08 — 2026-12-14

Após autorização do fundador (“SIm!”), foi executado o diagnóstico offline da Frente 2 (`tools/p0_pumpswap/trajectory_audit.py`) sobre as 672 operações A0 com entrada/saída (`586 priced + 86 last_known`, `h=300s`, `q=0,1 SOL`) em W02–W08, sem novas chamadas RPC, coleta ou capital. Artefatos: [2026-12-14-trajectory-audit.json](raw/processed/2026-12-14-trajectory-audit.json) e [relatório](raw/processed/2026-12-14-trajectory-audit.md).

Achados principais:
- **MFE/MAE e devolução:** nas 672 operações, MFE mediano de +6,60% (média +19,15%) vs. final mediano +1,71% (devolução mediana 3,45 p.p., média 17,58 p.p.). Nas 222 perdas precificadas, 37,4% (83/222) nunca ficaram positivas (`MFE ≤ 0`) e o MFE mediano foi +0,72%; nas 86 `last_known`, 72,1% passaram de 0% (MFE mediano +2,92%) antes de devoluções severas (média 42,53 p.p.).
- **Assimetria temporal:** nas 364 vencedoras, o MAE mediano (−2,13%) ocorre cedo (13,5 s) e o MFE (+12,19%) ocorre tarde (280,6 s) — indicando que stops iniciais apertados tendem a cortar vencedoras no ruído inicial.
- **Gatilhos reativos no próximo slot:** a carteira-alvo vendeu em 57,9% (389/672) das operações (mediana 36,9 s; 67,3% das vencedoras em 31,4 s), e sair ali derruba as vencedoras de +8,44% para +0,10% medianos (retorno agregado mediano −0,54%). Queda ≥30% da reserva quote disparou em 63/672 operações, mas no próximo slot o retorno executável mediano já estava em −83,94% (−99,97% em `last_known`).

Diagnóstico puramente retrospectivo: não aprova política de saída, não otimiza na mesma amostra e não altera D-005/D-006. Aponta para a Frente 3 (perfil das carteiras que geram A0 e perdas).

## Auditoria offline de execução e perdas W02–W08 — 2026-12-14

Após a análise parcial W02–W08, foi executada auditoria offline somente leitura (`tools/p0_pumpswap/execution_audit.py`) sobre os 1.547.440 swaps bem-sucedidos e as 681 operações de A0 (`h=300s`), sem novas chamadas RPC, retomada de coleta ou capital. Artefatos gerados e preservados: [v1](raw/processed/2026-12-14-execution-loss-audit.json), [v2](raw/processed/2026-12-14-execution-loss-audit-v2.json), [v3](raw/processed/2026-12-14-execution-loss-audit-v3.json) e [relatório](raw/processed/2026-12-14-execution-loss-audit.md).

Achados principais:
- **Execução e taxas:** os formatos `buy` 504/507/500 B trazem `quote_amount == bounded_quote_amount` em 100% dos eventos; em 504 B, `user_quote_amount` bate na curva (`1e-6`), mas 507/492/500 B mantêm erro mediano de 6,6%–13,3%. Há resíduos positivos de taxa além de `lp_fee + protocol_fee` em 28,8% dos `sell` 441 B, 33,9% dos `buy` 489 B e 97,6% dos `buy` 492 B (mediana de 95 bps). A fórmula aproximada atual não está validada para todos os formatos e tende a subestimar taxas reais.
- **Decomposição das perdas A0:** das 222 perdas precificadas, 185 (83,3%) caem já no preço bruto e 37 (16,7%) viram perda por taxa/impacto DEX (arrasto mediano 0,63%); 5 têm `WithdrawEvent` e 9 sofrem queda ≥90% da reserva quote. Das 86 `last_known`, 25 já estavam ≤−90%, 24 tinham queda ≥90% da reserva e 23 tinham `WithdrawEvent`.
- **Sensibilidade do portfólio:** trocar o estresse de −100% em `last_known` pelo último estado observado reduz a perda de D-005 (rede R$0) de −R$130,31 para −R$43,96, mas **todos os 12 cenários continuam negativos**, inclusive excluindo todas as saídas incertas (diagnóstico com viés de sobrevivência: −R$21,60 a −R$72,10).

D-005 e D-006 permanecem inalteradas; nenhum capital ou shadow foi autorizado.

## Encerramento e análise parcial W02–W08 — 2026-12-14

O fundador pediu: “analise os sete conjuntos do coletor corrigido, preserve como coleta incompleta o W09, não precisa retornar [...] vamos usar o que temos”. Após explicação da falta de mints e orçamento de aproximadamente 49 chamadas, autorizou “Autorizo! execute!”. Registrada D-006, limitada ao encerramento desta coleta e ao escopo parcial.

Foram inventariados 1.718.939 registros e completados os metadados das 6.781 pools de swaps bem-sucedidos: caches existentes, 371 eventos de criação e 49 chamadas espaçadas, sem retries/erros. Não houve retomada da campanha. W09, manifesto e pré-registro foram preservados por hash. Processados horizontes de 5 min (primário) e 1 min (diagnóstico), com os mesmos parâmetros de sinal e q=0,1 SOL.

O primeiro processamento excedeu o tempo da ferramenta após completar os metadados. A otimização do fluxo acumulado usa deque e agregados inteiros; cinco artefatos anteriores foram preservados e resultados comparados, sem mudança de sinais/retornos. A revisão independente identificou perda de reservas da entrada em operações sem saída: isso fazia o cenário de portfólio evitar algumas perdas de estresse. O teste falhou antes da correção, passou depois e os artefatos finais foram regenerados. Nenhuma chamada RPC extra foi feita nas reexecuções.

Resultado parcial: A0 teve 681 sinais, 672 retornos modelados (86 por último estado conhecido), mediana positiva em 6/7 janelas e média aparada positiva em 4/7. Superou as medianas dos controles nas sete janelas. No portfólio cronológico com R$500/R$50 e cenários de rede zero ou R$1,80, os quatro braços terminaram negativos, inclusive com a reserva prospectiva candidata. Não é evidência de lucro, nem refutação universal de acumulação.

[Relatório completo](raw/processed/2026-12-14-accumulation-partial-audit.md) · [Plano e registro](plans/2026-12-14-partial-accumulation-audit.md). Nenhum capital, assinatura de transação ou alteração de D-005.

Verificação final: 94 testes de código e 10 documentais passaram; wiki-lint estrito sem problemas (25 páginas). Conferidos hashes de todos os 14 resultados e respectivas fontes, cobertura de metadados, contagem de sinais e entradas/saídas; W09, manifesto e pré-registro permanecem byte a byte. Revisões de cálculo usaram o cache existente: 49 chamadas totais, nenhuma adicional.

## Disponibilidade, custos e cenário preventivo — 2026-12-09

Após o fundador perguntar se os ajustes poderiam ser feitos agora, foram corrigidos relógio UTC, intervalos de assinatura e silêncio de entrega do coletor. O teste com relógio falso reproduz reconexão e mede seis segundos reais sem assinatura, sem confundir o orçamento restante. Há backoff assíncrono, limite de tentativas, recusa de sobrescrita e gate que rejeita telemetria legada/inválida e arquivo truncado/vazio. O smoke ao vivo de 30 s registrou 5.064 eventos, gap inicial de 0,684 s e silêncio máximo de 0,408 s; não prova cobertura integral.

O scheduler residente e o calendário permanecem ativos. Foi registrada [emenda explícita](raw/processed/2026-12-09-accumulation-campaign/collection-amendment-v2.json) para que as próximas janelas usem filhos v2 e seus hashes; o manifesto original não foi reescrito. W01 permanece v1 com cobertura a revisar.

Sem consultas RPC adicionais, `cost_audit.py` auditou amostras locais: seis sucessos on-chain com fee mediano 12.024 lamports por transação e quatro falhas com mediana 5.923; dez consultas indisponíveis. Isso não valida os custos fixos hipotéticos anteriores nem mede o round trip do bot. Corrigida a narrativa de mínimo econômico universal; D-005 permanece selada.

O replay agora discrimina rede, tips, falhas e setup/rent. Um cenário opcional reserva a perda integral potencial e custos futuros antes de comprar (`--enforce-loss-budget`), com testes de caixa/custo e choque correlacionado. Não houve mudança automática de limites, capital real ou cálculo de probabilidade de ruína. Ver [relatório de ajustes](raw/processed/2026-12-09-gap-cost-risk-adjustments.md).

Verificação deste ajuste: 86 testes de código, 10 testes documentais, wiki-lint estrito sem avisos (25 páginas), integridade gzip e hashes da emenda/coletores/pré-registro conferidos. Scheduler original ativo; calendário preservado e próximas janelas pendentes no momento da conferência.

## Corrigenda e preparação de cenários — 2026-12-09

Após o pedido do fundador “execute!”, a revisão reproduziu dois erros na análise: pools canônicas sem `quote_mint` eram removidas do braço WSOL; pools invertidas mantinham os montantes originais, fazendo A0/FLOW somar unidades erradas. Corrigida a normalização com preservação de campos nativos, testes de equivalência, exportação por operação e hashes de código/fontes.

Relatórios antigos e eventos brutos preservados. Pré-registro, manifesto, coletor e scheduler não foram reescritos. Foram produzidos novos JSONs `h300-v2` e `h60-v2`, ligados na [corrigenda](raw/processed/2026-12-09-corrigenda-analise-acumulacao.md). A0 em 5 min: mediana modelada +2,5918%, média aparada −3,8540%; em 1 min: −0,0445% e −1,4764%. Não é conclusão de rentabilidade. Os +4,35% históricos foram retirados como evidência.

Implementado `tools/p0_pumpswap/risk_scenarios.py`: replay com caixa, simultaneidade, reservas, taxas de rede explícitas, limites D-005 e bootstrap por blocos. Bootstrap validado apenas com dados sintéticos; a janela técnica recebeu somente replay ilustrativo, sem probabilidade de ruína. [Plano de cenários](plans/2026-12-09-portfolio-scenarios.md).

Achado de risco: três posições de R$50 podem perder R$150 antes do hard kill em R$100; os limites selados não foram alterados. Pendência antes de produção. Identificada também limitação na métrica de gap do coletor, sem modificar o processo em execução.

Verificação desta corrigenda: 75 testes de código, 10 testes documentais e wiki-lint estrito com 25 páginas sem problemas. JSONs v2 conferidos contra hashes de código/fontes e contagem de todos os sinais. Collector, scheduler e pré-registro mantêm os hashes do manifesto; nenhuma chamada de rede nova foi feita.

## Confirmacao do fundador

Em 2026-12-07, nesta sessão, o usuário aprovou a abordagem documental apresentada com **“sim aprovo!”** e confirmou: **“Mas de fato vamos construir o maelstrom que é um copy trading de memecoins na solnaa orientando por grafos, acumulação e gestão de riscos com inteligencia off-chain e propostas de proteção on-chain”**.

Esse trecho é uma citação da confirmação no chat, não parte da transcrição do Maximus. A proposta aprovada foi adaptar a estrutura do Adrix, preparar os arquivos faltantes antes da ingestão, preservar a fonte e distinguir decisões de sugestões. O [desenho](plans/2026-12-07-segundo-cerebro-design.md) e o [plano](plans/2026-12-07-segundo-cerebro-plan.md) registram o escopo da execução documental. Fundamenta D-001 e D-002.

## Registro cronológico

| Data | Fonte / ação | Resultado |
|---|---|---|
| 2026-12-07 | Inspeção do Maelstrom e referência `adrix-finance/adrix-docs` | Identificados arquivos de suporte ausentes, comando herdado no `AGENTS.md` e linter ainda apontando para Adrix. A referência fornece método, não decisões de produto. |
| 2026-12-07 | Aprovação do fundador nesta sessão | D-001 e D-002: produto confirmado e desenho documental aprovado. Detalhes técnicos de Maximus continuam propostas. |
| 2026-12-07 | Preparação da base documental | Criados README, decisões, índice, histórico e planos; `AGENTS.md` atualizado. Linter adaptado para localizar seus próprios docs e exigir `supersede`; regras específicas do Adrix removidas sem importar IDs. Oito testes de regressão do CLI passaram após observar as falhas iniciais. |
| 2026-12-07 | Ingestão de [first-conversation-maximus.md](raw/processed/first-conversation-maximus.md) | Leitura integral das 1.255 linhas; criadas 15 páginas interligadas: produto, estratégia, grafo, seleção, arquitetura, ingestão, execução, risco, saídas, PositionGuard, SessionVault, shadow mode, infraestrutura, premissas financeiras e escala. Uma página `active` de produto e 14 propostas `draft`; todas identificadas como hubs. Fonte movida de `raw/` para `raw/processed/` sem intenção de alterar bytes. SHA-256 original: `362c2ea85e766ece8fbcf697e90375dbe890702bd162710154609b186b53444a`. |
| 2026-12-07 | [Rodada 1 de Maximus](raw/processed/2026-12-07-maximus-rodada-1.md), fornecida pelo fundador no chat | Corpo da resposta arquivado com nota de proveniência, sem alterar a primeira fonte. Não existia arquivo de entrada para mover: o registro foi criado diretamente em `raw/processed/` após leitura integral. Maximus retirou projeções sem base e a escada automática de regimes; novos parâmetros, recorte e experimentos continuam propostas. |
| 2026-12-07 | Pedido do fundador “Faça o que tu tem que fazer então!”, após revisão crítica no chat | Preparada [devolutiva para Maximus](plans/2026-12-07-devolutiva-rodada-1-maximus.md) com oito grupos de correções e entrega esperada antes da Rodada 2. Criadas duas páginas: alcance da evidência do estudo e critérios de avanço/interrupção. Reconciliadas seis páginas existentes, índice e acompanhamento do questionário. Sem novas decisões seladas ou alteração de D-001/D-002. |
| 2026-12-07 | Pedido do fundador “Já salve/escreva o que já temos. Já volto com a resposta da rodada 5.” | Registradas quatro **sínteses**, não transcrições literais: [corrigenda da Rodada 1](raw/processed/2026-12-07-maximus-corrigenda-rodada-1-sintese.md), [Rodada 2](raw/processed/2026-12-07-maximus-rodada-2-sintese.md), [Rodada 3](raw/processed/2026-12-07-maximus-rodada-3-sintese.md) e [Rodada 4](raw/processed/2026-12-07-maximus-rodada-4-sintese.md). As mensagens integrais permanecem no chat; não foi fornecido arquivo exportado para mover. Notas editoriais distinguem proposta recebida de revisão do assistente. |
| 2026-12-07 | Consolidação das Rodadas 2–4 | Criadas cinco páginas atômicas: AFLC, contabilidade/resíduos, ordens, simulação contrafactual e protocolo estatístico. Reconciliadas 11 páginas existentes, índice, acompanhamento e pendências abertas. Criado [registro de revisões e retomada](plans/2026-12-07-revisoes-rodadas-2-a-4.md): **Rodada 5 aguardada**, R4-01 a R4-07 ainda a conferir na próxima resposta. D-001/D-002 preservadas, sem novos IDs selados. |

## Fase 0 e PumpSwap

Em 2026-12-08, o fundador respondeu às três definições pedidas: **“1) Não, mas consigo uma OCI free uma vps baratinha. 2) Aprovo. 3) Referencia de raciocionio, se eu ver que consigo render muito mais, vou aumentando o aporte.”** Em seguida escreveu **“Concordo com seu posicionamento”**, perguntou o próximo passo e autorizou a execução com **“Execute!”** depois de receber as formulações propostas de D-003 e D-004.

Leitura registrada:
- **“Aprovo”** autoriza investigar PumpSwap como primeiro programa da Fase 0, não consolida o programa como universo comercial definitivo.
- **R$ 100** são perda máxima aceita num eventual teste técnico, não gasto autorizado agora.
- **R$ 500** é referência de raciocínio, não verba comprometida.
- A OCI Always Free ou VPS barata é a infraestrutura-alvo; sua disponibilidade, capacidade e política de recuperação de instância ainda serão verificadas.
- Rendimento observado pode justificar aportes adicionais no futuro; nenhum aporte extra está aprovado nesta decisão.
- O trabalho de desenvolvimento sem cobrança tem desembolso zero, mas não custo econômico zero.

Esse registro fundamenta D-003 e D-004 e inicia o [plano da Fase 0](plans/2026-12-08-fase-0-pumpswap.md). Não há capital em risco nesta etapa.

### Execução da P0

Em 2026-12-08, após a autorização **“Execute!”**, o assistente:
- registrou D-003/D-004 e reconciliou wiki, índice e plano;
- criou a sonda somente leitura `tools/p0_pumpswap/probe.py` e 15 testes unitários, todos aprovados;
- executou sondas de fumaça e uma janela final de 60 s;
- não usou capital, chave privada, transação, contrato ou OCI.

Resultado final registrado em [P0 — Resultado](raw/processed/2026-12-08-p0-pumpswap-resultado.md) e [página da wiki](wiki/viabilidade-coleta-p0.md): 42.450 menções, 18.601 invocações Pump, cobertura de assinaturas exata em 5 slots internos (371/371), Buy/Sell decodificado em 99,33% dos sucessos, mas 193 inversões de ordem intrasslot, `blockSubscribe` indisponível e `getTransaction` público com 10 sucessos/10 HTTP 429. Stream bruto medido ≈132,1 GB/dia; eventos JSON ≈17,2 GB/dia. A rota gratuita pública testada foi considerada **insuficiente para coletor completo contínuo**, porém útil para uma amostra curta de eventos. Provedores gratuitos com conta/chave não foram testados. Nenhuma nova decisão foi selada; a escolha do próximo caminho é do fundador.

## Opção A — Amostra limitada PumpSwap

Em 2026-12-08, após o fundador aprovar a Opção A e perguntar sobre tempo/rede/disco, o assistente executou uma amostra curta somente leitura, sem capital ou OCI:
- tentativa de 180 s encerrada pelo endpoint público em 39,21 s com `ConnectionClosedError 1002`;
- amostra final de 60 s concluída, sem erro de conexão;
- **28.044** mensagens WebSocket/72,8 MB; **12.248 eventos** em **3,69 MB** gzip; **9 chamadas HTTP**/12,3 MB; **247/247** assinaturas em cinco slots; **106 inversões** de ordem;
- **6.208 Buys, 5.729 Sells, 2 CreatePool, 1 Withdraw e 308 eventos auxiliares**;
- **10.850 de 10.855** invocações bem-sucedidas com evento (**99,954%**).

A amostra inicial foi substituída por uma coleta limpa após a correção de atribuição de `Program data` pelo contexto de invocação. A amostra final tem 12.248 eventos: 6.208 Buy, 5.729 Sell, 2 CreatePool, 1 Withdraw, 308 eventos auxiliares; 450 pools e 5.967 carteiras reconstructadas; 11.299 transições com 2 divergências (0,0177%). Três Buy/Sell e um Withdraw foram validados contra vaults reais, 4/4 exatos. O adaptador revelou que as reservas do evento são pré-trade. Deposit real e eventos auxiliares permanecem pendentes. Ver [resultado](raw/processed/2026-12-08-p0a-pumpswap-resultado.md), [resumo A2](raw/processed/2026-12-08-p0a-adapter-summary.json) e [wiki](wiki/amostra-p0a-pumpswap.md). Nenhuma decisão nova foi selada.

## Critérios aplicados nesta ingestão
- Propostas técnicas, custos e resultados financeiros atribuídos a Maximus; nenhum número tratado como benchmark, previsão ou regra aprovada.
- Evidência nova do chat mantida separada da transcrição histórica; data da conversa original desconhecida.
- Divergências explícitas: copiar trades/acumulação e pré/pós-migração; WSOL/SOL nativo; custódia do primeiro/segundo exemplo; gasto/perda; ausência de venda no SessionVault; paralelismo condicionado por contas compartilhadas; sete dias não comprovam edge.
- Observações e critérios novos desta ingestão identificados como análise/proposta, não fala do fundador ou conclusão de auditoria.
- Execução direta no workspace existente, sem Git ou commits; revisão documental e testes do verificador são a evidência desta entrega. Não houve compilação dos exemplos Solana, operação real, deploy ou pesquisa externa de provedores/retornos.

## Revisão final
- A revisão independente apontou dois problemas corrigidos nesta sessão: explicitar na página SessionVault o conflito entre sessão gravável e bloqueio de sua passagem à CPI; e rejeitar no linter caminhos absolutos locais/Windows, além de links `file://`.
- Os dois novos testes de caminhos absolutos falharam antes da correção; a verificação final está registrada abaixo.
- A movimentação via ferramenta de edição acrescentou uma quebra de linha final; esse byte adicional foi removido após conferir o hash do conteúdo sem ele. O arquivo arquivado recuperou exatamente o SHA-256 original, sem alteração de conteúdo ou formatação.
- Resultado final em 2026-12-07: `python3 -B -m unittest discover -s maelstrom-docs/scripts -p 'test_*.py'` — **10 testes passaram**; `python3 maelstrom-docs/scripts/wiki-lint.py --strict` — **15 páginas, nenhum problema**. Verificação ampliada também conferiu títulos iguais ao h1 e atribuição nas páginas; após atualizar plano/log, foram reconferidos **133 links locais** e o hash da fonte idêntico ao original.

## Revisão da Rodada 1
- O assistente conferiu diretamente o resumo e seções pertinentes da v2 de arXiv:2601.08641: dataset de 6.000 projetos; retorno de copiador modelado na curva Pump.fun; replicação imediata de mesma quantidade e trades do alvo exógenos. Não houve reprodução do estudo nem comparação com a v3. Solidus e Jupiter permanecem sem conferência primária nesta revisão.
- Atribuição separada: resposta recebida do Maximus, evidência consultada e análise/propostas do segundo cérebro. O original recebido preserva inclusive “aproximadamente 4.000” e as conclusões contestadas; as correções ficam nas páginas e na devolutiva.
- Conflitos expostos: mesmo slot não implica atomicidade/MEV; ausência de vínculo não prova independência; PnL do alvo não é condição suficiente ou necessária de todo sinal copiável; não significância não é refutação automática; universos precisam ser point-in-time; liquidez não garante saída; diferença live/sim não prova manipulação.
- A autorização foi executada como registro, reconciliação documental e preparação da devolutiva. Não confirma a recomendação de universo B, thresholds, orçamento, piloto real ou encerramento automático do produto. O documento está pronto para reenvio pelo fundador; não houve contato externo com Maximus.
- Verificação desta atualização: `python3 maelstrom-docs/scripts/wiki-lint.py --strict` — **17 páginas, nenhum problema**. Verificação ampliada — **175 links locais válidos**, títulos/fontes/hubs presentes, apenas D-001/D-002, hash da primeira fonte preservado e estrutura das cinco respostas/oito grupos de correção conferida. Código do linter inalterado; não foram repetidos os testes unitários nem executados testes de estratégia ou Solana.

## Consolidação até a Rodada 4 — Escopo da gravação
- As quatro fontes novas são registros editoriais por síntese, com fórmulas, desenhos, exemplos, retratações e limites relevantes; não substituem as mensagens integrais como evidência literal. Foram arquivadas diretamente em `raw/processed/` após leitura das mensagens, sem criar um falso arquivo original.
- A primeira conversa e a transcrição da Rodada 1 já existentes foram preservadas. Correções posteriores aparecem nas páginas e nos novos registros, sem apagar as versões históricas.
- O registro de revisões guarda as conferências aritméticas realizadas anteriormente na sessão. Os exemplos permanecem hipotéticos, não resultado do Maelstrom. A consulta a Solana RPC/expiração e ao artigo está atribuída; não houve pesquisa nova de preços/provedores ou validação de programas nesta gravação.
- Autorização para salvar não foi interpretada como aprovação de universo, algoritmo, parâmetros, capital, política de saída ou piloto. Nenhum bot, contrato, dependência, commit ou deploy foi criado.
- Verificação da consolidação: `python3 maelstrom-docs/scripts/wiki-lint.py --strict` — **22 páginas, nenhum problema**. Verificação ampliada — **315 links locais válidos**, títulos/fontes/hubs conferidos, D-001/D-002 preservadas, hash da primeira fonte idêntico, respostas 6–21 e sete pendências R4 registradas, checkpoint “Rodada 5 aguardada” conferido. Linter/código não foram modificados; não foram repetidos testes unitários ou realizados testes de estratégia.

## Verificação da execução P0

- `python3 maelstrom-docs/scripts/wiki-lint.py --strict` — **23 páginas, nenhum problema**.
- `python3 -B -m unittest discover -s maelstrom-docs/scripts -p 'test_*.py'` — **10 testes**.
- `python3 -B -m unittest tools.p0_pumpswap.test_probe` — **20 testes**.
- `gzip -t` no bruto compactado — válido.
- A sonda final registrou 42.450 menções, 18.601 invocações Pump, 371/371 assinaturas em 5 slots, 6.552 Buy + 6.540 Sell decodificados, 99,33% das invocações bem-sucedidas com evento, 193 inversões de ordem e 10/20 enriquecimentos HTTP.
- Limites: uma janela de 60 s não valida 24/7, e os preços/quotas de provedores não foram contratados nem exaustivamente testados.

## Verificação da amostra A

- `python3 maelstrom-docs/scripts/wiki-lint.py --strict` — **24 páginas, nenhum problema**.
- `python3 -B -m unittest discover -s maelstrom-docs/scripts -p 'test_*.py'` — **10 testes**.
- Verificação da amostra: `gzip -t` válido e dados consistentes com o resumo A2.
- Verificação ampliada: gzip de eventos com hash `b91dc04b...`; **12.248 registros** (6.208 Buy, 5.729 Sell, 2 CreatePool, 1 Withdraw, 308 auxiliares); **247/247** assinaturas em cinco slots; **106 inversões** de ordem; JSON, gzip e resumo A2 consistentes; vault checks 4/4.
- O armazenamento local da amostra ficou em 3,69 MB; nenhum stream bruto foi salvo.

## Verificação A2

- `python3 -B -m unittest tools.p0_pumpswap.test_probe tools.p0_pumpswap.test_adapter tools.p0_pumpswap.test_vault_check` — **43 testes**.
- `python3 -B -m unittest discover -s maelstrom-docs/scripts -p 'test_*.py'` — **10 testes**.
- `python3 maelstrom-docs/scripts/wiki-lint.py --strict` — **24 páginas, nenhum problema**.
- Verificação ampliada: gzip íntegro, 12.248 eventos, 450 pools, 11.299 transições com 2 divergências e checks de vaults 4/4; links verificados.
- Limites mantidos: amostra curta; sem DepositEvent real; eventos auxiliares não aplicados ao estado; ordem intrasslot não confiável; fluxos de carteira são observados, não PnL. A validação contra vaults passou em 4/4 e o Withdraw foi confirmado.

## Harness B0/B1/B1b — dry-run

- Executado offline sobre a amostra P0-A, sem rede e sem capital.
- Config: aquecimento 30 s, horizonte 10 s, acumulação 15 s, mínimo de 1 compra anterior.
- B0: 3.108 sinais, 1.822 com saída, média −0,510%.
- B1: 892 sinais, 547 com saída, média −0,069%.
- B1b: 168 sinais, 108 com saída, média +0,122% sem custos; top 5% representam 108% do total positivo.
- Com 100 bps ilustrativos, B1b cai para −1,878% e B0/B1 também ficam negativos.
- Resultado é validação de engenharia, não evidência; amostra pós-aquecimento de 30 s e sem impacto/execução. Ver [wiki](wiki/harness-b0-b1b-pumpswap.md).
- Verificação final: `python3 -B -m unittest tools.p0_pumpswap.test_probe tools.p0_pumpswap.test_adapter tools.p0_pumpswap.test_vault_check tools.p0_pumpswap.test_harness` — **43 testes**; `python3 maelstrom-docs/scripts/wiki-lint.py --strict` — **25 páginas, nenhum problema**.

## Campanha de janelas — 2026-12-08

- Coletadas 3 janelas de 60 s na mesma sessão, separadas por 60 s; sem capital ou rede paga.
- Harness congelado: 30 s warmup, 10 s horizon, 15 s acumulação.
- Sem custos, B1b teve mediana positiva nas 3 janelas (+0,814%, +0,007%, +0,002%), mas em duas delas praticamente zero.
- Com 100 bps ilustrativos, B1b teve mediana negativa em 3/3; médias aparadas +0,21%, −0,37%, −5,80%.
- W3 teve média de B0/B1 acima de 3.700% por um outlier, mediana negativa: média isolada é enganosa.
- Nenhum resultado justifica otimização, capital ou shadow. Evidência em [summary.json](raw/processed/2026-12-08-campaign1/summary.json) e [relatório](raw/processed/2026-12-08-campaign1.md).

## Verificação final do harness e campanha

- `python3 -B -m unittest tools.p0_pumpswap.test_probe tools.p0_pumpswap.test_adapter tools.p0_pumpswap.test_vault_check tools.p0_pumpswap.test_harness` — **44 testes**.
- `python3 -B -m unittest discover -s maelstrom-docs/scripts -p 'test_*.py'` — **10 testes**.
- `python3 maelstrom-docs/scripts/wiki-lint.py --strict` — **25 páginas, nenhum problema**.
- A campanha de três janelas está em `raw/processed/2026-12-08-campaign1/`; os resultados indicam B1b dependente de custos e uma janela com outlier extremo. Nenhuma decisão nova foi selada.

## Rodada 5, protocolo e Rodada 6

Em 2026-12-08, o fundador pediu para registrar a Rodada 5, definiu que **1–2% era por trade mas apenas como mínimo**, pediu uma recomendação, autorizou o protocolo e solicitou as perguntas para o Maximus.

- Resposta da Rodada 5 registrada como [síntese](raw/processed/2026-12-08-maximus-rodada-5-sintese.md), não transcrição literal.
- Criado o [protocolo de avaliação](plans/2026-12-08-protocolo-avaliacao.md), em draft: 12 janelas em ≥3 dias, harness congelado, unidade por janela, metade/trimmed, custos 0/100 bps e critérios favorável/desfavorável/inconclusivo.
- Recomendação registrada: **não usar 1–2% líquido por trade como gate universal**; pesquisar `MESE_trade = max(0,25% líquido; 2 × custo round-trip)` e meta de negócio de ≥1% ao mês sobre capital após OPEX, ambas ainda dependentes de aprovação. Moeda: SOL para o edge primário, USD/BRL reportados; decisão de negócio na moeda de financiamento.
- Criadas [perguntas da Rodada 6](plans/2026-12-08-rodada-6-maximus.md) para revisão adversarial do protocolo. Não houve contato externo; o fundador envia.
- Nenhuma nova decisão selada. R$ 100/R$ 500 permanecem conforme D-004.

## Correção do harness e Rodada 6 — 2026-12-08

- A Rodada 6 confirmou bug de custo duplo no harness, risco de orientação invertida de pool, ausência de `tx_index` intrasslot, censura em `missing_forward`, sobreposição de sinais, fragilidade do critério 8/12 e outlier de 15.996× em W3.
- O harness foi corrigido para cobrar o custo uma vez, exigir entrada em slot posterior ao sinal, deduplicar sinais, excluir borda e isolar outlier; também ganhou suporte opcional a metadados de orientação. A coleta em massa de metadados foi evitada para não abusar de chamadas de rede.
- A [auditoria corretiva](raw/processed/2026-12-08-corrected-audit.md) foi executada offline e registrada em [2026-12-08-corrected-audit](raw/processed/2026-12-08-corrected-audit/). B1b com 100 bps reais teve mediana entre −0,9963% e −0,9974% nas quatro janelas; os valores antigos de 100 bps eram, na prática, 200 bps. A resposta da Rodada 6 foi sintetizada em [2026-12-08-maximus-rodada-6-sintese.md](raw/processed/2026-12-08-maximus-rodada-6-sintese.md).
- O protocolo foi ajustado para **micro-fluxo** e para gates sem o 0,25% arbitrário; a orientação por metadados continua pendente. Nenhuma decisão nova foi selada.

## Campanha micro-fluxo — 2026-12-08

- Criado `tools/p0_pumpswap/campaign_runner.py` e teste de plano; campanha iniciada em 2026-12-08T19:23:44Z com **12 janelas de 60 s, uma por hora**, até 2026-12-08T06:23Z (horário local seguinte).
- Política: somente leitura, sem capital, sem cobertura de blocos, sem enriquecimento, sem metadados em lote; apenas eventos gzip e resultado por janela. O processo está em `raw/processed/2026-12-08-microflow-campaign/`.
- W01 concluída: 10.122 registros, 9.792 eventos Pump decodificados, 424 pools, 9.846 eventos Buy/Sell, zero erro de decodificação, 3 chamadas RPC, 3,07 MB gzip. Harness corretivo na W01: B1b com 100 bps, 26 sinais, 26 saídas, mediana −0,9969%, média aparada −1,1802%, zero `missing_forward`.
- As 11 janelas restantes são coleta de dados para análise posterior; não autorizam capital nem conclusão antecipada.

## Verificação final após correções

- `python3 -B -m unittest tools.p0_pumpswap.test_probe tools.p0_pumpswap.test_adapter tools.p0_pumpswap.test_vault_check tools.p0_pumpswap.test_harness tools.p0_pumpswap.test_pool_metadata tools.p0_pumpswap.test_campaign_runner` — **50 testes**.
- `python3 -B -m unittest discover -s maelstrom-docs/scripts -p 'test_*.py'` — **10 testes**.
- `python3 maelstrom-docs/scripts/wiki-lint.py --strict` — **25 páginas, nenhum problema**.

## Auditoria final do micro-fluxo — 2026-12-09

- As 12 janelas terminaram: 142.685 registros e 1.942 pools; metadados completos com 20 chamadas únicas. Orientação: 437 pools invertidas, 1.178 canônicas e 327 sem par suportado.
- Harness corrigido com orientação: B1b bruto +0,0815% de mediana por janela; a 25 bps, 2/12 janelas positivas e mediana −0,1685%; a 50 bps, −0,4185%; a 100 bps, −0,9185%. B0/B1 não foram superados.
- Conclusão: micro-fluxo B1b **desfavorável**; não otimizar nos mesmos dados, não autorizar capital nem shadow. Registro em [auditoria final](raw/processed/2026-12-09-microflow-audit.md) e [resumo](raw/processed/2026-12-09-microflow-audit/summary.json).
- Próxima tese proposta: acumulação em horizonte de minutos. Criado draft da [Rodada 7](plans/2026-12-09-rodada-7-maximus.md) para revisão do Maximus; nenhuma decisão nova foi selada.

## Acumulação em minutos — pré-registro e janela técnica

Em 2026-12-09, após a Rodada 7, o fundador autorizou a execução do plano de acumulação. Foram criados:
- `tools/p0_pumpswap/long_probe.py`, coletor de janelas longas com reconexão e registro de gaps;
- `tools/p0_pumpswap/accumulation_harness.py`, com A0, FLOW, B0/B1, taxa efetiva dos eventos e impacto de `q` por produto constante;
- `tools/p0_pumpswap/accumulation_campaign.py`, executor com gate técnico e calendário pré-registrado;
- [pré-registro](plans/2026-12-09-accumulation-campaign.md), com 12 janelas de 20 min, warmup 5 min, horizonte primário 5 min e A0/FLOW.

A janela técnica de 15 min passou: 1 segmento conectado, 0 gaps, 140.907 registros e 41,7 MB gzip; 1.380 pools com metadados completos. A taxa round-trip mediana observada foi **60 bps**. O harness preliminar mostrou A0 sem superioridade sobre B0 em 5 min; a amostra é de uma janela e não foi tratada como avaliação. Ver [janela técnica](raw/processed/2026-12-09-accumulation-technical.md).

A [campanha de acumulação](raw/processed/2026-12-09-accumulation-campaign/manifest.json) foi agendada para 2026-12-09T14:15Z, com 12 janelas a cada 6 h até 2026-12-12T08:15Z. Nenhum capital, shadow ou transação foi autorizado.

## Verificação após acumulação

- `python3 -B -m unittest` dos testes de probe, adapter, vault, harness, pool metadata, campaign runner, long probe, accumulation harness e accumulation campaign — **61 testes**.
- `python3 maelstrom-docs/scripts/wiki-lint.py --strict` — **25 páginas, nenhum problema**.

## Politica de risco D-005

Em 2026-12-09, após a resposta da Rodada 7 e a confirmação do fundador, foi selada D-005:

- R$ 100 são orçamento de **teste de fumaça**: 1 trade de R$ 40–50 na carteira quente, depois parar; não são banca operacional nem autorização de gasto.
- R$ 500 são o piso de planejamento para banca operacional, não verba comprometida.
- Piloto: R$ 50 fixo por trade (10%), no máximo 3 posições/30% simultâneas, 70% de reserva, perda diária de R$ 50 e hard kill-switch de R$ 100.
- O risco por trade é o notional inteiro; stop não é garantia.
- A [política de saída](plans/2026-12-09-exit-policy.md) continua draft; nenhuma família de saída foi aprovada.

Ver [Política de Risco D-005](plans/2026-12-09-risk-policy.md), [D-005](DECISIONS.md) e [Gestão de Risco](wiki/gestao-risco.md). Nenhum capital foi liberado; a campanha de acumulação continua somente leitura.
