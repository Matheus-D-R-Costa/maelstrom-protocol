---
titulo: "Prop Firm A-Book On-Chain na Hyperliquid — Arquitetura, Prova Anti-Sybil e Unit Economics"
tipo: wiki
status: draft
atualizado: 2026-12-28
decisoes: []
supersede: []
---

# Prop Firm A-Book On-Chain na Hyperliquid — Arquitetura, Prova Anti-Sybil e Unit Economics

Arquitetura exploratória de uma *prop firm* cripto *A-Book* construída sobre HyperCore e HyperEVM ("ser a casa" via avaliação simulada rigorosa → conta real isolada com *Builder Code* → financiamento por *Escrow* no Lote Gênese e depois Vault `ERC-7540`), incluindo prova matemática anti-*Sybil*, dimensionamento de margem na HyperCore, plano de escalonamento cofinanciado e planilha completa de *unit economics*.

**Hub:** conecta [Estratégia de Negócio](estrategia-negocio-cascata-escolhas.md), [Monetização Hyperliquid](monetizacao-hyperliquid.md), [Camada DeFi Realtime](camada-defi-realtime-hyperliquid.md), [Gestão de Risco](gestao-risco.md), [Escala e Monetização](escala-monetizacao.md), [Teto Estrutural da v6](teto-estrutural-copy-perps-hyperliquid.md), [Vaults de Referência](vaults-referencia-hyperliquid.md) e [Mercados de Previsão](mercados-predicao-multichain.md).

**Registro exploratório em `draft` (2026-12-28) — REFUTADO TECNICAMENTE na revisão adversarial do mesmo dia (ver Seção 11).** Preserva integralmente as duas rodadas iniciais recebidas do Maximus, a auditoria independente, a revisão adversarial do Claudinho e a concessão verificada em Python pelo próprio Maximus. Não é decisão selada, não constitui parecer jurídico, não comprova demanda nem autoriza contratos, coleta ou capital. Não altera `v5b`, `v6`, gravador ([D-040](../DECISIONS.md)), Meteora ([D-041](../DECISIONS.md)) nem o encerramento formal ([D-007](../DECISIONS.md)/[D-009](../DECISIONS.md)).

## 1. Mudança de tese e diagnóstico das três falhas do desenho inicial

Parar de tentar extrair *alpha* público e passar para o lado da casa muda a natureza econômica do projeto: quem constrói negócios duráveis em cripto raramente prevê o BTC — controla o **fluxo de ordens, a distribuição de atenção e a precificação do risco de terceiros**.

A proposta inicial de duas fases (Fase 1 Liga *Pari-Mutuel* + Fase 2 Vault de LPs como contraparte *B-Book*) apresentou **três falhas estruturais graves** na crítica do Maximus:

