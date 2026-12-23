---
titulo: "Arquitetura do Sistema"
tipo: wiki
status: draft
atualizado: 2026-12-07
decisoes: [D-001]
supersede: []
---

# Arquitetura do Sistema

A arquitetura proposta distribui observação, inteligência e risco off-chain, com execução Solana e proteções on-chain ainda a definir.

**Hub:** mapa dos componentes; o detalhamento técnico abaixo não está selado.

## Fluxo proposto
```text
Dados Solana → decodificação/ALTs → grafo e qualificação → sinal
                                                        ↓
Registro/avaliação ← confirmação ← execução ← sizing e risco
                                      ↓
                        programa de proteção → DEX/pool
```

O diagrama organiza a proposta da fonte. Os formatos de eventos, interfaces e persistência ainda não foram aprovados.

## Seis responsabilidades
| Componente | Responsabilidade | Tecnologia sugerida por Maximus |
|---|---|---|
| Ingestão | Observar transações/contas e resolver endereços | Rust/Tokio, Yellowstone gRPC ou LaserStream |
| Grafos e sinais | Relacionar financiamento, qualificar carteiras e detectar fluxo | Rust, grafo em memória; PostgreSQL/ClickHouse e Redis citados |
| Simulação e risco | Estimar execução, exposição e tamanho | Matemática local das curvas/pools |
| Execução | Montar, enviar e acompanhar ordens | Versioned transactions, SWQoS e Jito citados |
| Proteção on-chain | Verificar condições de swap, posição e limites de custódia | Native Rust; exemplos PositionGuard e SessionVault |
| Telemetria e validação | Guardar sinais, atrasos, custos e resultados | Shadow mode e histórico de operações |

## Fronteiras ainda abertas
O primeiro exemplo usa contas de tokens pertencentes à carteira executora. O segundo transfere a custódia para uma PDA de sessão. Não são dois módulos já integrados: têm autoridades, contas e instruções diferentes. O segundo não apresenta venda pelo bot.

Também há diferença entre pools AMM com WSOL e a curva inicial do Pump.fun com SOL nativo. Não existe caminho completo de compra, venda, pausa e recuperação aprovado para nenhum dos dois universos.

## Decisão e proposta
D-001 fixa o produto e a separação conceitual entre inteligência off-chain e propostas de proteção on-chain. Não fixa bancos de dados, framework, hospedagem ou programas próprios. Não há justificativa nesta ingestão para instalar toda a stack sugerida antes de validar a necessidade de cada componente.

## Fonte
- [Primeira conversa com Maximus](../raw/processed/first-conversation-maximus.md), linhas 540–549 e 565–1062; [D-001](../DECISIONS.md).

## Páginas relacionadas
- [Ingestão de Dados Solana](ingestao-dados-solana.md)
- [Funding Graph](funding-graph.md)
- [Gestão de Risco](gestao-risco.md)
- [Execução e Liquidez](execucao-liquidez.md)
- [PositionGuard](position-guard.md)
- [SessionVault](session-vault.md)
- [Validação em Shadow Mode](validacao-shadow-mode.md)
- [Motor Consolidado Multi-Bloco e Empilhamento de Yield — Hyperliquid](motor-consolidado-multibloco-hyperliquid.md)
- [Mercados de Previsão (Polymarket) e Visão Multichain de Motores](mercados-predicao-multichain.md)
