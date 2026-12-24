# Maelstrom — índice

Copy trading de memecoins na Solana orientado por grafos, acumulação e gestão de risco. Leia primeiro as [decisões](DECISIONS.md) e o [guia de uso](README.md).

**Estado:** projeto **formalmente encerrado por D-007, restabelecida em D-009** após a reabertura histórica D-008; a pesquisa Hyperliquid é exploratória e gratuita. D-011 aposentou a v4; em 2026-12-22 às 14:59 UTC a v4 estava inativa, a v5b ativa e a unidade `maelstrom-shadow-v6.service` ausente. O plano registra triagem v6 iniciada, cujo andamento não foi consultado. D-012/D-013 tratam da parada e do resultado inconclusivo. Não há bot de execução ou programa on-chain implementado, rentabilidade comprovada ou capital liberado. A wiki contém 45 páginas; cada uma aparece uma única vez no índice.

**Triagem kill-fast:** o Gate 1 foi executado em 2026-12-18 com 11 chamadas públicas gratuitas, sem 429, e terminou **INCONCLUSIVO** — a primeira candidata tinha ~11 dias recuperáveis, o universo tem só três endereços escolhidos após destaque e faltavam transferências/liquidez para medir hold e impacto. Gate 2 não foi executado. Ver [plano das candidatas](plans/2026-12-18-copy-carteiras-candidatas.md). A campanha encerrada em D-006 não foi retomada; reabertura formal futura requer novo pedido explícito.