1. **A Fase 1 *Pari-Mutuel* mata o *PMF*:** trader de *prop firm* não quer jogar torneio de pôquer (*"pague US$ 100 para tentar ficar no top 10% contra 99 pessoas e ganhar US$ 400"*), que compete com competições gratuitas de exchanges e sofre dilema do ovo e da galinha com potes pequenos. O que o cliente compra é a **alavancagem sem risco pessoal de patrimônio** (*"pago ~US$ 100, opero US$ 10k–100k, fico com 80% do lucro e construo carreira"*).
2. **Consistência multi-dia NÃO mata ataques *Sybil*:**
   - ***Bracket Sybil* (Árvore Binária):** sem KYC, um bot usa $2^5 = 32$ carteiras (ou 16 em 4 dias) dividindo metade *LONG* e metade *SHORT* com OCO travado em ±2% por dia; no Dia 5, 1 carteira termina com 5 dias seguidos de ganho, zero dias negativos, *drawdown* próximo de zero e *Sharpe*/*Calmar* astronômicos, passando em 100% das regras determinísticas.
   - ***Cross-Venue Sybil*:** o atacante nem precisa de duas carteiras na mesma plataforma — abre 1 conta na *prop firm* e faz o *hedge* oposto na Binance ou na própria Hyperliquid; nenhum contrato on-chain nem grafo interno enxerga a outra perna.
   - **Outros vetores:** *sniping* de fim de época em placar público, manipulação de *mark price* em altcoins ilíquidas ou HIP-3 rasos, e corrida de LPs contra NAV (*Vault Bank Run*) se o passivo dos vencedores ficar visível antes dos resgates.
3. **Vault *B-Book* (LP como contraparte direcional) quebra em *bull market*:** quando o BTC sobe +30% e 80% dos financiados estão *long*, os LPs estão **vendidos em opções de compra (*short gamma*)** contra uma manada correlacionada; fazer *hedge* dinâmico na Hyperliquid compra caro na alta e vende barato na queda em semanas laterais, destruindo o retorno do LP, além de sofrer seleção adversa crônica dos melhores traders.

## 2. O redesenho em 2 fases: *Pot-Seeded A-Book* → Vault `ERC-7540` de Margem Real Isolada

O pivô estrutural elimina o *Pari-Mutuel* puro e elimina o *B-Book*, trocando ambos por **execução real *A-Book* em margem isolada na HyperCore**:

### Fase 1 — Lote Gênese (*Pot-Seeded A-Book*, caixa próprio = US$ 0, zero Ponzi)
1. **Entrada:** $N$ traders pagam taxa fixa em `USDC` para entrar num lote fechado de avaliação (contrato *escrow* na HyperEVM).
2. **Alocação transparente:** 20% comissão instantânea de afiliado on-chain, 5% taxa base de infraestrutura do protocolo e **75% travados no *escrow* como margem real de financiamento**.
3. **Premiação = Conta Financiada Real (não cashback):** quem passa nas regras determinísticas recebe uma **conta real isolada na HyperCore** financiada com `USDC` real saído do próprio *escrow*, com 80% do lucro para o trader e escalonamento automático cofinanciado.
4. **Solvência = 100% sempre e zero Ponzi:** só se distribui margem já existente no *escrow*; os saques dos traders financiados vêm do **lucro real deles no livro da Hyperliquid**, nunca de novos entrantes; e o protocolo monetiza duplamente (taxa do desafio + ***Builder Code*** sobre 100% do volume real).

### Fase 2 — Vault `ERC-7540` de LPs (“Financiador de Margem Real Isolada”)
- Os LPs **não assumem risco *B-Book***. As taxas líquidas de desafios (75%) entram no Vault `ERC-7540` (com janela assíncrona de resgate contra *front-run* e `depositCap` dinâmico).
- Quando um trader passa, o Vault aloca uma fatia fixa de **margem real isolada** na HyperCore.
- **Quando o BTC sobe +30% e 80% dos financiados estão *LONG*:** **quem paga o lucro deles é o livro da Hyperliquid, não o Vault.** Os traders devolvem a margem ao Vault, levam 80% do lucro real e deixam **20% do lucro real + *Builder Code***, tornando o *bull market* lucrativo para o LP em vez de letal.

## 3. Arquitetura técnica na Hyperliquid / HyperEVM (fronteira on-chain vs. off-chain)

Separar com precisão o que **é** on-chain do que **precisa** ser off-chain evita vender uma narrativa falsa de "100% on-chain":

| Camada | Desafio (Avaliação) | Conta Financiada (*A-Book* Real) |
|---|---|---|
| **Execução de ordens** | **Motor simulado off-chain** usando `l2Book`, `markPx` e `funding` reais da HyperCore (impossível alocar margem real para milhares de contas de avaliação com caixa zero). | **Execução real na HyperCore** via contas isoladas + **Builder Code** do protocolo. Zero simulação, zero manipulação de oráculo. |
| **Custódia e Solvência** | **100% on-chain na HyperEVM:** taxas entram no contrato *escrow*/vault; regras e hashes de snapshots publicados on-chain. | **100% controlada pelo protocolo:** trader nunca tem permissão de saque; lucros realizados são liquidados automaticamente via contrato. |
| **Kill Switch / Drawdown** | Determinístico no motor simulado (registro auditável de cada fill e snapshot L2). | **Dupla camada:** margem real depositada na conta isolada cobre o *drawdown* máximo permitido (o motor de liquidação nativo da HyperCore é *hard stop* físico à prova de *gap*), com *Risk Keeper* off-chain acionando `reduce-only` antes da liquidação (a ~85%–90% do *drawdown*). |

**Brechas técnicas obrigatórias a fechar:**
- **Anti-arbitragem de latência no simulador:** nunca preencher no *mid-price* ou em feed atrasado (bots leem a Binance 50–150 ms na frente). O simulador deve preencher contra a profundidade real do `l2Book`, cobrar taxa *taker* e *funding* reais, restringir pares a ativos ultra-líquidos (`BTC`, `ETH`, `SOL`, `HYPE`) e aplicar *buffer* mínimo de execução (confirmar fill no snapshot de 300–500 ms depois).
- **Order Gateway (sem vazamento de *Agent Wallet*):** nunca entregar a chave privada da *Agent Wallet* diretamente ao trader (ele enviaria ordens direto à HyperCore burlando limites de ativo ou tamanho). O trader assina intenções (EIP-712) para o **Order Gateway**, que valida deterministicamente as regras pré-trade e encaminha a ordem assinada com o **Builder Code** para a HyperCore.

