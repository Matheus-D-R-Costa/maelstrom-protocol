```python
import zipfile, os, glob

print("Files in cwd:", os.listdir("."))
zip_path = "wiki.zip"
with zipfile.ZipFile(zip_path, "r") as z:
    names = sorted([n for n in z.namelist() if n.endswith(".md")])
    print(f"Total md files: {len(names)}")
    for n in names:
        info = z.getinfo(n)
        print(f" - {n} ({info.file_size} bytes)")


```

```text
Files in cwd: ['wiki.zip', 'input_file_11.png', 'input_file_10.png', 'maelstrom.zip', 'input_file_9.png', 'input_file_8.png', 'input_file_7.png', 'input_file_6.png', 'input_file_5.png', 'input_file_4.png', 'input_file_3.png', 'input_file_2.png', 'input_file_1.png', 'input_file_0.png']
Total md files: 44
 - amostra-p0a-pumpswap.md (4696 bytes)
 - arquitetura-sistema.md (3214 bytes)
 - camada-defi-realtime-hyperliquid.md (6948 bytes)
 - ciclo-vida-ordens.md (4076 bytes)
 - confluencia-especialista-ativo-hyperliquid.md (4331 bytes)
 - contabilidade-posicoes.md (4435 bytes)
 - criterios-avanco-interrupcao.md (5504 bytes)
 - escala-monetizacao.md (4782 bytes)
 - estrategia-acumulacao.md (7458 bytes)
 - estrategia-negocio-cascata-escolhas.md (12264 bytes)
 - evidencia-estudo-copy-trading.md (4109 bytes)
 - execucao-liquidez.md (5953 bytes)
 - funding-graph.md (4442 bytes)
 - gestao-risco.md (7152 bytes)
 - harness-b0-b1b-pumpswap.md (9493 bytes)
 - hip3-mercados-hyperliquid.md (5029 bytes)
 - infraestrutura-custos.md (6871 bytes)
 - ingestao-dados-solana.md (8050 bytes)
 - mercados-predicao-multichain.md (9522 bytes)
 - monetizacao-hyperliquid.md (8821 bytes)
 - motor-consolidado-multibloco-hyperliquid.md (12670 bytes)
 - motor-pesos-hyperliquid.md (8214 bytes)
 - o-que-e-previsivel-hyperliquid.md (5019 bytes)
 - pos-cascata-liquidacoes-hyperliquid.md (6145 bytes)
 - position-guard.md (3469 bytes)
 - premissas-financeiras.md (6529 bytes)
 - produto-maelstrom.md (4908 bytes)
 - protocolo-estatistico.md (5009 bytes)
 - rotacao-filtros-hyperliquid.md (17549 bytes)
 - saidas-desrisco.md (5996 bytes)
 - selecao-carteiras-anti-farming.md (8792 bytes)
 - series-promocao-rebaixamento-hyperliquid.md (8476 bytes)
 - session-vault.md (4067 bytes)
 - simulacao-contrafactual.md (5240 bytes)
 - sinal-aflc.md (5261 bytes)
 - sinal-agregado-hyperliquid.md (3618 bytes)
 - sinal-contrario-volateis-hyperliquid.md (5159 bytes)
 - sorte-ruido-selecao-hyperliquid.md (6134 bytes)
 - triagem-spot-hyperliquid.md (3949 bytes)
 - troca-carteiras-hyperliquid.md (9905 bytes)
 - validacao-shadow-mode.md (8698 bytes)
 - vaults-especialistas-mercados-previsao.md (9515 bytes)
 - vaults-referencia-hyperliquid.md (6654 bytes)
 - viabilidade-coleta-p0.md (7416 bytes)


```

```python
import zipfile

with zipfile.ZipFile("wiki.zip", "r") as z:
    batch1 = [
        "produto-maelstrom.md",
        "estrategia-negocio-cascata-escolhas.md",
        "monetizacao-hyperliquid.md",
        "motor-consolidado-multibloco-hyperliquid.md",
        "o-que-e-previsivel-hyperliquid.md",
        "camada-defi-realtime-hyperliquid.md",
    ]
    for fn in batch1:
        print("=" * 80)
        print("FILE:", fn)
        print("=" * 80)
        print(z.read(fn).decode("utf-8"))


```

```text
================================================================================
FILE: produto-maelstrom.md
================================================================================
---
titulo: "Maelstrom — Produto e Escopo"
tipo: wiki
status: active
atualizado: 2026-12-22
decisoes: [D-001, D-007, D-009]
supersede: []
---

# Maelstrom — Produto e Escopo

O Maelstrom será um copy trading de memecoins na Solana orientado por grafos, acumulação e gestão de risco, com inteligência off-chain e propostas de proteção on-chain.

**Hub:** ponto de entrada do produto e das suas dependências.

## Direção confirmada
Queremos acompanhar capital relevante com contexto: quem financiou as carteiras, quem acumula, quem apenas copia e quando o fluxo se desfaz. O objetivo é construir um sistema de decisão e execução, em vez de operar manualmente olhando moedas que já subiram.

O fundador confirmou essa direção em D-001. A conversa começa com uma rejeição explícita de MEV/arbitragem como objetivo e evolui para copy trading melhorado, grafos, acumulação e gestão de risco.

## O que ainda é proposta
- Filtrar carteiras por histórico, toxicidade e independência de financiamento.
- Detectar acumulação ao longo de minutos/horas, além de compras pontuais.
- Dimensionar exposição pela capacidade de liquidez e adotar saídas próprias.
- Validar sinais com simulação ao vivo antes de usar capital real.
- Aplicar proteções de posição e custódia por programas Solana.

Os detalhes desses mecanismos, stack, fornecedores, limites e universo inicial não foram selados. Comercializar um terminal ou API também é uma possibilidade levantada por Maximus, não um compromisso do produto inicial.

## Estado vigente: encerrado, com triagem exploratória (D-009)

O fundador determinou em 2026-12-18 manter **D-007 selada**: a atividade é limitada à triagem exploratória gratuita e kill-fast, sem reabertura formal, custo pago, bot de execução ou capital. O [plano de candidatas Solana](../plans/2026-12-18-copy-carteiras-candidatas.md) previa até três gates; seu Gate 1 foi executado e ficou inconclusivo, sem Gate 2. A investigação Hyperliquid posterior é separada; ver [índice](../index.md) e D-010–D-013. Nova reabertura formal depende de pedido explícito separado.

## Reabertura anterior (D-008, 2026-12-18; supersedida por D-009)

O fundador pediu explicitamente reabrir o projeto e investigar estratégias de copy trading. D-008 substitui o estado geral de arquivamento de D-007. A busca por resultado financeiro relevante é ambição, não comprovação ou garantia. A seleção histórica de carteiras, o risco dos tokens, a copiabilidade e o grafo precisam de testes separados; ver [protocolo draft](../plans/2026-12-18-copy-carteiras-candidatas.md).

D-006 continua encerrando a campanha específica; D-004/D-005 e os requisitos de autorização e proteção seguem vigentes. A reabertura anterior não liberou automaticamente capital, contratos, bot ou contratação.

## Encerramento anterior (D-007, 2026-12-14)
O fundador decidiu em **D-007** encerrar e arquivar o Maelstrom ao final da pesquisa empírica sobre PumpSwap (Fase 0 / W02–W08), sem construir bot operacional nem programas on-chain e com **zero capital arriscado ou perdido**.

A decisão apoia-se nas evidências registradas nas quatro frentes offline:
- [Frente 1 — Execução e perdas](../raw/processed/2026-12-14-execution-loss-audit.md): lacunas de formato/taxas não modeladas (até 95 bps) e portfólio A0 negativo mesmo no cenário otimista `priced_only`.
- [Frente 2 — Trajetórias MFE/MAE](../raw/processed/2026-12-14-trajectory-audit.md): limites estruturais de stop curto, saída na 1ª venda do alvo e reação tardia a drenos de liquidez.
- [Frente 3 — Perfis de carteira e pools](../raw/processed/2026-12-14-wallet-profile-audit.md): poluição por *spray bots* multi-pool, pools rasas (`< 50 SOL`) e rugs dispersos em carteiras descartáveis de uso único.
- [Frente 4 — Capacidade econômica](../raw/processed/2026-12-14-capacity-audit.md): pinça OPEX × *price impact* e **0/60 cenários positivos** entre R$500 e R$50.000 de banca.

As decisões e os dados do encerramento anterior, o segundo cérebro e os scripts permanecem preservados como registro reproduzível.

## Fonte
- [Confirmação explícita do fundador](../log.md#confirmacao-do-fundador), 2026-12-07; [D-001, D-007, D-008 e D-009](../DECISIONS.md).
- [Primeira conversa com Maximus](../raw/processed/first-conversation-maximus.md), linhas 1–38 e 1140–1255: origem e evolução da ideia. A transcrição não informa a data da conversa original.
- [Encerramento oficial D-007](../log.md), 2026-12-14, e [síntese consolidada das 4 frentes](../raw/processed/2026-12-14-capacity-audit.md).

## Páginas relacionadas
- [Estratégia de Acumulação](estrategia-acumulacao.md)
- [Arquitetura do Sistema](arquitetura-sistema.md)
- [Gestão de Risco](gestao-risco.md)
- [Validação em Shadow Mode](validacao-shadow-mode.md)
- [Escala e Monetização](escala-monetizacao.md)

================================================================================
FILE: estrategia-negocio-cascata-escolhas.md
================================================================================
---
titulo: "Estratégia de Negócio — Cascata de Escolhas e Monopólio"
tipo: wiki
status: draft
atualizado: 2026-12-23
decisoes: []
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
- **Canais (hipóteses a testar):**
  1. Vitrine *on-chain* nativa (conta pública auditável e histórico verificável);
  2. *Build in public* técnico no X/Twitter (publicando pesquisa sem maquiagem, auditorias, quedas e relatórios mensais);
  3. Comunidades fechadas Web3 (Discord/Telegram de DeFi e Hyperliquid) e parcerias com *curators*/agregadores DeFi.
- **Estágios Verticais de Produção:**
  - *Fora do escopo (terceirizado à infra existente):* blockchain, livro de ordens/liquidez (HyperCore/Polygon) e custódia centralizada.
  - *Controlados de ponta a ponta:* (1) pesquisa quantitativa *kill-fast* sem viés → (2) motor de execução e gestão de risco 24/7 → (3) camada *on-chain* de confiança (`ERC-4626/7540`, travas de permissão e segurança) → (4) interface transparente e distribuição (*Builder Code* / depósito em 1 clique).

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
1. **Governança de Pesquisa *(em operação)*:** segundo cérebro (`DECISIONS.md`), pré-registro antes dos dados, testes sem viés de sobrevivência e regras explícitas de `PARAR`.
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
- [Camada DeFi Realtime na HyperEVM — Wrapper Líquido vs. Splitter Contínuo](camada-defi-realtime-hyperliquid.md)
- [Maelstrom — Produto e Escopo](produto-maelstrom.md)
- [Monetização e Oportunidades — Hyperliquid](monetizacao-hyperliquid.md)
- [Vaults de Referência na Hyperliquid — Panorama e Estratégias](vaults-referencia-hyperliquid.md)
- [Motor Consolidado Multi-Bloco e Empilhamento de Yield — Hyperliquid](motor-consolidado-multibloco-hyperliquid.md)
- [Mercados de Previsão (Polymarket) e Visão Multichain de Motores](mercados-predicao-multichain.md)
- [Escala e Monetização](escala-monetizacao.md)
- [Premissas Financeiras e Evidência](premissas-financeiras.md)
- [Gestão de Risco](gestao-risco.md)

================================================================================
FILE: monetizacao-hyperliquid.md
================================================================================
---
titulo: "Monetização e Oportunidades — Hyperliquid"
tipo: wiki
status: draft
atualizado: 2026-12-22
decisoes: []
supersede: []
---

# Monetização e Oportunidades — Hyperliquid

Mapeamento exploratório de modelos nativos de monetização na Hyperliquid (Vaults, Builder Codes e assinatura/API) condicionados à validação prévia da estratégia fora da amostra.

**Hub:** conecta validação em shadow mode, escala, gestão de risco e eventual transição de operação própria para produto. **Não altera D-007/D-009, não constitui projeção financeira garantida nem orientação jurídica/regulatória.**

## Pré-requisito obrigatório
Nenhuma das opções abaixo deve ser construída ou comercializada antes de:
1. Passar pelo **Gate 2** fora da amostra (retorno líquido positivo do seguidor após atraso realista, taxa *taker*, *spread* e *funding*, superando controles);
2. Confirmar consistência em **forward shadow gratuito ao vivo**; observar contas após congelamento reduz viés de seleção futura, mas não elimina seleção prévia nem falhas de cobertura;
3. Validar controles de risco reais (margem isolada, stop-loss `reduce-only` na exchange, teto de alavancagem, *circuit breakers* e chaves sem permissão de saque).

## 1. Vault nativo na Hyperliquid (*performance fee*)
- **Mecanismo proposto:** operar uma estratégia automatizada em vault HyperCore *legacy*. A documentação descreve participação de 10% do líder nos lucros; a alegação de *high-water mark* ainda requer verificação específica. Depositantes participam também das perdas, e saques podem provocar fechamento de posições e slippage.
- **Vantagens:** dispensa construir frontend e cobrança na etapa inicial; o próprio histórico on-chain do Vault serve como *track record* público auditável e vitrine de descoberta.
- **Requisitos oficiais legacy consultados em 2026-12-22:** taxa de criação de **10.000 USDC**, depósito mínimo de **100 USDC** e participação mínima do líder de **5%**. O lockup informado para vaults de usuários é de um dia. Condições podem mudar e não se aplicam automaticamente a vaults programáveis HyperEVM; confirmar antes de qualquer criação.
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
Como hipótese comercial, um app com *Builder Code* poderia ajudar a formar caixa e audiência antes de um vault; não há receita garantida e a criação legacy tem custos adicionais:

1. **Degrau 1 — Prova gratuita ao vivo (shadow na OCI):** concluir *forward shadow* gratuito com `l2Book` real e publicar painel auditável do histórico.
2. **Degrau 2 — Caixa sem capital próprio (Web App com *Builder Code* + SaaS):**
   - **Site/Web App > Telegram:** na Hyperliquid, a conexão de carteira no navegador facilita assinar a *Agent Wallet* (somente envio/cancelamento de ordens, sem saque) e aprovar o *Builder Code* em 2 cliques, passando mais confiança; Telegram fica opcional para alertas.
   - **Alavancagem escolhida pelo usuário:** oferecer presets simples (ex.: 1x Conservador, 2x Moderado, 3x Agressivo) com teto rígido para evitar liquidações triviais.
   - **Realidade da receita:** a *Builder Fee* (até 10 bps/lado) gera caixa mesmo em meses laterais, mas **não substitui estratégia vencedora** — se os usuários perderem de forma consistente, desconectam a carteira (*churn*) e inviabilizam a subida para o Vault.
3. **Degrau 3 — Vault nativo na HyperCore (sem upgrade de contrato):**
   - Uma hipótese seria usar caixa do Degrau 2 para a participação mínima e taxa de criação legacy, se houver receita, autorização e viabilidade.
   - Como o Vault nativo roda na HyperCore (Rust) controlado por bot off-chain, **a estratégia e a watchlist evoluem no servidor sem precisar migrar usuários ou fazer upgrade de contrato**; o protocolo garante nativamente que o líder não pode sacar fundos dos depositantes.
4. **Degrau 4 (hipótese futura) — Evolução DeFi na HyperEVM:**
   - Apenas após TVL relevante e histórico consolidado, tokenizar cotas na HyperEVM (ex.: `ERC-4626`) para uso como colateral e composabilidade DeFi.
   - **Por que NÃO `PT/YT` (modelo Pendle):** na Pendle o yield base é sempre ≥ 0 e o Principal (`PT`) é preservado no vencimento; um Vault de perps pode ter drawdown negativo, quebrando a garantia do `PT`. Para separar risco e retorno em trading, a arquitetura adequada é **Tranches (Senior / Junior)** — onde a tranche *Junior* absorve primeiras perdas em troca de maior fatia do lucro — exigindo contratos Solidity auditados e liquidez secundária.

## Riscos e verificações pendentes
- **Parâmetros oficiais:** os requisitos legacy acima foram consultados em 2026-12-22; reconfirmar na criação e verificar separadamente regras HyperEVM, *high-water mark*, listagem e limites de Builder Codes.
- **Regulação e responsabilidade:** avaliar requisitos jurídicos/regulatórios aplicáveis antes de captar capital de terceiros em Vault ou ofertar execução automatizada ao público.
- **Risco de execução e reputação:** um bug de execução, falha de stop ou escolha de trader com martingale escondido pode destruir rapidamente TVL e base de usuários.
- **Competição e distribuição:** ter uma estratégia funcional não garante aquisição de usuários ou TVL automaticamente.

## Fonte
- Pedido explícito do fundador em 2026-12-18 para registrar possibilidades e oportunidades de monetização na Hyperliquid caso os gates sejam aprovados. Ver [log documental](../log.md).
- Atualização em 2026-12-20 após conversa sobre escada sem capital próprio, Web App vs Telegram, Vault sem upgrade de contrato e evolução DeFi/Tranches na HyperEVM: [síntese da conversa](../raw/processed/2026-12-20-conversa-hyperliquid-vault-defi-rotacao.md).
- Contexto técnico da triagem: [protocolo Hyperliquid Gate 1](../plans/2026-12-18-hyperliquid-gate1.md) e [relatório v2](../raw/processed/2026-12-18-hyperliquid-gate1-report-v2.md).
- [Hyperliquid — líderes de vaults legacy](https://hyperliquid.gitbook.io/hyperliquid-docs/hypercore/vaults/for-vault-leaders-legacy.md), [depositantes](https://hyperliquid.gitbook.io/hyperliquid-docs/hypercore/vaults/for-vault-depositors-legacy.md) e [vaults HyperEVM](https://hyperliquid.gitbook.io/hyperliquid-docs/hypercore/vaults.md), consultados em 2026-12-22.

## Páginas relacionadas
- [Rotação Contínua e Filtros Anti-Hedge — Hyperliquid](rotacao-filtros-hyperliquid.md)
- [Escala e Monetização](escala-monetizacao.md)
- [Gestão de Risco](gestao-risco.md)
- [Validação em Shadow Mode](validacao-shadow-mode.md)
- [Premissas Financeiras e Evidência](premissas-financeiras.md)
- [Critérios de Avanço e Interrupção](criterios-avanco-interrupcao.md)
- [Maelstrom — Produto e Escopo](produto-maelstrom.md)

================================================================================
FILE: motor-consolidado-multibloco-hyperliquid.md
================================================================================
---
titulo: "Motor Consolidado Multi-Bloco e Empilhamento de Yield — Hyperliquid"
tipo: wiki
status: draft
atualizado: 2026-12-23
decisoes: [D-014, D-015, D-017, D-018, D-019, D-020, D-021, D-022, D-023, D-024]
supersede: []
---

# Motor Consolidado Multi-Bloco e Empilhamento de Yield — Hyperliquid

Hipótese arquitetural: evoluir a pesquisa da Hyperliquid para um sistema quantitativo multi-bloco onde cada sensor/estratégia é validado isoladamente antes de entrar num único motor consolidado com *netting* global, orçamento de risco e proteção unificada — potencialmente empacotado como Vault ou ferramenta com Builder Code.

**Visão exploratória discutida entre fundador e assistente em 2026-12-22, registrada como hipótese a pedido do fundador. Não é arquitetura aprovada nem reabre D-007.** Continua estritamente subordinada a D-009 e à regra de parada D-012 (se v5b e v6 falharem em entregar retorno líquido positivo em 30 dias, encerra-se o copy trading direcional sem criar v7).

## Qual problema esta visão tenta resolver
Substituir o copy trading ingênuo (escolher poucos "gênios" olhando o retrovisor do leaderboard, pagar taxa *taker* atrasada em cada trade e sofrer com hedge externo, troca de carteira ou tombos coletivos) por engenharia quantitativa de portfólio baseada em dados públicos *on-chain* da Hyperliquid.

## Princípio de validação: testar separado, combinar só o aprovado
Misturar blocos não testados de uma vez esconde qual peça gera valor e qual vaza retorno (um bloco bom misturado a dois ruins pode somar zero). A sequência hipotética prevê validar cada bloco sozinho primeiro:
- **Bloco 1 (D-012):** a [v5b](rotacao-filtros-hyperliquid.md) copia sinais em livros separados e bloqueia sinais contrários; a [v6](../plans/2026-12-21-hyperliquid-v6-indice-amplo.md) propõe índice de contas filtradas por PnL e copiabilidade, com posições agregadas, peso por risco e travas. São estruturas distintas.
- **Bloco 2 (encerrado em 2026-12-22, [D-015](../DECISIONS.md)):** excesso extremo de manada e reversão pós-cascata de liquidações; a etapa A deu PARAR ([Pós-Cascata de Liquidações e Anti-Copy](pos-cascata-liquidacoes-hyperliquid.md), [Sinal Contrário das Contas Voláteis](sinal-contrario-volateis-hyperliquid.md)).
- **Bloco 3 (encerrado em 2026-12-22, [D-014](../DECISIONS.md)):** grafo de migração, rastreável mas sem *swing* copiável, para localizar carteiras novas de traders lucrativos antes do *crowding* ([Troca de Carteiras e Traders que Somem](troca-carteiras-hyperliquid.md)).
- **Camada opcional de base mecânica (*yield stacking*):** evitar capital ocioso rendendo zero em semanas sem sinal, alocando a base da margem em fluxo mecânico não direcional (como arbitragem de *funding* delta-neutro ou liquidez/HLP) e rodando apenas os blocos táticos aprovados por cima, com orçamento de risco estrito. **Carry de *funding* testado offline em 2026-12-22: PARAR.** O melhor resultado foi 5,9% a.a. líquido sobre o capital total (rotação nas 10 moedas, custo maker) e 5,0% no Core 4, abaixo do piso de 8% ([relatório](../raw/processed/2026-12-22-hyperliquid-funding-carry-report.md)).
- **Bloco de tendência e momentum (testado offline em 2026-12-22, [D-017](../DECISIONS.md)): PARAR fora da amostra.** Nos 192 dias das 10 moedas de hoje, a força relativa (M2) passou com +62,9% a.a. ([relatório](../raw/processed/2026-12-22-hyperliquid-momentum-report.md)), mas de 2023 a 2026, com universo Top 10 escolhido na data e as 58 moedas delistadas incluídas, M1 deu −5,7% a.a. e M2 +1,1% a.a. no custo base ([relatório](../raw/processed/2026-12-22-hyperliquid-momentum-oos-report.md)). O giro de 340× a 400× em 4 anos consome o sinal; com custo maker (diagnóstico), a M2 ficou positiva nos 4 anos, mas com Sharpe 0,57. Lição: amostra curta com as moedas sobreviventes infla o resultado. O teste final de momentum lento ([D-018](../DECISIONS.md)), com retorno de 30 dias e troca a cada 14 dias, reduziu o giro para ~146× mas também deu PARAR: S1 +5,4% e S2 +6,2% a.a. no custo base, com Sharpe ≤ 0,35, ganho concentrado em 2023 e numa moeda ([relatório](../raw/processed/2026-12-23-hyperliquid-momentum-lento-report.md)). **Frente de momentum encerrada.**
- **Fator tamanho/diluição (testado offline em 2026-12-23, [D-019](../DECISIONS.md)): PARAR por margem estreita.** Comprar 25% BTC e 25% ETH e vender uma cesta igual das moedas 31–70 por volume, trocando a cada 30 dias, rendeu +10,4% a.a. com Sharpe 0,55 de jun/2023 a dez/2026 no custo base, na versão pura (G1) e com filtro de *funding* (G2). Só 2 de 4 anos foram positivos ([relatório](../raw/processed/2026-12-23-hyperliquid-fator-tamanho-report.md)). A ponta vendida tem sinal (+36 pp, um terço em *funding*) e protege em quedas: −24% de queda máxima contra −68% do BTC. Mas 2023 perdeu ~17%, e 2026 é negativo. Limite: 51 moedas não têm *funding* na API em parte de 2023. Preenchendo essa lacuna, a G2 iria no máximo a INCONCLUSIVO, nunca a PASSAR. **Frente encerrada pelo fundador ([D-020](../DECISIONS.md)).**
- **Arbitragem de *funding* Hyperliquid × Binance, Etapa A (testada offline em 2026-12-23, [D-021](../DECISIONS.md)): INCONCLUSIVO.** Vender o perp onde o *funding* é maior e comprar na outra exchange, com até 5 moedas do Top 30, rendeu no custo maker (12 bps nas 4 pernas) +17,0% a.a. (X1) e +15,1% (X2) sobre o capital, em 1,0×. No taker (40 bps), +7,1% e +8,8% ([relatório](../raw/processed/2026-12-23-funding-cross-exchange-report.md)). O prêmio se esgotou: o |*spread*| mediano caiu de 25,7% a.a. em 2023 para 5,3% em 2026, e 2025–2026 ficaram perto de zero no maker e negativos no taker. Em 78% das entradas o lado vendido foi a Hyperliquid. Sem *basis* de preço nem risco de liquidação. **Frente encerrada pelo fundador ([D-022](../DECISIONS.md)), sem Etapa B.**
- **Índice curado de *User Vaults* contra 100% HLP (testado offline em 2026-12-23, [D-023](../DECISIONS.md)): PARAR.** Um Meta-Vault escolhendo *User Vaults* mês a mês, sem olhar o futuro e com os 623 vaults fechados incluídos, perdeu −76% (todos os elegíveis), −30% (PnL > 0, peso 1/vol) e −25% a.a. (Top 10 retorno/risco), depois de 10% para o líder e 1% + 5% do Meta-Vault. O HLP rendeu +17,2% a.a. com Sharpe 2,48 ([relatório](../raw/processed/2026-12-23-hyperliquid-vault-index-report.md)). O sinal se mantém com Modified Dietz (−14% a −56%). O HLP é a barra a bater. **Frente encerrada pelo fundador ([D-024](../DECISIONS.md)).**

## O que faz o motor consolidado final
Se mais de um bloco demonstrar valor líquido positivo (ou redução comprovada de risco) em testes limpos fora da amostra, um único livro no topo substitui múltiplos bots independentes:
1. **Recebe a carteira-alvo de cada bloco aprovado** (por exemplo, Bloco 1 pede `+12%` em BTC e Bloco 2 pede `−8%` em BTC).
2. ***Netting* global antes de executar:** soma as posições alvo por ativo (`+12% − 8% = +4%`), anulando ordens opostas sem pagar taxa ou *slippage* duplicados.
3. **Execução mais barata (hipótese futura):** em blocos que não dependem de latência de segundos (como rebalanceamentos periódicos de 5 min), testar ordens limite (*maker*/post-only) para reduzir custos frente à execução *taker*.
4. **Alocação por risco e escudo global único:** distribui peso conforme volatilidade de cada bloco e aplica limites globais na conta inteira (teto por ativo, trava de direção líquida, alvo de volatilidade e *kill-switch* único).
5. **Empacotamento em produto e expansão multichain (condicional à validação):** caso o conjunto entregue retorno líquido consistente em dólar, pode ser operado como Vault nativo ou interface com Builder Code ([Monetização e Oportunidades — Hyperliquid](monetizacao-hyperliquid.md)), removendo o teto imposto por uma banca própria pequena. Somente após concluir a tese na Hyperliquid, a visão exploratória prevê avaliar um eventual **Motor 2** descorrelacionado em mercados de previsão *on-chain* ([Mercados de Previsão e Visão Multichain](mercados-predicao-multichain.md)).

## Calibração realista de expectativas e rotação
Discussão registrada para evitar retorno a premissas infladas ([Premissas Financeiras e Evidência](premissas-financeiras.md)):
- **Por que `+10%/mês` no histórico das 1.084 contas da v6 (`+10,5%/mês` mediano nos últimos 12 meses) não vira `+10%/mês` para frente:** o número histórico sofre de viés de seleção/sobrevivência e pode refletir alavancagem. No teste "como era na data", que reduz parte do viés mas mantém limites de cobertura, contas com `perpAllTime` ≥ US$ 50 mil tiveram medianas trimestrais de −0,7%, +5,8% e −1,8%, e médias negativas nos três cortes quando o ganho é limitado a +100% ([relatório](../raw/processed/2026-12-21-hyperliquid-gate-v5b-report.md)).
- **Rotação é hipótese de controle de risco, não garantia de retorno:** rebaixar por perda recente piorou o resultado nas simulações por *whipsaw*. Rotação por mudança de comportamento ou risco pode ser investigada, mas não foi validada como proteção ([Séries](series-promocao-rebaixamento-hyperliquid.md) e [Motor de Pesos](motor-pesos-hyperliquid.md)).
- **Ordem de grandeza sem comprovação:** `+1%` a `+3%/mês` líquido foi mencionado apenas como referência subjetiva, não meta nem previsão. Retornos táticos podem ser irregulares. Metas elevadas exigem demonstrar suas fontes de retorno, custos, capacidade e riscos; nenhuma regra universal sobre alavancagem é demonstrada aqui.

## Caminhos alternativos conceituais caso `v5b` e `v6` falhem (hipótese — `D-012` intacta)
Se `v5b` e `v6` falharem nos 30 dias, `D-012` encerra o copy trading direcional contínuo (ajustar parâmetros de uma `v6` similar seria perda de tempo). Em exercício exploratório solicitado pelo fundador (sem reabrir `D-012`/`D-015` nem autorizar execução), três rupturas conceituais distintas foram mapeadas e ordenadas para eventual decisão futura:

1. **Força Relativa Assimétrica Lenta + Execução *Maker* (prioridade 1 se revisitar Hyperliquid):** reaproveitar o motor de risco da `v6` trocando carteiras por mecânica de mercado — *Long* nos 2–3 líderes mais fortes do Top 8 contra *Short* em cesta pulverizada de 10–20 altcoins fracas/inflacionárias (posições 11–50), com rebalanceamento lento (quinzenal/mensal) e ordens limite para eliminar o giro de `340×–400×` que matou `M1/M2` ([Vaults de Referência](vaults-referencia-hyperliquid.md)). Testável *offline* sobre os 27,2 MB de 2023–2026 já em disco, mediante autorização explícita.
2. **Sniper de Confluência Rara + Alta Convicção (prioridade 2 se ainda buscar sinal em carteiras):** ficar ~85%–90% do tempo em caixa e operar apenas quando ≥ 3–5 contas independentes entram na mesma direção em janela curta, com tamanho ≥ 2× o habitual e histórico positivo naquele ativo ([Confluência e Especialista por Ativo](confluencia-especialista-ativo-hyperliquid.md)), cortando ~90% do giro — avaliável *offline* nos próprios logs de 30 dias gravados por `v5b`/`v6`.
3. **Mudança de arena ou modelo de negócio (prioridade 3):** migrar pesquisa para mercados ineficientes de baixa capacidade ([Mercados de Previsão / Polymarket](mercados-predicao-multichain.md)) ou pivotar a engenharia já construída para infraestrutura/ferramenta não-custodial monetizada por volume ([Builder Code / SaaS](monetizacao-hyperliquid.md)), onde o usuário escolhe as estratégias sem depender de um único *alpha* proprietário.

## Fonte
- Conversa entre o fundador e o assistente em 2026-12-22 sobre expectativas realistas, rotação comportamental, ideias fora da caixa e arquitetura quantitativa multi-bloco.

## Páginas relacionadas
- [Maelstrom — Produto e Escopo](produto-maelstrom.md)
- [Motor de Pesos do Índice de Traders — Hyperliquid](motor-pesos-hyperliquid.md)
- [Pós-Cascata de Liquidações e Anti-Copy — Hyperliquid](pos-cascata-liquidacoes-hyperliquid.md)
- [Confluência de Alta Convicção e Especialista por Ativo — Hyperliquid](confluencia-especialista-ativo-hyperliquid.md)
- [Troca de Carteiras e Traders que Somem — Hyperliquid](troca-carteiras-hyperliquid.md)
- [Séries de Promoção e Rebaixamento de Carteiras — Hyperliquid](series-promocao-rebaixamento-hyperliquid.md)
- [Monetização e Oportunidades — Hyperliquid](monetizacao-hyperliquid.md)
- [Mercados de Previsão (Polymarket) e Visão Multichain de Motores](mercados-predicao-multichain.md)
- [Premissas Financeiras e Evidência](premissas-financeiras.md)
- [Gestão de Risco](gestao-risco.md)

================================================================================
FILE: o-que-e-previsivel-hyperliquid.md
================================================================================
---
titulo: "O Que É Previsível na Cópia de Traders — Hyperliquid"
tipo: wiki
status: draft
atualizado: 2026-12-22
decisoes: []
supersede: []
---

# O Que É Previsível na Cópia de Traders — Hyperliquid

Hipótese: na cópia de traders, risco, custos e quebras são bem mais previsíveis que o retorno; o motor deveria se apoiar no que é previsível e tratar a escolha de vencedores como sinal fraco.

**Hipótese sugerida pelo assistente e registrada a pedido do fundador em 2026-12-21. As referências a estudos são lembranças do assistente, não verificadas nesta sessão; conferir antes de citar como fato.** Nenhuma decisão selada é implementada aqui.

## A ideia
O objetivo não é saber o futuro. É encontrar algo que deixe as apostas **um pouco melhores que o acaso, na média**, depois dos custos. Nem tudo é igualmente previsível:

| O quê | Previsível? | Por quê |
|---|---|---|
| Volatilidade e correlação | Bem | Períodos agitados vêm em sequência; grupos com a mesma inclinação caem juntos (agosto/2026, ver [mercado ou habilidade](../raw/processed/2026-12-21-hyperliquid-gate-v5b-report.md)) |
| Custos (taxa, slippage, atraso) | Parcialmente estimáveis | Tarifas podem ser conhecidas; spread, profundidade, latência e execução variam com mercado e infraestrutura |
| Quebra | Razoavelmente | Alavancagem alta e martingale antecedem falência |
| Quem vai perder | Melhor que quem vai ganhar | Ver evidência abaixo |
| Quem vai ganhar mais | Fracamente, só numa minoria | Ver evidência abaixo |

## Evidência de outros mercados (a conferir)
- **Fundos de investimento:** estudo clássico de Carhart (1997, *On Persistence in Mutual Fund Performance*). A persistência dos melhores gestores seria explicada quase toda por fatores comuns e custos; a persistência mais forte seria a dos **piores**.
- **Day traders em Taiwan:** Barber, Lee, Liu e Odean (2014, *The cross-section of speculator skill*). Uma **minoria pequena** de traders teria habilidade persistente; os melhores do passado continuariam ganhando, mas seriam uma fração pequena do total.

## O que isso sugere para o motor
1. **Testar controles de risco:** a diversificação e alguns pesos reduziram quedas nas simulações de 2026-12-21, sem demonstrar vantagem econômica. Travas de direção, livro consolidado e efeito de custos não foram testados nessas simulações ([séries](series-promocao-rebaixamento-hyperliquid.md), [motor de pesos](motor-pesos-hyperliquid.md)).
2. **Usar filtros para evitar perdedores, não para achar vencedores.** É compatível com a pista do Gate v5b de que os aprovados tiveram com mais frequência meses positivos, sem retorno maior.
3. **Dar peso à habilidade só devagar,** se ela aparecer com evidência acumulada, porque a minoria hábil, se existir, é pequena e difícil de separar da sorte ([H1, H3 e H5](sorte-ruido-selecao-hyperliquid.md)).
4. **Lembrar que muito lucro em mercados não vem de previsão,** e sim de prestar serviço ou assumir risco: formação de mercado, arbitragem de *funding*, *vaults* de liquidação. Ver [Monetização e Oportunidades — Hyperliquid](monetizacao-hyperliquid.md).

## Como saber se vale para a Hyperliquid
O teste do universo "como era na data" ([protocolo](../plans/2026-12-21-hyperliquid-gate-v5b.md)) inclui contas que perderam saldo após o corte e reduz esse viés, sem eliminar limitações de cobertura e seleção. Procura medir:
- se os filtros evitam perdedores;
- se há uma minoria com resultado persistente.

O teste limpo, com meses que ninguém viu, vem com o [universo congelado](../plans/2026-12-21-hyperliquid-universe-frozen.json).

**Primeiro indício na Hyperliquid (2026-12-21):** ter acumulado ≥ US$ 50 mil de lucro em perps até a data previu resultado futuro um pouco melhor (camada 1 do Gate v5b, PASSAR, +1,55 p.p./mês), enquanto consistência mensal e ranking não previram. Ainda com viés de sobrevivência.

No universo "como era na data", o mesmo sinal ficou mais fraco (INCONCLUSIVO, p = 0,060), mas as contas com lucro acumulado quebraram menos (12–14% × 17–19%), o que é compatível com a ideia de que quebras são mais previsíveis que vencedores. Ver [relatório](../raw/processed/2026-12-21-hyperliquid-gate-v5b-report.md).

## Fonte
- Explicação do assistente ao fundador em 2026-12-21, registrada como hipótese a pedido do fundador.
- Carhart, M. (1997), *Journal of Finance*; Barber, B., Lee, Y.-T., Liu, Y.-J. e Odean, T. (2014), *Journal of Financial Markets*: referências citadas de memória, a conferir.

## Páginas relacionadas
- [Sorte, Maldição do Vencedor e Ruído na Seleção — Hyperliquid](sorte-ruido-selecao-hyperliquid.md)
- [Motor de Pesos do Índice de Traders — Hyperliquid](motor-pesos-hyperliquid.md)
- [Séries de Promoção e Rebaixamento de Carteiras — Hyperliquid](series-promocao-rebaixamento-hyperliquid.md)
- [Monetização e Oportunidades — Hyperliquid](monetizacao-hyperliquid.md)
- [Gestão de Risco](gestao-risco.md)

================================================================================
FILE: camada-defi-realtime-hyperliquid.md
================================================================================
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



```

