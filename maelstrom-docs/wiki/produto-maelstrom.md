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
