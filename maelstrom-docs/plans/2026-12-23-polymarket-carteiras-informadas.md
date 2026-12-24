# Sonda de só leitura: carteiras informadas na Polymarket preveem resoluções fora da amostra?

**Status:** plano em **draft**, pré-registrado em 2026-12-23 **antes de qualquer consulta** à Polymarket; Etapa 0 feita e Emenda 1 registrada no mesmo dia, antes da coleta. Coleta e análise feitas em 2026-12-23 (Emendas 2–4): **veredito pré-registrado PARAR**, ver [relatório](../raw/processed/2026-12-23-polymarket-carteiras-report.md). Frente encerrada em [D-026](../DECISIONS.md). Frente exploratória autorizada pelo fundador ([D-025](../DECISIONS.md)). Só leitura de dados públicos, R$ 0, sem conta, carteira, capital nem ordens (D-009). v5b e v6 seguem intocadas na OCI até as leituras de 19–21/01. Nenhuma consulta sai antes de o fundador aprovar a **Etapa 0** (contagem) e, depois, a estimativa refeita.

## Pergunta
Carteiras **direcionais** (não *market makers*) com histórico **recorrente** de acerto, medido só até uma data de corte, continuam acertando resoluções **depois** do corte? E um seguidor que compra **depois** delas, ao preço que o livro mostra 1–5 minutos mais tarde, ainda ganha?

É a mesma pergunta da Camada 1 na Hyperliquid (o único resultado estatisticamente positivo do projeto), levada para um mercado em que o preço depende de informação, não de velocidade. Contexto: [Mercados de Previsão](../wiki/mercados-predicao-multichain.md).

## Fontes (documentação oficial consultada em 2026-12-23)
- **Gamma API** (`gamma-api.polymarket.com`): lista de mercados e eventos encerrados (datas, volume, resultado, *token ids*, taxa). Limite: 300 consultas por 10 s em `/markets`.
- **Data API v2** (`data-api.polymarket.com`):
  - `/v2/positions?status=CLOSED&condition=…`: posições encerradas por mercado (carteira, resultado);
  - `/v2/trades`: negócios por mercado ou por carteira, com `taker_only` (padrão `true`: cada negócio aparece uma vez, pelo lado *taker*; `false` inclui as linhas *maker*). Limite de 300 por 10 s;
  - `/v2/activity`: primeira atividade da carteira;
  - `/v2/prices-history`: séries de 3 h e 12 h desde 2022-11. O passo de 1 minuto só fica guardado ~7 dias e o de 5 minutos ~60 dias.
- **Ritmo próprio:** ≤ 2 consultas por segundo (bem abaixo dos limites), sequencial. Parada no primeiro erro, HTTP 429 ou resposta inesperada.
- **Máquina local**, com IPv4 distinto da OCI, conferido antes da coleta.
- **Brutos fora do git**, com `manifest.json` (SHA-256) e `requests.json` versionados.
- **Acesso:** só leitura de dados públicos. Se a frente avançar, operar exige verificar antes se o acesso é legal no Brasil (não verificado).

## Desenho (fixado antes dos dados)

### Janelas
- **Formação:** mercados binários resolvidos de **2025-01-01 a 2025-12-31**. O ranking usa só esses mercados.
- **Teste (fora da amostra):** entradas das carteiras escolhidas em mercados binários **abertos e resolvidos de 2026-01-01 a 2026-11-30**. Nenhum mercado aparece nas duas janelas.
- **Diagnóstico:** o mesmo procedimento em cortes trimestrais de 2026 (formação sempre só com o passado), reportado ao lado.

### Universo de mercados
- Binários (YES/NO), resolvidos com pagamento 0 ou 1 (anulados e resoluções fracionadas ficam fora e são contados), volume ≥ **US$ 100 mil**.
- **Ficam de fora:** mercados de cripto de curtíssimo prazo (por exemplo, "BTC sobe nos próximos 15 minutos"), que são jogo de velocidade e não de informação. A regra exata é fixada na Etapa 0 a partir das categorias e da duração do mercado, antes de qualquer ranking.

### Carteiras (só com dados da formação)
- **Recorrência:** pelo menos **20 mercados** resolvidos na formação e pelo menos **US$ 5 mil** de custo somado.
- **Direcionais, não *market makers*** (cuidado 1), checado nas candidatas:
  - fração *maker* = 1 − linhas `taker_only=true` / linhas `taker_only=false`. Fica fora quem tem **fração *maker* > 50%**;
  - **dois lados:** fica fora quem compra YES e NO no mesmo mercado em **mais de 30%** dos seus mercados;
  - **farm de recompensas:** fração *maker* alta com resultado perto de zero já cai no primeiro filtro. O número de excluídos por cada regra é reportado.
