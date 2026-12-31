---
titulo: "Estratégia de Negócio — Cascata de Escolhas e Monopólio"
tipo: wiki
status: draft
atualizado: 2026-12-31
decisoes: [D-059]
supersede: []
---

# Estratégia de Negócio — Cascata de Escolhas e Monopólio

Hipótese de posicionamento empresarial do Maelstrom estruturada pela *Cascade of Choices* (*Playing to Win*) e pela distinção entre competição e monopólio (*Zero to One*), alinhando a meta de renda recorrente do fundador ao perfil combinado de empreendedor, desenvolvedor blockchain, auditor e pesquisador quantitativo.

**Hipótese estratégica em `draft`, registrada a pedido do fundador em 2026-12-23. Não é decisão selada, não promete retorno nem autoriza capital, contratos em mainnet ou lançamento comercial.** Continua subordinada a D-007/D-009 (qualquer produto exige validação prévia de pelo menos um motor fora da amostra e em *shadow* ao vivo).

## Referências visuais do exercício

![Cascade of Choices — Playing to Win](assets/cascade-of-choices.jpg)

![Peter Thiel — Narrativas de Monopólios vs. Não-Monopólios](assets/thiel-monopolies-narratives.png)

**Nota metodológica sobre o diagrama de Peter Thiel:** o slide ilustra como empresas *narram* seu mercado (não-monopólios fingem monopólio definindo o mercado como interseção estreita `A ∩ B ∩ C`; monopólios reais disfarçam sua dominância citando a união ampla `A ∪ B ∪ C`). Na prática, construir um monopólio começa **dominando um nicho real e mal atendido** — fugindo da competição indiferenciada contra quase 10 mil vaults comuns ([Vaults de Referência](vaults-referencia-hyperliquid.md)) — para só depois expandir em círculos concêntricos.

---

## 1. Winning Aspiration (Aspiração de Vitória)
- **Meta pessoal do fundador:** construir uma renda recorrente acima de **US$ 20.000/mês** (US$ 240.000/ano), suficiente para independência financeira, atuando em ambientes meritocráticos *on-chain* que combinam com suas habilidades técnicas e empreendedoras.
- **Tradução orientada ao cliente:** tornar-se o gestor/protocolo de rendimento quantitativo *on-chain* mais confiável e transparente da sua categoria — entregando retorno em dólar verificável com risco travado em código.
- **Equivalência aritmética ilustrativa *(hipótese, não previsão)* para US$ 20k/mês:**
  - *Via Vault (10% performance fee):* ~US$ 10–12 mi de TVL com motor entregando ~20–24% a.a. (ou ~US$ 6 mi a ~40% a.a.);
  - *Via Builder Code (5 bps):* ~US$ 40 mi/mês em volume operado (~US$ 1,33 mi/dia);
  - *Via modelo híbrido (mais resiliente a meses laterais):* combinação de TVL em Vault + volume recorrente em Builder Code/SaaS.

## 2. Where Will You Play (Onde jogar)
- **Geografia / Ecossistema:** global e *permissionless on-chain*, começando focado em **um único ecossistema líquido (Hyperliquid / HyperEVM)** até validar motor e tração, deixando eventual expansão multichain ([Mercados de Previsão e Visão Multichain](mercados-predicao-multichain.md)) apenas para uma fase posterior.
- **Categoria de Produto:** **Protocolo de *Managed Yield* / Cofre Quantitativo Auditável em USDC (não-custodial)** — evitando a commodity "mais um bot de copy trading" ou "vault de trade no *feeling*". Caminho gradual: motor validado + interface/Builder Code transparente → Vault programável (`ERC-4626/7540` na HyperEVM ou Vault nativo).
- **Segmento de Clientes:**
  - *Primário (TVL):* investidores *on-chain* e *prosumers* DeFi com **US$ 25 mil a US$ 500 mil em USDC** que já se queimaram em vaults de "+300% APR" (30 dias anualizados) com queda brusca, acham o retorno do HLP (~8% a.a.) baixo e buscam rendimento em dólar consistente sem caixa-preta e sem custódia.
  - *Secundário (Degrau 1 — Builder Code):* traders ativos e pequenos gestores interessados em automação, leitura real de conta unificada e guardas de risco.
- **Canais e fronteira de exposição do fundador ([D-059](../DECISIONS.md)):**
  - *Permitidos (pós-validação do motor):* (1) vitrine *on-chain* nativa (conta pública auditável e histórico verificável); (2) presença pública do fundador e *Build in Public* técnico no **X/Twitter** e **Discord** (publicando pesquisa sem maquiagem, auditorias, quedas e relatórios mensais); (3) comunidades Web3 e integrações técnicas/programáticas com *curators* e agregadores DeFi.
  - *Excluídos:* **vendas B2B tradicionais com reuniões comerciais recorrentes** e trabalho operacional/consultoria manual (ex.: auditoria ou curadoria humana contínua). O motor e o produto continuam 100% código rodando 24/7.
