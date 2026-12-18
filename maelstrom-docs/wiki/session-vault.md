---
titulo: "SessionVault — Custódia e Limites de Gasto"
tipo: wiki
status: draft
atualizado: 2026-12-07
decisoes: []
supersede: []
---

# SessionVault — Custódia e Limites de Gasto

O segundo programa ilustrativo separa a chave quente da custódia e contabiliza gasto de WSOL por compra e por janela de slots.

**Hub:** fronteira proposta entre automação e capital sob autoridade fria.

## Modelo apresentado
`SessionCircuitBreaker` usa uma PDA `[b"session", bot_pubkey]`, com discriminador `SESSGRD1` e 81 bytes. Guarda bot, bump, máximo por trade, máximo por janela, duração e estado de gasto da janela. Contas SPL de WSOL e tokens pertencem à PDA. `COLD_OWNER` é hardcoded e aparece como placeholder na fonte.

| Instrução | Função no exemplo |
|---|---|
| `OP_INIT_SESSION` | Carteira fria cria sessão com limites |
| `OP_BOT_BUY` | Bot assina compra por CPI usando autoridade da PDA; compara saldos e atualiza gasto |
| `OP_OWNER_WITHDRAW` | Carteira fria saca WSOL para uma conta própria |

A janela reseta quando `current_slot >= window_start_slot + window_slots`; não é, por si só, um limite diário ou uma janela móvel. Compras dentro da mesma sessão compartilham o estado gravável e serializam. Sessões distintas permitem particionar trabalho, mas também particionam o orçamento de risco.

## Validações propostas
SPL clássico com autoridades de mint/freeze revogadas; DEX executável em allowlist; contas de tokens pertencentes à PDA; máximo por trade e gasto acumulado na janela; bloqueio de passagem da conta de sessão como writable para a CPI.

## Lacunas do ciclo completo
- Há uma incompatibilidade de privilégios no caminho de compra apresentado: a sessão precisa ser gravável para atualizar o gasto, mas sua passagem gravável entre as contas da DEX é rejeitada. Ela também precisa participar da CPI como autoridade. Repetir a mesma conta como readonly não contorna o bloqueio, pois os privilégios das contas duplicadas são unificados na transação. O exemplo precisa ser corrigido antes de demonstrar esse fluxo de compra.
- O exemplo não tem instrução de venda pelo bot nem saque dos tokens comprados; só compra e saque de WSOL pelo owner.
- Não apresenta revogação/pausa de sessão, alteração de limites ou rotação da chave fria.
- Não integra o marcador anti-compra duplicada do PositionGuard.
- Não implementa o cofre de SOL nativo sugerido para a curva inicial do Pump.fun.
- Não mede PnL, perda diária ou sequência de stops. Limitar compras não impede perdas dentro do orçamento ou em janelas seguintes.

## Limite da alegação de blindagem
A fonte afirma que comprometer a VPS não permite drenar capital. O exemplo pretende restringir transferências diretas, mas assinar chamadas de DEX com limites de gasto e mínimo de recebimento fornecido pelo bot ainda permite decisões econômicas ruins. A segurança depende de quais instruções, contas e destinos são autorizados, além da allowlist. A blindagem não está comprovada.

## Testes sugeridos na fonte
Saque pelo bot deve falhar; alvo de CPI não permitido deve falhar; sessão writable na CPI deve falhar; compras devem respeitar a soma por janela e reset de slots. O exemplo 1 SOL/trade, 2 SOL/janela e 100 slots é apenas fixture sugerida, não configuração aprovada.

## Fonte
- [Primeira conversa com Maximus](../raw/processed/first-conversation-maximus.md), linhas 565–1062 e 1237. Lacunas e distinção gasto/perda são análise documental, sem compilação ou auditoria.

## Status D-005

A [Política de Risco D-005](../plans/2026-12-09-risk-policy.md) exige que os limites de gasto, o caminho de venda e o kill-switch estejam implementados, testados e auditados antes de qualquer produção. Esta página continua sendo proposta; a lacuna de privilégios e a ausência de venda pelo bot não foram resolvidas.

## Páginas relacionadas
- [PositionGuard](position-guard.md)
- [Gestão de Risco](gestao-risco.md)
- [Saídas e Desrisco](saidas-desrisco.md)
- [Execução e Liquidez](execucao-liquidez.md)