- **Ranking:** retorno sobre o custo nos mercados da formação, por carteira. As **100 melhores** com retorno > 0 entram no grupo "informadas".
- **Grupos de comparação:**
  - as 100 carteiras do meio do ranking (mesmos filtros), como controle de "acerto por sorte";
  - todas as entradas não-*market maker* nos mesmos mercados de teste, como referência do mercado.

### Medida no teste
- **Entrada:** a primeira compra de um lado (YES ou NO) pela carteira no mercado de teste, com preço e horário do negócio.
- **Acerto na resolução:** retorno por dólar = pagamento (0 ou 1) / preço de entrada − 1.
- **Preço do seguidor (cuidado 3):** preço do primeiro negócio no **mesmo token** por outra carteira, depois de **+1 min** e de **+5 min** da entrada.
  - Sai dos próprios negócios do mercado (`/v2/trades?condition=`), porque o histórico de preço de 1 a 5 minutos não fica guardado tanto tempo.
  - Entrada sem negócio seguinte em até 60 min conta como "seguidor sem preço" (reportado, fora da medida do seguidor).
  - Retorno do seguidor = pagamento / preço do seguidor − 1, menos a taxa do mercado quando houver (campo da Gamma); sem taxa, 0.
- **Teto de páginas:** se a entrada estiver além do teto de páginas de negócios do mercado (fixado na Etapa 0), o preço do seguidor fica como "não medido", e essas entradas são contadas.
- **Carteiras novas (cuidado 2, à parte, não decide):** apostas de ≥ US$ 10 mil em carteiras cuja primeira atividade foi até 7 dias antes, com o acerto delas. Apenas anotadas como possível sinal de *insider*.

## Critério pré-registrado (grupo "informadas", seguidor a +5 min)
- **PASSAR** (justifica desenhar um shadow em papel, com autorização própria). Ao mesmo tempo:
  - pelo menos **300 entradas em 100 mercados** de teste com preço do seguidor;
  - retorno médio do seguidor a +5 min ≥ **+5% por aposta**, com intervalo de 95% acima de zero (*bootstrap* por mercado);
  - acima do grupo de controle;
  - positivo nas duas metades do teste;
  - nenhum mercado com mais de 25% do ganho.
- **PARAR:** retorno médio do seguidor a +5 min ≤ **+1%**, ou intervalo de 95% contendo zero, ou não acima do controle.
- **INCONCLUSIVO:** os demais casos, inclusive amostra abaixo do mínimo.
- **Reportado sem decidir:** acerto na resolução pelo preço da própria carteira, seguidor a +1 min, prazo médio até a resolução (para converter em retorno ao mês com o capital parado), tamanho típico das entradas contra a profundidade do mercado, cortes trimestrais e carteiras novas.

## Estimativa de coleta (a priori, antes de qualquer consulta)
Sem consultar nada, a ordem de grandeza é:
- lista de mercados: ~20–200 consultas;
- posições encerradas por mercado da formação: ~2.000–6.000 mercados × 1–3 páginas;
- negócios das candidatas (`taker_only` true e false): ~300 × 2–10;
- negócios dos mercados de teste para o preço do seguidor: limitado pelo teto de páginas.

Total provável de **5 mil a 15 mil consultas**, ~1–2 h a ≤ 2 por segundo. É estimativa larga, por isso a Etapa 0.

**Etapa 0 (pede aprovação):** ≤ **60 consultas** no total, entre a lista de mercados da Gamma (para contar os mercados de formação e de teste) e a Data API numa amostra de 10 mercados (para medir quantas páginas de posições e de negócios cada um tem). Com isso:
- refaço a estimativa;
- fixo o teto de páginas e a regra dos mercados de curtíssimo prazo;
- registro tudo como emenda **antes** da coleta.

A coleta completa só roda com nova aprovação do fundador.

## Emenda 1: resultado da Etapa 0 (2026-12-23, antes de qualquer coleta ou ranking)

**Consultas:** 52 de 60, todas desta máquina local, com IPv4 distinto da OCI.
- 49 voltaram 200.
- 2 deram 422, por *offset* alto demais (parâmetro meu).
- 1 deu 500 do servidor.
- Nenhum 429.

**Desvio:** a regra original mandava parar no primeiro erro, mas segui depois do primeiro 422. Isso foi relatado ao fundador. Depois do 500, ele aprovou a regra que vale daqui em diante:
- erro por parâmetro meu (4xx que não seja 429): corrijo e sigo, e a consulta conta no teto;
- 429: paro na hora;
- 5xx: uma nova tentativa depois de 5 s; se repetir, paro.