## 4. Prova matemática anti-*Sybil* (*Cross-Venue* + *Self-Referral*, sem KYC)

Sob um passeio aleatório sem deriva (martingale) — limite superior teórico, antes de descontar taxas de exchange — um atacante operando *hedge* externo 1:1 (Binance/Hyperliquid) tem:

- **Probabilidade máxima de passar:** em uma etapa com meta $+T$ e *drawdown* máximo $-D$, o Teorema da Parada Opcional fixa $p_{\max} = \frac{D}{T + D}$.
  - **1 Fase (`+10% / −5%`):** $p_{\max} = \frac{5}{15} = \mathbf{33{,}33\%}$.
  - **2 Fases (`+10% / −5%` → `+5% / −5%`):** $p_{\max} = \frac{5}{15} \times \frac{5}{10} = \mathbf{16{,}67\%}$.
- **Valor exato da Conta Financiada ($V_{\text{funded}}$):** com orçamento real de *drawdown* $D_{\text{funded}} = \text{US\$ } 500$ (conta nominal de US$ 10k a 5% DD) e *split* $s = 80\%$, mesmo com **saques repetidos infinitos** em qualquer meta $G$, o valor teórico da opção (tanto no *hedge* externo quanto sem *hedge*) é independente de $G$:

$$V_{\text{sem\_escala}} = s \cdot D_{\text{funded}} = 0{,}80 \times 500 = \mathbf{400{,}00}$$

- **Dois furos críticos fechados na desigualdade:**
  1. **Escalonamento ingênuo explode o valor da opção:** promover de US$ 500 → US$ 1.500 → US$ 5.000 injetando margem nova do protocolo em cima de 80% de saque livre eleva $V_{\text{funded}}$ de **US$ 400,00 para US$ 977,78 (+144%)**. Com o **Escalonamento Cofinanciado** (Seção 7), o valor recursivo cai para **US$ 464,71** (redução de 89% da brecha).
  2. **Auto-indicação (*Self-Referral*):** sem KYC, o atacante usa uma segunda carteira como afiliada para embolsar 20%–25% de *cashback*. A condição exata que mata o *Sybil* mesmo com auto-indicação e zero taxa de exchange — e mantém o *Escrow*/Vault no azul — é:

$$F \cdot (1 - \text{aff}_{\text{upfront}} - \text{taxa\_base\_proto}) > p_{\max} \cdot V_{\text{funded}}$$

### Tabela comparativa anti-*Sybil* (Conta US$ 10k · DD real US$ 500 · $V_{\text{smart}} = \text{US\$ } 464{,}71$)

| Estrutura do Desafio | $p_{\max}$ (0 taxa) | Taxa mín. $F$ (sem *self-ref*) | $EV_{\text{Sybil}}$ a $F = \text{US\$ } 109$ (puro) | $EV_{\text{Sybil}}$ a $F = \text{US\$ } 109$ c/ 20% *self-ref* | Veredito |
|---|---|---|---|---|---|
| **1 Fase (`+10% / −5%`)** | 33,33% | US$ 154,90 | **+US$ 45,90** | **+US$ 67,70** | **Inviável** (Sybil drena o cofre) |
| **1 Fase (`+12% / −4%`)** | 25,00% | US$ 116,18 | +US$ 7,18 | +US$ 28,98 | **Frágil** |
| **2 Fases (`+8% / −5%` e `+5% / −5%`)** | 19,23% | US$ 89,37 | −US$ 19,63 | +US$ 2,17 | Vulnerável a *self-ref* |
| **2 Fases (`+10% / −5%` e `+5% / −5%`)** | **16,67%** | **US$ 77,45** | **−US$ 31,55 (−28,9%)** | **−US$ 9,75 (−11,2%)** | **Blindado** |

- **Parâmetros fechados:** **2 Fases (`+10% / −5%` → `+5% / −5%`)**, taxa **$F = \text{US\$ } 109$ USDC**, teto de afiliado *upfront* em **20%** (US$ 21,80; ganho extra via *Builder Code* perpétuo) e **5%** de taxa base do protocolo (US$ 5,45) → **75% (US$ 81,75)** entram no *Escrow*/Vault, superando o teto sem taxas ($16{,}67\% \times 464{,}71 = \text{US\$ } 77{,}45$). Com taxas *taker* reais nas duas pontas (*cross-venue*), $p_{\text{Sybil}}$ prático cai para ~13%–15% e o prejuízo esperado do atacante vai a **−US$ 17 a −US$ 27 por tentativa**.

