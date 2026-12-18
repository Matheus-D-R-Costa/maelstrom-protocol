---
titulo: "PositionGuard — Proteção de Posição"
tipo: wiki
status: draft
atualizado: 2026-12-07
decisoes: []
supersede: []
---

# PositionGuard — Proteção de Posição

O primeiro programa ilustrativo propõe validar o mint, limitar o resultado do swap e marcar uma posição por autoridade e token.

**Hub:** proposta de proteção, sem implementação compilada ou auditada.

## Modelo apresentado
`GuardedMemecoinRouter`, em Native Rust, usa contas SPL pertencentes à carteira executora e uma PDA com seeds `[b"pos", authority, token_mint]`. O marcador de 97 bytes guarda discriminador `POSGRD01`, bump, autoridade, mint, WSOL gasto, tokens recebidos e slot de entrada.

| Instrução | Intenção |
|---|---|
| `guarded_buy` | Checar autoridade/mint/DEX, medir saldos antes/depois, exigir `max_wsol_in` e `min_tokens_out`, criar marcador |
| `guarded_sell` | Validar marcador e DEX, exigir `min_wsol_out`, permitir fechar marcador e recuperar rent |

O exemplo exige SPL Token clássico, mint inicializado e autoridades de mint/freeze revogadas. Bloqueia Token-2022 por owner e tamanho; isso é uma política proposta de compatibilidade, não conclusão de que todo Token-2022 é malicioso.

## O que o exemplo pretende proteger
Recusar compra duplicada enquanto a PDA existir, validar contas SPL e destino de CPI por allowlist, rejeitar swaps fora dos limites de saldo e tratar PDA pré-financiada com transfer/allocate/assign. O fechamento zera dados e lamports, reduz o tamanho e reatribui o owner.

## Limites e lacunas observáveis
- O programa não faz custódia fria: as contas de token pertencem à autoridade executora. O detentor dessa chave pode operar fora do wrapper.
- Fechar o marcador permite futura compra do mesmo mint; não é uma proibição permanente de reentrada.
- O fechamento é solicitado por flag e não demonstra que o saldo do token foi zerado. A venda não atualiza os valores históricos de entrada para refletir parciais.
- A fonte promete paralelismo cross-mint, mas o exemplo compartilha contas graváveis como autoridade e WSOL. PDAs distintas não eliminam toda contenção.
- Revogar mint/freeze e usar allowlist não comprova que um token é economicamente seguro, que há liquidez ou que qualquer payload de DEX é aceitável.

Há chaves placeholder no código e nenhum resultado de testes ou benchmark anexado. Os vetores listados pela fonte são intenções de proteção, não garantias verificadas nesta ingestão.

## Testes sugeridos na fonte
Mints com autoridades, programa de token incompatível, contas falsas, pré-financiamento de PDA, fechamento/reenvio de lamports, violação de limites, corrida de compras no mesmo mint e contenção entre mints. A integração com custódia de sessão ainda precisa de desenho próprio.

## Fonte
- [Primeira conversa com Maximus](../raw/processed/first-conversation-maximus.md), linhas 28–518: código e alegações originais preservados integralmente. Limites acima são leitura documental do exemplo, não auditoria de segurança.

## Status D-005

A [Política de Risco D-005](../plans/2026-12-09-risk-policy.md) exige auditoria e testes de integração antes de qualquer produção. Esta página continua sendo proposta; o exemplo não foi compilado nem auditado.

## Páginas relacionadas
- [SessionVault](session-vault.md)
- [Gestão de Risco](gestao-risco.md)
- [Execução e Liquidez](execucao-liquidez.md)
- [Saídas e Desrisco](saidas-desrisco.md)
