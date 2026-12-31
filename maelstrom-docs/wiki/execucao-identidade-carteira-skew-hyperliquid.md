---
titulo: "Execução com Identidade de Carteira e Alpha Skew — Hyperliquid"
tipo: wiki
status: draft
atualizado: 2026-12-31
decisoes: [D-057]
supersede: []
---

# Execução com Identidade de Carteira e Alpha Skew — Hyperliquid

Hipóteses de quatro mecanismos de microestrutura para tentar contornar o bloqueio de taxa taker apontado em Ding & Zhai (2026) na Hyperliquid — seja como motor próprio ou como camada de execução passiva para melhorar a `v6`.

**Hub:** conecta literatura de vetores, teto estrutural da v6, mercados HIP-3, motor consolidado e estratégia de negócio. **Registro exploratório a pedido do fundador em 2026-12-24. São hipóteses não testadas: não constituem decisão selada, não abrem coleta, não provam lucro e não alteram `v5b`, `v6`, `D-029`, `D-036` ou `D-057` (que revogou a trava "sem v7" de `D-012`).**

## 1. O gargalo exato na literatura (Ding & Zhai, 2026)

O artigo *Beyond Anonymous Order Flow: Wallet Identity as a Feature for Short-Horizon Return Prediction* ([arXiv:2608.04373](https://arxiv.org/abs/2608.04373), Jing-Qiu Ding e Dao-Jing Zhai, ICAIF '26) analisou `17,1 bilhões` de mensagens L4 e `147.113` carteiras na Hyperliquid (jul/2026, `US$ 84,3 bi` de volume taker):

- A identidade pública da carteira no livro L4 carrega informação própria de curtíssimo prazo, **mesmo após controlar para *lead-lag* externo** (ex.: Binance).
- Carteiras pontuadas pelo *markout* assinado de `10 s` mantêm persistência forte entre janelas disjuntas de `10` dias (correlação de Spearman $\rho = 0,52$).
- Features do top decil melhoram o $R^2$ fora da amostra em `1 s` (`10,88% → 12,31%`) e sobrevivem a atrasos simulados de `200–300 ms`.
- **Onde trava:** o ganho médio do top decil é de apenas `~2,1 bps` em `10 s`, contra taxa taker Tier 0 de `4,5 bps` por lado (`9 bps` ida e volta) nos perps nativos. O bloqueio, portanto, é específico de **copiar a média do top 10% pagando taxa taker Tier 0 em perps nativos**.

## 2. Quatro mecanismos candidatos para contornar o bloqueio de taxa

### Mecanismo 1 — *Alpha-Skewed Market Making* (`ALO` + Cartea–Jaimungal + prioridade L1)
Em vez de pagar taxa taker copiando a carteira tóxica, o motor opera como **maker passivo (`ALO` / *post-only*)** capturando *spread* nos dois lados e usa o fluxo vivo do top decil como deriva de curto prazo (*alpha skew*, $H_t$, no arcabouço de Cartea & Jaimungal):
- Quando uma carteira tóxica agride comprando (ou empilha ordens no L4), o motor puxa imediatamente o *ask* para longe (evitando seleção adversa) e encosta o *bid* (`ALO`) para absorver fluxo não-informado na direção da deriva.
- Quando carteiras não-informadas (*markout* historicamente negativo) agridem o livro, o motor aperta o *spread*.
- **Peculiaridade da Hyperliquid:** no consenso L1, **cancelamentos e ordens `ALO` têm prioridade sobre ordens taker (`GTC`/`IOC`) no mesmo bloco**, reduzindo atropelos de latência.
- **Limites reais:** no Tier 0 (`< US$ 5 mi` em 14 dias), até o *maker* paga `1,5 bps` por lado (`3 bps` ida e volta); a taxa maker só zera (`0,0 bps`) no Tier 4 (`> US$ 500 mi` em 14 d) e *rebates* (`−0,1` a `−0,3 bps`) exigem `> 0,5%` do volume maker da exchange. Exige feed L4 em `100–300 ms` e cai em competição técnica de *market making* (ver [Estratégia de Negócio](estrategia-negocio-cascata-escolhas.md)).

### Mecanismo 2 — *Alpha Skew* em mercados HIP-3 (*Growth Mode*, taxa 90% menor)
Nos mercados HIP-3 em *Growth Mode* (como `134` de `140` mercados do `xyz`, ver [Mercados HIP-3](hip3-mercados-hyperliquid.md)), as taxas caem `90%`:
- **Taker:** `0,45–0,9 bps` por lado (`0,9–1,8 bps` ida e volta).
- **Maker (`ALO`):** `0,15–0,3 bps` por lado (`0,3–0,6 bps` ida e volta).
- **Gancho:** muda drasticamente a aritmética contra um sinal de `~2 bps` já a partir do Tier 0.
- **Limites reais:** ainda não foi medido se existe persistência de identidade de carteira nos mercados HIP-3 (ancorados fora de cripto); *spreads* mais largos e livros rasos limitam a capacidade e continuam exigindo execução *maker* com *skew* em vez de *taker* cego.

### Mecanismo 3 — Cauda extrema / rajada simultânea (*Hawkes* + Top 1%–5%)
Os `2,1 bps` de Ding & Zhai são a **média** de todos os fills das `14.700` carteiras do top decil.
- **Hipótese:** filtrar apenas rajadas coordenadas (`≥ 3` carteiras independentes do Top 1%–5% agredindo o mesmo lado em `1–5 s`) em altcoins médias mais voláteis pode produzir *markouts* na cauda bem maiores que a média, viabilizando execução híbrida (*opportunistic execution*: `ALO` curto no topo por `300–500 ms` ou *taker* só quando a deriva prevista superar `2×` o custo total).
- **Limites reais:** totalmente não testado na Hyperliquid; em rajadas fortes, o livro pode pular `5–10 bps` nos primeiros `200 ms` antes da chegada da ordem, deixando apenas seleção adversa no `ALO`.

### Mecanismo 4 — Camada de execução passiva para melhorar a `v6` (ou outro motor lento)
Em vez de viver do sinal de `10 s`, usar o detector de carteiras tóxicas apenas como **agendador de execução passiva (`ALO` com *alpha skew*)** para sinais mais lentos (horas/dias) da `v6` ou de outro motor aprovado:
- Quando o índice `v6` decide rebalancear um ativo, em vez de cruzar o livro como *taker* (`4,5 bps` + *slippage*), posiciona ordem `ALO` e usa a identidade das carteiras para cancelar antes de ser atropelado por fluxo tóxico e preencher contra fluxo não-informado.
- Converte um sinal de `2,1 bps` (insuficiente para pagar taxa sozinho) em **redutor líquido de custo de giro** — atacando diretamente o arrasto de execução da `v6`.
- **Limites reais:** não cria alfa se o motor lento subjacente (a ser avaliado em 19–21/01) não tiver sinal positivo; risco de ficar sem execução em movimentos rápidos.

## 3. Ordens de grandeza hipotéticas de retorno (sem comprovação empírica)

Estimativas conceituais de referência de mercado, **não promessas nem resultados simulados** (ver [Premissas Financeiras e Evidência](premissas-financeiras.md)):

| Mecanismo | Papel | Faixa hipotética mensal | Condição crítica / teto |
|---|---|---|---|
| **4. Executor passivo na `v6`** | Redutor de custo | `+0,2%` a `+0,8% a.m.` de *economia* | Não gera retorno sozinho; depende de o motor da `v6` sobreviver em 21/01. |
| **1. *Alpha-Skewed MM* (perps nativos)** | Motor próprio | `≤ 0%` a `+0,5% a.m.` (Tier 0) · `~1%` a `3% a.m.` (Tier 4 / rebate) | No Tier 0 a taxa maker (`1,5 bps`) esmaga o *spread* em *majors*; risco de inventário/salto (como referência, o HLP fez `+10%` nos últimos 12 m ≈ `0,8% a.m.`). |
| **2. *Alpha-Skewed MM* (HIP-3 *Growth Mode*)** | Motor próprio | `~1%` a `3% a.m.` (se houver sinal) | Apenas para capital pequeno (`US$ 50 mil–500 mil`); depende de liquidez, persistência no HIP-3 e manutenção do *Growth Mode*. |
| **3. Cauda extrema (rajada Top 1%)** | Motor próprio | `≤ 0%` (se atraso comer) ou `~1%` a `4% a.m.` (se cauda > `15–20 bps`) | Hipótese mais incerta; baixa capacidade em altcoins médias e sensibilidade extrema a `200–300 ms`. |

## 4. Pré-requisitos técnicos antes de qualquer teste futuro

Qualquer avaliação futura destes mecanismos (sujeita à leitura de `D-036`, aos resultados de `v5b`/`v6` em 19–21/01 e à aprovação explícita de plano pré-registrado pelo fundador) exige sair de *polling* REST de 30 s e montar **captura L4 em tempo real (`100–300 ms`, WebSocket ou nó não-validador)** para medir *markout* da cauda, fila real e seleção adversa sem custo financeiro nem ordens.

## Fontes

- Ding, J.-Q. & Zhai, D.-J. (2026). *Beyond Anonymous Order Flow: Wallet Identity as a Feature for Short-Horizon Return Prediction* ([arXiv:2608.04373](https://arxiv.org/abs/2608.04373), ICAIF '26).
- Cartea, Á., Jaimungal, S. & Penalva, J. *Algorithmic and High-Frequency Trading* (Cambridge University Press) — arcabouço de *short-term alpha skew* e seleção adversa em ordens limitadas.
- Documentação oficial da Hyperliquid sobre faixas de taxa *maker/taker*, prioridade L1 de cancelamento/`ALO` e *HIP-3 Growth Mode* (consultada em 2026-12-24).

## Páginas relacionadas

- [O Que a Literatura Diz Sobre os Vetores (dez/2026)](literatura-vetores-2026-12.md)
- [Teto Estrutural do Copy Trading de Perps e Contradições da v6 — Hyperliquid](teto-estrutural-copy-perps-hyperliquid.md)
- [Mercados HIP-3 na Hyperliquid — Mapa e Sondagem](hip3-mercados-hyperliquid.md)
- [Motor Consolidado Multi-Bloco e Empilhamento de Yield — Hyperliquid](motor-consolidado-multibloco-hyperliquid.md)
- [Estratégia de Negócio — Cascata de Escolhas e Monopólio](estrategia-negocio-cascata-escolhas.md)
- [Premissas Financeiras e Evidência](premissas-financeiras.md)
