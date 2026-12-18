# Maelstrom — desenho documental aprovado

## Intenção
Preparar o segundo cérebro e ingerir a primeira conversa com Maximus antes de desenvolver o sistema. O fundador confirmou em 2026-12-07 que vamos construir um copy trading de memecoins na Solana orientado por grafos, acumulação e gestão de risco, com inteligência off-chain e propostas de proteção on-chain.

## Abordagens
- **Adaptação do Adrix — aprovada:** reutilizar organização, frontmatter, rastreabilidade e verificações gerais, com decisões próprias do Maelstrom.
- Cópia literal: rejeitada porque importa regras e decisões financeiras de outro projeto.
- Estrutura nova: dispensada porque a organização documental existente já atende à necessidade.

## Desenho
`DECISIONS.md` registra decisões explícitas e pendências; `README.md` explica o fluxo; `index.md` navega pelas páginas; `log.md` preserva o histórico. A wiki contém uma ideia por página, fontes e links relativos. `raw/processed/` mantém a conversa integral após a ingestão. Os planos ficam nesta pasta para preservar o contexto da execução.

O linter existente será adaptado para Maelstrom, mantendo verificações gerais e exigindo `supersede`. Um teste de regressão pequeno comprovará caminhos e detecção de problemas.

## Critérios de conteúdo
- Selar somente decisões explícitas do fundador, com evidência; propostas de Maximus permanecem propostas.
- Preservar a evolução da conversa, conflitos e lacunas: WSOL versus SOL nativo, posição versus sessão, limites de gasto versus perda e ausência de venda no exemplo SessionVault.
- Números de retorno, probabilidades, custos, compute e thresholds sem comprovação apresentada são hipóteses atribuídas à fonte.
- Propostas ativas na wiki não equivalem a implementação aprovada ou entregue; propostas técnicas ainda não aprovadas ficam `draft`.

## Entrega e limites
Base documental funcional, páginas atômicas interligadas, fonte arquivada sem alteração e lint estrito passando. Não inclui implementar bot, programas Solana, contratar provedores ou comprovar rentabilidade. O objetivo de construir o produto está confirmado; o desenho executável de software será trabalho posterior.

## Aprovação
O usuário aprovou a abordagem apresentada e reafirmou o produto em 2026-12-07. Evidência registrada no [log](../log.md). Escolha operacional: implementação documental direta nesta sessão e revisão final independente.
