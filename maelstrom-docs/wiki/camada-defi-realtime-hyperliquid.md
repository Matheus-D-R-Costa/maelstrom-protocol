---
titulo: "Camada DeFi Realtime na HyperEVM — Wrapper Líquido vs. Splitter Contínuo"
tipo: wiki
status: draft
atualizado: 2026-12-23
decisoes: []
supersede: []
---

# Camada DeFi Realtime na HyperEVM — Wrapper Líquido vs. Splitter Contínuo

Hipótese de arquitetura DeFi (Estágios 2 e 3) para dar liquidez secundária e separação de perfis de risco em tempo real sobre Vaults perpétuos da Hyperliquid — substituindo o modelo `PT/YT` por vencimento fixo (adequado a ativos com prazo e valor de face, mas inadequado a Vaults perpétuos voláteis).

**Hipótese em `draft` registrada a pedido do fundador em 2026-12-23. Não autoriza desenvolvimento de contratos, auditoria, deployment ou capital.** Subordinada a D-007/D-009 (a V1 deve primeiro validar pelo menos um motor econômico ou demanda real de liquidez).

## Por que descartar `PT/YT` por temporada (30–90 dias) em Vaults de Perps
- Vaults de perpétuos não têm data de vencimento nem valor de face fixo, e podem apresentar meses negativos (*drawdowns*).
- Fatiar em épocas fixas (modelo Pendle) **fragmenta a liquidez** a cada vencimento, obriga rolagem periódica e gera ambiguidade de precificação quando ocorrem quedas no meio da temporada.
- A camada DeFi para Vaults perpétuos precisa ser **contínua (*realtime*) e sem expiração**.

---

## Modelo 1 — Wrapper Líquido (`ERC-4626/7540`) + Mercado de Crédito / *Looping* em 1 Clique

### Como funciona
- Emite **um único token líquido composável** (`mVault`, padrão `ERC-4626` / `ERC-7540` na HyperEVM) representando a cota do Vault subjacente (próprio ou de terceiros, como o HLP ou líderes de TVL).
- **Mercado secundário contínuo:** uma pool `mVault/USDC` (ou fila de resgate) permite entrada e saída rápidas sem forçar o Vault a fechar posições de perp com *slippage* em cada saque.
- **Separação natural de risco em tempo real (sem criar 2 tokens exóticos):**
  - **Perfil conservador (Sênior):** empresta `USDC` em mercado de crédito isolado (ex.: arquitetura estilo Morpho Blue / Euler, ou protocolo de *lending* já ativo na HyperEVM) aceitando `mVault` como colateral — ganha juros em dólar sem exposição direta ao *drawdown* do Vault, protegido pelo LTV e liquidação.
  - **Perfil agressivo (Júnior):** usa `mVault` como colateral, toma `USDC` emprestado e faz ***looping* em 1 clique** (ex.: 2×–4×) para amplificar o retorno.

### Vantagens
- **Menor superfície de ataque e auditoria mais direta:** apoia-se em primitivas DeFi maduras (`ERC-4626/7540` + *lending* isolado).
- **Valor imediato no Dia 1 (sem dilema do ovo e da galinha):** o token líquido já resolve o problema de liquidez/lockup do Vault mesmo antes de existir mercado de alavancagem.
- **Padrão de monopólio comprovado em DeFi:** replica o efeito de rede de ativos únicos composáveis (`stETH`, `sUSDe`) — um único ativo-padrão integrado como colateral em todo o ecossistema HyperEVM.
- **UX simples:** compreensível em segundos pelo usuário DeFi.

### Riscos específicos
- **Atraso de oráculo (`HyperCore` → `HyperEVM`):** precificação do colateral precisa proteger contra *front-run* em movimentos bruscos do Vault.
- **Risco de liquidação em cascata no *looping*:** em *drawdowns* rápidos do Vault, posições muito alavancadas precisam ser liquidadas a tempo para evitar *bad debt* nos emprestadores de `USDC`.
- **Liquidez da pool secundária:** se a pool `mVault/USDC` secar em pânico, o token pode negociar com deságio temporário frente ao NAV até o resgate da fila.

