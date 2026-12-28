---
titulo: "Mercados de Previsão (Polymarket) e Visão Multichain de Motores"
tipo: wiki
status: draft
atualizado: 2026-12-28
decisoes: []
supersede: []
---

# Mercados de Previsão (Polymarket) e Visão Multichain de Motores

Hipótese exploratória de longo prazo: evoluir o Maelstrom para uma arquitetura **multichain** de motores descorrelacionados — concluindo primeiro a tese de perpétuos na Hyperliquid (`v5b`, `v6` e eventual força relativa lenta/assimétrica se autorizada) e, somente depois, avaliando um eventual **Motor 2** em mercados de previsão *on-chain* (Polymarket / Polygon) empacotado como *capped vault* EVM.

**Hipótese em draft registrada a pedido do fundador em 2026-12-22. Não é decisão selada, não constitui validação, projeção financeira nem autorização de coleta, código ou capital.** A sondagem direcional posterior em D-025 é uma investigação separada; decisões e autorizações vigentes prevalecem sobre a priorização histórica abaixo.

## Resultado da sonda de carteiras informadas (D-025, 2026-12-23)
A cópia direcional de carteiras "informadas" foi testada fora da amostra, só com leitura de dados públicos, e deu **PARAR** ([relatório](../raw/processed/2026-12-23-polymarket-carteiras-report.md)).
- O seguidor a +5 min ganhou em média +4,5% por aposta, com intervalo de 95% de −4,9% a +14,9%.
- As apostas são de curtíssimo prazo (5,5 h na mediana, ~76% esportes). O efeito do atraso não foi demonstrado: com o preço travado em 5¢–95¢, +7,6% a +1 min e +6,3% a +5 min, ambos com intervalo que inclui zero.
- Fora de esportes, comprar `NO` não mostrou vantagem negociável: ponderado por dólar, perdeu em 4 de 5 períodos.
- A frente foi encerrada em [D-026](../DECISIONS.md), sem V2.

**Lições para qualquer frente futura aqui:**
- cerca de 2 em cada 3 carteiras do topo do ranking são *market makers*;
- a lista `CLOSED` de posições esconde as perdedoras não resgatadas (`REDEEMABLE`), o que infla qualquer ranking;
- em 2026, o volume é dominado por esportes com taxa de tomador.

As três ineficiências estruturais abaixo (soma ≠ US$ 1, *market making*, reação a dados objetivos) não foram testadas em D-025. Posteriormente, o teste de CLV ([D-035](../DECISIONS.md), [relatório](../raw/processed/2026-12-24-polymarket-clv-report.md)) deu **PARAR** (−1,41¢ líquidos por cota) e encerrou de vez a tese de especialistas na Polymarket; a frente de *market making* abriu sua porta de entrada em [D-036](../DECISIONS.md) ([plano](../plans/2026-12-24-polymarket-maker-porta.md)), que deu **PARAR** em 2026-12-25 e foi encerrada em [D-039](../DECISIONS.md) como Vault isolado, com o *Spoke* de US$ 50–100 mil em pausa: com US$ 1 milhão, os saltos custam mais que as recompensas ([relatório](../raw/processed/2026-12-24-polymarket-maker-porta-report.md)).

## Hipóteses de melhorias e variantes para *Market Making* na Polymarket (2026-12-24)

**Hipóteses técnicas em `draft` (não testadas; não alteram os critérios congelados de D-036 nem abrem coleta adicional).** O modelo base da porta D-036 testa deliberadamente um *maker* simples (renova a cada 1 min, *spread* zerado, sem reutilizar colateral). Caso a porta mostre bolo e capacidade suficientes — ou como variantes conceituais futuras — quatro microajustes reais usados por *makers* em livros CLOB são candidatos:

1. **Cancelamento em sub-segundo + pausa em eventos marcados:** substituir renovação de 1 min por cancelamento rápido via WebSocket em picos de volume/movimento e desligamento programado antes de janelas conhecidas de notícia (decisões do Fed, CPI, apurações, início de jogos), atacando diretamente as perdas por atropelo (Etapa 4 de D-036).
2. **Captura de *spread* + *inventory skew*:** somar o ganho de *spread* às recompensas (a D-036 zera o *spread* por conservadorismo) e deslocar as cotações conforme o inventário acumulado (`YES` vs. `NO`) para descarregar risco direcional.
3. **Seleção de mercados lentos (“chatos”):** concentrar liquidez em mercados de resolução mais longa e baixa probabilidade de salto súbito de notícia, evitando dias de decisão binária.
4. **Reutilização de capital via *merge* on-chain (`YES + NO = US$ 1,00`):** ao preencher os dois lados por soma abaixo de `US$ 1,00`, executar *merge* on-chain para travar o diferencial e liberar `USDC` imediatamente, sem esperar meses pela resolução.

**Limites estruturais que essas variantes NÃO eliminam:**
- **Competição pura e diluição (não é MEV nem monopólio):** recompensas diárias são um bolo fixo; quanto mais capital de bots entra no livro, mais o rendimento se dilui, somado à corrida de latência Web2/notícias para cancelar antes de atropelos (ver [Estratégia de Negócio](estrategia-negocio-cascata-escolhas.md)).
- **Dependência de subsídio:** a plataforma pode reduzir ou encerrar programas de recompensas a qualquer momento (como encerrou o programa de US$ 1 milhão de cripto em agosto).
- **Teto de capacidade:** as variantes melhoram a viabilidade em capital pequeno/médio (ordem de US$ 50 mil–500 mil), mas escalar para milhões dilui o próprio rendimento.
- **Restrição de ecossistema:** Kalshi e Robinhood (que roteia contratos da Kalshi) são plataformas Web2 reguladas nos EUA, fora do alcance de um Vault on-chain `ERC-4626`/`ERC-7540` e sem programa público aberto equivalente de recompensas por livro.

## Leitura forense do PARAR de D-036, hipótese de US$ 100 mil e papel no motor (2026-12-25)

**Análise documental em `draft` (não reabre [D-036](../DECISIONS.md), não prova viabilidade e não autoriza coleta, código ou capital).** A inspeção de [`maker_gate.py`](../../tools/polymarket/maker_gate.py) e de [`audit.json`](../raw/processed/2026-12-24-polymarket-maker-porta/audit.json) após o **PARAR** de D-036 mostra que a simulação teve vieses nos dois sentidos:

- **Onde a Etapa 4 (saltos) foi conservadora:** (1) o robô simulado só renova ordens na virada do minuto cheio (`60 s`), sem WebSocket, sem cancelamento em notícia agendada e sem *inventory skew*; (2) conta apenas atropelos (`≥ 1¢` além da ordem) com *spread* normal zerado; e (3) mediu a perda (`2,93%/dia`) nos 643 mercados **grandes** (`≥ US$ 500 mil`) de D-025, enquanto a recompensa da Etapa 3 veio de ~3.632 mercados pequenos (capital mediano de **US$ 421** no livro). Nos jogos pré-início, por exemplo, a perda caiu para `1,00%/dia` (contra `3,36%/dia` no resto).
- **Onde a Etapa 3 (capacidade) foi otimista demais:** os `895% a.a.` em US$ 1 milhão (`4.660% a.a.` em US$ 100 mil) saíram de livros coletados na véspera de Natal (`24–25/12`), incluindo **1.365 mercados com zero rivais** na conta conservadora (US$ 5.575/dia), assumindo reação zero dos competidores — enquanto os ~US$ 40 milhões já nos livros recebem ~60% a.a. brutos — e tratando o teto configurado (`total_daily_rate`) como pagamento garantido.
- **Por que US$ 100 mil (`4,35×` na auditoria) NÃO é achado aprovado:**
  1. **Efeito Natal:** quase metade da recompensa teórica em US$ 100 mil (US$ 5,6 mil de US$ 12,8 mil/dia) veio dos 1.365 livros vazios no feriado.
  2. **Perda real de micromercados nunca medida (incluindo inventário preso):** num livro de ~US$ 421, ser atropelado por fluxo informado pode prender o capital até a resolução por falta de liquidez para zerar.
  3. **Reação competitiva:** outros bots que lêem `/rewards/markets/current` diluem rapidamente qualquer livro vazio descoberto.
  4. **Inviável como Vault isolado:** a diluição quebra a escala (`4,35×` em US$ 100 mil → `0,84×` em US$ 1 milhão → `0,22×` em US$ 6 milhões); um cofre isolado com teto de US$ 100 mil não paga estrutura jurídica internacional, auditoria e operação.