## 5. Colchão de margem de manutenção na HyperCore (*Risk-Parity Notional Caps*)

Para que a HyperCore não liquide a conta isolada antes do *Risk Keeper* (e para lidar com alavancagens máximas distintas entre `BTC`/`ETH`, `SOL` e `HYPE`, lidas em tempo real via `metaAndAssetCtxs`), o *Order Gateway* impõe tetos de notional proporcionais à alavancagem máxima do ativo de modo que a Margem Inicial ($\text{IM}$) e a Margem de Manutenção ($\text{MM}$) em dólares fiquem iguais em todos os pares:

$$M_{\text{dep}} = D_{\text{funded}} + \text{MM}(Q_{\max}) + \text{Buffer}_{\text{keeper}}$$

- **Tier A (enxuto, Lote Gênese):** `1×` nominal BTC/ETH, `0,5×` SOL, `0,25×` HYPE → $\text{IM} = 0{,}5 D$, $\text{MM} = 0{,}25 D$, $\text{Buffer} = 0{,}10 D \implies \mathbf{M_{\text{dep}} = 1{,}35 \cdot D}$.
- **Tier B (padrão competitivo):** `2×` nominal BTC/ETH, `1×` SOL, `0,5×` HYPE → $\text{IM} = 1{,}0 D$, $\text{MM} = 0{,}50 D$, $\text{Buffer} = 0{,}10 D \implies \mathbf{M_{\text{dep}} = 1{,}60 \cdot D}$.

| Conta Nominal (5% DD) | Drawdown Real ($D$) | Taxa 2-Fases ($F$) | Tier A (`1,35·D`) | Tier B (`1,60·D`) | Fluxo no encerramento a $-D$ |
|---|---|---|---|---|---|
| **US$ 10.000** | US$ 500 | US$ 109 | **US$ 675** (MM $125 + Buf $50) | **US$ 800** (MM $250 + Buf $50) | Keeper fecha a −$500; **$175–$300 voltam ao Vault** |
| **US$ 25.000** | US$ 1.250 | US$ 269 | **US$ 1.688** | **US$ 2.000** | Keeper fecha a −$1.250; **$438–$750 voltam ao Vault** |
| **US$ 50.000** | US$ 2.500 | US$ 529 | **US$ 3.375** | **US$ 4.000** | Keeper fecha a −$2.500; **$875–$1.500 voltam ao Vault** |

- **Distinção contábil vital:** o colchão de US$ 175–US$ 300 é **capital de giro recuperável**, não despesa perdida na quebra.
- **Proteção contra descasamento de giro no Mês 1:** num Lote Gênese de 200 entradas a US$ 109 (`US$ 16.350` no *escrow*), 8% de aprovação (16 contas × US$ 800 = `US$ 12.800`) é 100% autofinanciado (`+$3.550` livres). Sob ataque *Sybil* simultâneo de 15% (30 contas), o P&L esperado ainda é positivo (`+$2.409`), mas o depósito simultâneo exigiria `US$ 24.000` (Tier B) ou `US$ 20.250` (Tier A). **Solução determinística no contrato:** começar no **Tier A (`$675`)** com **Fila FIFO de Ativação** limitada a `Escrow_Disponível / M_dep`.

## 6. Planilha completa de *Unit Economics* (meta ≥ US$ 20k/mês + Vault `ERC-7540`)

**Fluxo alinhado (evita que o protocolo lucre enquanto o LP sangra sob ataque *Sybil*):**
- **75%** da taxa bruta ($81,75) → **Escrow / Vault de LPs** primeiro.
- **20%** da taxa bruta ($21,80) → **Afiliados** instantaneamente on-chain.
- **5%** da taxa bruta ($5,45) → **Taxa base de infraestrutura do protocolo**.
- **Receita do protocolo na Fase 2:** `5% taxa base` + **`25% Performance Fee`** sobre o lucro líquido do Vault de LPs + **`100% do Builder Code líquido`** (modelado em 4 bps líquidos = 5 bps brutos menos 1 bp perpétuo para o afiliado).

**Premissas explícitas de modelagem (sujeitas a medição real):** ticket padronizado US$ 109 (Conta US$ 10k, Tier B `M_dep = $800`); custo líquido esperado *A-Book* = US$ 450/aprovado (Base/Alta Adesão, conservador) e US$ 465 (Sybil); vida média 2,0 meses e volume US$ 200k/mês por conta ativa (Base/Alta Adesão) vs. 0,5 mês e US$ 80k–120k/mês (Sybil); fator `1,25×` na margem travada para contas escaladas.