- **Estágios Verticais de Produção:**
  - *Fora do escopo (terceirizado à infra existente):* blockchain, livro de ordens/liquidez (HyperCore/Polygon) e custódia centralizada.
  - *Controlados de ponta a ponta:* (1) pesquisa quantitativa *kill-fast* por variante sem viés, explorando todos os ângulos e visões da fonte até esgotá-la ([Critérios de Avanço e Interrupção](criterios-avanco-interrupcao.md)) → (2) motor de execução e gestão de risco 24/7 → (3) camada *on-chain* de confiança (`ERC-4626/7540`, travas de permissão e segurança) → (4) interface transparente e distribuição (*Builder Code* / depósito em 1 clique).

## 3. How Will You Win (Proposta de valor e vantagem competitiva)
- **Proposta de Valor:** *"Rendimento em dólar 100% verificável on-chain, com risco matematicamente travado em código, zero caixa-preta e transparência institucional."*
- **Vantagem Competitiva (bases de um mini-monopólio defensável):**
  1. **Combinação rara de 3 disciplinas no fundador:** pesquisa quantitativa rigorosa + engenharia e auditoria de *smart contracts* (`HyperEVM`/EVM) + visão de produto. Dificulta clonagem rápida por times que dominam só uma ponta.
  2. **Monopólio de *Track Record* e Confiança Radical:** num mercado marcado por métricas infladas e caixas-pretas, meses de histórico auditado *on-chain* com relatórios honestos constroem uma barreira que concorrentes novos não conseguem copiar da noite para o dia.
  3. **Composabilidade DeFi (fase HyperEVM):** se a cota do cofre (`ERC-4626`) passar a ser aceita como colateral ou integrada a outros protocolos DeFi, cria efeito de rede de liquidez (mais TVL → mais integrações → mais TVL).

## 4. What Capabilities Must Be in Place (Competências obrigatórias)
1. **Descoberta e validação de *edge* real *(gargalo nº 1 atual)*:** validar ao menos um motor com retorno líquido positivo fora da amostra e em *shadow* ao vivo antes de qualquer lançamento comercial.
2. **Engenharia de execução e risco 24/7:** operação confiável sem quedas, execução de baixo custo (*maker*), *circuit breakers*, gestão de margem e reconciliação exata.
3. **Segurança e *Smart Contracts*:** cofres não-custodiais (`ERC-4626/7540`), chaves/módulos restritos sem permissão de saque e auditoria externa obrigatória antes de captar TVL relevante de terceiros.
4. **Distribuição e narrativa técnica (*Go-to-Market* Web3):** converter rigor técnico em autoridade pública e acesso a depositantes e *curators*.
5. **Gestão de capacidade e portfólio multi-motor:** saber travar TVL (*cap*) para preservar o retorno e integrar novos motores descorrelacionados apenas após validação isolada.

## 5. What Management Systems Are Required (Sistemas de suporte e métricas)
1. **Governança de Pesquisa *(em operação)*:** segundo cérebro (`DECISIONS.md`), pré-registro antes dos dados, testes sem viés de sobrevivência, regras explícitas de `PARAR` por variante (*kill-fast*) e análise exaustiva de todos os ângulos e visões antes de encerrar uma fonte ([Critérios de Avanço e Interrupção](criterios-avanco-interrupcao.md)).
2. **Telemetria e Alertas 24/7:** monitoramento contínuo de patrimônio, *drawdown*, exposição bruta/líquida, *slippage* real vs. simulado, saúde da API e *kill-switch* automático com alertas em tempo real.
3. **Ritual de Transparência Pública:** relatórios mensais/quinzenais automatizados com retorno líquido, Sharpe, *MaxDD*, custos e diagnóstico aberto (alimenta aquisição e retenção).
4. **Scorecard semanal rumo aos US$ 20k/mês:**
   - *Qualidade do motor:* retorno líquido anualizado, Sharpe e *MaxDD* reais *on-chain*;
   - *Tração:* TVL ativo (ou volume mensal no *Builder Code*) e retenção de depositantes;
   - *Receita:* *fees* realizadas no mês vs. meta de US$ 20k;
   - *Segurança:* zero incidentes críticos e aderência entre execução real e modelo.

---

## 6. Hipótese de Evolução para Infraestrutura e Monopólio DeFi (Estágios 2 e 3)
Inspirada no princípio de que **produtos competem e morrem, enquanto infraestrutura cria efeito de rede e dura**, esta seção registra hipóteses de como evoluir o Maelstrom além de "mais um Vault" — respeitando integralmente a disciplina de **não construir camada DeFi avançada antes de validar a V1**.

