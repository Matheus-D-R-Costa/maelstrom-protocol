---
titulo: "Captação de TVL, Crowdfunding, Pontos e Airdrop — Estratégia de Go-to-Market"
tipo: wiki
status: draft
atualizado: 2026-12-31
decisoes: [D-059]
supersede: []
---

# Captação de TVL, Crowdfunding, Pontos e Airdrop — Estratégia de Go-to-Market

Hipótese de estratégia de aquisição de usuários (TVL) e captação de capital semente/auditoria (sem dívida bancária) para um futuro Vault quantitativo do Maelstrom, estabelecendo a ordem correta entre validação de motor, programa de pontos com *cap* progressivo, *Syndicate* em `USDC`, *grants* de ecossistema, *crowdfunding* Web3 e eventual *airdrop*/token apenas em estágios maduros.

**Hub:** conecta [Estratégia de Negócio — Cascata de Escolhas e Monopólio](estrategia-negocio-cascata-escolhas.md), [Camada DeFi Realtime na HyperEVM](camada-defi-realtime-hyperliquid.md), [Monetização e Oportunidades — Hyperliquid](monetizacao-hyperliquid.md), [Escala e Monetização](escala-monetizacao.md), [Premissas Financeiras e Evidência](premissas-financeiras.md), [Maelstrom — Produto e Escopo](produto-maelstrom.md) e [Vaults de Referência na Hyperliquid](vaults-referencia-hyperliquid.md).

**Hipótese em `draft` registrada a pedido do fundador em 2026-12-30. Não é decisão selada, não constitui parecer jurídico e não autoriza emissão de token, campanha de pontos, captação de terceiros, submissão de *grants*, contratos em mainnet ou liberação de capital.** Continua integralmente subordinada a [D-007](../DECISIONS.md)/[D-009](../DECISIONS.md): qualquer produto ou captação exige validação prévia de pelo menos um motor fora da amostra e em *shadow* ao vivo, além de estruturação jurídica *offshore* prévia.

---

## 1. Regra de ouro: nunca lançar token ou *airdrop* antes de motor provado + TVL real

Lançar token ou *airdrop* antes de o Vault comprovar retorno líquido real *on-chain* e retenção orgânica tende a destruir o protocolo por duas vias simultâneas:

- **Seleção adversa de capital mercenário (*airdrop farmers*):** atrai depositantes de curtíssimo prazo que entram no Dia 1 apenas para capturar o token, liquidam o *airdrop* imediatamente (pressão vendedora de −80% a −90%) e sacam o principal logo em seguida, deixando TVL vazio e reputação comprometida.
- **Risco regulatório (*security / valor mobiliário*):** vender ou distribuir token atrelado a promessa de rendimento ou financiamento prévio de desenvolvimento cria exposição jurídica severa — mesmo em estrutura operada fora do Brasil — sem que o produto tenha receita real para bancar *compliance* e defesa legal.

O sequenciamento adotado por protocolos DeFi duráveis (referências operacionais: Hyperliquid, Ethena, Kamino, Morpho) inverte essa ordem: **primeiro prova o motor e trava TVL real com incentivos não-dilutivos; só avalia tokenização ou *airdrop* quando já existe faturamento, liquidez e estrutura jurídica *offshore* auditada.**

---

## 2. Como atrair usuários e TVL para o Vault (Estágio 1 → Escala)

Três alavancas complementares de custo fixo próximo de zero, alinhadas ao perfil de investidores *prosumer* DeFi (`US$ 25 mil` a `US$ 500 mil`) descrito em [Estratégia de Negócio](estrategia-negocio-cascata-escolhas.md):

### 2.1. Sistema de Pontos + *Cap* Progressivo + Desconto Vitalício de Taxa
- **Teto rígido por lote (*progressive caps*):** abrir o Vault sem token próprio, com limites crescentes de depósito (`US$ 50k → US$ 250k → US$ 1M`). O *cap* cumpre dupla função: limita o risco operacional/reputacional nas primeiras fases (substituindo parcialmente escala prematura) e cria escassez real verificável *on-chain*.
- **Acúmulo de pontos ponderado por permanência:** atribuir pontos proporcionais a `capital depositado × dias no Vault`, com multiplicadores para quem assumiu o risco inicial (ex.: `3×` na Temporada 1 / *cap* gênese).
- **Desconto vitalício de *performance fee*:** alternativa ou complemento aos pontos — depositantes do primeiro *cap* garantem permanentemente taxa reduzida (ex.: `10%` de *performance fee* em vez de `20%`).
- **Vantagem econômica:** desembolso inicial de `R$ 0`, fideliza capital paciente em vez de *farmers* voláteis e mantém opcionalidade total para converter (ou não) pontos em eventual *airdrop* somente nos Estágios 2–3.

### 2.2. *Syndicate* / Afiliados com *Revenue Share* em `USDC` real
- Expansão prática da mecânica de distribuição já prevista na Seção 6 de [Estratégia de Negócio](estrategia-negocio-cascata-escolhas.md).
- Em vez de pagar *marketing* adiantado ou inflar token nativo, o protocolo oferece rastreamento *on-chain* onde *curators*, comunidades fechadas de DeFi e criadores técnicos recebem **`20%` a `30%` da *performance fee* do gestor em `USDC` real** enquanto o capital originado permanecer ativo e lucrativo no Vault.
- **Alinhamento estrutural:** custo de aquisição (CAC) 100% variável; o protocolo só remunera o parceiro quando o motor gera lucro líquido realizado.