| Métrica Mensal (US$) | Fase 1: Lote Gênese *(Meta $20k sem LPs)* | Fase 2: Base *(Meta $20k c/ LPs)* | Fase 2: Ataque Sybil *(100% Cross-Venue + Self-Ref, p=15%)* | Fase 2: Sybil Extremo *(0 taxa exchange, p=16,67%)* | Fase 2: Alta Adesão / Escala |
|---|---|---|---|---|---|
| **Desafios vendidos / mês** | **450** | **800** | 800 | 800 | **2.500** |
| **Receita Bruta Desafios (@ $109)** | $49.050 | $87.200 | $87.200 | $87.200 | $272.500 |
| (−) Afiliados Upfront (20%) | −$9.810 | −$17.440 | −$17.440 | −$17.440 | −$54.500 |
| (=) Taxa Base Protocolo (5%) | $2.452 | $4.360 | $4.360 | $4.360 | $13.625 |
| (=) **Entrada no Escrow / Vault (75%)** | **$36.788** | **$65.400** | **$65.400** | **$65.400** | **$204.375** |
| Pass-rate efetivo (`2 Fases`) | 8,0% | 8,0% | 15,0% | 16,67% | 8,0% |
| Novas contas financiadas / mês | 36 | 64 | 120 | 133,3 | 200 |
| (−) Custo Esperado *A-Book* | −$16.200 | −$28.800 | −$55.800 | −$61.961 | −$90.000 |
| (=) **Superávit Bruto Escrow / Vault** | **+$20.588** | **+$36.600** | **+$9.600** | **+$3.439** | **+$114.375** |
| Contas *A-Book* ativas simultâneas | 72 | 128 | 60 | 67 | 400 |
| Volume mensal *A-Book* (HyperCore) | $14,4M | $25,6M | $7,2M | $5,3M | $80,0M |
| (+) **Builder Code Líquido (4 bps)** | **+$5.760** | **+$10.240** | **+$2.880** | **+$2.133** | **+$32.000** |
| (−) OPEX (Simulador, Keeper, RPC, Ops) | −$2.500 | −$3.500 | −$3.500 | −$3.500 | −$7.500 |
| **FASE 1 — Lucro Líq. Protocolo** *(retendo 20% em reserva)* | **+$22.182/mês** *(+$4.118 reserva)* | +$40.380/mês *(+$7.320 reserva)* | +$11.420/mês | +$5.744/mês | +$129.625/mês |
| **FASE 2 — Performance Fee (25% Vault)** | $5.147 | $9.150 | $2.400 | $860 | $28.594 |
| **FASE 2 — Lucro Líq. Protocolo** *(Base + Perf + Builder − OPEX)* | +$10.859/mês | **+$20.250/mês** | **+$6.140/mês** | **+$3.853/mês** | **+$66.719/mês** |
| **FASE 2 — Lucro Líq. dos LPs / mês** | +$15.441/mês | **+$27.450/mês** | **+$7.200/mês** | **+$2.579/mês** | **+$85.781/mês** |
| Margem Travada *A-Book* (c/ *scaling* 1,25×) | $72.000 | $128.000 | $60.000 | $66.667 | $400.000 |
| **TVL Cap Sugerido (`ERC-7540`)** | — | **$1.000.000** *(12,8% util.)* | $1.000.000 *(6,0% util.)* | $1.000.000 *(6,7% util.)* | **$3.000.000** *(13,3% util.)* |
| **APR Líquido Realista dos LPs** | — | **+32,9% a.a.** | **+8,6% a.a.** | **+3,1% a.a.** | **+34,3% a.a.** |

- **Capacidade do Vault:** o rendimento do LP depende de `Volume de Desafios / TVL`; o contrato `ERC-7540` exige **`depositCap` dinâmico** (ex.: 6× a 8× a margem travada) para impedir diluição do APR.

## 7. Plano de Escalonamento Cofinanciado (*Co-Funded Scaling*)

Para escalar contas reais até US$ 100k sem abrir subsídio *Sybil* oculto, o trader escolhe no marco de lucro entre:
- **Modo Saque Rápido (fica no nível):** saca 80% em `USDC`, 20% vai para o protocolo/Vault.
- **Modo Escala (*Co-Funded Scaling*):** **50% saque imediato em `USDC`** + **30% travado como *First-Loss Equity* do trader** + **20% de taxa do protocolo reinvestida 1:1 como nova margem**.

