# Maximus — Corrigenda da Rodada 1 (síntese)

## Proveniência e limites
Registro por síntese elaborado pelo assistente em 2026-12-07 a partir da mensagem do fundador que começa por “1. Corrigenda objetiva das afirmações anteriores”. É uma resposta atribuída a Maximus no chat, recebida depois da devolutiva da Rodada 1 e antes da Rodada 2. **Não é transcrição literal nem exportação do original.** O texto integral permanece na conversa; este arquivo preserva os pontos de planejamento e suas ressalvas para consulta documental.

Os blocos de proposta abaixo sintetizam a posição de Maximus nessa mensagem, não aprovação do fundador ou verificação independente. Notas editoriais identificam revisões posteriores sem atribuí-las a Maximus; o [registro separado](../../plans/2026-12-07-revisoes-rodadas-2-a-4.md) reúne essas revisões.

## 1. Correções declaradas
- Artigo arXiv:2601.08641v2: retira “aproximadamente 4.000”, reconhece 6.000 projetos e ausência de subconjunto verificado de 4.000. Os 3% vêm do modelo determinístico da curva Pump.fun com alvo exógeno e replicação imediata de mesma quantidade. Não demonstram latência real, crowding, reação do alvo, outro tamanho, AMMs pós-migração, prioridade/tips/reverts ou capital real. O detalhamento de eventuais taxas em A.6 é deixado por Maximus para conferência.
- Solidus Labs: informa não ter consulta web ativa para verificar URL/PDF e não fornece link fabricado. Cita título *2025 Solana Rug Pulls and Pump-and-Dumps Report*, maio/2025, domínio `soliduslabs.com`, e repete recorte jan/2024–mar/2025, mais de 7 milhões Pump.fun/98,6% e aproximadamente 388 mil Raydium V4/93%, **pendentes de conferência primária**. Não atribui essas taxas ao universo filtrado do Maelstrom.
- Retira inexistência absoluta de evidência pública auditada. Formula que, nas fontes revisadas e sem busca exaustiva, não dispõe dessa evidência para o produto.
- Reconhece que mesmo slot não implica atomicidade ou MEV e que drift não equivale a atraso. Avaliação conjunta: observação–inclusão, ordenação intrasslot, custos e resultado de portfólio. Uma modalidade lenta pode ser descartada sem refutar uma estratégia viável em outra modalidade alcançável.
- Retira independência “provada”, prioridade universal de filtros sobre latência, monotonicidade presumida de drift/crowding, garantia de liquidez futura e identificação automática do live-to-sim gap como reação adversarial.

## Relações entre carteiras
Propõe tupla `Relação(wa, wb, t) = (evidência de vínculo, cobertura do grafo, confiança de não-vínculo)`.

Evidências candidatas: financiamento direto/multissalto, rotas de consolidação/deposit addresses e coocorrência anômala. Cobertura `Cw` mede parcela de aportes rastreáveis; cobertura baixa implica incerteza. Propõe descontar confluência por vínculo e baixa cobertura usando `N_eff` de confluência, com pesos ainda livres.

Para medir FP/FN, sugere controles públicos distintos, clusters confirmados ex-post, carteiras de mesmo deployer/programa e testes sintéticos. **Esses exemplos de rótulos foram contestados e refinados nas rodadas seguintes**; não constituem ground truth aprovado. `N_eff` de confluência e tamanho efetivo de amostra são conceitos diferentes, apesar da notação semelhante.

## 2. Hipóteses reformuladas
| Hipótese | Enunciado e mecanismo propostos | Dados e comparação |
|---|---|---|
| H1 | Informação disponível em `t0` melhora o retorno executável do evento; persistência do PnL do alvo vira H1b subordinada | Swaps, liquidez, mortos, transferências e estado Mint/pool PIT. B0 mercado puro; B1 carteira sem grafo; candidato carteira+acumulação+grafo, com execução/saída congeladas |
| H2 | Vantagem sobrevive a atraso, ordenação, tamanho, taxas/OPEX e saídas degradadas | Estados intrasslot e fricções; ablação 2×2 grafo/não grafo × latência rápida/lenta alcançável |
| H3 | Pipeline e piloto preservam fidelidade e resultado sob adversários | Shadow paralelo a piloto, logs sincronizados e possível A/B; separar erros de dados, inclusão/custo, regime e indícios adversariais |