### 2.3. *Build in Public* técnico no X/Twitter e Discord ([D-059](../DECISIONS.md))
- Conforme esclarecido pelo fundador em [D-059](../DECISIONS.md), **aparecer em redes sociais e comunidades (X/Twitter, Discord e conteúdo técnico aberto) é permitido** — a restrição de exposição do projeto aplica-se apenas a **vendas B2B tradicionais com reuniões comerciais recorrentes** e a trabalho operacional/serviço manual (o produto em si segue 100% código 24/7).
- Publicação recorrente e sem maquiagem dos bastidores da pesquisa: testes pré-registrados, hipóteses encerradas com `PARAR`, auditorias de código, *drawdowns* reais e relatórios mensais auditáveis *on-chain*.
- Investidores DeFi de tíquete médio/alto desconfiam de promessas promocionais e respondem à autoridade técnica verificável (código aberto, endereço público e disciplina estatística).

---

## 3. Como captar capital para auditoria e desenvolvimento (sem dívida bancária)

Para financiar auditorias de *smart contracts*, infraestrutura inicial ou liquidez semente sem recorrer a crédito pessoal/bancário (que introduz risco de ruína assimétrico antes de validar o motor):

### 3.1. *Grants* de ecossistema (não-dilutivos e sem dívida)
- Programas voltados a construtores de cofres e infraestrutura auditável — como **Solana / Superteam / Meteora**, **Base Ecosystem Grants**, **Uniswap Foundation** (ex.: *Hooks* V4) e ecossistema **HyperEVM** — costumam financiar entre **`US$ 10 mil` e `US$ 100 mil`** em marcos técnicos verificáveis.
- Encaixe ideal para custear auditoria externa de contratos e infraestrutura de monitoramento sem ceder *equity* nem contrair empréstimo.

### 3.2. *Crowdfunding* Web3 moderno e sindicatos de anjos
- Plataformas cripto-nativas voltadas a rodadas comunitárias/anjos (ex.: **`Echo.xyz`**, **`Legion`**, **`Juicebox`**) permitem levantar `US$ 50 mil` a `US$ 500 mil` após a comprovação de um protótipo funcional e histórico forte em *shadow* / conta própria.
- **Condição bloqueante obrigatória:** qualquer captação de terceiros com expectativa de retorno financeiro, participação societária ou emissão futura de token exige **estrutura jurídica *offshore* revisada por advogado especializado** antes do anúncio ou recebimento de fundos.

---

## 4. Sequenciamento obrigatório (ordem de execução)

| Fase | Foco principal | Mecanismos de captação / GTM permitidos | Bloqueios |
|---|---|---|---|
| **0. Pesquisa (atual)** | Provar ao menos 1 motor líquido positivo fora da amostra e em *shadow* ao vivo | Nenhum (0 captação, 0 promessa pública, 0 dívida) | [D-007](../DECISIONS.md)/[D-009](../DECISIONS.md); nenhum motor validado ainda |
| **1. Estágio 1 (V1 — Vault simples)** | Histórico *on-chain* auditável com capital próprio pequeno e risco travado em código | *Cap* progressivo (`US$ 50k → US$ 250k → US$ 1M`), Pontos / desconto vitalício de taxa, *Build in Public* técnico e submissão a *Grants* para auditoria | Sem token nativo, sem *airdrop*, sem alavancagem bancária |
| **2. Escala de TVL** | Multiplicar TVL até capacidade comprovada do motor sem diluir o *alpha* | Ativação do *Syndicate* (*rev-share* de `20%–30%` em `USDC` real) e integrações com *curators* | Respeitar teto de capacidade do motor (*hard cap*) |
| **3. Estágios 2–3 (Infraestrutura DeFi)** | Wrapper líquido `ERC-4626/7540` (`mVault`), crédito/*looping* e abertura a grandes Vaults ([Camada DeFi Realtime](camada-defi-realtime-hyperliquid.md)) | Eventual rodada comunitária (`Echo`/`Legion`) ou conversão estruturada de pontos em *airdrop*/token | Exige TVL consolidado, auditorias múltiplas e parecer jurídico *offshore* formal |

---

## Fonte
- Discussão de Go-to-Market entre o fundador e o assistente em 2026-12-30, complementando os Estágios 1–3 definidos em [Estratégia de Negócio — Cascata de Escolhas e Monopólio](estrategia-negocio-cascata-escolhas.md) e [Camada DeFi Realtime na HyperEVM](camada-defi-realtime-hyperliquid.md).

## Páginas relacionadas
- [Estratégia de Negócio — Cascata de Escolhas e Monopólio](estrategia-negocio-cascata-escolhas.md)
- [Camada DeFi Realtime na HyperEVM — Wrapper Líquido vs. Splitter Contínuo](camada-defi-realtime-hyperliquid.md)
- [Monetização e Oportunidades — Hyperliquid](monetizacao-hyperliquid.md)
- [Escala e Monetização](escala-monetizacao.md)
- [Premissas Financeiras e Evidência](premissas-financeiras.md)
- [Maelstrom — Produto e Escopo](produto-maelstrom.md)
- [Vaults de Referência na Hyperliquid — Panorama e Estratégias](vaults-referencia-hyperliquid.md)