- **O que dá para checar offline vs. em janeiro (se o fundador um dia autorizar):**
  - **Checklist offline (zero consultas de API; não reabre D-036, serve para descartar miragem ou refinar hipóteses):**
    - *Sobre os 6 `snap_*.json.gz` de 24–25/12 (na máquina que guarda os brutos de D-036, fora do git):*
      1. **Autópsia dos 1.365 livros sem rivais e dos ~1.880 mercados do cenário de US$ 100 mil:** distribuir por preço médio (extremos `< 10¢`/`> 90¢` vs. miolo), `volume_24hr`, prazo até `end_date`, `rewards_min_size` e `v` — separando livros mortos/armadilha de livros utilizáveis.
      2. **Recálculo conservador de `allocate()` em US$ 100 mil:** excluir (a) livros com `0` rivais, (b) livros com `volume_24hr = 0` e (c) extremos `< 10¢`/`> 90¢`, medindo quanto sobrevive da recompensa de US$ 12,8 mil/dia.
      3. **Mapa por categoria em US$ 100 mil:** verificar se a recompensa que sobrevive se concentra em categorias lentas (Clima, Jogos pré-início, Cultura pop) ou em categorias de salto brusco (Política, Geopolítica).
    - *Sobre os brutos históricos de D-025 (apenas mercados `≥ US$ 500 mil`, sem cobrir micromercados):*
      4. **Inclusão realista de *spread* normal + *inventory skew*:** modelar execuções passivas sem rompimento em vez de zerar o *spread*, comparando ganho de *spread* contra perda de atropelo.
      5. **Ablação por categoria e cadência de cancelamento:** medir a redução da perda de `2,93%/dia` ao excluir política/geopolítica, simular renovação sub-minuto (onde a densidade de *timestamps* permitir) e aplicar pausa após salto consecutivo.
  - **O que permanece impossível offline (exige semana útil normal de janeiro, ex.: ~05/01, mediante autorização explícita):** (1) tirar novo retrato fora do feriado de Natal para verificar se os livros vazios persistem após o retorno dos bots; e (2) medir saltos reais e risco de inventário preso diretamente nos micromercados (`~US$ 421` no livro), ausentes dos brutos de D-025.
- **Hipótese do fundador — *Spoke* com teto rígido como acelerador inicial do motor (*Hub-and-Spoke*):** caso a `v6` (com eventuais melhorias pós-21/01) seja validada na Hyperliquid **e** uma manga pequena de cauda longa na Polymarket sobreviva ao teste fora do Natal, alocar uma fatia inicial com teto rígido (ex.: US$ 50 mil–100 mil) nessa manga poderia acelerar o retorno inicial do Vault com fonte descorrelacionada, diluindo-se naturalmente conforme o TVL cresce e o motor da Hyperliquid absorve a escala.
  - **Limites e condições dessa combinação:** (1) dupla condição ainda não provada (nem `v6` nem US$ 100 mil estão validados); (2) o impacto percentual encolhe com o TVL (ex.: US$ 30–50 mil/ano sobre US$ 200 mil soma `+15%` a `+25% a.a.`, mas sobre US$ 5 milhões vira `< 1% a.a.`); (3) acoplar Polymarket ao Vault principal faz o Vault inteiro herdar *geoblock*, estrutura jurídica externa, risco de *bridge* e risco de fila de resgate se houver capital preso em ~1.800 micromercados ilíquidos; e (4) dependência de subsídio revogável.