| Nível | Conta Nominal | Drawdown Total ($D_{\text{tot}}$) | Composição ($D_{\text{proto}}$ + $D_{\text{trader}}$) | Meta Acumulada p/ Subir | Distribuição (50% / 30% / 20%) | Subsídio Novo do Escrow |
|---|---|---|---|---|---|---|
| **Nível 1** | **US$ 10.000** | **US$ 500** | $500 Proto + $0 Trader | +$2.000 *(+20%)* | **$1.000 saque** · $600 *lock* · $400 proto | — |
| **Nível 2** | **US$ 30.000** | **US$ 1.500** | $900 Proto + $600 Trader | +$7.000 *(+23,3%)* | **$3.500 saque** · $2.100 *lock* · $1.400 proto | **US$ 0** *(pago pela própria taxa)* |
| **Nível 3** | **US$ 100.000** | **US$ 5.000** | $2.300 Proto + $2.700 Trader | *Nível Máximo* | **80% saque / 20% proto** ilimitado | **US$ 0** *(pago pela própria taxa)* |

- Se o trader encerrar voluntariamente sem quebrar, saca seu $D_{\text{trader}}$ travado e retorna ao Nível 1; se quebrar nos Níveis 2 ou 3, $D_{\text{trader}}$ absorve a primeira perda antes de tocar o capital do Vault.
- Valor de opção *Sybil* da jornada inteira até US$ 100k: **US$ 464,71** (apenas +US$ 64,71 acima de uma conta fixa de US$ 500 sem escala).

## 8. Fosso competitivo contra `PROPR`, `Breakout` e `HyroTrader`

Transparência de caixa e saque automático on-chain são apenas o **gancho de entrada** (copiáveis em 3–6 meses). O fosso defensável apoia-se em **três travas estruturais**:

1. **Exército de afiliados com receita perpétua on-chain:** contrato imutável na HyperEVM pagando `USDC` instantâneo na compra do desafio + fatia perpétua do *Builder Code* sobre todo o volume vitalício do trader referido (custo de troca brutal frente a painéis Web2 opacos).
2. **Custo de capital DeFi composável:** cota líquida `ERC-4626`/`ERC-7540` na HyperEVM potencialmente aceita como colateral em crédito local, barateando o custo de capital frente a balanço próprio de mesas Web2.
3. **Pipeline verificável “Prop Trader → Líder de Vault Nativo”:** histórico on-chain real na HyperCore promovendo os poucos traders consistentes a gestores de Vaults nativos ou maiores alocações de LP.

## 9. Ordem real de letalidade e MVP de 30 dias (*Genesis Cohort A-Book*)

**Onde morre primeiro (ordem real de risco):**
1. **Distribuição e CAC vs. LTV:** não vender desafios sem máquina real de afiliados/conteúdo, ou comissão + marketing esmagando a margem.
2. **Enquadramento jurídico e regulatório:** *Pari-Mutuel* puro corre risco de enquadramento como jogo de azar; Vault de LPs aberto ao varejo corre risco de oferta irregular de valor mobiliário / derivativos; operar interface, marketing e *Risk Keeper* a partir de jurisdição restrita expõe o fundador pessoalmente mesmo usando contratos inteligentes (exige advogado especialista antes de escalar TVL ou receber fundos de terceiros).
3. **Exploit no simulador ou desbalanceamento da fórmula taxa × pass-rate × margem.**

**Menor MVP testável em 30 dias (sem construir Vault `ERC-7540` nem gastar em auditoria completa antes de provar demanda paga):**
- **Dias 1–10:** contrato *escrow* mínimo na HyperEVM para Lote Gênese limitado (100–200 vagas) com comissão de afiliado instantânea; simulador lendo `l2Book` real (`BTC`, `ETH`, `SOL`, `HYPE`) com *slippage* real, taxas, *funding* e *buffer* anti-latência; pipeline de conta isolada real na HyperCore + *Builder Code* + *Risk Keeper* com margem financiada 100% pelo *escrow*.
- **Dias 11–30:** fechar 5–10 afiliados/comunidades ativas de Hyperliquid testando a conversão real.
- **Critério duro de corte no Dia 30:** matar ou pivotar se 5–10 afiliados não encherem sequer 80–100 entradas pagas, ou se `Margem Real Alocada > Receita Líquida do Escrow`.

## 10. Auditoria independente e pontos abertos para revisão adversarial (2026-12-28)

A verificação independente confirmou a exatidão da recursão de martingale ($V_{\text{sem\_escala}} = 400{,}00$, $V_{\text{ingênuo}} = 977{,}78$, $V_{\text{smart}} = 464{,}71$) e levantou **quatro pontos práticos abertos** para escrutínio antes de qualquer especificação ou código:

