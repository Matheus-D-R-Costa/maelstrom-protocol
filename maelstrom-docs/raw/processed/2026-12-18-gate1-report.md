# Gate 1 — triagem gratuita das carteiras candidatas

## Resultado

**INCONCLUSIVO — PARAR antes do Gate 2.** Nenhuma candidata passou pela triagem de perfil e fonte com o orçamento e os dados disponíveis. O projeto permanece formalmente encerrado em D-007/D-009; não houve Gate 2, coleta contínua, bot, transação, capital ou custo pago.

## Execução

- Executado em 2026-12-18, das ~16:50 às ~16:52 UTC; cerca de 1,5 min ativos.
- **11 chamadas HTTP gratuitas**, serializadas com pausa de ~1,2 s:
  - 8 `getSignaturesForAddress`;
  - 3 `getTransaction`;
  - **0 HTTP 429**, 0 retries, 0 custos.
- Todas as chamadas e retornos estão em [initial-rpc.json](2026-12-18-gate1/initial-rpc.json), [primary-probe.json](2026-12-18-gate1/primary-probe.json) e [first-anterior-page.json](2026-12-18-gate1/first-anterior-page.json).
- Não foram realizadas consultas de metadados adicionais, RPC pago, indexação ou assinatura.

## Resultado por candidata

| Carteira | Chamadas | Observação da fonte |
|---|---:|---|
| `2Mpbv…7Fuzv` | 5 | Duas páginas de `getSignaturesForAddress`: 1.000 e 135 assinaturas; a página anterior retornou 0. Cobertura observada ~11 dias (2026-12-07 a 2026-12-18), abaixo dos ≥14 dias exigidos. 1 `getTransaction` local, sucesso. |
| `Bwdh1…zHuNc` | 3 | Primeira página com 1.000 assinaturas cobrindo ~18 dias; 1 amostra de 3 assinaturas e 1 `getTransaction`, sucesso. Sem validação de histórico completo, transfers ou pool. |
| `35oQz…UqgCo` | 3 | Primeira página com 804 assinaturas cobrindo ~33 dias; 1 amostra de 3 assinaturas e 1 `getTransaction`, sucesso. Sem validação de histórico completo, transfers ou pool. |

As três transações consultadas estavam presentes, sem erro no `meta`: a compra local da primeira tinha fee de 22.500 lamports; as amostras das outras duas tinham fee de 10.000 lamports. Isso prova apenas que `getTransaction` respondeu para três assinaturas, **não** valida 30 assinaturas nem o histórico das carteiras.

## Por que não passou

1. **Fonte/horizonte:** a primeira candidata não alcançou 14 dias recuperáveis no endpoint público dentro do orçamento; as outras duas tiveram amostragem mínima. O resultado positivo é que o endpoint respondeu sem 429 em 11 chamadas, mas não foi demonstrada uma rota gratuita com 14–30 dias completos para todas as candidatas.
2. **Universo:** existem apenas **3 endereços escolhidos após destaque de performance**, não ≥10 carteiras definidas point-in-time. As três não são uma população que permita selecionar por regra antes do período futuro; escolher vencedoras conhecidas criaria viés.
3. **Perfil copiável:** não há, nesse orçamento, transferências, saldos iniciais, inventário de posições, histórico de pools ou estado de liquidez para medir:
   - hold completo das posições;
   - impacto próprio das entradas;
   - se as entradas são pós-migração em pools com liquidez;
   - se as vendas são proporcionais e copiáveis.
4. **Amostra:** foram consultadas 3 transações, não ≥30 assinaturas contra transações primárias (≥10 por candidata). O requisito de ≥95% de recuperação não foi testado.
5. **Custo:** OPEX de caixa da rota permanece R$ 0; não se contratou nada. Isso não é estimativa de lucro nem viabilidade de produção.

## Interpretação

A triagem **não provou que as carteiras são incopiáveis** nem que existe uma estratégia lucrativa. Provou apenas que, com o teto atual de 5 chamadas iniciais por candidata e sem uma população point-in-time, não há evidência suficiente para selecionar candidatas e avançar.

Por regra do plano, `INCONCLUSIVO` interrompe o avanço. **Gate 2 não deve ser executado** e não se autoriza coleta, bot, capital ou provedor pago. O registro de que o endpoint gratuito respondeu a páginas iniciais sem 429 fica para uma futura triagem que tenha orçamento/universo definidos; não altera D-007/D-009 automaticamente.