## Regra de priorização
Não abrir nova frente do zero enquanto a tese da Hyperliquid estiver em andamento:
1. **Concluir Hyperliquid primeiro:** aguardar a leitura de 30 dias de `v5b` e `v6` na OCI (`D-012`/`D-013`) e decidir eventualmente sobre um único teste offline (usando os 27,2 MB de 2023–2026 já em disco) de **M2 lenta** (menor giro) e **Força Relativa Assimétrica** (*Long* líderes de liquidez × *Short* cesta pulverizada de altcoins fracas), análoga à estrutura observada nos maiores vaults independentes positivos ([Vaults de Referência](vaults-referencia-hyperliquid.md)).
2. **Eventual Motor 2 (Polymarket) somente depois:** se validado em pesquisa *kill-fast* própria no futuro, operaria como fonte descorrelacionada de retorno (baixa correlação com BTC/altcoins), somando-se aos motores aprovados da Hyperliquid.

## Por que mercados de previsão não significam "apostar" (hipótese mecânica)
Tentar adivinhar resultados de eventos (eleições, esportes) é aposta direcional e está fora de escopo. A hipótese quantitativa em mercados de previsão foca em três ineficiências estruturais de baixa capacidade onde fundos grandes não cabem:
1. **Arbitragem matemática (soma de probabilidades ≠ US$ 1,00):** em mercados mutuamente exclusivos cuja soma dos preços `SIM` cai abaixo de US$ 1,00 (ou cuja venda cruzada de `NÃO` excede US$ 1,00) em picos emocionais, comprar o conjunto trava o diferencial até a liquidação sem depender do resultado.
2. ***Market making* em livros de spread largo:** enquanto perps líquidos de BTC operam com spreads de ~1–2 bps contra HFTs institucionais, mercados de previsão frequentemente exibem spreads de 100 a 500+ bps contra varejo direcional — exigindo, porém, controle rigoroso de inventário e risco de *adverse selection*.
3. **Reação rápida a dados objetivos:** captura de atrasos de segundos/minutos após divulgação verificável de dados objetivos (macro, preço de fechamento cripto, eventos objetivos), sem depender de opinião.

## Arquitetura de Vault *on-chain* (Polymarket vs Kalshi)
- **Kalshi (fora do escopo Web3):** corretora regulada nos EUA (KYC, restrição geográfica), sem suporte a *vaults* não-custodiais ou *Builder Codes*.
- **Polymarket (Polygon EVM — viável tecnicamente como *Capped Vault*):** liquidação em `USDC` com *Conditional Tokens* (`ERC-1155`) permite construir contratos próprios (`ERC-4626` / `ERC-7540`) com taxa de performance.
  - **Teto rígido de TVL (*capped vault*):** obrigatório porque a liquidez por evento é limitada; travar depósitos (ex.: US$ 100 mil–500 mil) impede que o próprio cofre destrua a ineficiência do livro.
  - **Assinatura no CLOB off-chain:** ordens na Polymarket são assinadas via EIP-712 e liquidadas on-chain; um cofre exige `ERC-1271` ou conta/Safe com permissão restrita exclusivamente ao contrato de *exchange*, sem poder sacar `USDC` para fora do cofre.
  - **Resgate por época (`ERC-7540`):** saque instantâneo em mercados binários abre vetor de *front-run* antes de resoluções; resgates por fila/época protegem o NAV dos demais depositantes.
  - **Riscos específicos a auditar antes de qualquer código:** risco de contrato inteligente (custo de auditoria), risco de resolução ambígua/disputa de oráculo (UMA), bloqueio geográfico/regulatório e tabela vigente de taxas/spreads da plataforma.

## Arquitetura *Hub-and-Spoke* (Meta-Vault único sobre cofres isolados — hipótese)
Para conciliar a UX de **1 único vault** com a diferença de capacidade entre Hyperliquid (milhões em perps) e Polymarket (centenas de milhares em mercados de previsão), a arquitetura exploratória segue o padrão *Hub-and-Spoke* (análogo a Yearn V3 / BoringVault / Lagoon):

```text
[ Depositante: 1 cota USDC ] → Meta-Vault (ERC-7540, roteador de capacidade + reserva líquida)
                                  ├─ Spoke 1: Polymarket (Capped Vault EVM, teto rígido ex. US$ 200–300k)
                                  └─ Spoke 2: Hyperliquid (Vault Perps + Netting, absorve escala de milhões)
```