1. **Sensibilidade ao *Builder Code* (`5 bps` vs. `2–3 bps`):** na Fase 2 Base, metade do lucro líquido do protocolo (`US$ 10.240/mês`) vem de 5 bps brutos (4 bps líquidos) de *Builder Code* — o que leva o custo *taker* do trader a `~9,5 bps`/lado (`19 bps` ida e volta), mais que o dobro da taxa padrão da Hyperliquid. Se o mercado só aceitar `2–3 bps`, a Fase 1 segue perto de US$ 20k/mês (~480 desafios), mas a Fase 2 precisa subir de 800 para ~1.050 desafios/mês.
2. **Proibição em contrato de cupons abaixo do piso anti-*Sybil*:** descontos promocionais de 25%–50% comuns na Web2 derrubam o ingresso líquido abaixo de US$ 77,45 e reabrem dreno *Sybil*. O piso líquido mínimo precisa ser imutável no contrato.
3. **Limites nativos da HyperCore para dezenas/centenas de contas isoladas:** a Hyperliquid impõe teto nativo de subcontas por carteira mestre (e requisitos de volume por subconta), além de limites de taxa (*rate limits*) para *Risk Keeper* e *Order Gateway*. Operar `72–400` contas simultâneas exige validar na documentação oficial da HyperCore/HyperEVM a arquitetura viável (carteiras isoladas controladas por KMS/MPC ou `CoreWriter`/contratos HyperEVM) e seus custos operacionais/gás.
4. **Concorrência real e *PMF* de 2 Fases + 5% DD em 2026:** verificar condições exatas atuais de `PROPR`, `Breakout`, `Hypernova`, `CarrotFunding` e `HyroTrader` (preço efetivo com cupom, *drawdown* de 5% vs. 6%–10%, alavancagem máxima, regras de *payout*) para testar se `US$ 109` com 2 Fases e `5%` DD + `1×–2×` notional consegue converter traders frente aos incumbentes.

## 11. Revisão adversarial (Claudinho) e concessão técnica (Maximus) — 2026-12-28

Submetida à revisão de advogado do diabo (documentação oficial da Hyperliquid + dados públicos dos concorrentes em 2026) sob a restrição do fundador de **100% on-chain e sem KYC**, a arquitetura **não sobreviveu** — e o próprio Maximus verificou os números em Python e reconheceu a refutação integral dos 5 pontos centrais:

1. **Pinça mortal *A-Book* vs. *B-Book* (insolúvel):** no *A-Book*, cada financiado que quebra queima `~US$ 450–476` de `USDC` real na HyperCore; concorrentes *B-Book* simulados (**Breakout/Kraken**, **Propr**, **Hypernova**) têm custo `US$ 0` em quem quebra (`~US$ 256` médios/aprovado). Isso força nossa oferta para **US$ 109, 2 Fases, 5% DD, `1×–2×` e `9,5 bps`** contra concorrentes a **US$ 25–85, 1 Fase, `3%–10%` DD, `10×` e `0–4 bps`**. Precedentes reais confirmam o risco: **Funded Unicorn** (*A-Book*) fechou com perdas milionárias e **HyperPNL** (baseada na Hyperliquid) encerrou em novembro por reservas baixas; **Carrot** somava apenas ~500 desafios vendidos na história inteira contra **650–1.070 desafios/mês** exigidos com *Builder Code* de `1,5 bp` líquido e OPEX realista de US$ 15 mil/mês.
2. **Estrangulamento por taxas:** `US$ 400 mil` de volume em 2 meses a `9,5 bps` consomem **US$ 380 em taxas (`76%` dos US$ 500 de *drawdown*)**.
3. **Quebra da prova anti-*Sybil* sob saltos de preço (*News-Gap Arbitrage*) e bug no Nível 3:**
   - A cota $V = s \cdot D$ exige trajetórias contínuas sem saltos. Em eventos CPI/FOMC, um *gap* de `−5%` a `2×` consome todos os **US$ 800** depositados na subconta (responsabilidade limitada) enquanto o *short* externo na Binance embolsa `+US$ 1.000+` (`+US$ 400` a `+US$ 640` de lucro sem risco num único evento). Com `20%` de *self-referral* (`US$ 87,20`), a folga sobre `US$ 464,71` era de apenas **`US$ 58,50`** (basta perda média deslizar para `~US$ 563` ou salto na avaliação virar `25%` de *pass-rate* para o *Sybil* passar a `EV = +US$ 29` a `+US$ 99`/tentativa).
   - No Nível 3 do *Co-Funded Scaling*, o Tier B exigia `US$ 8.000` de depósito (`1,6×` DD), mas a composição somava apenas `US$ 5.000`, omitindo `US$ 3.000` extras de colchão de manutenção.
