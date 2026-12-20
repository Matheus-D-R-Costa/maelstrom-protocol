# Conversa — Hyperliquid: deploy OCI, escada sem capital, DeFi e rotação (2026-12-19 a 2026-12-20)

Registro sintético da conversa exploratória do fundador durante os dois primeiros dias do *forward shadow* v4 na OCI, incluindo consultas somente leitura na API pública da Hyperliquid. **Nenhuma decisão selada nova foi criada; D-007 e D-009 permanecem intactos; zero capital liberado.**

## 1. Operação do forward shadow v4 na OCI
- Serviço `maelstrom-shadow.service` implantado em `ubuntu@llm-infinita.duckdns.org:42918` em 2026-12-19T00:30:19Z (somente leitura, watchlist v4 congelada `SHA-256 44492a02…`).
- Instabilidade pontual de `HTTP 502/504` na API da Hyperliquid entre 09:34–09:36 UTC em 2026-12-19 recuperada automaticamente pelo cursor com *overlap*, sem reinício do serviço.
- Primeiros sinais observados em 43 h (todos no grupo Controle; Principal ainda em 0 aberturas novas):
  - Controle #4 (`0x03ed2f4e…`): abriu `SHORT UNI` a US$ 4,4799. Consulta ao vivo de `clearinghouseState` confirmou carteira *Long/Short* quase neutra (+US$ 95,7 mil em longs ETH/DeFi vs −US$ 74,1 mil em shorts BTC/UNI); `UNI` representava apenas 2,3% da exposição bruta (micro-hedge).
  - Controle #8 (`0xaf9eb4f8…`): abriu `LONG HYPE` a US$ 66,949. Consulta `clearinghouseState` confirmou exposição 100% direcional pura (única posição aberta, ~2,2x efetivo).
  - Controle #2 (`0x9302d357…`): primeiro trade encerrado (~5,5 min em `LONG HYPE`, `66,652 → 66,775`, lag 0,4 s), fechando positivo (+US$ 0,019 em 1x/3s), mas com metade do lucro bruto consumida pela taxa *taker* (9 bps round-trip).

## 2. Histórico `portfolio` (`allTime`) dos 10 traders do Principal (consulta em 2026-12-20)
- Consulta serializada a `POST /info` (`type: "portfolio"`) para os 10 endereços do Principal (mistura spot + perps; sujeito a viés de sobrevivência):
  - Todos têm **1,1 a 3,1 anos** de histórico na Hyperliquid (410 a 1.131 dias).
  - Consistência mensal acumulada: **160 meses positivos vs 94 negativos (~63%)**; destaques `#1` (75%), `#8` (71%) e `#9` (69%).
  - Retorno mensal real (delta de PnL mensal ÷ `accountValue` médio do mês, 14–38 meses ativos): **mediana do grupo +5,97% a.m.** (+71,7% simples / +100,6% composto a.a.) e **média +7,04% a.m.**.
  - Forte correlação direcional e concentração em `HYPE` (9/10 operam `HYPE`): em 2026-08, 10/10 fecharam positivos; em 2026-10, 7/10 fecharam negativos juntos.

## 3. Hipóteses de evolução de produto, arquitetura e perenidade
- **Escada a partir de capital zero:** (1) *forward shadow* gratuito na OCI como prova auditável → (2) Web App não-custodial com *Builder Code* (até 10 bps/lado) + assinatura leve para gerar caixa e audiência sem exigir *skin in the game* → (3) Vault nativo na HyperCore (10% *performance fee*, 5% *skin in the game*, sem necessidade de upgrade de contrato pois a lógica roda off-chain) → (4) eventual evolução DeFi na HyperEVM.
- **Formato Web App vs Telegram:** site/Web App é preferível na Hyperliquid para assinatura EIP-712 de *Agent Wallet* (só trade, sem saque) e *Builder Code*, deixando Telegram opcional para alertas. Presets de alavancagem escolhidos pelo usuário no App (com teto rígido, ex.: 1x/2x/3x).
- **Camada DeFi (HyperEVM) — Tranches em vez de PT/YT:** um token estilo Pendle (`PT/YT`) não funciona diretamente em Vault de perps porque o principal pode sofrer drawdown negativo; a estrutura adequada para dividir risco/retorno em trading é **Tranches (Senior / Junior)** ou cotas `ERC-4626` como colateral, apenas após TVL validado (custo de auditoria Solidity e liquidez).
- **Perenidade via rotação contínua:** o ativo de longo prazo não é uma lista estática de 10 carteiras (que eventualmente param ou mudam de perfil), e sim o motor estilo índice/multi-gestor: filtros direcionais mais rígidos (`≤ 2–3` posições, proibição de long/short simultâneo), guarda em tempo real via `clearinghouseState`, *netting* de sinais opostos entre traders, diversificação e regras automáticas de expulsão (*circuit breaker* por carteira).