- **Roteamento automático de capacidade:** com TVL inicial pequeno, parcela maior pode fluir ao *Spoke* Polymarket (até o teto rígido); quando o TVL cresce, o *Spoke* Polymarket trava no limite e todo o capital excedente flui ao motor escalável da Hyperliquid, impedindo degradação por falta de liquidez.
- **Isolamento de risco:** cada *Spoke* tem limite máximo de alocação; falha de oráculo ou evento extremo em um *Spoke* não contamina nem liquida o outro.
- **Sequência prudente de implantação (não construir o Meta-Vault de início):** (1) validar e rodar primeiro o *Spoke* Hyperliquid sozinho (Vault nativo da HyperCore = zero contrato próprio e zero *bridge*); (2) se validado no futuro, rodar o *Spoke* Polymarket isolado com teto de TVL; (3) somente com TVL e histórico provados nos dois, plugar o Meta-Vault *cross-chain* (`ERC-7540`, ponte CCTP e oráculo de NAV) por cima.
- **Alternativa futura sem *bridge* (mercados `#` nativos na HyperCore):** a Hyperliquid já lista mercados *outcome* (`#`, filtrados fora em `shadow_select.py`). Caso ganhem liquidez relevante no futuro, seria possível operar perps e mercados de previsão dentro de um único Vault nativo da HyperCore, na mesma margem e sem risco de *bridge* ou contratos *cross-chain*.

## Multiplicador de negócio vs alavancagem de mercado (hipótese aritmética)
Em perps líquidos, buscar `+8% a.m.` (`+152% a.a.`) puramente em trading próprio empurra para alavancagem perigosa ou *overfitting*. A alternativa conceitual discutida separa o retorno do motor do retorno sobre o capital próprio do criador:
- **Alavancagem de negócio no Vault (Hyperliquid):** com `5%` de *skin in the game* e `10%` de *performance fee*, o líder recebe seu retorno próprio mais `10%` sobre `19×` de capital de terceiros (`1 + 0,10 × 19 = 2,9×`). Um motor estável em 1× entregando hipoteticamente `+2,5%` a `+2,8% a.m.` (`+35%` a `+39% a.a.`) representaria `+7,25%` a `+8,1% a.m.` sobre o capital próprio do líder — sem elevar o risco de mercado do Vault.
- **Builder Code (Hyperliquid) e *Capped Vault* (Polygon):** no *Builder Code*, a receita vem de volume sem exigir *skin in the game*; na Polymarket, um cofre limitado por TVL somaria receita de performance descorrelacionada do ciclo de BTC. **Todos esses números são hipóteses aritméticas condicionadas à prova prévia de retorno líquido positivo fora da amostra em cada motor isolado.**

## Fonte
- Conversa entre o fundador e o assistente em 2026-12-22 após o relatório OOS de momentum (`PARAR`) e a leitura ao vivo de `v5b`/`v6` na OCI.
- Discussão de 2026-12-24 sobre a porta D-036 (melhorias candidatas de *market making* na Polymarket, diluição vs. MEV e limites frente a Kalshi/Robinhood).
- Auditoria documental de 2026-12-25 após o **PARAR** de D-036 (`maker_gate.py`, `audit.json`), avaliando a hipótese não provada de US$ 100 mil em micromercados e seu eventual papel como *Spoke* limitado no conceito *Hub-and-Spoke*.

## Páginas relacionadas
- [Arquitetura do Sistema](arquitetura-sistema.md)
- [Motor Consolidado Multi-Bloco e Empilhamento de Yield — Hyperliquid](motor-consolidado-multibloco-hyperliquid.md)
- [Monetização e Oportunidades — Hyperliquid](monetizacao-hyperliquid.md)
- [Vaults de Referência na Hyperliquid — Panorama e Estratégias](vaults-referencia-hyperliquid.md)
- [Premissas Financeiras e Evidência](premissas-financeiras.md)
- [Escala e Monetização](escala-monetizacao.md)
- [Estratégia de Negócio — Cascata de Escolhas e Monopólio](estrategia-negocio-cascata-escolhas.md)
- [Gestão de Risco](gestao-risco.md)
- [Vaults e Índices de Especialistas em Mercados de Previsão](vaults-especialistas-mercados-previsao.md)