```python
import zipfile

with zipfile.ZipFile("wiki.zip", "r") as z:
    batch2 = [
        "confluencia-especialista-ativo-hyperliquid.md",
        "hip3-mercados-hyperliquid.md",
        "mercados-predicao-multichain.md",
        "motor-pesos-hyperliquid.md",
        "pos-cascata-liquidacoes-hyperliquid.md",
        "rotacao-filtros-hyperliquid.md",
    ]
    for fn in batch2:
        print("=" * 80)
        print("FILE:", fn)
        print("=" * 80)
        print(z.read(fn).decode("utf-8"))


```

```text
================================================================================
FILE: confluencia-especialista-ativo-hyperliquid.md
================================================================================
---
titulo: "Confluência de Alta Convicção e Especialista por Ativo — Hyperliquid"
tipo: wiki
status: draft
atualizado: 2026-12-22
decisoes: []
supersede: []
---

# Confluência de Alta Convicção e Especialista por Ativo — Hyperliquid

Hipótese: em vez de diluir a carteira copiando dezenas de traders em tempo integral, permanecer em caixa na maior parte do tempo e operar apenas quando ocorre confluência rara de alta convicção entre contas independentes, filtrando cada trader apenas para os ativos em que ele tem histórico positivo.

**Hipótese sugerida pelo assistente e registrada a pedido do fundador em 2026-12-22. Não testada, não é estratégia aprovada e não autoriza coleta, bot ou capital.** Continua dentro de D-009 e não altera a v5b nem a v6.

## Relação com a v6 e com o Sinal Agregado
Esta hipótese é um refinamento seletivo de [Sinal Agregado de Contas Consistentes](sinal-agregado-hyperliquid.md). O [plano da v6](../plans/2026-12-21-hyperliquid-v6-indice-amplo.md) propõe uma soma ponderada contínua de posições com banda de rebalanceamento; a hipótese desta página propõe entradas discretas, sem comprovação de vantagem.

## As quatro peças da ideia
1. **Confluência de contas não correlacionadas:** exigir que um número mínimo de contas filtradas (`perpAllTime` relevante e copiáveis), sem histórico habitual de operar juntas, abra posição na mesma moeda e direção dentro de uma janela curta.
2. **"Pele em jogo" (tamanho relativo ao saldo):** contar apenas entradas em que o trader alocou fração relevante do próprio `accountValue` perp, descartando ordens exploratórias pequenas.
3. **Filtro de especialista por ativo:** usar o histórico por moeda (`coin` nos fills) para que o voto de cada trader conte apenas nos ativos em que ele demonstra desempenho positivo (por exemplo, aceitar o sinal de um especialista em `HYPE` ou `BTC`, ignorando quando opera altcoins fora da sua especialidade).
4. **Filtro contrário opcional (proteção contra manada):** cruzar com [Sinal Contrário das Contas Voláteis](sinal-contrario-volateis-hyperliquid.md) para priorizar confluências em que contas alavancadas/voláteis estejam posicionadas do lado oposto, evitando entrar quando todos estão amontoados no mesmo lado.

## Limites e por que tende a perder para liquidações ou migração
- **Falsa independência:** em agosto/2026, dezenas de contas consistentes estavam vendidas ao mesmo tempo e perderam juntas (−21% na mediana mensal) quando o BTC subiu 25% ([relatório do Gate v5b](../raw/processed/2026-12-21-hyperliquid-gate-v5b-report.md)). Confluência aparente pode ser apenas reação simultânea ao mesmo gráfico ou notícia.
- **Entrada atrasada e *crowding*:** painéis públicos já monitoram grandes carteiras do leaderboard; esperar vários traders entrarem significa pagar preço pior após o movimento inicial.
- **Depende de seleção persistente:** se o filtro histórico tiver poder preditivo fraco ([Sorte e Ruído](sorte-ruido-selecao-hyperliquid.md)), combinar contas com sinal fraco continua gerando sinal fraco.
- **Baixa frequência de eventos:** por disparar apenas em convergências raras, gera poucas operações por mês e exige janelas longas para validação estatística.

## Como testar sem nova coleta imediata (não autorizado)
Se a v6 for autorizada e implantada, será preciso verificar se seus registros incluem snapshots suficientes e auditáveis de `clearinghouseState` a cada 60 s antes de afirmar que podem testar convergência. Qualquer análise futura continua subordinada às decisões vigentes, incluindo D-012/D-013.

## Fonte
- Discussão entre o fundador e o assistente em 2026-12-22, expandindo [Sinal Agregado de Contas Consistentes](sinal-agregado-hyperliquid.md).

## Páginas relacionadas
- [Sinal Agregado de Contas Consistentes — Hyperliquid](sinal-agregado-hyperliquid.md)
- [Sinal Contrário das Contas Voláteis — Hyperliquid](sinal-contrario-volateis-hyperliquid.md)
- [Pós-Cascata de Liquidações e Anti-Copy — Hyperliquid](pos-cascata-liquidacoes-hyperliquid.md)
- [Sorte, Maldição do Vencedor e Ruído na Seleção — Hyperliquid](sorte-ruido-selecao-hyperliquid.md)
- [Motor Consolidado Multi-Bloco e Empilhamento de Yield — Hyperliquid](motor-consolidado-multibloco-hyperliquid.md)

================================================================================
FILE: hip3-mercados-hyperliquid.md
================================================================================
---
titulo: "Mercados HIP-3 na Hyperliquid — Mapa e Sondagem de Ineficiências"
tipo: wiki
status: draft
atualizado: 2026-12-23
decisoes: []
supersede: []
---

# Mercados HIP-3 na Hyperliquid — Mapa e Sondagem de Ineficiências

Retrato dos perps HIP-3 (criados por terceiros) em 2026-12-23. Três teses de ineficiência estrutural foram sondadas, e nenhuma sobreviveu a custo e liquidez.

**Sonda exploratória de só leitura, feita a pedido do fundador em 2026-12-23:** 93 consultas gratuitas `/info`, todas HTTP 200, peso 5.142, desta máquina local e sem tocar na OCI. Os brutos (74 arquivos, 16 MB) ficam fora do git em `raw/processed/2026-12-23-hyperliquid-hip3-probe/raw/`, com [`manifest.json`](../raw/processed/2026-12-23-hyperliquid-hip3-probe/manifest.json) e [`requests.json`](../raw/processed/2026-12-23-hyperliquid-hip3-probe/requests.json). As contas foram ad hoc, sem plano pré-registrado. Não é teste de estratégia, recomendação nem aprovação de produto. Subordinado a D-009.

## Mapa (2026-12-23)
- **10 criadores, 6 mortos.** Felix, Ventuals, HyENA, Kinetiq (`km`), ABCDEx e dreamcash têm todos os mercados delistados.
- **Vivos:**
  - **xyz:** 140 mercados, US$ 2,5 bi de volume em 24 h e US$ 4,3 bi de OI;
  - **io:** 26 mercados, US$ 42 mi;
  - **para:** 34 mercados, US$ 5,5 mi;
  - **mkts:** 1 mercado.
- **Colateral:** USDC nos quatro vivos. Os mortos usavam USDH, USDe ou USDT0.
- **Taxas:**
  - `deployerFeeScale` = 1,0 em todos os mercados olhados. Pela documentação oficial, a fatia do criador vai de 0% a 300% da taxa base (até 100% em *growth mode*), e acima de 100% a taxa do protocolo sobe junto. Na prática, cerca do **dobro da taxa de um perp normal**.
  - Quase todos estão em *growth mode*; o desconto exato não está documentado.
- **Margem:** independente por criador ("each perp dex features independent margining, order books, and deployer settings"). Arbitrar entre criadores prende capital dos dois lados, como em duas exchanges. Alguns mercados só aceitam margem isolada (`noCross`, `strictIsolated`).
- **Liquidez:**
  - xyz: spread de 0,1 a 0,7 bps, US$ 0,5 a 7 mi a ±10 bps;
  - io e para: spread de 1,5 a 6,7 bps, US$ 9 mil a 900 mil.
- **Mesmo ativo em mais de um criador:** 34 casos, quase todos entre xyz e io.

## Teses sondadas
- **Funding persistente de um lado: existe, mas é pequeno.**
  - Nas ações, quem está comprado paga de 2% a 12% a.a., como custo de financiamento; o xyz usa multiplicador de *funding* 0,5.
  - O io cobrou de forma consistente **3,5% a 5% a.a. a mais** que o xyz no mesmo ativo (NVDA, SNDK, MU, GOOGL, META, em 30 dias). É pouco, com capital preso nos dois criadores e livro raso no io.
- **Diferença de preço entre criadores: não paga as 4 pernas.**
  - xyz × io: mediana de 3 a 7 bps e percentil 90 de 9 a 31 bps (1 h, até ~200 dias).
  - Com ~9 bps por lado, seria preciso passar de ~36 bps.
  - Anthropic pré-IPO (xyz:ANT, US$ 543 mi por dia, contra io e para): quem está comprado recebe 10% a 23% a.a., mas é aposta direcional, com preço do próprio criador.
- **Bolsa fechada: ruído que muda de regime.**
  - Madrugada de dia útil: nada.
  - Fim de semana nas ações e índices do xyz: nos 28 fins de semana de jun–dez/2026, segunda-feira continuou o movimento do fim de semana (+45 bps por evento, 60% de acerto). Nos 34 anteriores (out/2025–jun/2026, velas de 4 h), aconteceu o contrário (−40 bps, 39%). Os dois com t ≈ ±1,4.

## Checagens descartadas na mesma rodada (zero consultas)
- **Picos de *funding* por hora** (≥ 0,10%/h) duram ~1 dia e pagam ~1,4% em 24 h, mas:
  - 94% dos eventos são negativos;
  - sem proteção, a queda de preço come o *funding* (mediana −0,8% no total);
  - com proteção no perp da Binance, o ganho some (−0,07%), porque a Binance paga o mesmo;
  - o lado positivo, que daria para proteger com spot, rende ~0,25%, sem pagar a ida e volta.
- **Pré-lançamento:** 18 moedas listadas na Hyperliquid antes da Binance tiveram mediana de −7% nos 30 dias seguintes, com dispersão enorme (de −53% a +180%). Sem ineficiência clara.

## Leitura
Onde há volume (xyz), o preço já é eficiente. Onde há ineficiência (io, para, pré-IPO), a liquidez é minúscula ou o risco é direcional. O HIP-3 é menos arbitrado que os perps grandes, mas não a ponto de pagar o dobro da taxa. A referência de retorno por risco continua sendo o HLP: +17% a.a. com queda máxima abaixo de 1%, no [teste do índice de vaults](../raw/processed/2026-12-23-hyperliquid-vault-index-report.md).

## Fonte
Sonda de 2026-12-23: `perpDexs`, `spotMeta`, `metaAndAssetCtxs` por criador, `fundingHistory` de 30 dias e velas de 1 h e 4 h de 21 mercados, e `l2Book` de 9. Documentação oficial do HIP-3 (gitbook da Hyperliquid), consultada no mesmo dia.

## Páginas relacionadas
- [Motor Consolidado Multi-Bloco](motor-consolidado-multibloco-hyperliquid.md)
- [Vaults de Referência](vaults-referencia-hyperliquid.md)
- [Monetização Hyperliquid](monetizacao-hyperliquid.md)

================================================================================
FILE: mercados-predicao-multichain.md
================================================================================
---
titulo: "Mercados de Previsão (Polymarket) e Visão Multichain de Motores"
tipo: wiki
status: draft
atualizado: 2026-12-24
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

As três ineficiências estruturais abaixo (soma ≠ US$ 1, *market making*, reação a dados objetivos) não foram testadas.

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

* **Roteamento automático de capacidade:** com TVL inicial pequeno, parcela maior pode fluir ao *Spoke* Polymarket (até o teto rígido); quando o TVL cresce, o *Spoke* Polymarket trava no limite e todo o capital excedente flui ao motor escalável da Hyperliquid, impedindo degradação por falta de liquidez.
* **Isolamento de risco:** cada *Spoke* tem limite máximo de alocação; falha de oráculo ou evento extremo em um *Spoke* não contamina nem liquida o outro.
* **Sequência prudente de implantação (não construir o Meta-Vault de início):** (1) validar e rodar primeiro o *Spoke* Hyperliquid sozinho (Vault nativo da HyperCore = zero contrato próprio e zero *bridge*); (2) se validado no futuro, rodar o *Spoke* Polymarket isolado com teto de TVL; (3) somente com TVL e histórico provados nos dois, plugar o Meta-Vault *cross-chain* (`ERC-7540`, ponte CCTP e oráculo de NAV) por cima.
* **Alternativa futura sem *bridge* (mercados `#` nativos na HyperCore):** a Hyperliquid já lista mercados *outcome* (`#`, filtrados fora em `shadow_select.py`). Caso ganhem liquidez relevante no futuro, seria possível operar perps e mercados de previsão dentro de um único Vault nativo da HyperCore, na mesma margem e sem risco de *bridge* ou contratos *cross-chain*.