Os brutos ficam fora do git, com [`manifest.json`](../raw/processed/2026-12-23-polymarket-etapa0/manifest.json) e [`requests.json`](../raw/processed/2026-12-23-polymarket-etapa0/requests.json).

### O que a Etapa 0 mediu
- **Muito mais mercados que o previsto.**
  - A Gamma entrega no máximo 100 mercados por página e recusa *offset* alto (3.200 foi recusado; 1.600 passou). Para ir mais fundo, exige outra paginação, também de 100 por página.
  - Cada semestre tem mais de 1.600 mercados binários resolvidos com volume ≥ US$ 500 mil.
  - Como a lista vem ordenada por data de início, dá para extrapolar pela data do mercado nº 1.550. Resultado aproximado, com volume ≥ US$ 500 mil:
    - 2025-1: ~3.500;
    - 2025-2: ~4.300;
    - 2026-1: ~12.000;
    - 2026-2 (até novembro): ~21.000.
  - O crescimento de 2026 vem sobretudo de esportes (jogos, *over/under*, *spread*). Com volume ≥ US$ 100 mil, seria várias vezes mais.
- **As posições "encerradas" ficam enviesadas para os vencedores.**
  - `status=CLOSED` traz quem vendeu ou resgatou. As posições ainda não resgatadas ficam em `REDEEMABLE`, fora dessa lista, e são quase todas perdedoras.
  - Num mercado pequeno (Wizards × Clippers), havia 16 encerradas e mais 40 não resgatadas: 39 perdedoras, com US$ 16 mil de custo, nenhuma presente em "encerradas".
  - **O ranking precisa juntar `CLOSED` e `REDEEMABLE`.**
- **Campos das posições:**
  - preço médio de entrada (`avg_price`), ações compradas na vida (`total_size`), lucro realizado e primeira e última atividade;
  - `total_cost_usdc` só reflete o saldo que sobrou, então o custo é `avg_price × total_size`;
  - nenhum campo diz se a carteira segurou até o fim. A atividade da carteira (`/v2/activity`) tem o tipo `REDEEM`, que mostra quem resgatou; numa carteira, foram 190 resgates em 773 eventos.
- **Páginas por mercado:**
  - posições: 1 página de até 1.000 em 9 de 10 mercados (o maior passou de 1.000);
  - negócios (mais novos primeiro, 1.000 por página): para cobrir a vida inteira do mercado seriam 1, 1, 1, 3, 4, 7, 11, 49, 61 e 349 páginas (mediana ~5).
- **Lado do negócio:** cada linha traz BUY ou SELL do ponto de vista da carteira. Com `taker_only=true` (padrão), a linha é de quem tomou liquidez. Com `false`, aparecem também as linhas *maker*: num mercado pequeno, 399 viraram mais de 1.000. Não há campo *maker* explícito, então a fração *maker* sai da diferença entre as duas contagens, por carteira.
- **Caminho por carteira:**
  - `/v2/positions?user=` trouxe numa só página as 238 posições encerradas de uma carteira ativa;
  - `/v2/activity?user=` trouxe 773 eventos (TRADE, REDEEM, YIELD, TAKER_REBATE).
- **Preços extremos:** a fração de posições com preço médio abaixo de 5¢ ou acima de 95¢ teve mediana de 11% das posições (de 0% a 31%) e de 6% do custo (de 0% a 51%). O corte em 5¢–95¢ importa.

### Mudanças no desenho (fixadas antes de qualquer ranking)
1. **Universo:** volume ≥ **US$ 500 mil** nas duas janelas.
   - Ficam de fora os mercados "Up or Down" de cripto e qualquer mercado com menos de 24 h entre o início e o fim.
2. **Formação por amostra, depois por carteira:**
   - **(a)** Amostra aleatória fixa (semente 20261223) de **1.000 mercados de 2025**, metade por semestre, com posições `CLOSED` e `REDEEMABLE` por mercado (teto de 3 páginas por consulta).
   - **(b)** Carteiras que aparecem em pelo menos **5** desses mercados viram candidatas. As **1.000 com mais custo somado** recebem o histórico completo por carteira (`/v2/positions?user=`, `CLOSED` e `REDEEMABLE`, teto de 5 páginas cada). Quem bate o teto é marcado como provável bot ou *market maker* e sai.
   - **(c)** A recorrência (≥ 20 mercados binários resolvidos em 2025, ≥ US$ 5 mil de custo) é medida nesse histórico.
