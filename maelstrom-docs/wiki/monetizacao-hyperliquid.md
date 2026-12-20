---
titulo: "Monetização e Oportunidades — Hyperliquid"
tipo: wiki
status: draft
atualizado: 2026-12-20
decisoes: []
supersede: []
---

# Monetização e Oportunidades — Hyperliquid

Mapeamento exploratório de modelos nativos de monetização na Hyperliquid (Vaults, Builder Codes e assinatura/API) condicionados à validação prévia da estratégia fora da amostra.

**Hub:** conecta validação em shadow mode, escala, gestão de risco e eventual transição de operação própria para produto. **Não altera D-007/D-009, não constitui projeção financeira garantida nem orientação jurídica/regulatória.**

## Pré-requisito obrigatório
Nenhuma das opções abaixo deve ser construída ou comercializada antes de:
1. Passar pelo **Gate 2** fora da amostra (retorno líquido positivo do seguidor após atraso realista, taxa *taker*, *spread* e *funding*, superando controles);
2. Confirmar consistência em **forward shadow gratuito ao vivo** (eliminando viés de sobrevivência do leaderboard);
3. Validar controles de risco reais (margem isolada, stop-loss `reduce-only` na exchange, teto de alavancagem, *circuit breakers* e chaves sem permissão de saque).

## 1. Vault nativo na Hyperliquid (*performance fee*)
- **Mecanismo proposto:** abrir um **Vault** diretamente na L1 da Hyperliquid e operar a estratégia automatizada lá dentro. Depositantes alocam USDC sem custódia do líder (depósitos, saques e regras geridos pelo protocolo), e o protocolo repassa nativamente uma taxa de performance (descrita na conversa como **10% do lucro líquido** sob *high-water mark*).
- **Vantagens:** dispensa construir frontend e cobrança na etapa inicial; o próprio histórico on-chain do Vault serve como *track record* público auditável e vitrine de descoberta.
- **Restrição principal:** o protocolo exige participação própria mínima do líder (ex.: regra citada de **5% de *skin in the game***, além de depósito inicial — parâmetros exatos devem ser verificados na documentação vigente antes de qualquer criação).
- **Ordem de grandeza ilustrativa *(hipótese aritmética, não previsão)*:**
  - Capital próprio de US$ 1.000 a +40%/ano gera US$ 400/ano.
  - Um Vault com US$ 5 milhões de TVL a +40%/ano (= US$ 2M de lucro) geraria US$ 200.000/ano em 10% de *performance fee*.

## 2. Interface / Bot de copy trading com *Builder Codes* (*taker rate* nativo)
- **Mecanismo proposto:** construir uma interface web ou bot (ex.: Telegram) de copy trading curado na Hyperliquid (filtros anti-HFT, anti-martingale, anti-hedger, margem isolada, teto de alavancagem e stop automático). O usuário conecta sua carteira, autoriza uma **Agent Wallet** (permissão exclusiva de envio de ordens, **sem saque**) e aprova o **Builder Code** do aplicativo.
- **Receita nativa por volume:** a própria Hyperliquid cobra uma *Builder Fee* por ordem (descrita como teto de até **10 bps / 0,10%** em perpétuos; faixa típica de mercado entre **2 e 5 bps**) e deposita automaticamente on-chain na carteira do *builder*, independentemente do resultado individual de cada trade.
- **Vantagens:** elimina a trava de 5% de TVL próprio do Vault, mantém custódia 100% com o usuário e gera receita recorrente baseada em volume mesmo em meses laterais.
- **Ordem de grandeza ilustrativa *(hipótese aritmética, não previsão)*:**
  - 500 usuários ativos girando US$ 200.000 de volume/mês cada (= US$ 100M/mês) a 3 bps (0,03%) de *Builder Fee* equivalem a US$ 30.000/mês brutos.
- **Desafios:** UX confiável, suporte, distribuição/marketing e competição direta contra frontends existentes na Hyperliquid.

## 3. Camada SaaS (assinatura / API de inteligência)
- **Mecanismo proposto:** cobrança mensal recorrente (ex.: US$ 29–US$ 99/mês) para acesso a ranking curado de *smart money* copiável, alertas em tempo real, detectores de martingale/hedger e métricas *point-in-time*.
- **Papel:** complemento estável ao volume de *Builder Codes*, sem depender de TVL ou de ciclos de euforia isolados.

## Rota híbrida sugerida — escada a partir de capital zero (caso todos os gates passem)
Quando o fundador começa sem capital para o *skin in the game* de 5% exigido por um Vault grande, a ordem inverte — o App com *Builder Code* serve de **escada de caixa e audiência** para chegar ao Vault:

1. **Degrau 1 — Prova gratuita ao vivo (shadow na OCI):** concluir *forward shadow* gratuito com `l2Book` real e publicar painel auditável do histórico.
2. **Degrau 2 — Caixa sem capital próprio (Web App com *Builder Code* + SaaS):**
   - **Site/Web App > Telegram:** na Hyperliquid, a conexão de carteira no navegador facilita assinar a *Agent Wallet* (somente envio/cancelamento de ordens, sem saque) e aprovar o *Builder Code* em 2 cliques, passando mais confiança; Telegram fica opcional para alertas.
   - **Alavancagem escolhida pelo usuário:** oferecer presets simples (ex.: 1x Conservador, 2x Moderado, 3x Agressivo) com teto rígido para evitar liquidações triviais.
   - **Realidade da receita:** a *Builder Fee* (até 10 bps/lado) gera caixa mesmo em meses laterais, mas **não substitui estratégia vencedora** — se os usuários perderem de forma consistente, desconectam a carteira (*churn*) e inviabilizam a subida para o Vault.
3. **Degrau 3 — Vault nativo na HyperCore (sem upgrade de contrato):**
   - Usar o caixa acumulado no Degrau 2 para financiar o *skin in the game* inicial (5% do TVL) e migrar audiência já validada, reinvestindo parte dos 10% de *performance fee* para ampliar o teto de TVL.
   - Como o Vault nativo roda na HyperCore (Rust) controlado por bot off-chain, **a estratégia e a watchlist evoluem no servidor sem precisar migrar usuários ou fazer upgrade de contrato**; o protocolo garante nativamente que o líder não pode sacar fundos dos depositantes.
4. **Degrau 4 (hipótese futura) — Evolução DeFi na HyperEVM:**
   - Apenas após TVL relevante e histórico consolidado, tokenizar cotas na HyperEVM (ex.: `ERC-4626`) para uso como colateral e composabilidade DeFi.
   - **Por que NÃO `PT/YT` (modelo Pendle):** na Pendle o yield base é sempre ≥ 0 e o Principal (`PT`) é preservado no vencimento; um Vault de perps pode ter drawdown negativo, quebrando a garantia do `PT`. Para separar risco e retorno em trading, a arquitetura adequada é **Tranches (Senior / Junior)** — onde a tranche *Junior* absorve primeiras perdas em troca de maior fatia do lucro — exigindo contratos Solidity auditados e liquidez secundária.

## Riscos e verificações pendentes
- **Parâmetros oficiais:** confirmar diretamente na documentação vigente da Hyperliquid os limites atuais de *Builder Codes*, requisitos de depósito/stake do líder em Vaults, *lockup* e taxas de *taker/maker*.
- **Regulação e responsabilidade:** avaliar requisitos jurídicos/regulatórios aplicáveis antes de captar capital de terceiros em Vault ou ofertar execução automatizada ao público.
- **Risco de execução e reputação:** um bug de execução, falha de stop ou escolha de trader com martingale escondido pode destruir rapidamente TVL e base de usuários.
- **Competição e distribuição:** ter uma estratégia funcional não garante aquisição de usuários ou TVL automaticamente.

## Fonte
- Pedido explícito do fundador em 2026-12-18 para registrar possibilidades e oportunidades de monetização na Hyperliquid caso os gates sejam aprovados. Ver [log documental](../log.md).
- Atualização em 2026-12-20 após conversa sobre escada sem capital próprio, Web App vs Telegram, Vault sem upgrade de contrato e evolução DeFi/Tranches na HyperEVM: [síntese da conversa](../raw/processed/2026-12-20-conversa-hyperliquid-vault-defi-rotacao.md).
- Contexto técnico da triagem: [protocolo Hyperliquid Gate 1](../plans/2026-12-18-hyperliquid-gate1.md) e [relatório v2](../raw/processed/2026-12-18-hyperliquid-gate1-report-v2.md).

## Páginas relacionadas
- [Rotação Contínua e Filtros Anti-Hedge — Hyperliquid](rotacao-filtros-hyperliquid.md)
- [Escala e Monetização](escala-monetizacao.md)
- [Gestão de Risco](gestao-risco.md)
- [Validação em Shadow Mode](validacao-shadow-mode.md)
- [Premissas Financeiras e Evidência](premissas-financeiras.md)
- [Critérios de Avanço e Interrupção](criterios-avanco-interrupcao.md)
- [Maelstrom — Produto e Escopo](produto-maelstrom.md)