## Multiplicador de negócio vs alavancagem de mercado (hipótese aritmética)

Em perps líquidos, buscar `+8% a.m.` (`+152% a.a.`) puramente em trading próprio empurra para alavancagem perigosa ou *overfitting*. A alternativa conceitual discutida separa o retorno do motor do retorno sobre o capital próprio do criador:

* **Alavancagem de negócio no Vault (Hyperliquid):** com `5%` de *skin in the game* e `10%` de *performance fee*, o líder recebe seu retorno próprio mais `10%` sobre `19×` de capital de terceiros (`1 + 0,10 × 19 = 2,9×`). Um motor estável em 1× entregando hipoteticamente `+2,5%` a `+2,8% a.m.` (`+35%` a `+39% a.a.`) representaria `+7,25%` a `+8,1% a.m.` sobre o capital próprio do líder — sem elevar o risco de mercado do Vault.
* **Builder Code (Hyperliquid) e *Capped Vault* (Polygon):** no *Builder Code*, a receita vem de volume sem exigir *skin in the game*; na Polymarket, um cofre limitado por TVL somaria receita de performance descorrelacionada do ciclo de BTC. **Todos esses números são hipóteses aritméticas condicionadas à prova prévia de retorno líquido positivo fora da amostra em cada motor isolado.**

## Fonte

* Conversa entre o fundador e o assistente em 2026-12-22 após o relatório OOS de momentum (`PARAR`) e a leitura ao vivo de `v5b`/`v6` na OCI.

## Páginas relacionadas

* [Arquitetura do Sistema](arquitetura-sistema.md)
* [Motor Consolidado Multi-Bloco e Empilhamento de Yield — Hyperliquid](motor-consolidado-multibloco-hyperliquid.md)
* [Monetização e Oportunidades — Hyperliquid](monetizacao-hyperliquid.md)
* [Vaults de Referência na Hyperliquid — Panorama e Estratégias](vaults-referencia-hyperliquid.md)
* [Premissas Financeiras e Evidência](premissas-financeiras.md)
* [Escala e Monetização](escala-monetizacao.md)
* [Gestão de Risco](gestao-risco.md)
* [Vaults e Índices de Especialistas em Mercados de Previsão](vaults-especialistas-mercados-previsao.md)

# ================================================================================
FILE: motor-pesos-hyperliquid.md

---

## titulo: "Motor de Pesos do Índice de Traders — Hyperliquid"
tipo: wiki
status: draft
atualizado: 2026-12-22
decisoes: []
supersede: []

# Motor de Pesos do Índice de Traders — Hyperliquid

Hipótese: em vez de **escolher** 10 traders, o índice deveria **pesar** todos os candidatos pela evidência acumulada e ajustar esses pesos aos poucos, para falhar de forma suave quando o sinal é fraco.

**Hipótese sugerida pelo assistente e registrada a pedido do fundador em 2026-12-21. Não é estratégia aprovada.** Continua dentro de D-009 (triagem gratuita, sem capital, ordens ou bot) e não altera a v5b.

## Por que trocar escolha por peso

O Gate v5b e suas extensões não acharam poder preditivo no ranking ([relatório](../raw/processed/2026-12-21-hyperliquid-gate-v5b-report.md); [H5](sorte-ruido-selecao-hyperliquid.md)). Com sinal fraco, o corte "top 10" é onde mais se erra: um ranking ruidoso decide tudo ou nada. Pesar todos reduz o impacto de cada erro. Sem habilidade nenhuma, o motor vira um índice diversificado; com alguma, ele a concentra aos poucos.

## As quatro peças

1. **Peso por evidência (encolhimento).** O retorno médio de cada trader é puxado em direção à média do universo, mais forte quando o histórico é curto ou ruidoso. É o estimador de Bayes empírico, também chamado de credibilidade em seguros. O peso é proporcional ao retorno encolhido dividido pela variância.
2. **Atualização por pesos multiplicativos.** A cada período, o peso de cada trader é multiplicado por `exp(η × retorno)`. Métodos relacionados de aprendizado online têm limites de arrependimento sob hipóteses definidas de perdas e comparador; não se demonstrou que a variante com entradas, saídas, tetos e custos aqui tenha a mesma garantia nem que gere lucro.
3. **Livro consolidado.** Somar posições ponderadas por ativo e operar a diferença pode evitar ordens opostas desnecessárias. Custos das posições líquidas remanescentes e atrasos continuam; a v5b apenas bloqueia a nova posição oposta, conforme [Rotação Contínua](rotacao-filtros-hyperliquid.md).
4. **Travas no índice.** Limite de exposição líquida por direção e por ativo, para que uma alta forte não atinja todos ao mesmo tempo, como em agosto/2026. Pode usar o [sinal contrário das contas voláteis](sinal-contrario-volateis-hyperliquid.md) como termômetro.

**Limite:** nenhuma peça cria edge. Se os traders não tiverem habilidade, o motor entrega um índice diversificado de traders menos custos.

## Regras fixadas para a simulação das peças 1 e 2 (registradas antes de rodar)

As peças 3 e 4 precisam de posições e só podem ser testadas daqui para frente.

**Base:** a mesma da [simulação das séries](series-promocao-rebaixamento-hyperliquid.md).

* 1.970 contas do Gate v5b, decisões no fim de cada mês de jan a out/2026 e resultado no mês seguinte, sem consultas novas.
* Retorno copiado = `forward_change`, com perda limitada a −100%.
* Só é copiável quem tem saldo perp médio ≥ US$ 10 mil no mês da decisão.
* **Teto de 10% por trader** em todas as variantes.

**Histórico de cada conta na decisão:** até os últimos 24 retornos mensais válidos (`monthly_returns`), com média `m`, desvio `s` (piso de 0,005) e número de meses `n`.

**Variantes:**

* **W1 — evidência:** todas as aprovadas na consistência no mês.
* Média do universo `μ0` e variância entre contas `τ²`, ambas calculadas sobre todas as elegíveis copiáveis, com `τ² = variância das médias − média de s²/n` e piso 0.
* Retorno encolhido `μ̂ = μ0 + k(m − μ0)`, com `k = τ² / (τ² + s²/n)`.
* Peso ∝ `max(μ̂, 0) / s²`. Se ninguém tiver `μ̂ > 0`, pesos iguais.


* **W2 — multiplicativo nas aprovadas:**
* Começa com pesos iguais entre as aprovadas.
* Depois de cada mês, cada peso é multiplicado por `exp(η × r)`, com `η = 1` e `r` = retorno copiado do mês limitado a [−1, 1].
* Quem deixa de ser aprovada ou copiável sai. Quem entra recebe o peso médio atual.


* **W3 — multiplicativo em todas as elegíveis:** igual à W2, mas sobre todas as elegíveis copiáveis, aprovadas ou não. Testa se o aprendizado substitui o filtro.

**Referências:**

* **R:** a cada mês, sortear entre as elegíveis copiáveis tantas contas quantas forem as aprovadas, com pesos iguais; 2.000 sorteios, semente `20261221`.
* **T:** todas as aprovadas com pesos iguais. **E:** todas as elegíveis com pesos iguais.

**Critério:**

* Uma variante é **promissora** se ficar no percentil ≥ 98,33 de R (0,05 dividido por 3 variantes) em retorno total ou em menor queda acumulada, e não abaixo da mediana de R na outra medida.
* Caso contrário, **sem evidência**.
* **Diagnóstico:** W1 e W2 contra T, e W3 contra E, mostram se pesar ganha de pesos iguais no mesmo grupo.

**Limitações:**

* Sem custos, sem atraso e sem *netting*.
* Os mesmos 10 meses já vistos.
* Universo de sobreviventes, que favorece contas voláteis.
* `η` e os limites foram escolhidos sem calibração, para não ajustar ao passado.
* Com 10 períodos mensais, os pesos multiplicativos aprendem pouco.

## Resultado da simulação (2026-12-21)

Rodada com as regras acima, sem emendas. Saída em [analysis-weights.json](../raw/processed/2026-12-21-hyperliquid-gate-v5b/analysis-weights.json); script `tools/hyperliquid/weight_sim.py` (5 testes).

| Fev–nov/2026 | Retorno total | Pior mês | Maior queda | Meses positivos | Percentil vs R (total / queda) | Veredito |
| --- | --- | --- | --- | --- | --- | --- |
| W1 evidência (aprovadas) | +41,9% | −3,6% | −4,5% | 7 | 0 / 41 | sem evidência |
| W2 multiplicativo (aprovadas) | +168% | −16,7% | −16,7% | 8 | 3 / 0,2 | sem evidência |
| W3 multiplicativo (todas as elegíveis) | +198% | −11,0% | −11,0% | 7 | 6 / 4 | sem evidência |
| T aprovadas, pesos iguais | +146% | −15,3% | −15,3% | 8 | — | referência |
| E elegíveis, pesos iguais | +376% | −0,7% | −0,7% | 9 | — | referência |
| R sorteio do mesmo tamanho (mediana) | +360% |  | −3,4% |  | — | referência |

* **Nenhuma variante foi promissora.** Carteiras sorteadas com o mesmo número de contas (~55–80) foram melhores em retorno e quase sempre em queda.
* **A diversificação sozinha explicou quase tudo.** Com dezenas de contas, até o sorteio teve queda máxima de ~3%. O ganho de estabilidade veio de ter muitos nomes, não de escolhê-los bem.
* **W1 fez o que a peça 1 promete, mas pagou caro.** Contra as mesmas aprovadas com pesos iguais (T), a queda máxima caiu de −15,3% para −4,5% e o pior mês de −15,3% para −3,6%, com retorno muito menor (+42% contra +146%).
* **A atualização multiplicativa não aprendeu nada útil.** W3 ficou bem abaixo das mesmas contas com pesos iguais (+198% contra +376%). Dar mais peso a quem acabou de ganhar concentrou em contas que depois voltaram. É o mesmo sinal das extensões anteriores: quem ganha num mês não tende a ganhar no seguinte.
* **Os retornos absolutos não valem como expectativa:** o universo de sobreviventes infla as referências e favorece contas voláteis, o que pesa contra W1 e contra as aprovadas.

## Fonte

* Proposta do assistente ao fundador em 2026-12-21, registrada como hipótese a pedido do fundador.
* Referências de método: Freund e Schapire (1997), *A decision-theoretic generalization of on-line learning*; Cover (1991), *Universal Portfolios*; estimador de Bayes empírico (James-Stein).

## Páginas relacionadas

* [O Que É Previsível na Cópia de Traders — Hyperliquid](o-que-e-previsivel-hyperliquid.md)
* [Plano da v6 — índice amplo](../plans/2026-12-21-hyperliquid-v6-indice-amplo.md)
* [Séries de Promoção e Rebaixamento de Carteiras — Hyperliquid](series-promocao-rebaixamento-hyperliquid.md)
* [Sorte, Maldição do Vencedor e Ruído na Seleção — Hyperliquid](sorte-ruido-selecao-hyperliquid.md)
* [Sinal Agregado de Contas Consistentes — Hyperliquid](sinal-agregado-hyperliquid.md)
* [Sinal Contrário das Contas Voláteis — Hyperliquid](sinal-contrario-volateis-hyperliquid.md)
* [Rotação Contínua e Filtros Anti-Hedge — Hyperliquid](rotacao-filtros-hyperliquid.md)
* [Gestão de Risco](gestao-risco.md)

# ================================================================================
FILE: pos-cascata-liquidacoes-hyperliquid.md

---

## titulo: "Pós-Cascata de Liquidações e Anti-Copy — Hyperliquid"
tipo: wiki
status: draft
atualizado: 2026-12-22
decisoes: [D-015]
supersede: []

# Pós-Cascata de Liquidações e Anti-Copy — Hyperliquid

Hipótese: em vez de inverter individualmente cada operação de um trader perdedor (o que também perde em taxas e tendências), explorar dois mecanismos públicos da Hyperliquid — excesso extremo de manada alavancada e distorções de preço imediatamente após cascatas de liquidação forçada.

**Hipótese sugerida pelo assistente e registrada a pedido do fundador em 2026-12-22. Não testada, não é estratégia aprovada e não autoriza coleta, bot ou capital.** Continua dentro de D-009 (pesquisa gratuita em papel) e não altera a v5b nem a v6.

## Por que o "anti-copy ingênuo" falha

Inverter 1 para 1 a ordem de um perdedor ("o perdedor entrou *short* em BTC, então o algoritmo entra *long*") **não gera lucro automático**:

* Inverter uma operação exige pagar custos próprios; se a perda do alvo decorrer principalmente de taxas, *slippage* ou gestão de risco, a inversão não garante vantagem. Não foi medida uma taxa de acerto típica neste estudo.
* Em uma tendência, posições do grupo observado podem continuar corretas por períodos prolongados; operar contra elas pode perder.

## A ideia (dois gatilhos mecânicos, não opinião)

Dados do [Gate v5b](../raw/processed/2026-12-21-hyperliquid-gate-v5b-report.md) mostraram que 56% das contas do leaderboard acumulam prejuízo e cerca de 1 em cada 6 elegíveis quebra em 3 meses. Na Hyperliquid, `clearinghouseState` expõe em tempo real a alavancagem e o preço de liquidação (`liquidationPx`) de contas públicas.