---

## Modelo 2 — Splitter Contínuo *Realtime* sem Vencimento (estilo *f(x) Protocol*)

### Como funciona
- O cofre divide continuamente o patrimônio total do Vault a cada atualização de NAV em **dois tokens perpétuos** (`NAV_total = NAV_protegido + NAV_alavancado`):
  - **Token Protegido (`sM` / baixa volatilidade):** absorve fração pequena da oscilação do Vault (alvo de baixa volatilidade, comportando-se como rendimento mais estável).
  - **Token Alavancado (`xM` / *first-loss*):** absorve o restante da volatilidade em tempo real (ex.: 2×–4× do movimento do Vault), sem data de expiração e com mecanismo de rebalanceamento suave em vez de liquidação abrupta por pavio.

### Vantagens
- Separa risco e retorno nativamente dentro do próprio protocolo, sem depender de mercado externo de empréstimos.
- Oferece exposição alavancada ao rendimento do Vault sem taxa de *funding* de perp e sem vencimento periódico (sem fragmentação de liquidez por época).

### Riscos específicos (mais severos que o Modelo 1)
- **Problema de equilíbrio dos dois lados:** exige demanda simultânea pelos dois tokens na proporção adequada; se faltar demanda pelo token alavancado (`xM`), o token protegido (`sM`) perde colchão de proteção.
- **Risco de insolvência em *flash crash*:** uma queda brusca do Vault antes da execução do rebalanceamento pode zerar o colchão do `xM` e transferir perda ao `sM`, disparando corrida de saques (*bank run*).
- **Complexidade de auditoria e UX:** matemática de rebalanceamento dinâmico e *stability pools* aumenta custo de auditoria, superfície de bug e dificuldade de integração por outros protocolos DeFi.

---

## Comparação resumida e preferência exploratória (hipótese)

| Critério | Modelo 1 — Wrapper `ERC-4626` + Crédito/*Looping* | Modelo 2 — Splitter *Realtime* (*f(x)*) |
|---|---|---|
| **Complexidade e risco de contrato** | **Baixa/Média** (primitivas maduras) | Alta (rebalanceamento + *stability pool*) |
| **Dependência de liquidez bilateral** | **Baixa** (valor já existe no token único) | Alta (precisa balancear `sM` e `xM`) |
| **Composabilidade / efeito de rede** | **Altíssima** (1 token padrão estilo `stETH`/`sUSDe`) | Média (mais difícil de integrar em terceiros) |
| **Clareza de UX** | **Alta** | Média/Baixa |

**Leitura exploratória:** o **Modelo 1 (Wrapper Líquido `ERC-4626/7540` + Crédito/*Looping*)** é tecnicamente superior como primeiro degrau DeFi na HyperEVM — menor risco de contrato, valor imediato sem precisar equilibrar dois mercados artificiais e maior potencial de efeito de rede de liquidez caso seja aberto a grandes Vaults da Hyperliquid (Estágio 3). O Modelo 2 fica preservado apenas como referência alternativa futura.

## Fonte
- Discussão entre fundador e assistente em 2026-12-23 refinando [Estratégia de Negócio — Cascata de Escolhas e Monopólio](estrategia-negocio-cascata-escolhas.md).

## Páginas relacionadas
- [Estratégia de Negócio — Cascata de Escolhas e Monopólio](estrategia-negocio-cascata-escolhas.md)
- [Monetização e Oportunidades — Hyperliquid](monetizacao-hyperliquid.md)
- [Vaults de Referência na Hyperliquid — Panorama e Estratégias](vaults-referencia-hyperliquid.md)
- [Mercados de Previsão (Polymarket) e Visão Multichain de Motores](mercados-predicao-multichain.md)
- [Gestão de Risco](gestao-risco.md)
