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