4. **Furos técnicos na HyperCore:**
   - **Subcontas nativas inviáveis:** limite de `10` (após US$ 100 mil de volume) + `1` por US$ 100 milhões, teto de `80` (`72` contas exigiriam `~US$ 6,2 bilhões` de volume). Alternativa de carteiras/contratos isolados + API REST (WS limita `10` usuários/IP; `CoreWriter` atrasa segundos) deixa o *Risk Keeper* mais lento e amplia o risco de *gap*.
   - **ETH é `25×`, não `40×`:** no Tier B (`US$ 800`), `US$ 20 mil` em ETH exige `US$ 800` de IM e `US$ 400` de MM → liquida em **`−US$ 400`**, antes do *Risk Keeper* (`−US$ 425` a `−US$ 450`). Faltava também teto somado de margem inicial entre os 4 ativos.
5. **Irracionalidade econômica do Vault `ERC-7540`:** na própria tabela de 800 desafios/mês, ceder `US$ 27.450/mês` (`US$ 329 mil/ano`) aos LPs para financiar `US$ 128 mil` de margem travada representa um custo de capital de **`257% a.a.`** — além de concentrar o maior risco jurídico (fundo coletivo de derivativos) e risco de trava na fila de resgate.

### Conclusão prática e duas alternativas remanescentes sob `On-Chain + Sem KYC + Solidity`
*Prop firm* cripto sem KYC está **descartada tecnicamente** como via de MVP pós-21/01 (sem KYC não sobrevive em *B-Book*; em *A-Book* perde estruturalmente em preço, alavancagem e custos contra mesas *B-Book* como Breakout/Kraken). Na concessão, o Maximus indicou apenas **dois modelos** onde um contrato Solidity sem KYC e sem balanço próprio possui vantagem física real sobre servidores Web2:
1. **Automação não-custodial de proteção anti-liquidação e refinanciamento de dívida** (*flashloan deleveraging* / troca de colateral em 1 bloco sem custódia de chaves, taxa de `15–25 bps` — frente já aberta em [D-034](../DECISIONS.md) e encerrada por foco em [D-035](../DECISIONS.md) após a BSC passar no Critério 1 com US$ 548 milhões de dívida, antes de medir liquidações).
2. **Protocolo de *Escrow* colateralizado P2P para OTC / *Vestings* / ativos travados** (*dual-collateral escrow* sem oráculo e sem balanço próprio; a `1%–1,5%`, `US$ 1,3M–2,0M/mês` = `US$ 45k–65k/dia` batem `US$ 20k/mês`; risco principal: liquidez bilateral e diferenciação vertical frente à Whales Market).

## Fonte

- Duas rodadas técnicas completas do Maximus em 2026-12-28 (crítica à arquitetura Fase 1/Fase 2, redesenho *Pot-Seeded A-Book* e Vault `ERC-7540` de margem isolada, prova matemática anti-*Sybil* em Python, *Risk-Parity Notional Caps*, *Co-Funded Scaling* e planilha de *unit economics*).
- Auditoria independente da recursão de martingale, sensibilidade de *Builder Code*, pisos de cupom e limites de subcontas na HyperCore em 2026-12-28.
- Revisão adversarial de advogado do diabo do Claudinho (documentação oficial HyperCore/HyperEVM, tabela real de concorrentes `Breakout`/`Propr`/`Hypernova`/`HyroTrader`/`Carrot`, precedentes `Funded Unicorn`/`HyperPNL`, ETH `25×` e *stress test* de saltos e OPEX) e verificação/concessão em Python pelo Maximus em 2026-12-28.

## Páginas relacionadas

- [Estratégia de Negócio — Cascata de Escolhas e Monopólio](estrategia-negocio-cascata-escolhas.md)
- [Monetização e Oportunidades — Hyperliquid](monetizacao-hyperliquid.md)
- [Camada DeFi Realtime na HyperEVM — Wrapper Líquido vs. Splitter Contínuo](camada-defi-realtime-hyperliquid.md)
- [Gestão de Risco](gestao-risco.md)
- [Escala e Monetização](escala-monetizacao.md)
- [Teto Estrutural do Copy Trading de Perps e Contradições da v6 — Hyperliquid](teto-estrutural-copy-perps-hyperliquid.md)
- [Vaults de Referência na Hyperliquid — Panorama e Estratégias](vaults-referencia-hyperliquid.md)
- [Mercados de Previsão (Polymarket) e Visão Multichain de Motores](mercados-predicao-multichain.md)
