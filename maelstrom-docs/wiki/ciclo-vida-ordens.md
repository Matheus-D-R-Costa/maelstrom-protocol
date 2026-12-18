---
titulo: "Ciclo de Vida e Reconciliação de Ordens"
tipo: wiki
status: draft
atualizado: 2026-12-07
decisoes: []
supersede: []
---

# Ciclo de Vida e Reconciliação de Ordens

Uma intenção, suas transações e a posição efetiva devem ser reconciliadas separadamente, inclusive quando o sinal morre ou a confirmação demora.

**Hub:** proposta para evitar compras duplicadas e posições desconhecidas; não há máquina de estados implementada.

## Entidades e estados candidatos
`intent_id` identifica a intenção; uma ou mais assinaturas identificam tentativas. O sinal não é uma transação, e a transação não é o livro da posição.

| Entidade | Estados ilustrativos |
|---|---|
| Sinal | ativo, invalidado, expirado |
| Ordem/tentativa | reservada, transmitida, confirmação incerta, sucesso, falha incluída, expirada sem inclusão comprovada |
| Posição | aberta, saída pendente/parcial/incerta, encerrada, baixa contábil com resíduo |

Separar esses estados é mais preciso que uma única cadeia linear. Transições, persistência após crash e contexto de confirmação ainda precisam de desenho/testes.

## Regras propostas
- Reservar capital e exposição antes de enviar; incluir ordens reservadas/incertas no orçamento, não só posições preenchidas.
- Invalidar antes de enviar impede nova transmissão. Depois de enviada, invalidação não retira a transação da rede.
- Se uma compra invalidada em voo preencher, reconhecer posição e aplicar a política de saída de emergência candidata; não ignorar o saldo.
- Timeout local não é prova de falha ou expiração.
- Rebroadcast dos mesmos bytes assinados não cria nova tentativa econômica na cadeia canônica. Alterar blockhash, limites ou taxas gera outra assinatura; não cancela a primeira.
- Nova assinatura para a mesma intenção exige reconciliação da anterior ou exclusividade on-chain explícita e demonstrada. Durable nonce/intent guard foram mencionados como opções, não aprovados ou implementados.

## Reconciliação
Usar assinatura e metadados específicos (`meta.err`, `meta.fee`, pre/postBalances e pre/postTokenBalances), slot, contexto RPC e finalização. Saldo atual da ATA é auditoria auxiliar, não prova de que uma transação específica ocorreu ou deixou de ocorrer.

Com recent blockhash, a expiração depende do lastValidBlockHeight; a consulta de status precisa de cobertura/contexto. Uma resposta nula em cache recente não demonstra ausência no histórico. Não confundir altura de bloco com slot. Se operar antes da finalização, definir como reconciliar a visão operacional com a cadeia final.

Falhas incluídas, drops, preflight e sucesso têm efeitos financeiros diferentes. Taxas/tips devem vir de execução/mecanismo real, não regra universal de cobrança.

## Falhas a verificar no futuro
Reinício após envio sem confirmação; stream atrasado; RPC defasado/cache sem assinatura; preenchimento após invalidação; duas assinaturas válidas para mesma intenção; saída parcial com retry pendente; resíduo físico após baixa. São cenários de teste propostos, não testes já executados.

## Fonte
- [Rodada 3 — síntese](../raw/processed/2026-12-07-maximus-rodada-3-sintese.md), estados e falhas; [Rodada 4 — síntese](../raw/processed/2026-12-07-maximus-rodada-4-sintese.md), correção de reconciliação.
- [Solana — getSignatureStatuses](https://solana.com/docs/rpc/http/getsignaturestatuses) e [confirmação/expiração](https://solana.com/developers/guides/advanced/confirmation), consultados nesta sessão para os pontos de cache e expiração, não para validar uma implementação.
- [Revisões do assistente](../plans/2026-12-07-revisoes-rodadas-2-a-4.md). Nenhuma estratégia de nonce ou compromisso RPC foi selada.

## Páginas relacionadas
- [Execução e Liquidez](execucao-liquidez.md)
- [Contabilidade de Posições e Resíduos](contabilidade-posicoes.md)
- [Saídas e Desrisco](saidas-desrisco.md)
- [Ingestão de Dados Solana](ingestao-dados-solana.md)
- [Gestão de Risco](gestao-risco.md)
