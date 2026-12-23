# Sonda de só leitura: carteiras informadas na Polymarket preveem resoluções fora da amostra?

**Status:** plano em **draft**, pré-registrado em 2026-12-23 **antes de qualquer consulta** à Polymarket. Frente exploratória autorizada pelo fundador ([D-025](../DECISIONS.md)). Só leitura de dados públicos, R$ 0, sem conta, carteira, capital nem ordens (D-009). v5b e v6 seguem intocadas na OCI até as leituras de 19–21/01. Nenhuma consulta sai antes de o fundador aprovar a **Etapa 0** (contagem) e, depois, a estimativa refeita.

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