Em vez de operar o tempo todo, o algoritmo ficaria em caixa na maior parte do tempo e agiria apenas em dois cenários:

1. **Excesso extremo de manada (*crowding*):** dezenas ou centenas de contas historicamente voláteis/perdedoras amontoadas no mesmo lado, com alavancagem elevada e *funding* caro contra elas — cenário em que qualquer movimento contrário gera efeito dominó. Complementa [Sinal Contrário das Contas Voláteis](sinal-contrario-volateis-hyperliquid.md).
2. **Pós-cascata de liquidação:** mapear concentrações de `liquidationPx` e observar eventos de fechamento forçado. A hipótese é que parte dos deslocamentos possa ser temporária e seguida de reversão; notícias, condições do book e execução podem produzir outros resultados.

## Por que pode funcionar melhor que copiar vencedores

* **Física de margem em vez de previsão de habilidade:** liquidação forçada é obrigação mecânica do protocolo, não opinião de mercado ([O Que É Previsível](o-que-e-previsivel-hyperliquid.md)).
* **Preço de entrada favorável:** em vez de comprar depois de uma fila de seguidores (como na cópia tradicional), entra-se fornecendo liquidez contra quem foi forçado a encerrar no pior preço.
* **Base estatística maior:** há muito mais contas alavancadas quebrando do que traders de elite persistentes.

## Por que pode falhar

* **"Pegar faca caindo":** se a cascata coincidir com evento fundamental real (hack, notícia macro ou colapso do ativo), o preço continua andando contra a reversão até atingir o stop.
* **Concorrência já existente:** dados de posicionamento e liquidação da Hyperliquid são públicos; outros bots *mean-reversion* e o próprio HLP já competem pelo repique.
* **Retorno irregular:** em semanas calmas de mercado lateral quase não há cascatas relevantes (rendimento perto de zero); o ganho potencial concentra-se em episódios de estresse.

## Como testar (não autorizado; só após a v6 estabilizar)

1. **Sonda offline / observação passiva:** congelar uma amostra de contas alavancadas/perdedoras a partir do cache já coletado (`portfolio-perp-pit.json.gz`), acompanhar `clearinghouseState` + `allMids` + `funding` sem operar, e medir se episódios de *crowding* extremo e quedas acompanhadas de desaparecimento em bloco de posições próximas ao `liquidationPx` preveem reversão líquida após taxas e *slippage*.
2. **Comparação obrigatória:** vencer um gatilho simples baseado apenas em queda brusca de preço (para provar que o mapa de carteiras/liquidações agrega valor além do preço puro).
3. **Orçamento de IP:** qualquer coleta nova exige autorização explícita e respeito ao teto de peso compartilhado com a v5b e a v6 na OCI.

## Resultado da etapa A (2026-12-22): PARAR

O teste *kill-fast* do [plano do Bloco 2](../plans/2026-12-22-hyperliquid-bloco2-pos-cascata.md) rodou offline com velas de 1 h e *funding* de 10 perps (~6 meses, 121 consultas locais). Reverter choques de 1 h ≥ 3σ não pagou os custos: em 24 h, −49 bps por evento líquido no gatilho só de preço (529 eventos) e −92 bps quando filtrado por *funding* extremo (137 eventos). O filtro de manada pública não melhorou nada. Pela regra pré-registrada, a observação ao vivo do mapa de carteiras não é aberta.

Diagnóstico, só descritivo e escolhido depois de ver os dados: comprar depois de queda brusca ficou em +83 bps em 24 h (IC incluindo zero, um dia explicando 53% do ganho), enquanto vender depois de alta brusca perdeu −159 bps. Ou seja, *short squeeze* tende a continuar. Ver o [relatório](../raw/processed/2026-12-22-hyperliquid-bloco2-stage-a-report.md).

**Encerrado em 2026-12-22 por [D-015](../DECISIONS.md):** o Bloco 2 não abre a etapa B; novas frentes de pesquisa ficam pausadas.

## Fonte

* Discussão de ideias fora da caixa entre o fundador e o assistente em 2026-12-22, registrada como hipótese a pedido do fundador.

## Páginas relacionadas

* [Sinal Contrário das Contas Voláteis — Hyperliquid](sinal-contrario-volateis-hyperliquid.md)
* [O Que É Previsível na Cópia de Traders — Hyperliquid](o-que-e-previsivel-hyperliquid.md)
* [Confluência de Alta Convicção e Especialista por Ativo — Hyperliquid](confluencia-especialista-ativo-hyperliquid.md)
* [Motor Consolidado Multi-Bloco e Empilhamento de Yield — Hyperliquid](motor-consolidado-multibloco-hyperliquid.md)
* [Gestão de Risco](gestao-risco.md)

# ================================================================================
FILE: rotacao-filtros-hyperliquid.md

---

## titulo: "Rotação Contínua e Filtros Anti-Hedge — Hyperliquid"
tipo: wiki
status: draft
atualizado: 2026-12-22
decisoes: []
supersede: []

# Rotação Contínua e Filtros Anti-Hedge — Hyperliquid

Princípios de seleção e risco, separação `perpAllTime` vs *spot*, bloqueio de sinais opostos na v5b e histórico dos shadows Hyperliquid.

**Hub:** conecta seleção, validação e risco. **Consulta somente leitura em 2026-12-22 às 14:59 UTC:** v4 inativa, v5b ativa; o serviço `maelstrom-shadow-v6.service` não foi encontrado. O [plano da v6](../plans/2026-12-21-hyperliquid-v6-indice-amplo.md) registra triagem autorizada e iniciada, cujo andamento não foi verificado nessa consulta. D-007/D-009 permanecem seladas.

## Por que o produto é o motor de rotação (e não 10 carteiras fixas)

Carteiras individuais têm prazo de validade: traders sacam capital, trocam de subconta, mudam de estilo (viram HFT ou martingale) ou perdem o *edge* em novos regimes. Uma lista fixa de 10 endereços é temporária; um **motor estilo índice / multi-gestor** é perene se combinar regras frias de entrada, pausa e substituição:

* **Expulsão automática (*circuit breaker* por carteira):** pausar ou remover carteiras que ficarem inativas por X dias, estourarem fills/dia (HFT), começarem a adicionar em prejuízo (martingale) ou atingirem drawdown/stops seguidos acima do limite individual.
* **Rebalanceamento periódico (ex.: quinzenal/mensal):** re-executar o funil por consistência real nos fills (ciclos fechados, *profit factor*, estabilidade por janela), evitando rotação semanal excessiva que "compra topo e vende fundo" de traders.

## Filtros anti-hedge (aprendizado ao vivo da v4)

Nos dois primeiros dias do *forward shadow* v4 na OCI, a consulta ao vivo de `clearinghouseState` diferenciou dois casos práticos no grupo Controle:

* **Carteira *Long/Short* (Controle #4, `0x03ed2f4e…`):** abriu `SHORT UNI` enquanto mantinha +US$ 95,7 mil em longs (ETH/DeFi) contra −US$ 74,1 mil em shorts (BTC/UNI). O short em `UNI` era apenas **2,3% do livro bruto** — copiar uma perna isolada de um *pair trade* expõe o seguidor a risco direcional sem proteção.
* **Carteira direcional pura (Controle #8, `0xaf9eb4f8…`):** abriu `LONG HYPE` como única posição aberta (~2,2x efetivo), perfil limpo para copy.
* **Scalp curto (Controle #2, `0x9302d357…`):** trade de ~5,5 min em `HYPE` (+0,18% bruto) teve **metade do lucro consumida pela taxa taker** (9 bps round-trip), reforçando a exigência de *hold* longo.

**Implementação realizada na v5 / v5b (sem mexer na v4):**

1. **Na seleção (origem):** teto de posições simultâneas reduzido de `≤ 10` para **`≤ 3` posições abertas**, mínimo de ciclos fechados em 30d elevado de `3` para **`5`**, exclusão de contas com *long* e *short* abertos simultaneamente (`long_short_now`) e exclusão de contas com mais de **`10%`** do tempo posicionado em 30d mantendo pernas opostas abertas (`opposite_overlap`).
2. **Em tempo real (guarda de abertura):** consulta de `clearinghouseState` (peso 2 na API) antes de reservar entrada, registrando snapshot auditável (`kind: "guard"`) e pulando sinais quando houver `> 3` posições, *long/short* simultâneo ou perna menor que **`12%`** (`MIN_LEG_FRACTION = 0.12`) do livro bruto do trader.

## Netting, diversificação e capacidade

* **Sinais opostos:** na v5b, `try_reserve` rejeita a nova posição contrária (`netting_opposite`); não reduz a posição já aberta. Na v6, a compensação das carteiras-alvo por ativo é uma regra distinta proposta no plano.
* **Alocação por fatias (ex.: 20% por trade, máx. 4 simultâneos):** pode reduzir concentração, mas volatilidade, drawdown, Sharpe e expectativa dependem de correlação, custos e tamanho das exposições; não há garantia de melhora.
* **Teto de capacidade (*crowding*):** em TVL alto, entradas simultâneas em altcoins menores geram *slippage* próprio no `l2Book`, exigindo teto de TVL ou fatiamento de ordem.

## Atenção à latência de ponta a ponta

Na observação de 2026-12-21, três sinais do Controle v5b levaram aproximadamente **28,9 s, 29,0 s e 41,6 s** entre o fill do alvo e a detecção. Os atrasos simulados de **3 s/5 s são adicionais após a detecção**, não o atraso total. O polling sequencial, o intervalo configurado de 45 s e o orçamento de chamadas ajudam a explicar a ordem de grandeza, mas a contribuição de cada componente não foi medida.

Antes de interpretar rentabilidade copiável ou propor uma nova versão, manter este risco visível e avaliar distribuição da latência total, sinais perdidos, preços executáveis após detecção e custos. As três observações não caracterizam a distribuição completa. Preservar a v5b e seus dados ao comparar eventuais mudanças; corrigir erro de medição identificado não implica alterar silenciosamente o experimento.

Fonte: consulta somente leitura aos eventos do shadow v5b na OCI em 2026-12-21 e implementação `forward_shadow.py`; valores observados não representam ordens reais.

## Proposta em avaliação: v6 de latência e aposentadoria da v4 (2026-12-21)

**Registro histórico de recomendação de IA, não decisão do fundador.** Em 2026-12-22 D-011 aposentou a v4 e o fundador adotou uma v6 de índice amplo diferente desta proposta de latência; ver [plano da v6](../plans/2026-12-21-hyperliquid-v6-indice-amplo.md). A fotografia e a recomendação abaixo preservam o que era conhecido em 2026-12-21.

**Divergência exposta.** A primeira resposta recomendou esperar antes de abrir uma v6. O fundador questionou: se o gargalo é de engenharia e pode ser corrigido, por que não corrigir? A recomendação foi revista: esperar vale para **nova seleção de traders** (cada reseleção sobre as mesmas 1.970 contas aumenta o risco de ajuste ao acaso), mas **não** para uma v6 que preserve a watchlist v5b e só encurte a detecção.

**Fotografia observada em 2026-12-21 (leitura somente leitura na OCI, 15:29–15:35 UTC):**

* Ambos os serviços ativos, 0 reinícios. v4: 11 sinais, 16 entradas, 8 saídas (−US$ 0,41); 46 erros HTTP 502/504, o último em 2026-12-19, sem avaliação de sinais perdidos. v5b: 5 sinais, 18 entradas, 0 saídas.
* **Nenhuma entrada do Principal** em nenhuma das duas (a v4 teve um sinal de fechamento do Principal, de posição que o livro não tinha). Sem entradas do Principal não há comparação com o Controle.
* Posições abertas do Controle, marcadas a mercado no último `mark` (não realizado, sem taxa de saída nem funding): v5b TAO long `0x54eef5fa…` −1,75%, ENA long `0xb7658d7c…` −0,86%, BTC short `0x2fd0115e…` +0,14%; v4 UNI short `0x03ed2f4e…` +3,53% (perna isolada de um *pair trade*, ver acima) e HYPE long `0xaf9eb4f8…` −0,72%.
* Latência de detecção (amostras, não distribuição): v5b 24,1–42,8 s em 5 sinais (mediana 29,0 s); v4 0,4–24,8 s nos 6 últimos sinais (mediana ~20,7 s). O polling de estado a cada 45 s da v5b é compatível com a ordem de grandeza, mas a contribuição de cada componente continua não medida.

**O que essa antiga proposta de v6 seria.** Mesma watchlist congelada da v5b (`SHA-256 847387df…`), sem reselecionar, com detecção mais rápida para isolar latência. Na estimativa de 2026-12-21, 20 traders a 10 s custariam cerca de 240 de peso/min só em estado, além de fills, contra ~804/min da v4 naquela época; a v4 foi depois aposentada. A v6 atualmente planejada é diferente, conforme o aviso acima.

**Aposentar a v4 (proposta).** Libera orçamento de IP e o Principal dela nunca abriu posição (6 de 10 traders eram lucro de spot, ver acima). Contra: é o experimento planejado para 14–30 dias (iniciado em 2026-12-19; 14 dias fecham em 2027-01-02) e hoje é a única amostra com saídas fechadas, só do Controle. Se parar, fazer antes o backup dos logs do guia de deploy, preservar os dados e registrar data e motivo.

**Antes de escolher o intervalo da v6:** medir de onde vêm os 24–43 s (intervalo de polling, consultas sequenciais, latência da API) e quantos sinais não foram vistos, reconciliando com os fills reais dos traders.

## Expectativa e avaliação da v5b (registradas em 2026-12-21, antes de qualquer resultado do Principal)

Registradas a pedido do fundador depois do [Gate v5b](../raw/processed/2026-12-21-hyperliquid-gate-v5b-report.md). São critérios sugeridos pela IA e aceitos para registro, não uma decisão selada; não alteram a v5b, que segue rodando como está.

**Expectativa prévia: Principal − Controle ≈ 0.** No momento do registro, o Principal passava por duas camadas adicionais: pré-filtro de PnL acumulado e consistência com ranking. O Gate não encontrou vantagem confiável da consistência. O teste posterior da camada de PnL foi favorável na primeira amostra, mas INCONCLUSIVO na amostra “como era na data”; ver [relatório](../raw/processed/2026-12-21-hyperliquid-gate-v5b-report.md). Uma diferença observada não prova habilidade e exige análise de concentração e incerteza.

**Datas.** Leitura intermediária em **2027-01-04** (14 dias), só descritiva, sem veredito, salvo falha operacional. Avaliação em **2027-01-20** (cerca de 30 dias de execução).

**Na avaliação:**

* **INCONCLUSIVO** se o Principal tiver menos de 30 trades fechados ou menos de 3 traders com trades fechados. Nesse caso decidir se estende o prazo, sem mudar a watchlist.
* **Desfavorável** se o Principal tiver líquido ≤ 0 no cenário base. Nesse caso não investir mais engenharia (v6, reseleção) na linha "copiar indivíduos" sem nova evidência.
* **Compatível com edge, não prova**, se ao mesmo tempo: líquido positivo nos cenários base e pessimista; Principal acima do Controle em pelo menos 2 dos 3 formatos de livro; nenhum trader acima de ~40% do resultado; e os próprios traders ainda lucrando nas contas deles no período (para separar perda de edge de custo de execução).
* Em qualquer caso, registrar sinais perdidos e latência mediana.

**Reteste fora da amostra.** Os meses de dez/2026 a fev/2027 ainda não aconteceram. Variações do filtro só devem ser testadas se forem fixadas antes, e aplicadas a esses meses em março de 2027, junto com a regra atual.

**Fotografia da v5b em 2026-12-22 às 14:59 UTC:** o `state.json` registrava zero posições e zero PnL realizado nos livros do Principal; no Controle, TAO long, ENA long e BTC short seguiam abertos em livros paralelos, com zero PnL realizado. Os eventos lidos não registravam saídas ou erros; três sinais do Controle foram rejeitados pela guarda em cada livro. O PnL das posições abertas e sinais perdidos não foram calculados nesta consulta. São observações simuladas, não resultado líquido de carteira nem evidência de vantagem.

**Lacunas:** avaliar distribuição da latência, reconciliação de sinais perdidos, PnL aberto e realizado com custos e comparação Principal × Controle. Os 46 erros 502/504 da v4 registrados em 19/12 ainda não foram reconciliados com sinais faltantes. D-013 determina decidir na ocasião se uma avaliação de 30 dias for inconclusiva, sem classificar automaticamente como falha ou autorizar extensão.

Estimativa de IA sem base estatística: a chance de edge real após custos, antes estimada em cerca de 1 em 5, ficou **menor** depois do Gate v5b; não há número novo que se sustente.

Fonte: consultas somente leitura aos eventos e `state.json` dos shadows v4 e v5b na OCI em 2026-12-21, leitura desta página e a conversa com o fundador. Valores observados não representam ordens reais.

## Diagnóstico `allTime` vs `perpAllTime` e evolução v4 → v5 → v5b

1. **Consulta inicial `allTime` (spot + perps misturados):** os 10 traders do Principal da v4 apresentavam 160 meses positivos contra 94 negativos (~63%), mediana mensal bruta de +5,97% a.m., mas alta correlação e 9/10 concentrados em `HYPE`.
2. **Por que a v4 enganava e por que a 1ª tentativa da v5 parou ([relatório v5](../raw/processed/2026-12-20-hyperliquid-shadow-select-report-v5.md)):**
* Ao trocar `allTime` exclusivamente por **`perpAllTime`** (histórico puro de perpétuos na API `portfolio`, descartando meses parciais e meses com saldo perp médio < US$ 10 mil) e exigir ≥ 12 meses completos, ≥ 60% de meses positivos, mediana > 0 e melhor mês ≤ 50% do PnL de 12m, **6 dos 10 traders do Principal da v4 reprovaram em consistência pura de perps** (o lucro aparente do leaderboard vinha de valorização *spot* de `HYPE` ou de um único mês de sorte), **1 reprovou nos três filtros anti-hedge** (`#8`) e **1 saiu do teto de US$ 5 mi** por saldo *spot* (`#1`). Apenas 2 da v4 (`0x2a21cc…` e `0x5db22b…`) sobreviveram.
* Com `MAX_PORTFOLIO_CANDIDATES = 400` (apenas 20,3% das 1.971 contas do pré-filtro), saíram **5** aprovados (< mínimo pré-registrado de 6), levando à **parada honesta** sem relaxar nenhum filtro.


3. **Por que a v5b fechou `10 × 10` e subiu em paralelo na OCI ([relatório v5b](../raw/processed/2026-12-20-hyperliquid-shadow-select-report-v5b.md)):**
* Com autorização explícita do fundador para ampliar **apenas o alcance de busca** (`MAX_PORTFOLIO_CANDIDATES` de 400 → 2.000, cobrindo 100% das `1.970` contas elegíveis sem relaxar nenhum limiar de qualidade), 93 contas passaram em consistência perp (4,72%) e **10 Principal + 10 Controle pareados 1-para-1 em `[0,5×, 2,0×]` de `accountValue`** foram congelados em [watchlist v5b](../plans/2026-12-20-hyperliquid-shadow-watchlist-v5b.json) (`SHA-256 847387df…`, 2.455 chamadas, 0 HTTP 429).
* **Ganhos estruturais medidos na v5b vs v4:** mediana `accountValue` Principal × Controle caiu de `14,1×` (US$ 1,33 mi × US$ 94 mil) para **`1,25×`** (US$ 196,9 mil × US$ 157,2 mil); concentração em `HYPE` caiu de **90% para 50%**; correlação mensal média par-a-par ficou em **`+0,096`**; overlap *long/short* é **`0,0%` em 9/10** do Principal; e ciclos fechados em 30d subiram de **61 para 159** (~2,6× mais sinais).
* **Isolamento e orçamento de IP na OCI em 2026-12-21:** a v5b foi implantada em `~/maelstrom-v5` com 12 livros, em paralelo à v4. Naquela fotografia, a v4 consumia ~804 de peso/min; a v5b usava polling primário de 45 s e teto efetivo de 220. A v4 foi posteriormente aposentada por D-011; esses valores não são o orçamento atual medido.



## Backlog para eventual `v6` (somente após observar 7–14 dias de dados reais da `v5b`)

Três melhorias estruturais identificadas ao revisar a `v5b`, mantidas em espera deliberada:

1. **Piso de margem por ciclo (`perp_pnl / perp_volume`) acima da fricção *taker*:** contas muito constantes mas de giro alto (ex.: `#2` da `v5b` em `kPEPE`, com 58 ciclos/mês e mediana `+2,54%/m`) podem operar como *maker* com margem média por trade estreita demais para absorver `9 bps` *taker* + *spread* do seguidor. Exigir um piso mínimo de `perp_pnl / perp_volume` (ex.: ≥ 25–30 bps por lado) cortaria perfis sensíveis à taxa *taker*.
2. **Acompanhamento de realizações parciais relevantes:** hoje o simulador entra na transição `0 → != 0` e só encerra quando o alvo zera `100%` (`!= 0 → 0`). Se o alvo realizar 70% do ganho no topo e devolver o restante até o ponto de entrada, o seguidor atual perde a realização principal.
3. **Separar saldo perp puro já no `stage1`:** o `accountValue` do arquivo público do leaderboard soma *spot + perps*, o que excluiu contas cujo saldo perp é elegível (< US$ 5 mi), mas cujo patrimônio *spot* ultrapassa o teto de US$ 5 mi (caso do `#1` da v4, com ~US$ 961 mil em perps e ~US$ 4,42 mi em *spot*).

**Por que NÃO subir uma `v5c` antes dos dados da `v5b`:**

* **Orçamento de IP na OCI (`1.200/min`):** `v4` (~804/min) + `v5b` (~100/min em regime, teto 220/min) já ocupam ~75%–85% da margem segura do IP; uma 3ª instância simultânea na mesma VM elevaria o risco de `HTTP 429` sobre a `v4`.
* **Avaliação *offline* gratuita nos logs da `v5b`:** os próprios `.jsonl` da `v5b` permitirão medir por carteira o impacto real de giro alto (*maker → taker*) sem chutar parâmetros no escuro.
* **Disciplina contra *data snooping*:** empilhar variantes antes de observar trades reais fora da amostra aumenta o risco de escolher ruído por acaso.

## Fonte

* Observações operacionais do *forward shadow* v4 na OCI e consultas públicas em 2026-12-19/20: [síntese da conversa](../raw/processed/2026-12-20-conversa-hyperliquid-vault-defi-rotacao.md).
* Implementação, parada honesta da v5, congelamento da v5b e deploy paralelo: [relatório v5](../raw/processed/2026-12-20-hyperliquid-shadow-select-report-v5.md), [relatório v5b](../raw/processed/2026-12-20-hyperliquid-shadow-select-report-v5b.md) e [watchlist v5b](../plans/2026-12-20-hyperliquid-shadow-watchlist-v5b.json).
* Contexto da v4 congelada: [relatório v4](../raw/processed/2026-12-18-hyperliquid-shadow-select-report-v4.md) e [guia de deploy OCI](../plans/2026-12-18-hyperliquid-shadow-oci-deploy.md).

## Páginas relacionadas

* [Sorte, Maldição do Vencedor e Ruído na Seleção — Hyperliquid](sorte-ruido-selecao-hyperliquid.md)
* [Seleção de Carteiras e Anti-Farming](selecao-carteiras-anti-farming.md)
* [Validação em Shadow Mode](validacao-shadow-mode.md)
* [Gestão de Risco](gestao-risco.md)
* [Monetização e Oportunidades — Hyperliquid](monetizacao-hyperliquid.md)
* [Execução e Liquidez](execucao-liquidez.md)
* [Triagem Spot — Compradores de Projetos Novos na Hyperliquid](triagem-spot-hyperliquid.md)

```



```python?code_reference&code_event_index=4
import zipfile

with zipfile.ZipFile("wiki.zip", "r") as z:
    batch3 = [
        "series-promocao-rebaixamento-hyperliquid.md",
        "sinal-agregado-hyperliquid.md",
        "sinal-contrario-volateis-hyperliquid.md",
        "sorte-ruido-selecao-hyperliquid.md",
        "triagem-spot-hyperliquid.md",
        "troca-carteiras-hyperliquid.md",
        "vaults-especialistas-mercados-previsao.md",
        "vaults-referencia-hyperliquid.md",
    ]
    for fn in batch3:
        print("=" * 80)
        print("FILE:", fn)
        print("=" * 80)
        print(z.read(fn).decode("utf-8"))


```

```text
================================================================================
FILE: series-promocao-rebaixamento-hyperliquid.md
================================================================================
---
titulo: "Séries de Promoção e Rebaixamento de Carteiras — Hyperliquid"
tipo: wiki
status: draft
atualizado: 2026-12-22
decisoes: []
supersede: []
---

# Séries de Promoção e Rebaixamento de Carteiras — Hyperliquid

Hipótese: em vez de tentar adivinhar os melhores traders, organizar as carteiras em séries (titulares, reservas, observação e desativadas), com regras fixas de promoção e rebaixamento, para errar menos e perder menos.

**Ideia do fundador, refinada pelo assistente e registrada a pedido do fundador em 2026-12-21. Tudo nesta página é hipótese, não estratégia aprovada.** Continua dentro de D-009 (triagem gratuita, sem capital, ordens ou bot) e não altera a v5b.

## A ideia do fundador
- **Série A:** titulares que a carteira copia.
- **Série B:** reservas, prontas para subir.
- **Série C:** observação.
- **Série D:** desativadas.

Carteiras sobem e descem conforme o desempenho, e com o tempo o algoritmo erraria menos e o rendimento ficaria mais consistente.

## O que o fundador propôs sobre consistência
A consistência deveria dar pontos. O [Gate v5b](../raw/processed/2026-12-21-hyperliquid-gate-v5b-report.md) mostra uma nuance: a consistência **não previu retorno maior**, mas os aprovados tiveram com mais frequência meses positivos (60–68% contra 49–61%). A hipótese refinada é que a consistência sirva para **medir risco**, não para prever lucro: ela decide quem entra e quanto peso cada um recebe, e não quem vai ganhar mais.

## Refinamentos propostos pelo assistente
1. **Consistência como medida de risco.** Trader mais volátil recebe menos peso; nenhum passa de uma fatia fixa.
2. **Rebaixamento por perda, não por ranking.** O titular só cai se perder muito, no mês ou desde que entrou, ou se deixar de passar no filtro. A hipótese é limitar exposição ao gestor; pode também retirar uma conta antes da recuperação, como observado na simulação abaixo.
3. **Permanência em vez de rodízio.** Trocar todo mês pelo ranking corre atrás de ruído ([H3 e H5](sorte-ruido-selecao-hyperliquid.md)) e aumenta custo. O titular fica enquanto não disparar uma regra.
4. **Quarentena.** Quem é rebaixado fica fora por alguns meses, para não voltar logo depois de um mês de sorte.
5. **Freio da carteira.** Num mês em que a carteira inteira perde muito, como agosto/2026, a exposição do mês seguinte cai à metade.
6. **Diversificação real (ainda não simulada).** Evitar titulares que sempre ganham e perdem juntos, medindo a correlação mensal entre eles.
7. **Como o algoritmo "melhora com o tempo": campeão e desafiante.** A regra em uso (campeã) só é trocada por uma desafiante que vença num período que **nenhuma das duas** viu antes. Sem isso, "melhorar" vira ajuste ao passado. As regras atuais e as variantes abaixo, congeladas, são avaliadas em março de 2027 nos meses de dez/2026 a fev/2027.

O que as regras não prometem: consistência maior tende a custar retorno. Regras de risco reduzem perdas, mas não criam lucro se os traders não tiverem edge.

## Regras fixadas para a simulação (registradas antes de rodar)
Simulação sem consultas novas, com as 1.970 contas do Gate v5b.
- **Decisão no fim de cada mês** de jan a out/2026, só com dados até ali. O resultado é medido no mês seguinte (fev a nov/2026).
- **Retorno copiado de uma conta no mês:** variação do PnL perp no mês dividida pelo saldo médio do mês da decisão (`forward_change`). A perda fica limitada a −100% do capital alocado; conta sem saldo no mês da decisão rende 0.
- **Pontos para subir:** `consistency_score` da v5b, entre as contas que passam na regra de consistência no mês.

**Variantes:**
- **V0 — reseleção total:** todo mês, os 10 de maior escore, com pesos iguais. É a v5b refeita todo mês.
- **V1 — séries com permanência:** começa com os 10 de maior escore. O titular é rebaixado para a Série D se perder ≥ 20% no mês, se acumular ≤ −30% desde que entrou, ou se deixar de passar na consistência. A vaga vai para a conta de maior escore fora da Série D. A quarentena na Série D dura 3 meses. Pesos iguais.
- **V2 — V1 com peso por risco:** peso proporcional a 1/desvio dos últimos 12 retornos mensais válidos, com teto de 20% por trader.
- **V3 — V2 com freio:** se a carteira perder ≥ 15% num mês, o mês seguinte usa 50% de exposição (o resto fica parado). A exposição volta a 100% depois de um mês não negativo.

**Referências:**
- **R:** 10 contas sorteadas entre as elegíveis (aprovadas e reprovadas), a cada mês, com pesos iguais; 2.000 sorteios, semente `20261221`.
- **T:** todas as aprovadas do mês, com pesos iguais.

**Medidas de fev a nov/2026:** retorno total composto, retorno médio mensal, pior mês, maior queda acumulada (*drawdown*) e meses positivos.

**Critério:**
- Uma variante é **promissora** se ficar no percentil ≥ 98,75 dos sorteios R em retorno total ou em menor *drawdown* (0,05 dividido por 4 variantes) e não ficar abaixo da mediana de R na outra medida.
- Caso contrário, **sem evidência**.

**Limitações declaradas:**
- Sem atraso de cópia, taxas, slippage nem funding.
- Supõe copiar o retorno mensal da conta na mesma proporção.
- São 10 meses, já vistos de forma agregada nos testes anteriores, num universo de sobreviventes.

O resultado é um indício, não prova; o teste limpo é o de março de 2027.

## Resultado da simulação (2026-12-21)
**Emenda feita depois de ver o resultado.** A primeira execução, com as regras acima, deu retornos de milhões por cento. São contas com saldo perp praticamente zero no mês da decisão que operam no mês seguinte; a divisão pelo saldo explode. Isso não estava previsto nas regras. Correção mínima, aplicada igualmente a todas as variantes e referências: só é copiável no mês a conta com saldo perp médio ≥ US$ 10 mil no mês da decisão, o mesmo piso da v5b. Por ser posterior ao primeiro resultado, a emenda enfraquece o valor do teste.

| Fev–nov/2026 | Retorno total | Pior mês | Maior queda | Meses positivos | Percentil vs R (total / queda) | Veredito |
|---|---|---|---|---|---|---|
| V0 reseleção total | +127% | −10,9% | −17,0% | 7 | 29 / 63 | sem evidência |
| V1 séries | +13,5% | −29,9% | −33,6% | 4 | 6 / 21 | sem evidência |
| V2 séries + peso por risco | +20,5% | −18,8% | −18,8% | 7 | 7,5 / 58,5 | sem evidência |
| V3 séries + risco + freio | igual a V2 | | | | | sem evidência |
| T todas as aprovadas | +146% | −15,3% | −15,3% | 8 | — | referência |
| R 10 sorteadas (mediana) | +249% | | −21,6% | | — | referência |

- **Nenhuma variante foi promissora.** As regras de séries foram **piores** que a reseleção simples: o rebaixamento por perda tirou 34 titulares, em geral logo antes da recuperação (V1 perdeu 29,9% em agosto e ganhou 55,1% em setembro já com outra formação).
- **O peso por risco ajudou no que prometia:** V2 teve pior mês de −18,8% contra −29,9% da V1, com o mesmo rebaixamento. Mas não ficou melhor que contas sorteadas.
- **O freio nunca disparou:** a única queda ≥ 15% da V2 foi no último mês.
- **Os retornos absolutos não valem como expectativa.** O universo foi montado com o lucro de dezembro, então quem quebrou nesses meses não está nele; a mediana de +249% das contas sorteadas mostra o tamanho desse viés.
- **O viés de sobrevivência favorece contas voláteis:** as voláteis que quebraram sumiram e as que sobreviveram aparecem com ganhos enormes. Isso pesa contra qualquer seleção por consistência neste teste. A comparação justa entre consistentes e voláteis só vem com dados que ninguém escolheu depois, ou seja, os meses futuros.

## Fonte
- Ideia do fundador e refinamentos do assistente na conversa de 2026-12-21, registrados como hipótese a pedido do fundador.
- Dados e regra de consistência do [Gate v5b](../plans/2026-12-21-hyperliquid-gate-v5b.md).

## Páginas relacionadas
- [Motor de Pesos do Índice de Traders — Hyperliquid](motor-pesos-hyperliquid.md)
- [Sorte, Maldição do Vencedor e Ruído na Seleção — Hyperliquid](sorte-ruido-selecao-hyperliquid.md)
- [Rotação Contínua e Filtros Anti-Hedge — Hyperliquid](rotacao-filtros-hyperliquid.md)
- [Gestão de Risco](gestao-risco.md)
- [Seleção de Carteiras e Anti-Farming](selecao-carteiras-anti-farming.md)
- [Sinal Agregado de Contas Consistentes — Hyperliquid](sinal-agregado-hyperliquid.md)

================================================================================
FILE: sinal-agregado-hyperliquid.md
================================================================================
---
titulo: "Sinal Agregado de Contas Consistentes — Hyperliquid"
tipo: wiki
status: draft
atualizado: 2026-12-21
decisoes: []
supersede: []
---

# Sinal Agregado de Contas Consistentes — Hyperliquid

Hipótese: o sinal útil pode estar no posicionamento conjunto de muitas contas consistentes, e não na escolha dos 10 melhores traders.

**Hipótese sugerida pela IA e registrada a pedido do fundador em 2026-12-21. Não testada, não é estratégia aprovada e não altera nada do que está rodando.** Continua dentro de D-009 (triagem gratuita, sem capital, ordens ou bot).

## A ideia
Em vez de copiar cada operação de 10 traders, olhar dezenas de contas aprovadas (as 93 da v5b, ou mais) e medir a exposição líquida delas por ativo: quantas estão compradas ou vendidas em BTC, ETH, HYPE etc., e quanto mudou. O sinal seria "muitas contas consistentes entraram juntas na mesma direção".

## Por que pode funcionar melhor que escolher indivíduos
- O [Gate v5b](../raw/processed/2026-12-21-hyperliquid-gate-v5b-report.md) não achou poder preditivo no ranking individual, e o erro do escore é grande (ver [H5](sorte-ruido-selecao-hyperliquid.md)). Somar muitas contas reduz o peso do ruído de cada uma.
- Uma posição isolada pode ser hedge de algo fora da Hyperliquid (o problema dos [filtros anti-hedge](rotacao-filtros-hyperliquid.md)); o consenso de muitas contas independentes tem menos chance de ser isso.
- Dá para escolher a hora de agir, em vez de herdar a latência de copiar cada entrada.

## Por que pode falhar
- **Consenso pode ser só *momentum* ou exposição ao mercado:** se todas estão compradas porque o mercado subiu, o sinal não traz nada além de seguir tendência.
- **Contas consistentes podem não ser independentes:** se reagem às mesmas notícias, o "consenso" é uma opinião contada várias vezes.
- **Pode já estar disputado:** painéis públicos de posicionamento de grandes contas da Hyperliquid existem, e o ganho, se houver, tende a ser arbitrado.
- **Selecionar quais contas entram no agregado** traz de volta o problema de [seleção](selecao-carteiras-anti-farming.md): se o filtro não prevê nada, o agregado de aprovados pode não diferir do agregado de quaisquer contas.

## Como testaria (não autorizado)
- O histórico de `portfolio` só tem PnL e saldo, não posições: não dá para reconstruir o consenso passado com os dados já coletados. Os fills históricos são limitados aos 10 mil mais recentes por conta.
- Teste viável: registrar daqui para frente a posição de um conjunto fixo de contas, em intervalos fixos, e medir se a exposição líquida agregada prevê o retorno do ativo nas horas ou dias seguintes, contra um agregado de contas não selecionadas e contra o simples *momentum* do preço.
- Exige nova coleta contínua e, portanto, autorização explícita, além de cuidado com o orçamento de IP dos *shadows* na OCI.

## Fonte
- Proposta do assistente ao fundador em 2026-12-21, após o Gate v5b, registrada como hipótese a pedido do fundador.

## Páginas relacionadas
- [Sorte, Maldição do Vencedor e Ruído na Seleção — Hyperliquid](sorte-ruido-selecao-hyperliquid.md)
- [Rotação Contínua e Filtros Anti-Hedge — Hyperliquid](rotacao-filtros-hyperliquid.md)
- [Seleção de Carteiras e Anti-Farming](selecao-carteiras-anti-farming.md)
- [Validação em Shadow Mode](validacao-shadow-mode.md)
- [Sinal Contrário das Contas Voláteis — Hyperliquid](sinal-contrario-volateis-hyperliquid.md)
- [AFLC — Sinal Candidato de Acumulação](sinal-aflc.md) — outra hipótese de sinal por fluxo observado, em Solana

================================================================================
FILE: sinal-contrario-volateis-hyperliquid.md
================================================================================
---
titulo: "Sinal Contrário das Contas Voláteis — Hyperliquid"
tipo: wiki
status: draft
atualizado: 2026-12-22
decisoes: [D-015]
supersede: []
---

# Sinal Contrário das Contas Voláteis — Hyperliquid

Hipótese: quando muitas contas voláteis e alavancadas se amontoam na mesma direção, o movimento tende a estar esticado, e apostar contra esse amontoado pode render.

**Hipótese sugerida pelo assistente e registrada a pedido do fundador em 2026-12-21. Não testada e não é estratégia aprovada.** Continua dentro de D-009 (triagem gratuita, sem capital, ordens ou bot) e não altera nada do que está rodando.

## A ideia
- **Quem é observado:** as contas que **falham** na consistência por serem voláteis: muitas oscilações mensais grandes, alavancagem alta, um ou dois meses explicando o lucro.
- **O que se mede:** a exposição líquida conjunta delas por ativo. Quantas estão compradas ou vendidas, com quanto, e quanto isso mudou.
- **O sinal:** um amontoado extremo numa direção sugere a direção oposta, ou pelo menos reduzir exposição a ela.

É o espelho do [sinal agregado de contas consistentes](sinal-agregado-hyperliquid.md): lá se segue quem é estável; aqui se usa quem é instável como termômetro de excesso.

## Por que pode funcionar
- **Alavancagem cria liquidações em cadeia.** Quando muitas contas alavancadas estão do mesmo lado, uma virada força vendas ou compras forçadas e acelera o movimento contra elas.
- **Agosto/2026 mostrou que grupos inteiros perdem juntos** quando o mercado vai contra a inclinação comum: os aprovados no corte de julho estavam inclinados para venda, e o BTC subiu 25% ([extensão mercado ou habilidade](../raw/processed/2026-12-21-hyperliquid-gate-v5b-report.md)). O mesmo vale, com mais força, para contas mais alavancadas.
- **Indicadores de posicionamento do varejo existem em outros mercados** e são usados como sinal contrário. É uma ideia conhecida, não inventada aqui.
- **Não depende de escolher o melhor trader.** Usa a multidão, e não o indivíduo, o que contorna o ruído do ranking ([H5](sorte-ruido-selecao-hyperliquid.md)).

## Por que pode falhar
- **Amontoado também é tendência:** em alta forte, todo mundo comprado pode continuar ganhando por semanas. Apostar contra cedo demais é perder.
- **Sinal disputado:** dados de posicionamento e de liquidações da Hyperliquid são públicos e acompanhados por muita gente.
- **Definição de "volátil" pode virar ajuste ao passado** se for escolhida olhando o resultado.
- **Contas voláteis entram e saem do universo** (quebram, sacam), o que torna o grupo instável e sujeito a viés de sobrevivência.

## Como testaria (não autorizado)
1. **Definição fixada antes:** contas elegíveis com ≥ 12 meses que falham na consistência e estão no terço de maior desvio mensal, congeladas na data de início.
2. **Coleta daqui para frente:** posição líquida conjunta por ativo, em intervalos fixos. O histórico de `portfolio` só tem PnL e saldo, não posições.
3. **Comparação:** o amontoado prevê o retorno do ativo nas horas ou dias seguintes **melhor que** o simples *momentum* do preço e que o amontoado de um grupo sorteado?
4. **Versão barata, só como indício:** com os dados já baixados, ver se o PnL mensal conjunto das contas voláteis antecipa o retorno do BTC no mês seguinte. Mede o resultado delas, não a posição, então é fraca.

A coleta nova exige autorização explícita e cuidado com o orçamento de IP dos *shadows* na OCI.

## Versão barata testada (2026-12-22)
A versão com dados já baixados (item 4 acima) rodou no [Bloco 2](../plans/2026-12-22-hyperliquid-bloco2-pos-cascata.md) sem consultas, com o grupo volátil redefinido a cada mês só com dados anteriores. Em 18 meses, o resultado mediano das voláteis teve correlação de **+0,17** com o BTC do mês seguinte, e o lado contrário acertou só 10 de 18 meses (56%). Não houve sinal contrário. O *funding* extremo, usado como indicador público de manada, também não ajudou a reverter choques. Com a etapa A em PARAR, a coleta de posições ao vivo não é aberta. Ver o [relatório](../raw/processed/2026-12-22-hyperliquid-bloco2-stage-a-report.md).

**Encerrado em 2026-12-22 por [D-015](../DECISIONS.md):** o Bloco 2 não abre a etapa B; novas frentes de pesquisa ficam pausadas.

## Fonte
- Proposta do assistente ao fundador em 2026-12-21, registrada como hipótese a pedido do fundador.
- Resultado de agosto/2026 da [extensão mercado ou habilidade do Gate v5b](../raw/processed/2026-12-21-hyperliquid-gate-v5b-report.md).

## Páginas relacionadas
- [Motor de Pesos do Índice de Traders — Hyperliquid](motor-pesos-hyperliquid.md)
- [Sinal Agregado de Contas Consistentes — Hyperliquid](sinal-agregado-hyperliquid.md)
- [Séries de Promoção e Rebaixamento de Carteiras — Hyperliquid](series-promocao-rebaixamento-hyperliquid.md)
- [Sorte, Maldição do Vencedor e Ruído na Seleção — Hyperliquid](sorte-ruido-selecao-hyperliquid.md)
- [Rotação Contínua e Filtros Anti-Hedge — Hyperliquid](rotacao-filtros-hyperliquid.md)
- [Gestão de Risco](gestao-risco.md)

================================================================================
FILE: sorte-ruido-selecao-hyperliquid.md
================================================================================
---
titulo: "Sorte, Maldição do Vencedor e Ruído na Seleção — Hyperliquid"
tipo: wiki
status: draft
atualizado: 2026-12-22
decisoes: []
supersede: []
---

# Sorte, Maldição do Vencedor e Ruído na Seleção — Hyperliquid

Escolher traders pelo desempenho passado pode premiar sorte junto com habilidade; estas hipóteses explicam por que a seleção da v5b precisa de teste fora da amostra antes de ser chamada de boa.

**Hub:** conecta a seleção de carteiras, o protocolo estatístico, a rotação de filtros da Hyperliquid e a validação em *shadow mode*. **Todas as afirmações abaixo são hipóteses e estimativas aproximadas, não fatos medidos sobre os traders; nenhuma decisão selada é implementada aqui.**

## H1 — Um filtro de consistência também aprova sorte
Se cada mês fosse cara ou coroa independente, a chance de ≥ 8 meses positivos em 12 seria **19,4%**; é uma ilustração para esse único critério. As 93 contas da v5b também passaram por outros critérios e diferentes históricos: a comparação direta entre 19,4% e 4,7% não identifica a causa da diferença. A conta não prova que as aprovadas sejam sorte nem habilidade; exige teste fora da amostra.

## H2 — O Maelstrom não é um S&P 500 de traders
O S&P 500 escolhe empresas por tamanho e carrega o mercado; não afirma escolher vencedores. Selecionar "os melhores traders" por PnL passado se parece mais com escolher gestores de fundos pelo histórico recente, prática em que a persistência de desempenho costuma ser fraca. A analogia de índice vale para a **diversificação e a rotação por regras**, não para a premissa de que o passado escolhe o futuro.

## H3 — Maldição do vencedor
Ao escolher os 10 melhores de muitos por uma métrica ruidosa, os escolhidos tendem a ser os que tiveram mais sorte somada a algum talento; no futuro, o resultado deles tende a voltar em direção à média. Filtro rigoroso ajuda quando o critério mede habilidade e piora quando mede ruído. Hoje não se sabe em qual caso a v5b está.

## H4 — Mês negativo não é, sozinho, sinal de edge acabando
Somando a chance de mês negativo de cada trader do Principal da v5b (pela fração histórica de meses positivos na watchlist congelada), o esperado num mês qualquer é **≈ 3,2 traders negativos**; no congelamento havia **4** com PnL perp negativo na janela de 30 dias do leaderboard. É compatível com ruído normal. Remover traders por um mês ruim pode virar rotação que compra topo e vende fundo; manter quem perdeu o edge custa dinheiro. Qualquer regra de remoção precisa ser testada antes.

## H5 — O ranking por `consistency_score` é ruidoso
O escore é mediana mensal dividida pelo desvio, calculado com 12 a 30 meses por trader. Aproximando pelo erro padrão de um índice de Sharpe com retornos independentes e normais, o erro fica entre **≈ 0,18 e 0,31** nos 10 do Principal, cujos escores vão de 0,11 a 0,66. A diferença entre o 3º (0,288) e o 10º (0,112) cabe em cerca de um erro padrão. A ordem entre os 10, e entre eles e os 83 aprovados não escolhidos, é em boa parte ruído. A aproximação é grosseira: o escore usa mediana e desvio populacional, não média e desvio amostral.

## H6 — Ajustes sem teste não têm benefício evidente
Exigir mais ciclos, punir forma recente ou trocar o ranking pode ajudar ou piorar; mexer sem medir vira mais uma rodada de ajuste sobre o mesmo histórico. Variações usadas para selecionar a vencedora precisam de avaliação futura independente. O [Gate v5b](../plans/2026-12-21-hyperliquid-gate-v5b.md) foi posteriormente autorizado e executado, conforme o resultado abaixo.

## Resultado do Gate v5b (2026-12-21)
O [Gate v5b](../raw/processed/2026-12-21-hyperliquid-gate-v5b-report.md) aplicou a regra de consistência em três cortes de 2026 sobre as 1.970 contas e terminou **INCONCLUSIVO**: aprovados ficaram +2,5 e +2,4 p.p./mês acima dos reprovados nos dois primeiros cortes e −4,0 p.p. no terceiro (agregado +0,29 p.p., p = 0,54). A correlação entre `consistency_score` e resultado futuro dentro dos aprovados ficou perto de zero (+0,02, +0,10, −0,11), o que é compatível com H5. Não houve mês em que quase todos os aprovados perdessem (máximo de 41% negativos), o que é compatível com H4. H1 e H3 seguem sem refutação nem confirmação: a regra não mostrou vantagem confiável, o que não prova que seja inútil.

**Camada 1 (2026-12-21):** o pré-filtro de PnL acumulado ≥ US$ 50 mil, aplicado sem olhar o futuro, deu PASSAR (+1,55 p.p./mês, p = 0,014), ao contrário da consistência e do ranking. Ainda num universo com viés de sobrevivência.

**Universo "como era na data" (2026-12-21):** o desenho inclui contas que depois perderam saldo, reduzindo esse viés, mas não elimina possíveis vieses de cobertura do leaderboard; a camada 1 ficou INCONCLUSIVO (+3,7 p.p. em 3 meses, p = 0,060). A consistência não pôde ser testada (poucos aprovados). O trader elegível típico teve mediana perto de zero ou negativa, e cerca de 1 em 6 quebrou segundo o critério do [relatório](../raw/processed/2026-12-21-hyperliquid-gate-v5b-report.md).

## Fonte
- Watchlist congelada [v5b](../plans/2026-12-20-hyperliquid-shadow-watchlist-v5b.json) (`positive_month_frac`, `active_months`, `consistency_score`, `perp_month_pnl`) e regra de consistência em `tools/hyperliquid/shadow_select.py`.
- Estimativas e argumentos apresentados pelo assistente ao fundador em 2026-12-21, registrados a pedido do fundador como hipóteses.

## Páginas relacionadas
- [Troca de Carteiras e Traders que Somem — Hyperliquid](troca-carteiras-hyperliquid.md)
- [O Que É Previsível na Cópia de Traders — Hyperliquid](o-que-e-previsivel-hyperliquid.md)
- [Seleção de Carteiras e Anti-Farming](selecao-carteiras-anti-farming.md)
- [Protocolo Estatístico de Validação](protocolo-estatistico.md)
- [Rotação Contínua e Filtros Anti-Hedge — Hyperliquid](rotacao-filtros-hyperliquid.md)
- [Validação em Shadow Mode](validacao-shadow-mode.md)
- [Sinal Agregado de Contas Consistentes — Hyperliquid](sinal-agregado-hyperliquid.md)

================================================================================
FILE: triagem-spot-hyperliquid.md
================================================================================
---
titulo: "Triagem Spot — Compradores de Projetos Novos na Hyperliquid"
tipo: wiki
status: draft
atualizado: 2026-12-22
decisoes: []
supersede: []
---

# Triagem Spot — Compradores de Projetos Novos na Hyperliquid

Hipótese exploratória separada de perpétuos: descobrir carteiras que compram tokens novos relativamente cedo, mantêm e vendem, e avaliar se compras e vendas são copiáveis depois de atraso e custos.

**Hub:** conecta descoberta de carteiras, execução e validação; não demonstra estratégia, autoriza coleta contínua ou altera as decisões vigentes.

## Pergunta e distinções

Um evento de compra observável difere de airdrop, transferência ou origem desconhecida. Um token alcançar 20x no pico não demonstra que o trader vendeu nesse preço, nem que um seguidor teria entrado e saído com lucro. Repetição exige observar mais de um episódio e incluir perdedores, ativos sem liquidez e posições abertas, com histórico e procedência conhecidos.

Compra precoce requer uma referência de início de mercado confiável e informação disponível na época. Data de implantação do token, primeiro candle disponível e primeira negociação são medidas distintas; um índice de token maior não prova idade. Saídas parciais, transferências e movimentos anteriores à janela não podem ser presumidos.

## Triagem local relatada em 2026-12-21

Na conversa, o fundador compartilhou um relatório do Claudinho: uma análise offline de **434 contas com fills locais** (420 do funil de perps e 14 adicionais), janela declarada de 30 dias, encontrou 11 contas com compras em pelo menos dois tokens após exclusões e limiares exploratórios. Três tinham evidência parcial de ciclos em mais de um token, mas nenhuma tinha evidência suficiente de compras precoces recorrentes e saídas; a idade de muitos tokens e a origem dos saldos eram desconhecidas.

**Status da evidência:** esses números são relato de terceiros na conversa, não conferidos independentemente nesta revisão; scripts e resultados foram descritos como mantidos em scratchpad. O universo já era selecionado por perps, algumas contas atingiram teto de fills e o `closedPnl` agregado depende de custo e saldos prévios. O resultado é **inconclusivo para a hipótese geral**: não foram encontradas candidatas suficientes nesse conjunto e cobertura, o que não mostra que não existam em outro universo.

Um caso HXMR relatado tinha compra e saldo reconciliados, mas uma única compra e nenhuma venda observada; não demonstra recorrência ou lucro copiável. A triagem foi encerrada nessa rota; novas consultas, serviços e capital não foram autorizados por esse encerramento.

## Lacunas para eventual proposta futura

- Descobrir compradores fora do funil de perps, com seleção de mercados que não use conhecimento do sucesso posterior.
- Observar compras e vendas com continuidade, separar transferências, reconciliação e saídas parciais.
- Medir preço executável **após** detecção, taxas, profundidade, impacto, sinais perdidos e resultado de carteira.
- Comparar com referência adequada e declarar custo de infraestrutura, cobertura e vieses.

Qualquer nova coleta ou shadow exige proposta e autorização próprias, além de respeitar D-007/D-009 e o escopo de D-012/D-013; não altera a pesquisa de perps.

## Fonte

- Relato do fundador na conversa de 2026-12-22 sobre a pesquisa realizada pelo Claudinho e decisão de encerrar essa triagem exploratória; síntese registrada no [histórico](../log.md#revisão-documental-e-interpretação-de-d-012-2026-12-22). Não há relatório bruto arquivado nesta página.

## Páginas relacionadas

- [Rotação Contínua e Filtros Anti-Hedge — Hyperliquid](rotacao-filtros-hyperliquid.md)
- [Seleção de Carteiras e Anti-Farming](selecao-carteiras-anti-farming.md)
- [Execução e Liquidez](execucao-liquidez.md)
- [Validação em Shadow Mode](validacao-shadow-mode.md)

================================================================================
FILE: troca-carteiras-hyperliquid.md
================================================================================
---
titulo: "Troca de Carteiras e Traders que Somem — Hyperliquid"
tipo: wiki
status: draft
atualizado: 2026-12-22
decisoes: [D-014]
supersede: []
---

# Troca de Carteiras e Traders que Somem — Hyperliquid

Hipótese: parte dos bons traders saca o dinheiro e passa a operar em outra carteira; isso tira traders bons do alcance da seleção e faz o *shadow* perder traders sem aviso.

**Hipótese levantada pelo fundador e detalhada pelo assistente, registrada a pedido do fundador em 2026-12-21. Não testada.** Nenhuma decisão selada é implementada aqui; continua dentro de D-009.

## O que acontece com quem troca de carteira
- **Carteira antiga:** se cessarem a atividade e a variação do PnL medido, pode aparecer com retorno posterior próximo de zero no [Gate v5b](../raw/processed/2026-12-21-hyperliquid-gate-v5b-report.md). Isso depende da métrica e da cobertura; saque não garante PnL estável.
- **Carteira nova:** começa sem histórico e só entra depois de acumular os meses mínimos: 3 no teste "como era na data", 12 na regra de consistência.

## Efeitos esperados
1. **A seleção favorece quem não troca de carteira.** A regra de consistência da v5b exige 12 meses completos na mesma carteira. Um trader bom que troca a cada poucos meses, por privacidade ou para não ser copiado, nunca passa. A v5b só vê os traders bons que ficam num endereço, e não se sabe quantos ficam de fora.
2. **Na cópia ao vivo, o trader some sem aviso.** A carteira copiada só para de operar; o *shadow* não falha, apenas fica sem sinais daquele trader. Pode explicar parte de um Principal parado, sem evidência por enquanto.
3. **A contagem de contas "mortas" pode misturar casos:** perdas, saques e outras causas. Saldo e PnL isolados não identificam automaticamente a causa nem garantem que a métrica de retorno seja indiferente aos fluxos.

## Como detectar (não autorizado)
- **Distinguir perda de saída sem perda grande:** o diagnóstico posterior ao desenho classificou contas por perda observada. Isso é compatível com saque em parte das contas, mas não prova saque, migração ou sua causa; ver medida ao fim da página.
- **Ligar a carteira antiga à nova:** pelos registros de saques, depósitos e transferências de cada conta (`userNonFundingLedgerUpdates`). Transferências internas da Hyperliquid mostram o destino; saques para a blockchain vão para um endereço externo, que pode ou não ser do mesmo dono. É a ideia do [grafo de financiamento](funding-graph.md), pensado para a Solana, aplicada à Hyperliquid. Exige consultas novas.
- **Monitorar a v5b:** um trader do Principal sem atividade por várias semanas, com saque registrado, é candidato a ter migrado.

## O que mudaria se for comum
- **A seleção exigiria ligar carteiras do mesmo dono** antes de contar o histórico, ou aceitaria históricos mais curtos com mais incerteza.
- **O motor precisaria tratar trader sumido como vaga aberta,** não como trader ativo sem posição.

## Sonda *kill-fast* executada — Grafo de Migração (2026-12-22)
Autorizada pelo fundador e executada desta máquina local (IPv4 distinto da OCI; zero interferência em v5b e v6; **107 consultas totais**, todas HTTP 200, nenhum 429, R$ 0). Arquivos brutos em [probe-top20.json](../raw/processed/2026-12-22-hyperliquid-migration-probe/probe-top20.json), [destinations-check.json](../raw/processed/2026-12-22-hyperliquid-migration-probe/destinations-check.json) e [copiability-check.json](../raw/processed/2026-12-22-hyperliquid-migration-probe/copiability-check.json).

**Amostra:** a partir do cache local (`portfolio-perp.json.gz` + `portfolio-perp-pit.json.gz`), foram filtradas **155 contas** com lucro perp acumulado `≥ US$ 200 mil`, pico de saldo `≥ US$ 50 mil`, saldo perp final `< US$ 1 mil` e lucro final `≥ 80%` do pico (saíram no lucro, sem quebrar). A sonda avaliou as **top 20** por lucro perp (US$ 2,3 mi a US$ 19,5 mi).

**Etapa 1 — Rastreabilidade interna (40 consultas: `spotClearinghouseState` + `userNonFundingLedgerUpdates`):**
- **9 de 20 (45%)** enviaram capital diretamente para outras carteiras internas da Hyperliquid (`send`, `subAccountTransfer`, `spotTransfer`, `internalTransfer`), gerando 17 destinos de usuários distintos (excluindo endereços de sistema/bridge `0x2000…`).
- **3 de 20** migraram via bridge HyperEVM (`0x2000…`).
- **8 de 20** fizeram apenas saque externo comum (`withdraw`).

**Etapa 2 — Status ao vivo das 15 principais carteiras destino (45 consultas):**
- Excluindo o HLP Vault (`0xdfc24b07…`), **6 destinos estavam ativos e lucrativos** (saldo efetivo ≥ US$ 10 mil e `perpAllTime > 0`), dos quais **5 não constavam no leaderboard público de 2026-12-21 (`inLB = False`)**:
  - `0xa3b4d5d5…` (`inLB = False`, saldo US$ 1,76 mi, perp PnL +US$ 1,58 mi) e `0xc1da911d…` (`inLB = False`, saldo US$ 1,58 mi, perp PnL +US$ 345 mil): ambas receberam transferências `send` de `0x6df99d59…` em 06/12 e 09/12/2026 (US$ 450 mil e US$ 605 mil).
  - `0xc6ac58a7…` (`inLB = False`, US$ 11,8 mil, +US$ 1,18 mi), `0xd8cfca9c…` (`inLB = False`, US$ 37 mil, +US$ 94 mil), `0xa6fab199…` (`inLB = False`, US$ 128 mil, +US$ 45 mil) e `0x58b27998…` (`inLB = True`, US$ 3,07 mi, +US$ 270 mil).
- Também apareceram destinos no prejuízo (`0x703c6509…` com −US$ 308 mil; `0x8ae4c5b3…` com −US$ 6,54 mi), indicando subcontas de perna perdedora ou estratégia separada.

**Etapa 3 — Checagem de copiabilidade v5b nos 6 destinos ativos (22 consultas):**
- **0 de 6 passaram** no filtro estrito de *swing* da v5b (`≥ 5 ciclos fechados em 30 dias`), mas o diagnóstico revelou três achados relevantes:
  1. **Rastreabilidade confirmada (passou no *kill-fast* técnico):** o grafo interno descobre carteiras/subcontas milionárias ativas que são invisíveis no leaderboard público.
  2. **Position traders / risco de hedge externo:** `0xa3b4d5d5…` e `0xc1da911d…` **não** são HFT (43–59 fills/dia, sem *hedge overlap*), mas tinham `0` ciclos fechados em 30 dias porque carregam posições abertas longas (`SHORT BTC` de US$ 9,22 mi e US$ 8,52 mi). Todas as posições abertas relevantes entre os 6 destinos eram **100% vendidas** (~US$ 31,4 mi em *short* de BTC, ETH, HYPE e BCH), reforçando o risco de *hedge* fora da Hyperliquid ou *basis/funding* (consistente com o beta negativo ao BTC visto no [relatório do Gate v5b](../raw/processed/2026-12-21-hyperliquid-gate-v5b-report.md)).
  3. **Grafo como filtro antifalsa-confluência:** `0xa3b4d5d5…` e `0xc1da911d…` pertencem ao mesmo originador (`0x6df99d59…`); sem grafo, pareceriam duas baleias independentes vendendo BTC juntas.

**Veredito parcial da sonda top-20:** técnica confirmada, copiabilidade não demonstrada; ficou pendente checar a faixa média, onde se esperava mais *swing* e menos *basis* institucional.

## Fechamento na faixa média (2026-12-22)
Autorizado pelo fundador e executado desta máquina local (IPv4 distinto da OCI; v5b e v6 intocadas) com o script `tools/hyperliquid/migration_probe.py` (4 testes), mesmos critérios de saída no lucro (pico de saldo ≥ US$ 50 mil, saldo perp final < US$ 1 mil, lucro final ≥ 80% do pico), faixa de PnL perp **US$ 200 mil a US$ 1 milhão**: **123 candidatas**, **20 sorteadas** com semente `20261222`. **73 consultas**, todas HTTP 200, zero 429, R$ 0. Dados em [probe-mid20.json](../raw/processed/2026-12-22-hyperliquid-migration-probe/probe-mid20.json).
- **Rastro de saída:** 12 de 20 (60%) transferiram ≥ US$ 10 mil para outra carteira interna (39 destinos distintos); 4 só via bridge HyperEVM; 1 só saque externo; 3 sem saída identificável (uma com o ledger cortado em 2.000 linhas).
- **Destinos:** checados os 15 maiores (90% dos US$ 27,9 mi transferidos, cobrindo 8 das 12 origens). A maioria eram carteiras de passagem, com saldo ≈ 0 hoje. Só **2 ativos e lucrativos**, e **os 2 já estão no leaderboard** (`inLB = True`). **0 ativos e lucrativos fora do leaderboard.**
- **Copiabilidade v5b:** **0 de 2** passaram (uma com 100 fills/dia e saltos; outra sem ciclos fechados, posições abertas em HYPE e ZEC).
- **Limite:** 24 destinos menores (10% do valor) não foram checados.

**Veredito do Bloco 3 (2026-12-22):** **rastreável, mas sem *swing* copiável.** Nas duas faixas, o grafo interno encontra para onde o dinheiro vai, mas nenhum destino passou no filtro de copiabilidade (0/6 nas mega-baleias, 0/2 na faixa média), e na faixa média nenhum destino ativo estava fora do leaderboard. Pela regra fixada pelo fundador antes da sonda ([D-014](../DECISIONS.md)), o Bloco 3 está encerrado e não recebe mais tempo de pesquisa.

## Fonte
- Pergunta do fundador em 2026-12-21 sobre traders que "sacam o dinheiro e somem, trocam de carteira", e explicação do assistente, registradas como hipótese a pedido do fundador.
- Expansão da sonda *kill-fast* do grafo de migração na conversa entre fundador e assistente em 2026-12-22.

## Páginas relacionadas
- [Funding Graph](funding-graph.md)
- [Seleção de Carteiras e Anti-Farming](selecao-carteiras-anti-farming.md)
- [Sorte, Maldição do Vencedor e Ruído na Seleção — Hyperliquid](sorte-ruido-selecao-hyperliquid.md)
- [Motor de Pesos do Índice de Traders — Hyperliquid](motor-pesos-hyperliquid.md)
- [Motor Consolidado Multi-Bloco e Empilhamento de Yield — Hyperliquid](motor-consolidado-multibloco-hyperliquid.md)
- [Rotação Contínua e Filtros Anti-Hedge — Hyperliquid](rotacao-filtros-hyperliquid.md)

**Primeira medida (2026-12-21):** entre contas elegíveis que morreram até dezembro, cerca de um terço quebrou (perda ≥ 50% do saldo do corte) e dois terços saíram sem perda grande, compatível com saque ou troca de carteira. Isso não prova migração: só mostra que a maioria das contas "mortas" não morreu por perda. Ver [relatório](../raw/processed/2026-12-21-hyperliquid-gate-v5b-report.md).

================================================================================
FILE: vaults-especialistas-mercados-previsao.md
================================================================================
---
titulo: "Vaults e Índices de Especialistas em Mercados de Previsão"
tipo: wiki
status: draft
atualizado: 2026-12-24
decisoes: []
supersede: []
---

# Vaults e Índices de Especialistas em Mercados de Previsão

Levantamento de produtos que combinam estratégias de mercados de previsão, gestores ou copy trading e cotas tokenizadas; a combinação completa com índice de especialistas e ERC-7540 não foi confirmada.

**Hub:** conecta mercados de previsão, seleção de traders, avaliação de vaults e execução. Esta pesquisa descreve ofertas encontradas em 2026-12-23, não recomenda investimento, comprova performance ou autoriza contratos ou capital.

## Pergunta

Existe um fundo quantitativo ou índice de especialistas de mercados de previsão, implementado como vault ERC-7540 com cota líquida?

**Resposta:** há produtos próximos e provedores que anunciam componentes dessa combinação. Nas fontes consultadas, não foi confirmado um único produto implantado que reúna seleção sistemática e rebalanceamento de vários especialistas, vault ERC-7540 e liquidez secundária comprovada da cota. Isso não demonstra inexistência.

## Referências encontradas

| Produto | O que a própria fonte descreve | O que não foi confirmado |
|---|---|---|
| [ZEIT](https://app.zeit.finance/earn) | Vaults separados de gestores e estratégias algorítmicas em mercados de previsão; a [FAQ](https://app.zeit.finance/faq) descreve um token ERC-20 por vault e resgate conforme regras publicadas. | Índice automático único de vários especialistas, ERC-7540 nos vaults existentes e liquidez secundária efetiva. |
| [Polythemes](https://www.polythemes.com/vaults) | Anuncia pesquisa/backtest de estratégias para Polymarket e lançamento em vault assíncrono ERC-7540 na Polygon. Afirma ter implantação própria, mas o site também se identifica como demonstração técnica. | Contrato implantado, operação e auditoria independentes, liquidez da cota e índice de vários especialistas. |
| [Gizmolab](https://www.gizmolab.io/products/polymarket-vaults) | Anuncia infraestrutura de vaults ERC-4626 para Polymarket e a possibilidade de combinar o [copy trading](https://www.gizmolab.io/products/polymarket-copy-trading) com vaults. | Uso de ERC-7540 e existência de fundo público implantado que combine especialistas. |
| [Polymarket Analytics](https://polymarketanalytics.com/copy-trading) | Descreve cópia de traders com tamanho definido pelo usuário. | Fundo comum, cota tokenizada, ERC-7540 ou índice automático. |

As descrições de produto e disponibilidade são alegações dos respectivos provedores, não verificação independente. Não foram verificados contratos, auditorias, volumes ou disponibilidade por jurisdição. Um ERC-20 transferível não comprova existência de compradores, profundidade de mercado ou saída a preço justo.

## ERC-7540 e resgates

O [ERC-7540](https://eips.ethereum.org/EIPS/eip-7540) estende o ERC-4626 para depósitos e/ou resgates assíncronos: uma requisição passa pelos estados pendente, disponível para reivindicação e reivindicada. O padrão não garante prazo, cotação, liquidez ou retorno; o preço e o tratamento de pedidos dependem da implementação.

O [PMVS da ZEIT](https://app.zeit.finance/research/pmvs) é uma proposta **pre-EIP**, não um padrão Ethereum final. Ela discute como registrar e reproduzir dados de custódia, avaliação e liquidação de vaults de previsão; a própria fonte ressalva que verificar posteriormente uma avaliação não impede uma publicação incorreta nem autentica automaticamente os preços das APIs.

## Relação com o Maelstrom

O levantamento é contexto de mercado para a hipótese de [Mercados de Previsão e Visão Multichain](mercados-predicao-multichain.md), não valida a estratégia ou o desenho de vault. A sondagem direcional autorizada em D-025 é distinta da hipótese mecânica anterior descrita naquela página; os detalhes e limites estão no [plano da sonda Polymarket](../plans/2026-12-23-polymarket-carteiras-informadas.md) e nas [decisões](../DECISIONS.md).

## Hipótese de Monopólio e Arquitetura em Duas Camadas (Vault-Bandeira + *User Vaults*)

Hipótese estratégica registrada a pedido do fundador em 2026-12-23, aplicando a lente de monopólio (`A → A ∪ B → A ∪ B ∪ C`) de [Estratégia de Negócio — Cascata de Escolhas e Monopólio](estrategia-negocio-cascata-escolhas.md) ao ecossistema EVM da Polymarket (Protocol V2 com contrato único `ERC-1155` e colateral `pUSD`). **Condicionada inteiramente à aprovação empírica da sonda D-025 e de eventual *shadow* ao vivo; não é decisão selada nem comprovação de retorno ou liquidez.**

1. **Onde não competir (`A ∩ B ∩ C`):**
   - Bots manuais de copy trading (Telegram/web como Polygun, Polycopy, Polymarket Analytics) já são concorridos e jogam o risco de seleção sobre o varejo.
   - Marketplaces fragmentados com dezenas de vaults separados (como a proposta da ZEIT ou os *User Vaults* da Hyperliquid) pulverizam liquidez em tokens sem mercado secundário e expõem depositantes a alta taxa de quebra (evidência na Hyperliquid em [relatório D-023/D-024](../raw/processed/2026-12-23-hyperliquid-vault-index-report.md)).
2. **Camada 1 — Vault-Bandeira Único (o "HLP" dos Mercados de Previsão):**
   - Concentrar 100% da liquidez secundária e da composabilidade DeFi em **um único token líquido** emitido por um contrato assíncrono `ERC-7540` (na mesma linha do Modelo 1 de [Camada DeFi Realtime](camada-defi-realtime-hyperliquid.md)), lastreado na cesta sistemática de especialistas validados (com dados limpos `CLOSED + REDEEMABLE`, exclusão de *market makers* e trava de faixa de preço).
   - **Tese de utilidade e fosso:** em mercados de previsão o capital fica travado até a resolução do evento; tokenizar a cota cria liquidez secundária instantânea sobre um ativo de **rendimento potencialmente descorrelacionado de BTC/ETH**.
   - **Expansão concêntrica hipotética:** (A) dominar o nicho com `depositCap` controlado e 6–12 meses de *track record* auditável on-chain → (`A ∪ B`) liquidez secundária e uso como colateral em DeFi → (`A ∪ B ∪ C`) expansão multi-mercado de previsão (ex.: Polymarket + Kalshi + novos venues).
   - **Travas de contrato previstas:** janelas assíncronas `ERC-7540` com fechamento oficial de NAV para bloquear *front-running* de resultados em andamento; `depositCap` escalonado conforme a profundidade real medida no *shadow*; e *keeper/executor* restrito por contrato (sem permissão de saque).
3. **Camada 2 — *User Vaults* dos Usuários (extensão futura opcional, análoga à Hyperliquid):**
   - Sobre a mesma infraestrutura `ERC-7540`, o protocolo poderia teoricamente oferecer *User Vaults* criados por especialistas ou usuários (com taxa de performance do líder e taxa de infraestrutura do protocolo), espelhando o modelo dual da Hyperliquid (`HLP` + *User Vaults*).
   - **Condições obrigatórias herdadas da lição empírica de D-023/D-024:**
     - **Separação estrita:** *User Vaults* nunca devem diluir a liquidez nem o risco do token-bandeira único;
     - **Transparência radical de sobrevivência:** o painel deve exibir vaults fechados, posições `REDEEMABLE`, *drawdown* real e *skin in the game* do líder — evitando o viés de sobrevivência observado na Hyperliquid;
     - **Sinergia potencial:** *User Vaults* auditados on-chain poderiam funcionar no futuro como funil transparente de descoberta de especialistas, sujeito a validação estatística rigorosa.

### Travas empíricas obrigatórias antes de qualquer contrato
- **Trava 1 (não atendida: [PARAR](../raw/processed/2026-12-23-polymarket-carteiras-report.md), encerrada em [D-026](../DECISIONS.md)):** a sonda [D-025](../plans/2026-12-23-polymarket-carteiras-informadas.md) precisava dar **PASSAR** (retorno líquido do seguidor a +5 min ≥ +5%/aposta, IC 95% > 0 e acima do controle).
- **Trava 2:** um *shadow* ao vivo em papel precisa medir a **capacidade real do book** (TVL suportado sem destruir o spread), taxa de preenchimento com ordens *limit* e giro efetivo do capital.

## Fontes

- [ZEIT — vaults](https://app.zeit.finance/earn), [FAQ](https://app.zeit.finance/faq) e [PMVS](https://app.zeit.finance/research/pmvs), consultados em 2026-12-23.
- [Polythemes — apresentação](https://www.polythemes.com/) e [vault launcher](https://www.polythemes.com/vaults), consultados em 2026-12-23.
- [Gizmolab — vaults](https://www.gizmolab.io/products/polymarket-vaults) e [copy trading](https://www.gizmolab.io/products/polymarket-copy-trading), consultados em 2026-12-23.
- [Polymarket Analytics — copy trading](https://polymarketanalytics.com/copy-trading), consultado em 2026-12-23.
- [ERC-7540 — especificação](https://eips.ethereum.org/EIPS/eip-7540), consultada em 2026-12-23.

## Páginas relacionadas

- [Mercados de Previsão (Polymarket) e Visão Multichain de Motores](mercados-predicao-multichain.md)
- [Estratégia de Negócio — Cascata de Escolhas e Monopólio](estrategia-negocio-cascata-escolhas.md)
- [Camada DeFi Realtime na HyperEVM — Wrapper Líquido vs. Splitter Contínuo](camada-defi-realtime-hyperliquid.md)
- [Seleção de Carteiras e Anti-Farming](selecao-carteiras-anti-farming.md)
- [Validação em Shadow Mode](validacao-shadow-mode.md)
- [Execução e Liquidez](execucao-liquidez.md)
- [Vaults de Referência na Hyperliquid](vaults-referencia-hyperliquid.md)

================================================================================
FILE: vaults-referencia-hyperliquid.md
================================================================================
---
titulo: "Vaults de Referência na Hyperliquid — Panorama e Estratégias"
tipo: wiki
status: draft
atualizado: 2026-12-24
decisoes: [D-023, D-027, D-028]
supersede: []
---

# Vaults de Referência na Hyperliquid — Panorama e Estratégias

Retrato empírico do ecossistema de Vaults da Hyperliquid em 2026-12-22: distribuição de retornos, barra real de mercado e composição ao vivo dos maiores vaults independentes com lucro acumulado positivo.

**Consulta exploratória somente leitura feita a pedido do fundador em 2026-12-22 (1 download de `stats-data.hyperliquid.xyz/Mainnet/vaults` + 8 chamadas leves `vaultDetails`/`clearinghouseState` desta máquina local, R$ 0). Não constitui recomendação de investimento, prova de persistência nem aprovação de produto.** Subordinado a D-009.

## Panorama do ecossistema (2026-12-22)
- **Total de vaults no histórico:** 9.482 criados, **3.013 abertos**.
- **Vaults abertos com TVL relevante (`≥ US$ 100 mil`):** apenas **66**.
  - **Metade (33 de 66)** apresentava APR `≤ 0%`.
  - **Mediana de APR** entre os 66: **`+0,9% a.a.`**
  - **HLP oficial (`Hyperliquidity Provider`, TVL US$ 135,5 mi):** APR recente de **`+8,4% a.a.`** (`allPnL` +US$ 141,9 mi).
  - **Acima de `+25% a.a.`:** apenas **22 vaults** (todos esses 22 estavam acima de `+40% a.a.` na janela recente).

**Ressalva crítica sobre o campo `apr`:** a API de vaults da Hyperliquid anualiza os **últimos 30 dias**, o que pode distorcer a leitura quando não cruzado com `allPnL` acumulado e data de criação. Exemplo observado no mesmo snapshot: `alpha-032` (TVL US$ 271 mil) exibia APR de `+212,2%`, mas acumulava prejuízo total de `−US$ 104 mil`. Outros vaults grandes (`Growi HF` US$ 7,7 mi, `DOUBLETOP Vault` US$ 4,2 mi, `BredoStrategy` US$ 2,95 mi) estavam com APR negativo (−8% a −33%).

## Radiografia ao vivo dos 4 maiores vaults independentes no lucro (TVL ≥ US$ 1,5 mi)

| Vault | Criado em | TVL | Fração líder | APR (30d an.) | `allPnL` | Bruto / Líquido | Estratégia observada ao vivo |
|---|---|---:|---:|---:|---:|---:|---|
| `[ Systemic Strategies ] HyperGrowth` (`0xd6e56265…`) | 2025-08-29 | US$ 11,05 mi | 8,3% | +225,6% | +US$ 8,10 mi | `0,68×` / `+0,28×` | 37 posições: `LONG HYPE` (US$ 5,31 mi) contra cesta pulverizada de 36 altcoins em `SHORT` (`MERL`, `W`, `PYTH`, `MORPHO`, `GRASS`, `AERO`, `AVAX`, ~US$ 80–155 mil cada) |
| `Long HYPE & BTC \| Short Garbage` (`0xac26cf5f…`) | 2025-04-09 | US$ 2,73 mi | 59,2% | +156,7% | +US$ 2,85 mi | `1,41×` / `+0,28×` | 40 posições: `LONG HYPE` (US$ 2,09 mi) + `LONG BTC` (US$ 207 mil) contra cesta de 38 altcoins de alto FDV/emissão em `SHORT` (`ETH`, `SOL`, `TRX`, `BNB`, `WLD`, `SUI`…) |
| `+convexity` (`0x5661a070…`) | 2025-08-23 | US$ 1,89 mi | 22,5% | +108,4% | +US$ 530 mil | `0,01×` / `−0,01×` | 99% em caixa (`SHORT BTC` de apenas US$ 22 mil); atua de forma seletiva quando enxerga assimetria |
| `Bitcoin Moving Average Long/Short` (`0xb1505ad1…`) | 2025-10-02 | US$ 1,64 mi | 6,7% | +347,3% | +US$ 512 mil | `1,32×` / `−1,32×` | 1 posição única: `SHORT BTC` (US$ 2,16 mi, +US$ 1,42 mi em aberto), seguindo tendência por média móvel |

## Teste histórico com os vaults fechados incluídos (2026-12-23)
O retrato acima mostra o lado sobrevivente. No [teste do índice curado de vaults](../raw/processed/2026-12-23-hyperliquid-vault-index-report.md) ([D-023](../DECISIONS.md)), os 1.254 vaults com algum tamanho entraram, 623 deles hoje fechados, escolhidos mês a mês sem olhar o futuro. O resultado, de abr/2024 a nov/2026:
- carteiras de *User Vaults* perderam de −25% a −76% a.a. depois das taxas (−14% a −56% pelo método Modified Dietz);
- 100% no HLP rendeu +17% a.a., com queda máxima abaixo de 1%;
- cerca de 6% dos meses de posição foram quebras de −100%, e mais de um terço dos vaults escolhidos estão hoje fechados.

Veredito: PARAR.

## Dá para antecipar a quebra? (2026-12-24)
Teste offline pré-registrado ([D-027](../DECISIONS.md)): **PARAR** ([relatório](../raw/processed/2026-12-24-vaults-sobrevivencia-report.md)); frente encerrada em D-028.
- De jul/2025 em diante, 14,7% dos pares vault-corte com TVL ≥ US$ 100 mil perderam ≥ 50% da cota em 12 semanas.
- Queda, volatilidade, fluxo, pior intervalo, idade e tamanho não batem com folga a regra "queda > 30%": 47,0% contra 44,7% das quebras, com o mesmo número de alertas.
- Quase um terço das quebras parte de vaults a menos de 10% do pico.
- A queda se mede na cota do depositante (Modified Dietz), não em dólares de PnL.

## Leitura estratégica para o Maelstrom
1. **Barra realista de mercado:** no universo de quase 10 mil vaults, a mediana dos vaults com TVL relevante é próxima de zero (`+0,9%`). Uma estratégia auditável entregando `+25%` a `+40% a.a.` com queda controlada já se posiciona no topo do ecossistema — sem necessidade de prometer retornos extremos com alavancagem perigosa.
2. **Alavancagem baixa é regra nos sobreviventes:** todos os quatro maiores vaults independentes positivos operam com alavancagem bruta baixa (`0,01×` a `1,41×`), e nenhum deles é HFT nem copy trading de leaderboard.
3. **Alinhamento estrutural com M1/M2 (Força Relativa e Tendência):** os dois maiores vaults independentes (~US$ 13,8 mi de TVL somados) operam força relativa *long/short* (comprados em líderes e vendidos numa cesta pulverizada de 35–40 altcoins fracas/inflacionárias), enquanto o 4º opera tendência *long/short* em BTC — análogos às hipóteses M2 e M1 em teste fora da amostra ([plano OOS 2023–2026](../plans/2026-12-22-hyperliquid-momentum-oos.md)).
4. **Risco de concentração a evitar:** os dois maiores vaults de força relativa observados estão concentrados manualmente em `LONG HYPE`, expondo-se a risco específico de ativo caso `HYPE` sofra reversão forte. Uma regra sistemática de rotação por força de preço busca evitar casamento fixo com um único ativo — hipótese ainda sujeita à validação *point-in-time* de 2023–2026.

## Fonte
- Consulta direta ao endpoint público `stats-data.hyperliquid.xyz/Mainnet/vaults` e às chamadas `vaultDetails` e `clearinghouseState` em 2026-12-22, registrada a pedido do fundador.

## Páginas relacionadas
- [Monetização e Oportunidades — Hyperliquid](monetizacao-hyperliquid.md)
- [Motor Consolidado Multi-Bloco e Empilhamento de Yield — Hyperliquid](motor-consolidado-multibloco-hyperliquid.md)
- [O Que É Previsível na Cópia de Traders — Hyperliquid](o-que-e-previsivel-hyperliquid.md)
- [Premissas Financeiras e Evidência](premissas-financeiras.md)
- [Gestão de Risco](gestao-risco.md)



```

```python
import zipfile, re

with zipfile.ZipFile("wiki.zip", "r") as z:
    for fn in sorted(n for n in z.namelist() if n.endswith(".md")):
        txt = z.read(fn).decode("utf-8")
        m = re.search(r"atualizado:\s*(.+)", txt)
        m2 = re.search(r"decisoes:\s*(.+)", txt)
        dt = m.group(1).strip() if m else "?"
        dec = m2.group(1).strip() if m2 else "[]"
        print(f"{dt} | {dec:45s} | {fn}")


```

```text
2026-12-22 | [D-003, D-004]                                | amostra-p0a-pumpswap.md
2026-12-07 | [D-001]                                       | arquitetura-sistema.md
2026-12-23 | []                                            | camada-defi-realtime-hyperliquid.md
2026-12-07 | []                                            | ciclo-vida-ordens.md
2026-12-22 | []                                            | confluencia-especialista-ativo-hyperliquid.md
2026-12-07 | []                                            | contabilidade-posicoes.md
2026-12-07 | []                                            | criterios-avanco-interrupcao.md
2026-12-22 | []                                            | escala-monetizacao.md
2026-12-14 | []                                            | estrategia-acumulacao.md
2026-12-23 | []                                            | estrategia-negocio-cascata-escolhas.md
2026-12-07 | []                                            | evidencia-estudo-copy-trading.md
2026-12-07 | []                                            | execucao-liquidez.md
2026-12-07 | []                                            | funding-graph.md
2026-12-22 | [D-001, D-005]                                | gestao-risco.md
2026-12-22 | [D-003, D-004]                                | harness-b0-b1b-pumpswap.md
2026-12-23 | []                                            | hip3-mercados-hyperliquid.md
2026-12-22 | []                                            | infraestrutura-custos.md
2026-12-22 | []                                            | ingestao-dados-solana.md
2026-12-24 | []                                            | mercados-predicao-multichain.md
2026-12-22 | []                                            | monetizacao-hyperliquid.md
2026-12-23 | [D-014, D-015, D-017, D-018, D-019, D-020, D-021, D-022, D-023, D-024] | motor-consolidado-multibloco-hyperliquid.md
2026-12-22 | []                                            | motor-pesos-hyperliquid.md
2026-12-22 | []                                            | o-que-e-previsivel-hyperliquid.md
2026-12-22 | [D-015]                                       | pos-cascata-liquidacoes-hyperliquid.md
2026-12-07 | []                                            | position-guard.md
2026-12-09 | []                                            | premissas-financeiras.md
2026-12-22 | [D-001, D-007, D-009]                         | produto-maelstrom.md
2026-12-09 | []                                            | protocolo-estatistico.md
2026-12-22 | []                                            | rotacao-filtros-hyperliquid.md
2026-12-14 | []                                            | saidas-desrisco.md
2026-12-18 | []                                            | selecao-carteiras-anti-farming.md
2026-12-22 | []                                            | series-promocao-rebaixamento-hyperliquid.md
2026-12-07 | []                                            | session-vault.md
2026-12-14 | []                                            | simulacao-contrafactual.md
2026-12-14 | []                                            | sinal-aflc.md
2026-12-21 | []                                            | sinal-agregado-hyperliquid.md
2026-12-22 | [D-015]                                       | sinal-contrario-volateis-hyperliquid.md
2026-12-22 | []                                            | sorte-ruido-selecao-hyperliquid.md
2026-12-22 | []                                            | triagem-spot-hyperliquid.md
2026-12-22 | [D-014]                                       | troca-carteiras-hyperliquid.md
2026-12-22 | []                                            | validacao-shadow-mode.md
2026-12-24 | []                                            | vaults-especialistas-mercados-previsao.md
2026-12-24 | [D-023, D-027, D-028]                         | vaults-referencia-hyperliquid.md
2026-12-22 | [D-003, D-004]                                | viabilidade-coleta-p0.md


```

Li a wiki inteira — as 44 páginas — e o primeiro mérito do que vocês construíram até aqui é raro: em vez de se enganar com backtests cheios de viés de sobrevivência, vocês mataram rapidamente mais de uma dezena de teses fracas sem queimar capital.

Antes de listar vetores novos, vale enxergar o **padrão estrutural por trás de quase tudo que deu `PARAR`** — porque é exatamente ali que estão os pontos cegos.

---

## 1. O padrão oculto nos seus encerramentos (e as 3 pistas na própria wiki)

Olhando todas as frentes encerradas em conjunto — Solana/PumpSwap (`D-007`), seleção/séries/pesos de traders na Hyperliquid, grafo de migração (`D-014`), pós-cascata (`D-015`), carry de funding single-exchange, momentum rápido/lento (`D-017`/`D-018`), tamanho por volume (`D-019`/`D-020`), funding HL × Binance (`D-021`/`D-022`), índice de User Vaults (`D-023`/`D-024`), previsão de quebra (`D-027`/`D-028`), HIP-3 e cópia de carteiras na Polymarket (`D-025`/`D-026`) — quase todas compartilhavam pelo menos um de três defeitos estruturais: tentavam **prever direção como *taker*** em livros já eficientes, usavam **proxies puramente de preço/volume sem catalisador mecânico**, ou tentavam **copiar o resultado final de quem na verdade ganha fornecendo liquidez**.

Ao mesmo tempo, a sua própria wiki deixou **três pistas gigantes em aberto** que ainda não foram exploradas:

1. **A lição do HLP (+17,2% a.a., Sharpe 2,48, queda máxima < 1%):** enquanto índices curados de User Vaults perderam de −25% a −76% a.a. (ou −14% a −56% via Modified Dietz), o HLP esmagou todo mundo porque **não tenta prever direção** — ele colhe fluxo estrutural (*market making*, spreads e absorção de fluxo *taker*).


2. **A lição da Polymarket (`D-025`/`D-026`):** vocês descobriram que cerca de **2 em cada 3 carteiras do topo do ranking são *market makers***, e encerraram apenas a cópia direcional de carteiras — deixando as **três ineficiências mecânicas** do protocolo (soma ≠ US$ 1, *market making* e reação a dados objetivos) totalmente sem teste.


3. **A lição do Fator Tamanho (`D-019`/`D-020`):** mesmo usando um proxy bruto (vender as posições 31–70 por volume), a ponta vendida gerou **+36 pp** (um terço em *funding*) e cortou a queda máxima em crises de −68% (BTC) para −24%. O fator só falhou por margem estreita (Sharpe 0,55; 2023 e 2026 negativos) porque **ranking de volume mistura altcoins saudáveis com lixo de alto FDV e desbloqueios pesados**.



Para gerar retorno próprio capaz de competir com a barra do HLP, os próximos vetores precisam sair da família "prever direção em perp líquido" e ir para **fluxo mecânico, precificação cruzada, oferta forçada ou colheita de taxa/volatilidade**.

---

## 2. Seis vetores genuinamente novos (ortogonais ao que já morreu)

Todos abaixo são **hipóteses não testadas** (sem promessa de retorno). Nenhum exige reabrir `D-012` nem mexer em `v5b`/`v6`.

### Vetor 1 — Precificação Cruzada de Opções Binárias + *Market Making* com Hedge Delta (Polymarket Cripto × Hyperliquid Perps)

* **O que você provavelmente não viu:** Os mercados da Polymarket do tipo *"BTC fecha acima de US$ X na sexta-feira?"* ou *"ETH toca US$ Y este mês?"* **não são pesquisas de opinião** — eles são matematicamente **opções digitais/binárias** ($N(d_2)$ em Black-Scholes ou *one-touch barriers*). Enquanto o varejo negocia essas probabilidades no olho nu com spreads largos, existe uma referência de preço justa em tempo real derivada do preço *spot*/perp na Hyperliquid + volatilidade implícita (*IV*) pública (ex.: Deribit).
* **Mecanismo e quem paga:** Você atua como **formador de mercado (*maker*, evitando taxa *taker*)** cotando os dois lados em torno do preço justo da opção binária + eventual captura de *Liquidity Rewards* da Polymarket, e faz ***delta-hedge* dinâmico na Hyperliquid** (ou cancelamento instantâneo de cotações se o perp mover > X bps, cortando a seleção adversa que destrói *market makers* ingênuos). Quem paga é o varejo direcional impaciente na Polymarket.
* **Por que foge dos erros anteriores:** Zero previsão direcional, zero cópia de carteiras, alinha-se ao achado de que os vencedores da Polymarket são *market makers* e combina exatamente os dois ecossistemas que você já estudou (EVM/Polygon + Hyperliquid).
* **Principal modo de falha:** Baixa capacidade/profundidade nos mercados cripto não-esportivos da Polymarket, concorrência crescente de MMs profissionais nesses mercados específicos, risco de *pin risk* (delta explode perto do *strike* no vencimento) e erro de resolução/oráculo (UMA).
* **Teste *kill-fast* (R$ 0):** Gravar por 7–14 dias o `l2Book` de 10–20 mercados cripto da Polymarket sincronizado com `allMids` da Hyperliquid e a *IV* pública (ex.: Deribit). Medir: (a) frequência e amplitude da discrepância `mid_polymarket − preço_justo_digital`; (b) profundidade executável em dólares; e (c) se o ganho teórico sobrevive ao custo de *rebalance* do *delta-hedge* e ao *adverse selection* nos 5–60 s após cada preenchimento.

---

### Vetor 2 — Arbitragem Combinatória *Cross-Market* na Polymarket (Restrições Lógicas, não apenas $\sum P < 1$)

* **Mecanismo:** A arbitragem trivial dentro de um único mercado NegRisk ($\sum P(\text{YES}_i) < 1$) hoje tende a ser muito disputada por bots rápidos. A camada menos explorada é a **inconsistência lógica entre mercados separados** (condições diferentes no contrato `ERC-1155` que obedecem a desigualdades matemáticas obrigatórias):
* *Monotonicidade temporal:* `P(evento até março)` não pode ser maior que `P(evento até junho)`;
* *Monotonicidade de strike:* `P(BTC > 120k)` não pode ser maior que `P(BTC > 110k)`;
* *Implicação composta:* `P(A e B)` não pode superar `min(P(A), P(B))`.


* **Quem paga:** Fluxo emocional isolado em um mercado específico que desloca o livro antes que os mercados irmãos se ajustem.
* **Principal modo de falha:** Liquidez rasa demais para justificar o esforço, capital travado até o vencimento (baixando o APR efetivo mesmo com lucro garantido — o custo de oportunidade contra o HLP pode matar a tese!), e risco de redação sutilmente diferente nas regras de resolução dos dois mercados (o que quebra a equivalência lógica).
* **Teste *kill-fast* (R$ 0):** Mapear manualmente 20–30 pares/grupos de mercados com relação lógica estrita (mesma fonte de resolução) e gravar snapshots do `l2Book` por 7 dias. Calcular o **retorno anualizado sobre capital travado** (não só o spread bruto) nas janelas que duram mais de 5–10 s. Se a soma de oportunidades não passar do HLP ou o capital ficar travado meses por 1%, matar rápido.

---

### Vetor 3 — LP Concentrado + *Delta-Hedge* em Perps (Colheita de Taxas DEX vs. LVR)

* **O que você provavelmente não viu:** Vocês testaram *funding carry* puro (deu 5,9% a.a.) e concluíram corretamente que o HLP ganha colhendo fluxo. O equivalente acessível a um desenvolvedor solo de "ser um mini-HLP" sem precisar de co-localização sub-milissegundo é **fornecer liquidez concentrada (CLMM/DLMM) em pools de alta relação `Volume / TVL` (na HyperEVM ou na Solana — Meteora DLMM / Orca) e neutralizar o delta do inventário operando *maker* nos perps da Hyperliquid**.


* **Mecanismo e quem paga:** Em vez de prever se `SOL` ou `HYPE` vai subir, você vende volatilidade de curto prazo (LVR — *Loss-Versus-Rebalancing*) em troca de **taxas de swap de varejo/roteadores na DEX + eventual *funding* positivo na perna vendida do perp**. A equação econômica é clara e mensurável:

$$\text{Resultado Líquido} = \text{Taxas de Swap da Pool} + \text{Funding do Perp} - \text{LVR (variância realizada)} - \text{Custo de Rebalanceamento do Hedge}$$


* **Por que foge dos erros anteriores:** É estruturalmente análogo ao HLP (fluxo mecânico de taxas, não previsão direcional), funciona melhor em pares com volume alto e dispersão de liquidez na HyperEVM/Solana, e **escala para milhões de TVL** — encaixando perfeitamente na sua visão de Vault `ERC-4626` em USDC.


* **Principal modo de falha:** Em choques de volatilidade violenta, o LVR (gama negativa) supera as taxas coletadas; a piscina sai da faixa (*out of range*) exigindo rebalanceamento caro; ou o *funding* fica negativo justamente quando você precisa ficar *short* no hedge.
* **Teste *kill-fast* (R$ 0):** Usar dados públicos históricos (snapshots horários/diários de `volume`, `TVL`, `fee tier` de pools como `HYPE/USDC` ou `SOL/USDC` + suas velas/funding da Hyperliquid já em disco) para simular o balanço `Taxas − LVR − Custo de Hedge` em 2–3 larguras de faixa fixas ao longo de 6–12 meses, comparando diretamente contra **100% HLP** (e verificando quais pares e regimes têm `Fee/TVL` suficiente para bater a variância realizada).

---

### Vetor 4 — Short Orientado por *Token Unlocks* / Inflação Real de Oferta (Evolução Causal de `D-019`/`D-020`)

* **O que você provavelmente não viu:** Em `D-019`/`D-020`, você já provou que vender altcoins contra líderes teve um sinal forte na ponta vendida (+36 pp) e proteção em quedas (−24% vs. −68%), mas o critério **"posição 31–70 por volume"** era cego demais.


* **Mecanismo e quem paga:** Trocar "ranking de volume" por um **catalisador mecânico verificável *point-in-time***: calendário de **desbloqueios de cliff (*cliff unlocks*) relevantes** (ex.: liberação de VCs/equipe/investidores $\ge 2\%$–$5\%$ da oferta circulante) e/ou altcoins com **taxa anualizada de diluição (*emissions*) extrema** e relação `MCap / FDV` muito baixa, pareadas em *short* contra líderes líquidos (`BTC` / `ETH` / cesta de líderes) em execução *maker*. Quem paga é o desequilíbrio estrutural de oferta criado por investidores iniciais liquidando posições com custo base ínfimo.
* **Atenção adversarial obrigatória:** Como o calendário de unlocks é público, o mercado frequentemente **antecipa a queda** (caindo entre $T-21$ e $T-3$ dias) e dá ***short squeeze* no dia do unlock** quando o *funding* fica muito negativo. Por isso, a hipótese precisa testar janelas separadas (pré-unlock vs. pós-unlock) **incluindo o custo real de *funding* pago na perna vendida** (usando o seu dataset 2023–2026 da Hyperliquid que já inclui delistadas).


* **Principal modo de falha:** *Funding* negativo severo comer o lucro da queda; *short squeezes* coordenados por formadores de mercado antes do unlock; ou falta de histórico *point-in-time* limpo de unlocks (se os dados de unlock forem reconstruídos com viés retrospectivo, o teste perde validade).
* **Teste *kill-fast* (R$ 0):** Cruzar eventos históricos de *cliff unlocks* de 2024–2026 (verificando fontes públicas de calendário histórico sem vazamento) com os 27,2 MB de velas e *funding* da Hyperliquid que você já tem em disco. Regra dura: só faz sentido se superar claramente o Sharpe 0,55 de G1/G2 e mantiver consistência entre anos.



---

### Vetor 5 — *Volatility Risk Premium* (VRP) / Colheita Sistemática de Prêmio de Volatilidade (Opções × Perps Hyperliquid)

* **O que você provavelmente não viu:** Toda a sua pesquisa na Hyperliquid operou apenas **ativos lineares (delta 1)**. O prêmio de risco mais documentado historicamente em cripto (além de *market making*) é a diferença entre **Volatilidade Implícita (IV)** paga pelo varejo em opções e **Volatilidade Realizada (RV)** subsequente — o *Volatility Risk Premium* (VRP).
* **Mecanismo e quem paga:** Vender volatilidade de forma **delta-hedged** (ex.: *strangles* curtos ou *iron condors* com asas compradas para travar a cauda esquerda, hedgiando delta no perp), **ou** operar a reversão de **regime de compressão de volatilidade** (comprar opções/convexidade apenas quando `IV` cai para percentis extremos baixos — o que se aproxima do comportamento do vault `+convexity` que você observou na wiki).


* **Principal modo de falha:** Risco de cauda extrema (um único evento tipo FTX/COVID sem asa comprada destrói anos de ganho, exatamente como nas quebras de vaults em `D-027`); spreads largos em opções ilíquidas; fragmentação de margem (opções líquidas hoje estão concentradas fora da Hyperliquid, como na Deribit, o que complica custódia *on-chain* não-custodial para um Vault).


* **Teste *kill-fast* (R$ 0):** Baixar histórico gratuito de índices de IV (ex.: DVOL/Deribit) vs. RV de BTC/ETH em 2023–2026 e simular uma estrutura com perda máxima travada (*iron condor* ou *put spread* delta-hedged) com custos conservadores de spread de opção.

---

### Vetor 6 — Convergência de Resolução (*Bonding* Objetivo) na Polymarket + Filtro de Disputa

* **Mecanismo:** Em vez de tentar acertar eventos incertos (como na `D-025`), comprar apenas resultados **já objetivamente definidos ou com probabilidade próxima de certeza** (ex.: faixa 95¢–98,5¢ nas horas/dias finais antes da liquidação) onde vendedores impacientes aceitam desconto para liberar `USDC` imediatamente em vez de esperar o período de desafio do oráculo UMA.
* **Por que é diferente:** Funciona como "desconto de recebíveis de curtíssimo prazo" (*receivables factoring* de liquidação), e **não** como aposta direcional — exigindo filtro determinístico rígido para **excluir qualquer mercado com redação subjetiva** (onde uma única disputa perdida a $0 apaga dezenas de operações).
* **Principal modo de falha:** Risco de cauda assimétrica (um único erro de interpretação de regra ou surpresa real em evento "98% certo" causa perda de −98%); competição comprimindo o desconto para menos do que o retorno equivalente do HLP; liquidez insuficiente no book.
* **Teste *kill-fast* (R$ 0):** Usar histórico público de mercados resolvidos da Polymarket filtrados estritamente para critérios objetivos (ex.: fechamento de preço cripto, datas oficiais verificáveis), medindo taxa real de reversão após cruzar 95¢–98¢, tempo médio até resgate e APR efetivo sobre capital travado (incluindo os eventos que viraram para $0).

---

## 3. Matriz de Priorização (Sem perder de vista a barra do HLP)

Na sua própria wiki, o HLP ficou registrado como a barra mínima de retorno ajustado ao risco (**+17,2% a.a., Sharpe 2,48, queda < 1%** no recorte testado). Qualquer motor novo que entregue menos que isso com mais risco não justifica construir um produto do zero.

| Vetor | Fonte do Retorno (Quem paga?) | Alinhamento com Meta de Vault/TVL | Dificuldade de Engenharia | Custo/Tempo do 1º Teste *Kill-Fast* | Prioridade Sugerida |
| --- | --- | --- | --- | --- | --- |
| **V1. Opções Binárias + Hedge (Polymarket × HL)** | Varejo pagando spread/erro de precificação + *Maker Rewards* | Média (*Capped Vault* — centenas de milhares de TVL) | Média-Alta (precificação + 2 venues) | R$ 0 · ~7–14 dias de captura `l2Book` | **1ª (mais original e menos saturada)** |
| **V3. LP Concentrado + Delta-Hedge (DEX × HL)** | Fluxo de swap de varejo/roteadores na DEX | **Altíssima** (escala para milhões em USDC na HyperEVM/Solana) | Média (matemática CLMM/DLMM + rebalanceamento) | R$ 0 · Offline em poucos dias (dados públicos de pools + HL) | **2ª (maior capacidade de escala)** |
| **V4. Short por *Token Unlocks* / Diluição Real** | Venda forçada de VCs/emissões + *funding* | Alta (opera direto na HyperCore em 1×) | Baixa (reusa dataset 2023–2026 já em disco) | R$ 0 · Offline (depende de base histórica limpa de unlocks) | **3ª (teste mais barato/rápido)** |
| **V2. Arb Combinatória *Cross-Market* (Polymarket)** | Ineficiência entre livros irmãos em picos emocionais | Baixa-Média (capacidade estreita + capital travado) | Média (mapeamento lógico + monitoramento) | R$ 0 · ~7 dias de snapshot `l2Book` | **4ª** |
| **V6. *Bonding* de Resolução Objetiva (Polymarket)** | Desconto por impaciência antes do resgate UMA | Baixa-Média (capacidade limitada + risco de cauda) | Baixa | R$ 0 · Offline em mercados resolvidos | **5ª** |
| **V5. VRP / Opções Delta-Hedged** | Prêmio de volatilidade (IV > RV) | Baixa no curto prazo (liquidez fora da HyperEVM) | Alta (gestão de gregas e cauda) | R$ 0 · Offline via API pública Deribit | **6ª** |

(Observação sobre dois itens já registrados na sua wiki que não precisam virar frentes novas agora: **Força Relativa Assimétrica Lenta + Maker** já está mapeada na wiki sobre os 27,2 MB em disco caso queira dar o golpe final nessa família; e **Confluência Rara + Especialista por Ativo** poderá ser checada a custo R$ 0 direto nos logs de 30 dias da `v5b`/`v6` em 20/01/2027.)

---

## 4. O ponto cego estratégico (a pergunta mais importante de todas)

Lendo `estrategia-negocio-cascata-escolhas.md` e `camada-defi-realtime-hyperliquid.md`, fica evidente uma tensão que vale enfrentar com total honestidade:

Você colocou como meta pessoal construir uma receita recorrente acima de **US$ 20.000/mês**, mas está tratando **"descobrir um alpha proprietário inédito que bata o HLP"** como único caminho para chegar lá. Só que a sua própria pesquisa já mostrou um fato poderoso:

* **Na camada de *alpha* puro**, 99% das estratégias direcionais morrem fora da amostra, e até os *User Vaults* da Hyperliquid perdem dinheiro no agregado.


* **Na camada de infraestrutura DeFi (`Modelo 1` da sua própria wiki — Wrapper Líquido `ERC-4626/7540` + Mercado de Crédito/*Looping* na HyperEVM)**, já existe um motor comprovado com mais de US$ 135 mi de TVL e Sharpe > 2 (**o próprio HLP**, além de futuros grandes vaults auditáveis).



Ou seja, existe um **Vetor 7 (Infraestrutura / DeFi Yield Layer)** que não depende de adivinhar o próximo trade:

* Construir **infraestrutura sobre motores que já funcionam** (cota líquida composável / automação de *looping* seguro / *Builder Code* com guardas de risco reais), onde você captura taxa de protocolo/volume/curadoria sem ficar preso na esteira infinita de tentar inventar um novo *alpha* direcional toda semana.
* *Atenção:* antes de cogitar qualquer camada sobre o HLP na HyperEVM, seria obrigatório verificar o cenário competitivo atual na HyperEVM (para não construir um wrapper que já tenha líder dominante com liquidez estabelecida) e checar viabilidade técnica/custodial de resgates e oráculos (`HyperCore → HyperEVM`).

---

## Próximo passo sugerido (sem quebrar sua disciplina)

1. **Manter `v5b` e `v6` intocadas até a leitura oficial de 20/01/2027** (respeitando `D-012`/`D-013`).


2. **Escolher no máximo 1 vetor ortogonal** para uma sonda *kill-fast* R$ 0 pré-registrada agora — para não diluir foco em 5 frentes ao mesmo tempo. Se o objetivo for **maior potencial de escala em Vault USDC**, comece pelo **Vetor 3 (LP Concentrado + Delta-Hedge)** ou pelo **Vetor 4 (Short por *Token Unlocks* usando o dataset já em disco)**; se o objetivo for explorar o **nicho menos arbitrado onde sua vantagem técnica brilha**, comece pelo **Vetor 1 (Precificação de Opções Binárias na Polymarket × Hyperliquid)**.

Qual desses vetores (V1, V3, V4 ou checar o espaço competitivo da camada DeFi/HyperEVM) faz mais sentido para você puxar o primeiro protocolo *kill-fast* pré-registrado?