3. **Ranking:** retorno de **segurar até o fim** = pagamento ÷ preço médio − 1, ponderado pelo custo, só com posições de preço médio entre 5¢ e 95¢.
   - O lucro realizado e a fração de `REDEEM` ficam como diagnóstico, para ver o descasamento entre o *swing* e o seguidor.
4. **Filtro de *market maker*:** fração *maker* pelos negócios da carteira, com `taker_only` `true` e `false`, uma página cada, nas 300 melhores do ranking antes do corte final em 100.
   - A regra dos dois lados (> 30% dos mercados) sai do próprio histórico.
5. **Teste:**
   - As entradas de 2026 das 100 informadas e das 100 do controle saem do mesmo histórico por carteira, já baixado. A posição traz `first_entry_at` e `avg_price`.
   - **Preço do seguidor:** o primeiro **BUY *taker*** no mesmo token, depois de +1 e de +5 min da primeira entrada. Para isso, os negócios do mercado são percorridos dos mais novos para os mais antigos até passar da entrada, com teto de 20 páginas por mercado. Além do teto, a entrada fica como "não medido" e é contada.
   - Se houver muitas entradas, uma amostra aleatória fixa de até **800 das informadas e 400 do controle**.
6. **Medida principal só com entradas entre 5¢ e 95¢.** A faixa completa fica como diagnóstico. Os critérios PASSAR/PARAR/INCONCLUSIVO não mudam.

### Estimativa refeita
- Formação (a): ~1.000 × 2 consultas + páginas extras ≈ **2.300**.
- Histórico por carteira (b): 1.000 × 2 a 4 ≈ **3.000**.
- Fração *maker*: 300 × 2 = **600**.
- Preço do seguidor: ~1.200 entradas em ~900 mercados × ~6 páginas na mediana, com teto de 20, ≈ **5.000–7.000**.
- A lista de mercados da Gamma, para o sorteio e o filtro de volume e tipo, pela paginação nova: 2025 com ~7.800 mercados ≈ **80** consultas. Em 2026 não é preciso listar, porque as entradas vêm das carteiras; o volume do mercado de teste é conferido na Gamma por lote de `condition_ids`, ≈ **30–100** consultas (o tamanho do lote é confirmado no início da coleta, não foi testado na Etapa 0).

**Total ≈ 11.000–13.000 consultas, ~1,5–2 h a ≤ 2 por segundo**, sequencial, com a regra de parada nova. A coleta completa pede aprovação do fundador.

## Emenda 2: script, piloto e detalhes fixados antes da coleta (2026-12-23)

O fundador aprovou a coleta completa **na OCI**, em diretório separado (`~/polymarket-probe`), sem tocar na v5b e na v6. Pediu ainda dois cuidados, adotados abaixo. Só voltaria para nova aprovação se o total passasse de ~15 mil consultas; o script tem teto de 15.000.

**Checagem da OCI:**
- duas consultas de teste voltaram 200, sem bloqueio de *datacenter* ou Cloudflare;
- 41 GB livres em disco;
- a v5b e a v6 seguem ativas, só lidas com `systemctl is-active`.

**Piloto na OCI (6 consultas, contadas no total):**
- a paginação da Gamma (`/markets/keyset` com `after_cursor`, 100 por página) respeita volume e datas;
- por carteira, `status=OPEN` já contém as perdedoras não resgatadas (`REDEEMABLE_LOST` não acrescentou nada), então o histórico usa `CLOSED` + `OPEN`;
- `/v2/trades` aceita `side=BUY` por mercado.

**Detalhes fixados no script** ([`tools/polymarket/informed_wallets.py`](../../tools/polymarket/informed_wallets.py), com testes):
- **Fração *maker* na mesma janela:**
  - consultas por carteira só de 2025 (`start`/`end`), com `taker_only` `true` e `false`, uma página cada;
  - se a página com *maker* encher, as duas contagens só valem para negócios **depois** do mais antigo dela.
- **Filtros iguais nos dois grupos:**
  - o controle (do meio do ranking para fora) passa pelos mesmos filtros de dois lados e de *maker* que as informadas;
  - fração *maker* desconhecida também exclui;
  - no máximo 300 verificadas por grupo.
- **Sem pulo por horário:**
  - a especificação oficial diz que `start`/`end` de `/v2/trades` só valem na busca por carteira; por mercado, a ordem é fixa, dos mais novos para os mais antigos;
  - por isso o seguidor percorre só as compras (`side=BUY`), com teto de 20 páginas por mercado;
  - o relatório mostra quantas entradas ficaram além do teto, separando as **cedo** (primeira metade da vida do mercado).