Métricas conjuntas: média/mediana por trade, patrimônio, exposição, drawdown/duração, concentração top 1%/5%, frequência, capacidade e pós-OPEX. Admite resultados inconclusivos por baixa amostra ou microestrutura desconhecida. Em H2 ainda usa write-off de 100% para saldo sem saída; a distinção contábil/física só é refinada depois.

## 3. Universos A/B e posições abertas
- A: pool pós-migração/listagem ativa, idade entre `tau_min,A`/`tau_max,A`, liquidez quote entre `L_min,A`/`L_max,A`, volume e carteiras ativas mínimos em janela `WA`, estado técnico válido no instante.
- B: idade maior, liquidez quote mínima maior, atividade sustentada em janela `WB` e verificações técnicas no instante.
- Pré-migração permanece opção do fundador. Recomenda foco B e comparação A/B; não fecha escolha.
- Universo vem dos registros históricos de criação e atividade, não dos tokens ativos hoje. Incluir mortos e sem saída.
- Nesta mensagem, propõe grafo com `slot < t`; a revisão pede substituir por corte de informação efetivamente disponível, inclusive eventos anteriores do mesmo slot. A Rodada 2 incorpora a alteração.
- Separar PnL realizado e exposição aberta. Marcar posições abertas por liquidação executável, sem venda futura antecipada. No fim da avaliação, não excluir posições abertas: liquidar sinteticamente e reportar a fração encerrada pela convenção de horizonte.

## 4. Experimentos E0–E4
| ID | Entrega proposta | Alcance |
|---|---|---|
| E0 | Auditoria PIT, fidelidade AMM e cobertura/FP/FN do grafo | Aprova dados/modelos, não lucro |
| E1 | Vantagem do evento sobre B0/B1 | Evidência para a especificação/recorte, não todo o produto |
| E2 | Filtros×latência, saídas, tamanho e OPEX | Viabilidade simulada e capacidade; ausência de dados pode exigir coleta |
| E3 | Forward shadow sem capital | Continuidade, atraso real e transferência ao futuro |
| E4 | Microcapital com shadow paralelo e possível A/B | Execução real e live-to-sim, dentro de limites não definidos |

## 5. Estatística, interrupção e decisões abertas
- Propõe calibração, validação e holdout temporal selado, embargo, bootstrap por tempo/token/cluster e correção por variantes. Nova especificação usa novo holdout; tentativas têm orçamento.
- Favorável: limite inferior do IC acima do MESE e risco/capacidade aceitáveis. Desfavorável: limite superior abaixo do MESE. Inconclusivo: incerteza cruza limiares. Valores, unidades e metodologia permanecem por definir.
- Mapeia interrupção a falha de dados, insuficiência, componente de grafo, modalidade de infraestrutura, estratégia em recorte ou viabilidade econômica. Propõe encerramento/reformulação ao acabar o orçamento; isso segue decisão do fundador, não automatismo aprovado.
- Parâmetros livres: idade/liquidez/volume/carteiras/WA/WB; profundidade/janela/score/cobertura/confluência; drift/crowding; sizing, slippage, saída e prioridade; bootstrap/embargo/amostra.
- Reserva ao fundador universo, MESE/moeda/horizonte, OPEX/dados, piloto/capital, drawdown/exposição/concentração e orçamento de tentativas.

## 6. Ajustes pedidos para a Rodada 2
Pede seis ajustes: dados PIT e incerteza; política comparável congelada; filtros/latência como hipóteses; saídas degradadas; requisitos de infraestrutura por estágio; três estados de evidência e teste não contaminado. Diz ainda não ter recebido o texto das perguntas 6–11. O assistente então forneceu a Rodada 2 ajustada no chat.