### Diferença fundamental de lastro: economia real vs. mercado especulativo
- Em protocolos de crédito real (RWA / recebíveis), o lastro vem de fluxo de caixa produtivo (jogo de soma positiva) com **data de vencimento exata** e **valor de face fixo** — onde o fatiamento `PT/YT` por vencimento (estilo Pendle) encaixa perfeitamente.
- No Maelstrom (perpétuos / *quant on-chain*), o subjacente é **perpétuo, volátil e de soma zero menos taxas** (com possibilidade real de meses negativos / *drawdowns*). Por isso, forçar `PT/YT` por temporada fixa (30–90 dias) tende a gerar atrito: fragmenta liquidez a cada vencimento, complica entradas/saídas no meio da temporada e exige regras delicadas para quedas intratemporada.

### Alternativas nativamente *realtime* e mais sinérgicas na HyperEVM (hipóteses)
Em vez de `PT/YT` com vencimento, dois desenhos contínuos (*realtime*, sem data de expiração) combinam melhor com Vaults perpétuos:
1. **Wrapper Líquido (`ERC-4626`) + Mercado de Crédito / *Looping* em 1 clique *(mais simples e auditável)*:**
   - Emitir uma cota líquida composável de Vault (`mVault`) negociável em mercado secundário (evitando forçar o Vault a fechar posições em cada resgate) e aceita como colateral em mercado de empréstimo na HyperEVM.
   - Separa naturalmente dois perfis em tempo real sem fragmentar liquidez: **perfil conservador (Sênior)** empresta `USDC` contra a cota e recebe juros sem exposição direta ao *drawdown*; **perfil agressivo (Júnior)** usa `mVault` como colateral para fazer *looping* e amplificar o retorno.
2. **Splitter Contínuo *Realtime* sem vencimento (estilo *f(x) Protocol*):**
   - Dividir o NAV do cofre continuamente a cada atualização em dois tokens perpétuos (`NAV_total = NAV_protegido + NAV_alavancado`): um token de baixa volatilidade (com piso de proteção em tempo real) e um token de alta convexidade/alavancagem sem vencimento e sem liquidação abrupta por pavio.
3. **Motor de Distribuição (*Syndicate* sustentável):**
   - Compartilhar fração das taxas reais realizadas em `USDC` (*performance fee* ou *Builder Code*) com afiliados/*curators* que originam TVL ou volume, criando aquisição com CAC variável e sem inflação artificial de token.

### Caminho potencial de monopólio (Estágio 3 — Plataforma Aberta)
- **Estágio 1 (V1):** validar 1 motor próprio real + Builder Code / Vault simples (sem AMM, sem tranches, sem token).
- **Estágio 2 (V2):** lançar cota líquida composável + mercado secundário / *looping* ou splitter *realtime* sobre o próprio cofre.
- **Estágio 3 (Infraestrutura):** abrir a camada de liquidez secundária, colateralização e separação de risco na HyperEVM para **outros grandes Vaults da Hyperliquid** (como o HLP e os líderes de TVL). Nesse estágio, o protocolo deixa de depender exclusivamente de um único *alpha* proprietário e passa a capturar efeito de rede de liquidez secundária e composabilidade DeFi.

## Fonte
- Exercício estratégico do fundador com o assistente em 2026-12-23, baseado em *Playing to Win* (Lafley & Martin), *Zero to One* (Peter Thiel) e comparação estrutural com arquiteturas DeFi (Adrix/Pendle, *f(x) Protocol* e mercados de colateral `ERC-4626`).

## Páginas relacionadas
- [Captação de TVL, Crowdfunding, Pontos e Airdrop — Estratégia de Go-to-Market](captacao-tvl-crowdfunding-airdrop.md)
- [Camada DeFi Realtime na HyperEVM — Wrapper Líquido vs. Splitter Contínuo](camada-defi-realtime-hyperliquid.md)
- [Maelstrom — Produto e Escopo](produto-maelstrom.md)
- [Monetização e Oportunidades — Hyperliquid](monetizacao-hyperliquid.md)
- [Vaults de Referência na Hyperliquid — Panorama e Estratégias](vaults-referencia-hyperliquid.md)
- [Motor Consolidado Multi-Bloco e Empilhamento de Yield — Hyperliquid](motor-consolidado-multibloco-hyperliquid.md)
- [Mercados de Previsão (Polymarket) e Visão Multichain de Motores](mercados-predicao-multichain.md)
- [Escala e Monetização](escala-monetizacao.md)
- [Premissas Financeiras e Evidência](premissas-financeiras.md)
- [Gestão de Risco](gestao-risco.md)
- [Critérios de Avanço e Interrupção](criterios-avanco-interrupcao.md)