- **Taxa:**
  - fórmula oficial: ações × alíquota × p × (1 − p);
  - em todo mercado com `feesEnabled` aplico a alíquota de **5%**, a maior das categorias. É conservador: os campos da Gamma não dizem a alíquota.
- **Exclusão "Up or Down":** vale para todo título com "Up or Down", inclusive índices de ações, que também são jogo de velocidade.
- **Entrada de teste:**
  - uma por carteira e mercado, o lado com maior custo;
  - o preço da carteira é o preço médio, e o horário é `first_entry_at`;
  - a amostra do seguidor é sorteada só entre as entradas de 5¢ a 95¢.
- **Carteiras novas (à parte):**
  - das compras de pelo menos US$ 10 mil vistas nos negócios baixados, até 200 carteiras sorteadas recebem uma consulta da primeira atividade;
  - é "nova" se essa atividade foi até 7 dias antes da aposta.

## Emenda 3: tratamento do 503 `request_timeout` (2026-12-23, aprovada pelo fundador)

**O que aconteceu:** a coleta parou depois de 273 consultas (271 OK), pela regra vigente. A segunda página de posições de um mercado grande (o 13º da amostra de formação) deu 503 duas vezes seguidas, mesmo com a nova tentativa depois de 5 s. A resposta trazia `"code":"request_timeout","retryable":true`: era a consulta estourando o tempo no servidor, não bloqueio nem limite de ritmo.

**Nova regra, só para 503 `request_timeout`:**
- até 3 novas tentativas, depois de 10, 30 e 60 s;
- se ainda falhar, o item (mercado, carteira ou mercado do seguidor) é gravado como **falho**, pulado e contado no relatório;
- a coleta só para se 3 itens seguidos falharem.

O resto continua igual: 429 para na hora; outro 5xx tem uma nova tentativa depois de 5 s e, se repetir, para; 4xx de parâmetro é registrado e a coleta segue.

**Na análise:** itens falhos ficam fora das candidatas e do ranking. Na fração *maker*, contam como "desconhecida" e excluem a carteira. No seguidor, aparecem com status "falhou". O relatório informa quantos falharam por etapa e se a falha se concentra em mercados gigantes.

## Emenda 4: coleta em paralelo (2026-12-23, aprovada pelo fundador)

Cada consulta leva ~2 s para responder, então a coleta sequencial rendia ~25 consultas/min (~8 h no total). O fundador aprovou rodar em paralelo, mantendo:
- o teto de **≤ 2 consultas por segundo** no total;
- a mesma regra de parada: 429 para na hora; 503 `request_timeout` com novas tentativas e trava de 3 itens falhos seguidos; outros 5xx com uma nova tentativa.

**Como funciona:**
- os itens de cada etapa rodam em até 5 *workers* (`--workers 5`);
- um limitador global espaça o **início** de quaisquer duas consultas em pelo menos 0,5 s, o que dá ≤ 120 por minuto;
- log, contagem e trava de falhas seguidas são compartilhados;
- qualquer parada interrompe todos os *workers*;
- se os 503 subirem, baixo para 2–3 *workers*.

**Fração *maker* em ondas:** as carteiras ainda sem fração *maker* contam provisoriamente como aprovadas. Baixo as pendentes em paralelo e repito a seleção até não sobrar nenhuma. A ordem e os filtros são os mesmos da Emenda 2; só muda a ordem de busca.

O desenho, os critérios e as amostras não mudam. O que foi gravado antes continua valendo, porque a coleta retoma de onde parou.

## Limites esperados
- **Viés de sobrevivência:** carteiras que pararam de operar ficam com poucas entradas no teste. A medida é por entrada, não por carteira.
- **Proxies:** a Polymarket usa carteiras proxy. Uma pessoa pode ter várias carteiras, o que dilui a recorrência.
- **Preço do seguidor:** o primeiro negócio seguinte não garante o tamanho. Para entradas grandes, o preço real seria pior; o tamanho contra a profundidade é reportado.
- **Taxas e regras mudaram ao longo de 2025–2026.** A taxa é usada só quando a Gamma informa.
- Não mede atraso real de detecção nem execução.

## Próximos passos
1. Commitar este plano e D-025.
2. Com aprovação, Etapa 0 (≤ 60 consultas) → emenda com contagem, teto e estimativa refeita.
3. Com nova aprovação, script e testes commitados, coleta, análise, relatório, wiki e log, testes e `wiki-lint --strict`, commit no main.