## Produto e estratégia
- [Maelstrom — Produto e Escopo](wiki/produto-maelstrom.md) — direção aprovada em D-001 e estado real do projeto.
- [Estratégia de Negócio — Cascata de Escolhas e Monopólio](wiki/estrategia-negocio-cascata-escolhas.md) — hipótese estratégica (*Playing to Win* + *Zero to One*): meta de ≥ US$ 20k/mês, nicho de cofres quantitativos auditáveis, vantagem competitiva, competências e sistemas de gestão.
- [Camada DeFi Realtime na HyperEVM — Wrapper Líquido vs. Splitter Contínuo](wiki/camada-defi-realtime-hyperliquid.md) — hipótese de Estágios 2–3: comparação entre cota líquida `ERC-4626` + crédito/*looping* (preferida) e splitter contínuo sem vencimento estilo *f(x) Protocol*, descartando `PT/YT` por temporada em Vaults perpétuos.
- [Estratégia de Acumulação](wiki/estrategia-acumulacao.md) — evolução de seguir trades para acompanhar fluxo sustentado; universo inicial em aberto.
- [AFLC — Sinal Candidato de Acumulação](wiki/sinal-aflc.md) — núcleo A0, retenção revisada e sequência de ablações.
- [Funding Graph](wiki/funding-graph.md) — financiamento e clusters como evidência probabilística de relacionamento.
- [Seleção de Carteiras e Anti-Farming](wiki/selecao-carteiras-anti-farming.md) — histórico, toxicidade e rotação da watchlist.

## Arquitetura e dados
- [Arquitetura do Sistema](wiki/arquitetura-sistema.md) — seis responsabilidades e fronteiras off-chain/on-chain.
- [Ingestão de Dados Solana](wiki/ingestao-dados-solana.md) — streams, ALTs, continuidade e histórico.
- [Execução e Liquidez](wiki/execucao-liquidez.md) — simulação, impacto, envio e distinção WSOL/SOL nativo.
- [Ciclo de Vida e Reconciliação de Ordens](wiki/ciclo-vida-ordens.md) — intenção, assinatura, incerteza, retransmissão e posição real.
- [Simulação Contrafactual de Execução](wiki/simulacao-contrafactual.md) — fidelidade por programa, cenários S1/S2/S3 e live-to-sim.
- [P0 — Viabilidade da Coleta PumpSwap](wiki/viabilidade-coleta-p0.md) — cobertura exata, eventos Buy/Sell, ordem intrasslot, rate limit, volume e gate.
- [P0-A — Amostra Limitada de Eventos PumpSwap](wiki/amostra-p0a-pumpswap.md) — 12.248 eventos em 3,69 MB, cobertura 247/247, 450 pools, 0,0177% de divergência e vaults 4/4.
- [Harness B0/B1/B1b — Dry-Run PumpSwap](wiki/harness-b0-b1b-pumpswap.md) — três janelas; B1b falha com custos e mostra como ler média, mediana e outliers.
- [Protocolo de Avaliação — Fase 1](plans/2026-12-08-protocolo-avaliacao.md) — draft de metas, janelas, custos e critérios; limiares ainda não selados.

## Risco e proteções propostas
- [Gestão de Risco](wiki/gestao-risco.md) — dimensionamento, exposição e distinção entre gasto e perda.
- [Saídas e Desrisco](wiki/saidas-desrisco.md) — parciais, trailing stop e cluster exit; limites de execução.
- [Contabilidade de Posições e Resíduos](wiki/contabilidade-posicoes.md) — inventário, fluxos, write-off físico/contábil e recuperação.
- [PositionGuard — Proteção de Posição](wiki/position-guard.md) — proposta de marcador por mint e limites de swap; não é custódia fria.
- [SessionVault — Custódia e Limites de Gasto](wiki/session-vault.md) — separação hot/cold e janela de gasto; ciclo de venda ausente no exemplo.

## Validação e sustentabilidade
- [Validação em Shadow Mode](wiki/validacao-shadow-mode.md) — PnL líquido, atraso, vieses e critérios ainda por definir.
- [Critérios de Avanço e Interrupção](wiki/criterios-avanco-interrupcao.md) — três estados de evidência e alcance de cada conclusão experimental.
- [Protocolo Estatístico de Validação](wiki/protocolo-estatistico.md) — lucro absoluto versus delta do grafo, poder, dependência e testes repetidos.
- [Estudo de Copy Trading — Alcance da Evidência](wiki/evidencia-estudo-copy-trading.md) — conferência do artigo 14%/3% e limites de transferência ao Maelstrom.
- [Infraestrutura e Custos](wiki/infraestrutura-custos.md) — estimativas históricas de RPC/gRPC/VPS, sem contratação ou preços verificados.
- [Premissas Financeiras e Evidência](wiki/premissas-financeiras.md) — retornos, probabilidades e alegações sem comprovação apresentada.
- [Escala e Monetização](wiki/escala-monetizacao.md) — multi-regime, LP e eventual produto/API como hipóteses futuras.
- [Deságio de ativos com fila de resgate](wiki/desagio-fila-resgate.md) — por que comprar abaixo do NAV e esperar a fila foi encerrado (D-033).
- [O Que a Literatura Diz Sobre os Vetores (dez/2026)](wiki/literatura-vetores-2026-12.md) — cópia de carteiras não paga após atraso e custo; o único candidato novo, tendência diversificada fora de cripto, foi testado e deu PARAR.
- [Mercados HIP-3 na Hyperliquid — Mapa e Sondagem](wiki/hip3-mercados-hyperliquid.md) — sonda de 2026-12-23 (93 consultas): 6 de 10 criadores mortos, xyz domina; taxa corrigida em 2026-12-24 (0,009% taker em 134 de 140 mercados do xyz), margem separada por criador; *funding* torto pequeno (io ~4% a.a. acima do xyz), diferença de preço entre criadores abaixo do custo, efeito de fim de semana que se inverte fora da amostra. Sem ineficiência que pague custo e liquidez.
- [Monetização e Oportunidades — Hyperliquid](wiki/monetizacao-hyperliquid.md) — hipóteses de escada sem capital (Web App + Builder Code → Vault nativo → DeFi/Tranches na HyperEVM), condicionados à validação prévia.
- [Vaults de Referência na Hyperliquid — Panorama e Estratégias](wiki/vaults-referencia-hyperliquid.md) — retrato ao vivo (2026-12-22) dos 9.482 vaults: mediana +0,9% a.a. entre os 66 com TVL ≥ US$ 100 mil, baixa alavancagem (0,01×–1,41×) e predominância de força relativa *long/short* e tendência entre os maiores independentes positivos.
- [Rotação Contínua e Filtros Anti-Hedge — Hyperliquid](wiki/rotacao-filtros-hyperliquid.md) — motor estilo índice, separação `perpAllTime` vs *spot*, guarda `clearinghouseState`, *netting* e evolução v4 → v5 → v5b em paralelo na OCI.
- [Sorte, Maldição do Vencedor e Ruído na Seleção — Hyperliquid](wiki/sorte-ruido-selecao-hyperliquid.md) — hipóteses: filtro de consistência também aprova sorte, analogia com S&P 500 limitada, regressão à média, mês negativo esperado e ranking ruidoso; por que testar fora da amostra.
- [Sinal Agregado de Contas Consistentes — Hyperliquid](wiki/sinal-agregado-hyperliquid.md) — hipótese não testada: medir a exposição conjunta de muitas contas consistentes em vez de copiar 10 indivíduos; riscos e teste possível só daqui para frente.
- [Sinal Contrário das Contas Voláteis — Hyperliquid](wiki/sinal-contrario-volateis-hyperliquid.md) — hipótese não testada: amontoado de contas voláteis e alavancadas numa direção como sinal de excesso; riscos e teste possível.
- [Séries de Promoção e Rebaixamento de Carteiras — Hyperliquid](wiki/series-promocao-rebaixamento-hyperliquid.md) — hipótese do fundador refinada: séries A–D, consistência como risco, rebaixamento por perda, campeão e desafiante; simulação sem evidência, rebaixamento piorou o resultado.
- [Troca de Carteiras e Traders que Somem — Hyperliquid](wiki/troca-carteiras-hyperliquid.md) — hipótese do fundador e sondas *kill-fast* (2026-12-22): o dinheiro é rastreável pelo grafo interno, mas 0/6 destinos das mega-baleias e 0/2 da faixa média passaram no filtro de *swing* da v5b; Bloco 3 encerrado como "rastreável mas sem *swing* copiável".
- [O Que É Previsível na Cópia de Traders — Hyperliquid](wiki/o-que-e-previsivel-hyperliquid.md) — hipótese: risco, custos e quebras são previsíveis, vencedores só fracamente; motor deve evitar perdedores e controlar risco.
- [Motor de Pesos do Índice de Traders — Hyperliquid](wiki/motor-pesos-hyperliquid.md) — hipótese: pesar todos por evidência e atualizar aos poucos, livro consolidado e travas; simulação sem evidência, diversificação explicou quase tudo.
- [Pós-Cascata de Liquidações e Anti-Copy — Hyperliquid](wiki/pos-cascata-liquidacoes-hyperliquid.md) — hipótese não testada: por que inverter perdedores 1:1 falha em taxas, e como explorar *crowding* alavancado e reversão pós-liquidação via `liquidationPx` público.
- [Confluência de Alta Convicção e Especialista por Ativo — Hyperliquid](wiki/confluencia-especialista-ativo-hyperliquid.md) — hipótese não testada: ficar em caixa e operar apenas confluência rara de contas independentes com tamanho relativo relevante e histórico positivo na moeda específica.
- [Motor Consolidado Multi-Bloco e Empilhamento de Yield — Hyperliquid](wiki/motor-consolidado-multibloco-hyperliquid.md) — visão arquitetural (hipótese): validar cada bloco isolado, combinar só os aprovados via *netting* global e escudo único, empilhamento de *yield* mecânico e calibração realista de expectativas.
- [Teto Estrutural do Copy Trading de Perps e Contradições da v6 — Hyperliquid](wiki/teto-estrutural-copy-perps-hyperliquid.md) — análise do Maximus (2026-12-24): limites de SNR/seleção adversa/`N=33`, duas contradições da v6 (corte de cauda direita e *spot* volátil em conta unificada), 4 hipóteses comportamentais alternativas, viabilidade offline e checklist forense para 21/01.
- [Mercados de Previsão (Polymarket) e Visão Multichain de Motores](wiki/mercados-predicao-multichain.md) — hipótese futura (pós-Hyperliquid): eventual Motor 2 descorrelacionado em mercados de previsão *on-chain* (arbitragem, *market making*, *capped vault* `ERC-4626`/`ERC-7540`) e efeito multiplicador de negócio de Vaults/Builder Codes.
- [Vaults e Índices de Especialistas em Mercados de Previsão](wiki/vaults-especialistas-mercados-previsao.md) — referências ZEIT, Polythemes, Gizmolab e Polymarket Analytics; hipótese de monopólio em duas camadas (Vault-Bandeira único `ERC-7540` + *User Vaults* opcionais com transparência radical), condicionada a D-025, que deu PARAR (D-026).
- [Triagem Spot — Compradores de Projetos Novos na Hyperliquid](wiki/triagem-spot-hyperliquid.md) — hipótese separada de perps; resultado relatado de busca local sem candidatas verificadas, com cobertura limitada.

## Rastreabilidade
- [Histórico documental](log.md) — aprovação, origem e registro da ingestão.
- [Conversa Hyperliquid — escada, DeFi e rotação (2026-12-20)](raw/processed/2026-12-20-conversa-hyperliquid-vault-defi-rotacao.md) — deploy OCI da v4, consultas ao vivo (`clearinghouseState`, `portfolio`), escada Builder Code → Vault → HyperEVM e rotação contínua.
- [Primeira conversa com Maximus](raw/processed/first-conversation-maximus.md) — fonte integral arquivada; data original não informada.
- [Resposta da Rodada 1](raw/processed/2026-12-07-maximus-rodada-1.md) — transcrição da resposta recebida no chat, com divergências preservadas no original.
- [Corrigenda da Rodada 1 — síntese](raw/processed/2026-12-07-maximus-corrigenda-rodada-1-sintese.md) — retratações e H1/H2/H3 reformuladas.
- [Rodada 2 — síntese](raw/processed/2026-12-07-maximus-rodada-2-sintese.md) — descoberta, grafo, AFLC e braços de comparação.
- [Rodada 3 — síntese](raw/processed/2026-12-07-maximus-rodada-3-sintese.md) — correções da Rodada 2, política candidata e exemplos.
- [Rodada 4 — síntese](raw/processed/2026-12-07-maximus-rodada-4-sintese.md) — correções da Rodada 3, dataset, estatística e piloto.
- [Questionário em oito rodadas](plans/2026-12-07-perguntas-planejamento-maximus.md) — 40 perguntas originais; próxima resposta aguardada: 22–26.
- [Devolutiva inicial da Rodada 1](plans/2026-12-07-devolutiva-rodada-1-maximus.md) — histórico dos primeiros pedidos de correção.
- [Plano da Fase 0 — PumpSwap](plans/2026-12-08-fase-0-pumpswap.md) — sonda gratuita, gate de cobertura e limites.
- [Resultado P0 PumpSwap](raw/processed/2026-12-08-p0-pumpswap-resultado.md) — relatório da execução, JSON de resumo e bruto compactado.
- [Resultado P0-A PumpSwap](raw/processed/2026-12-08-p0a-pumpswap-resultado.md) — amostra de eventos, consumo e validação do adaptador.
- [Resumo A2 do adaptador](raw/processed/2026-12-08-p0a-adapter-summary.json) — pools, carteiras, consistência de reservas e checks de vaults.
- [Harness 0 bps](raw/processed/2026-12-08-p0a-harness-dryrun-0bps.json) e [100 bps](raw/processed/2026-12-08-p0a-harness-dryrun-100bps.json) — dry-run histórico; valores de 100 bps anteriores à correção, não usar como custo real.
- [Campanha de três janelas](raw/processed/2026-12-08-campaign1/summary.json) — piloto histórico, anterior à correção do custo.
- [Auditoria corretiva do harness](raw/processed/2026-12-08-corrected-audit.md) — custo corrigido, entrada `slot+1`, deduplicação, borda e outlier; orientação ainda não normalizada.
- [Campanha micro-fluxo — W01](raw/processed/2026-12-08-microflow-campaign/w01-result.json) — exemplo das 12 janelas horárias concluídas em 2026-12-09; dados brutos e metadados.
- [Auditoria final do micro-fluxo](raw/processed/2026-12-09-microflow-audit.md) — 12 janelas, orientação normalizada e B1b negativo a 25 bps.
- [Janela técnica de acumulação](raw/processed/2026-12-09-accumulation-technical.md) — 140.907 registros; tabela financeira histórica afetada por bugs, com corrigenda explícita.
- [Campanha de acumulação em minutos](plans/2026-12-09-accumulation-campaign.md) — pré-registro, 12 janelas de 20 min, A0/FLOW contra B0/B1.
- [Manifesto da campanha encerrada](raw/processed/2026-12-09-accumulation-campaign/manifest.json) — registro original: oito coletas concluídas, uma falha e três não executadas; D-006 encerra sem retomada.
- [Análise parcial W02–W08](raw/processed/2026-12-14-accumulation-partial-audit.md) — sete janelas analisadas; seleção A0 melhor, lucro operacional não validado; W09 preservada.
- [Diagnóstico inicial de execução e perdas](raw/processed/2026-12-18-diagnostico-execucao-perdas.md) — distribuição de perdas modeladas, heterogeneidade de BuyEvent e validação matemática pendente.
- [Hyperliquid Gate 1 — relatório v2](raw/processed/2026-12-18-hyperliquid-gate1-report-v2.md) — veredito original PARAR, posteriormente corrigido para PASSAR por critério de histórico; Gate 2 foi executado e sua versão corrigida consta abaixo.
- [Hyperliquid forward shadow — Etapa 1 v5b (congelada e em execução paralela na OCI)](raw/processed/2026-12-20-hyperliquid-shadow-select-report-v5b.md) — varredura integral `perpAllTime` (1.970 contas, 2.455 chamadas, 0 429) → 93 consistentes → 10 Principal + 10 Controle pareados `[0,5×, 2,0×]` ([watchlist v5b](plans/2026-12-20-hyperliquid-shadow-watchlist-v5b.json), `SHA-256 847387df…`), 12 livros (`1x_stop`, `1x_mirror`, `2x_stop`).
- [Hyperliquid forward shadow — Etapa 1 v5 (parada honesta em 400 candidatos)](raw/processed/2026-12-20-hyperliquid-shadow-select-report-v5.md) — 477 chamadas, 0 429; 5 aprovados (< mínimo 6); demonstrou que 8/10 do Principal da v4 caem ao separar `perpAllTime` de *spot* e aplicar filtros anti-hedge.
- [Hyperliquid forward shadow — Etapa 1 v4](raw/processed/2026-12-18-hyperliquid-shadow-select-report-v4.md) — seleção histórica; 133 avaliados → 10 copiáveis + controle de 10 disjunto. O shadow foi aposentado em D-011.
- [Deploy na OCI — Hyperliquid forward shadow v4](plans/2026-12-18-hyperliquid-shadow-oci-deploy.md) — guia passo a passo de envio via `rsync`, serviço `systemd` 24/7, `summary` e backup.
- [Hyperliquid forward shadow — Etapa 1 v3](raw/processed/2026-12-18-hyperliquid-shadow-select-report-v3.md) — faixa US$ 25 mil–5 mi, ≤ 10 posições; 100 candidatos → 4 copiáveis + controle de 10 disjunto; congelada.
- [Hyperliquid forward shadow — Etapa 1 v2](raw/processed/2026-12-18-hyperliquid-shadow-select-report-v2.md) — Opção 2 aprovada; 120 candidatos → 4 copiáveis + controle de 10 disjunto; congelada, abaixo da meta de 10.
- [Hyperliquid forward shadow — Etapa 1 (v1)](raw/processed/2026-12-18-hyperliquid-shadow-select-report.md) — 48.300 contas → 60 candidatos → 2 copiáveis + controle de 10; congelado, decisão sobre o funil pendente.
- [Hyperliquid Gate 2 v2 — bug de ordenação corrigido](raw/processed/2026-12-18-hyperliquid-gate2-report-v2.md) — mesmo protocolo; Top 5/10 −US$ 13,54 base; PARAR; supera a v1.
- [Hyperliquid Gate 2 — fora da amostra (v1, corrompida)](raw/processed/2026-12-18-hyperliquid-gate2-report.md) — dias 16–30, 41 contas, Top 5/10 congelados nos dias 1–15; todos os cenários negativos; PARAR; Gate 1 corrigido para PASSAR.
- [Hyperliquid Gate 1 — sonda v1 histórica](raw/processed/2026-12-18-hyperliquid-gate1-report.md) — 18 chamadas; primeira sonda, superada pela v2.
- [Polymarket — sonda de carteiras informadas (plano executado)](plans/2026-12-23-polymarket-carteiras-informadas.md) — só leitura (D-025): carteiras direcionais com acerto recorrente em 2025 preveem resoluções de 2026? E o seguidor a +1/+5 min ainda ganha? Exclui *market makers* (fração *maker* > 50%, dois lados > 30%); PASSAR com seguidor ≥ +5% por aposta, intervalo de 95% > 0 e acima do controle. Executado, PARAR; encerrado por D-026.
- [Vault de *market making* na Polymarket (plano da porta)](plans/2026-12-24-polymarket-maker-porta.md) — D-036: rascunho para revisão; bolo de recompensas, capacidade com US$ 1 milhão e saltos.
- [CLV de especialistas na Polymarket — relatório](raw/processed/2026-12-24-polymarket-clv-report.md) — **PARAR**: seguidor a +5 min perde 1,41¢ por cota; as escolhidas não superam as sorteadas. Encerra a tese do índice.
- [CLV de especialistas na Polymarket (plano)](plans/2026-12-24-polymarket-clv.md) — D-035: aprovado; nota pelo CLV bruto, veredito pelo líquido; seleção em jan–mai, teste em jun–nov, seguidor a +5 min até o início do jogo, sem consultas.
- [Porta de entrada da proteção contra liquidação (regra)](plans/2026-12-24-antiliquidacao-porta.md) — D-034: dívida, fatia necessária e concorrência em redes fora do DeFi Saver. Encerrada por foco em D-035, sem veredito.
- [Porta de entrada PT/YT da Pendle — relatório](raw/processed/2026-12-24-pendle-porta-report.md) — **INCONCLUSIVO**: a lista pública esconde mercados que quebraram e só cabe US$ 1,08 mi.
- [Porta de entrada PT/YT da Pendle (regra)](plans/2026-12-24-pendle-pt-porta.md) — D-032: amostra, ativos quebrados, histórico e liquidez; sem olhar retornos.
- [Tendência diversificada fora de cripto — relatório](raw/processed/2026-12-24-tendencia-report.md) — **PARAR**: Sharpe 0,01 com o *funding* do xyz; nem sem custos passaria, pela queda de 31%.
- [Tendência diversificada fora de cripto (plano)](plans/2026-12-24-tendencia-diversificada.md) — D-030: 13 mercados do xyz, regra única de 12 meses, quatro critérios. Aprovado em 2026-12-24.
- [Rechecagem xyz × io — relatório](raw/processed/2026-12-24-hip3-xyz-io-report.md) — **MORRE**: a diferença capturada é ~0 bp antes de custos.
- [Rechecagem xyz × io com a taxa corrigida (regra)](plans/2026-12-24-hip3-xyz-io.md) — D-030: três critérios, só com brutos em disco.
- [Porta de entrada do V4, *token unlocks* — relatório](raw/processed/2026-12-24-unlocks-porta-report.md) — **ENCERRAR V4**: 22 *cliffs* conhecidos 14 dias antes, contra 200 exigidos; a fonte da época (capturas da DefiLlama na Wayback Machine) existe, com buracos.
- [Porta de entrada do V4, *token unlocks* (regra)](plans/2026-12-24-unlocks-porta-entrada.md) — D-029: existe calendário da época e há ≥ 200 *cliffs* de ≥ 2% em perps da Hyperliquid? Sem olhar retornos.
- [Antecipar a quebra de *User Vaults* — relatório](raw/processed/2026-12-24-vaults-sobrevivencia-report.md) — zero consultas: **PARAR**. Captura de 42,4% das quebras com 20% de alertas e +2,3 pp sobre a regra boba; 14,7% dos pares vault-corte quebram em 12 semanas. Notas descritivas de *makers* da Polymarket e cauda do HLP. Encerrada em D-028, com a Frente B.
- [Antecipar a quebra de *User Vaults* (plano)](plans/2026-12-24-vaults-sobrevivencia.md) — 100% offline (D-027): cinco sinais na data contra a regra boba de queda > 30%, na cota do depositante; inclui nota descritiva de *makers* da Polymarket e cauda do HLP.
- [Índice curado de *User Vaults* × HLP (plano)](plans/2026-12-23-hyperliquid-vault-index.md) — frente *kill-fast* (D-023): Meta-Vault que escolhe *User Vaults* por regras point-in-time (V0/V1/V2, teto de 20%, sobra no HLP), com taxa dupla; executado, PARAR.
- [Carteiras informadas na Polymarket — relatório](raw/processed/2026-12-23-polymarket-carteiras-report.md) — 11.020 consultas, só leitura (D-025): **PARAR**. As 48 informadas (depois de excluir 197 *market makers* do topo) dão ao seguidor a +5 min +4,5% por aposta, com intervalo de 95% de −4,9% a +14,9%; controle −7,9%. Revisão offline de 2026-12-24 corrige a leitura do atraso; encerrada em D-026. Achados de método: `CLOSED` × `REDEEMABLE` e fração *maker* via `taker_only`.
- [Índice curado de *User Vaults* × HLP — relatório](raw/processed/2026-12-23-hyperliquid-vault-index-report.md) — 1.256 consultas, todas 200; 1.254 vaults (623 fechados); abr/2024–nov/2026. Líquido das duas taxas: V0 −76,2%, V1 −29,6% e V2 −24,9% a.a., contra HLP +17,2% a.a. (Sharpe 2,48): PARAR. Confirmado por Modified Dietz. Frente encerrada (D-024).
- [Arbitragem de *funding* Hyperliquid × Binance (plano)](plans/2026-12-23-funding-cross-exchange.md) — frente *kill-fast* (D-021), Etapa A: vende onde o *funding* é maior e compra na outra exchange; X1 entra com *spread* de 72 h ≥ 25% a.a., X2 com ≥ 40%; custos de 12/40 bps nas 4 pernas; executado, INCONCLUSIVO.
- [Arbitragem de *funding* Hyperliquid × Binance — relatório](raw/processed/2026-12-23-funding-cross-exchange-report.md) — zero consultas à Hyperliquid; 845 à Binance (838 com 200 e 7 símbolos inexistentes); 146 moedas; 1.318 dias. 1,0×: X1 maker +17,0% a.a., X2 maker +15,1%, taker ≤ +8,8%: INCONCLUSIVO. |*spread*| mediano de 25,7% a.a. (2023) para 5,3% (2026); 2025–2026 perto de zero. Frente encerrada (D-022).
- [Fator tamanho/diluição G1/G2 (plano)](plans/2026-12-23-hyperliquid-fator-tamanho.md) — frente nova (D-019): 25% BTC + 25% ETH comprados contra 50% vendidos nas posições 31–70 por volume, troca a cada 30 dias; G2 tira vendidos com *funding* < −20% a.a.; executado, PARAR.
- [Fator tamanho/diluição — relatório](raw/processed/2026-12-23-hyperliquid-fator-tamanho-report.md) — 2.679 consultas, todas 200; 1.299 dias (jun/2023–dez/2026). Custo base: G1 e G2 +10,4% a.a., Sharpe 0,55, queda −24%, 2 de 4 anos positivos: PARAR por margem estreita. Vendida +36 pp; 51 moedas sem *funding* na API em parte de 2023 (no máximo INCONCLUSIVO). Frente encerrada (D-020).
- [Momentum lento S1/S2 (plano)](plans/2026-12-23-hyperliquid-momentum-lento.md) — teste final offline (D-018) sobre os dados já coletados: S1 é a M2 no Top 10 com retorno de 30 dias e troca a cada 14; S2 compra 3 no Top 10 e vende 5 nas posições 11–20 (pós-diagnóstico, no máximo shadow); executado, PARAR.
- [Momentum lento — relatório](raw/processed/2026-12-23-hyperliquid-momentum-lento-report.md) — zero consultas; giro ~146×; custo base S1 +5,4% a.a. (Sharpe 0,32, FARTCOIN 79% do ganho) e S2 +6,2% a.a. (Sharpe 0,35); maker até +12,2%: PARAR. Frente de momentum encerrada.
- [Momentum fora da amostra 2023–2026 (plano)](plans/2026-12-22-hyperliquid-momentum-oos.md) — M1/M2 sem mudança, num universo Top 10 point-in-time por volume de 30 dias; velas diárias de todos os perps e *funding* só onde preciso; executado, PARAR.
- [Momentum fora da amostra — relatório](raw/processed/2026-12-22-hyperliquid-momentum-oos-report.md) — 1.927 consultas, todas 200; 235 perps com as 58 delistadas; 1.421 dias. Top 10 custo base: M1 −5,7% a.a., M2 +1,1% a.a.: PARAR. M2 maker +14,8% a.a. (diagnóstico). Top 20 pior; ponta vendida da M2 vira positiva (+14,4 pp) e a comprada negativa. Dados brutos fora do git, com `manifest.json`.
- [Tendência e momentum nos 10 perps (plano)](plans/2026-12-22-hyperliquid-momentum.md) — último teste kill-fast 100% offline: M1 tendência por moeda, M2 força relativa neutra em dólar, rebalanceamento diário e alvo de volatilidade de 2,1%/dia; executado, PASSAR pela M2.
- [Tendência e momentum — relatório](raw/processed/2026-12-22-hyperliquid-momentum-report.md) — zero consultas; M2 +62,9% a.a. (+29,3% em 192 dias), Sharpe 1,53, metades +9,9% / +141,5%: PASSAR. M1 falhou pela primeira metade negativa. Ganho concentrado em set–dez/2026 e na ponta comprada; amostra curta e com viés de sobrevivência; pede teste fora da amostra.
- [Carry de funding delta-neutro (plano)](plans/2026-12-22-hyperliquid-funding-carry.md) — teste kill-fast 100% offline sobre o *funding* já salvo das 10 moedas, com F0 sempre ligado, F1 liga/desliga e F2 rotação top-3; executado, PARAR; encerrado por D-016.
- [Carry de funding — relatório](raw/processed/2026-12-22-hyperliquid-funding-carry-report.md) — zero consultas; melhor resultado 5,9% a.a. líquido sobre o capital total (F2 nas 10 moedas, maker, 0,67×) e 5,0% no Core 4 (F0), abaixo do piso de 8%; PARAR. INIT com *funding* de −102% a.a. mostra o risco de cauda.
- [Bloco 2 — pós-cascata e manada de voláteis (plano)](plans/2026-12-22-hyperliquid-bloco2-pos-cascata.md) — kill-fast em duas etapas, com critério pré-registrado contra B0 (só preço) e B1 (*funding* extremo); etapa A executada com veredito PARAR; bloco encerrado por D-015 sem abrir a etapa B.
- [Bloco 2 — relatório da etapa A](raw/processed/2026-12-22-hyperliquid-bloco2-stage-a-report.md) — 121 consultas, todas 200; reverter choques de 1 h ≥ 3σ em 10 perps deu −49 bps/evento líquido (B0) e −92 bps (B1) em 24 h; PARAR. Diagnóstico: queda +83 bps, alta −159 bps; A0 sem sinal contrário (correlação +0,17).
- [v6 — índice amplo de traders (plano draft)](plans/2026-12-21-hyperliquid-v6-indice-amplo.md) — sorteio após filtro perp de D-010, grupos de 25–50, pesos por risco e travas; motor local e triagem iniciada conforme plano, serviço separado sujeito a autorização.
- [Universo Hyperliquid congelado em 2026-12-21](plans/2026-12-21-hyperliquid-universe-frozen.json) — 4.827 contas do filtro de tamanho e atividade, SHA-256 `25bd83a3…`; reduz seleção posterior ao congelamento, sem eliminar vieses anteriores ou de cobertura.
- [Gate v5b — relatório da varredura completa](raw/processed/2026-12-21-hyperliquid-gate-v5b-report.md) — 1.970 chamadas, todas 200; aprovados − reprovados +2,5 / +2,4 / −4,0 p.p. por mês; p = 0,54; ranking sem poder preditivo; INCONCLUSIVO. Extensão de reseleção mensal: 8 de 10 meses positivos, mas agosto −31 p.p.; PARAR. Extensão mercado ou habilidade: aprovadas com beta −0,29 ao BTC e R² 0,07, retorno não é só mercado; agosto explicado por alta do BTC contra contas vendidas. Camada 1 (PnL acumulado ≥ US$ 50 mil no corte): +1,55 p.p./mês, p = 0,014, PASSAR; sobrevive ao controle de tamanho.
- [Gate v5b — relatório do piloto](raw/processed/2026-12-21-hyperliquid-gate-v5b-pilot-report.md) — 100 chamadas `portfolio`, todas 200, pico de 483 de peso/min; aprovados projetados por corte 20 / 39 / 118; seguir para a fase 2, com risco de INCONCLUSIVO.
- [Gate v5b — persistência da seleção (protocolo)](plans/2026-12-21-hyperliquid-gate-v5b.md) — executado (piloto + fase 2), veredito INCONCLUSIVO; regra de consistência aplicada em 3 cortes de 2026 sobre as 1.970 contas, aprovados contra reprovados, piloto de 100 chamadas antes da varredura.
- [Protocolo Hyperliquid Gate 1](plans/2026-12-18-hyperliquid-gate1.md) — triagem kill-fast separada; após correção do Gate 1, Gate 2 foi executado e sua versão corrigida terminou PARAR.
- [Gate 1 — triagem gratuita](raw/processed/2026-12-18-gate1-report.md) — 11 chamadas sem 429, histórico insuficiente na primeira candidata e universo não point-in-time; INCONCLUSIVO, parar antes do Gate 2.
- [Plano da análise parcial](plans/2026-12-14-partial-accumulation-audit.md) — escopo aprovado, parâmetros preservados, consultas limitadas e registro de revisão.
- [Frente 1 — Auditoria de execução e perdas](raw/processed/2026-12-14-execution-loss-audit.md) — formatos de compra, resíduos de taxa (até 95 bps), decomposição das 222 perdas e sensibilidade a saídas incertas.
- [Frente 2 — Diagnóstico de trajetórias MFE/MAE](raw/processed/2026-12-14-trajectory-audit.md) — MFE/MAE intraposição, trade-off de stop curto, 1ª venda do alvo e reação tardia a queda de liquidez.
- [Frente 3 — Perfis point-in-time de carteiras e pools](raw/processed/2026-12-14-wallet-profile-audit.md) — *spray bots* multi-pool, pools `< 50 SOL`, pools `< 20 min` e rugs em carteiras descartáveis.
- [Frente 4 — Capacidade econômica e síntese das 4 frentes](raw/processed/2026-12-14-capacity-audit.md) — pinça OPEX × impacto, 0/60 cenários positivos de R$500 a R$50.000 e opções de decisão.
- [Política de Risco D-005](plans/2026-12-09-risk-policy.md) — limites de fumaça, banca mínima, Kmax, perda diária e kill-switch.
- [Política de Saída](plans/2026-12-09-exit-policy.md) — hipóteses de take-profit, trailing, tempo, liquidez e cluster.
- [Portfólio e cenários](plans/2026-12-09-portfolio-scenarios.md) — registro individual, replay de caixa e bootstrap condicional por janelas.
- [Carteiras candidatas e captura GMGN](raw/processed/2026-12-18-carteiras-candidatas-copy.md) — três endereços, dois episódios locais e limites de copiabilidade.
- Protocolo de seleção histórica e copy: ver plano das candidatas no estado acima; triagem gratuita kill-fast, atrasos em segundos e teste fora da amostra sem grafo.
- [Ajustes de gaps, custos e perda potencial](raw/processed/2026-12-09-gap-cost-risk-adjustments.md) — coletor v2, taxas locais auditadas e cenário candidato de orçamento de perda.
- [Rodada 5 — síntese](raw/processed/2026-12-08-maximus-rodada-5-sintese.md) — banca, risco e capacidade; propostas ainda não seladas.
- [Rodada 6 — perguntas](plans/2026-12-08-rodada-6-maximus.md) — revisão adversarial do protocolo, pronta para envio.
- [Rodada 6 — síntese](raw/processed/2026-12-08-maximus-rodada-6-sintese.md) — correções materiais e recomendações recebidas.
- [Rodada 7 — perguntas](plans/2026-12-09-rodada-7-maximus.md) — draft sobre rejeição do micro-fluxo e acumulação em minutos.
- [Rodada 7 — síntese](raw/processed/2026-12-09-maximus-rodada-7-sintese.md) — resposta recebida: custo, A0/FLOW, desenho e critérios.
- [Desenho aprovado](plans/2026-12-07-segundo-cerebro-design.md) e [plano de execução](plans/2026-12-07-segundo-cerebro-plan.md).
