---
titulo: "Critérios de Avanço e Interrupção"
tipo: wiki
status: draft
atualizado: 2026-12-07
decisoes: []
supersede: []
---

# Critérios de Avanço e Interrupção

Cada experimento deve distinguir evidência favorável, desfavorável e insuficiente, limitando sua conclusão à hipótese e ao recorte realmente testados.

**Hub:** proposta metodológica para evitar tanto insistência ilimitada quanto abandono por teste inconclusivo.

## Proposta recebida e revisão
A Rodada 1 propõe três hipóteses: persistência de habilidade (H1), sobrevivência após execução (H2) e robustez adversarial (H3). Sugere critérios de interrupção por falha de persistência, latência, rarefação de sinais, diferença live/sim, capacidade econômica e orçamento de validação.

Esses critérios não foram aprovados pelo fundador. Na corrigenda da Rodada 1, Maximus aceita retirar persistência do PnL total como condição necessária e a equivalência entre mesmo slot e MEV. H1 passa a ser vantagem copiável do evento; a habilidade histórica da carteira é hipótese subordinada.

## Unidade de evidência proposta
Testar se informação disponível no instante da decisão melhora o retorno executável da **operação selecionada**, comparado a baselines sob condições equivalentes. A habilidade histórica da carteira pode ser uma variável; não precisa ser a única fonte da vantagem.

| Resultado | Interpretação proposta | Próximo passo possível |
|---|---|---|
| Evidência favorável | Benefício econômico com incerteza e robustez compatíveis com o critério pré-definido | Avançar ao próximo teste; não declarar lucro garantido |
| Evidência desfavorável | Dados suficientemente informativos sustentam ausência do benefício mínimo ou um prejuízo incompatível com o objetivo | Descartar/reformular a hipótese ou configuração testada |
| Evidência insuficiente | Amostra, cobertura, dependência ou incerteza não permitem concluir | Coletar mais dentro do orçamento ou encerrar a pesquisa como inconclusiva |

Os valores do benefício mínimo, tolerância a perdas, incerteza e orçamento continuam abertos. Ausência de significância isolada não demonstra que todo resultado anterior era sorte.

## Precisões pendentes após a Rodada 4
Separar dois limiares: resultado absoluto econômico do portfólio e efeito incremental exigido do grafo. Unidades, capital e horizonte precisam ser definidos; demonstrar efeito maior que zero não é o mesmo que demonstrar efeito maior que o piso econômico.

O protocolo de poder/IC, dependência, avaliações repetidas e multiplicidade ainda precisa ser especificado conforme [protocolo estatístico](protocolo-estatistico.md). Índices de concentração não são amostra independente; um IC convencional consultado repetidamente não conserva automaticamente sua interpretação original.

Maximus propõe integridade técnica, fidelidade replay, evidência econômica e controles de capital antes do piloto. Isso não libera capital nem define thresholds. Pausa imediata por limite de perda é controle de risco; encerramento por IC ou orçamento é outra decisão, com outro alcance. Não atribuir resíduo live/sim a adversários por exclusão informal.

## Alcance da interrupção
| Achado | Alcance justificável antes de generalizar |
|---|---|
| Grafo não melhora o baseline | Rever o grafo/modelo testado; não atribuir valor à complexidade sem evidência |
| Carteiras lucrativas deixam de prever retorno | Rejeitar aquela seleção; avaliar separadamente sinais condicionados ao evento |
| Retorno exige atraso menor que o alcançável ao custo aceitável | Rever modalidade de execução ou inviabilidade daquele sinal para a infraestrutura atual |
| Live pior que sim | Investigar cobertura, simulador, custos e execução antes de atribuir a diferença a adversários |
| Poucos sinais ou baixa capacidade não pagam OPEX | Distinguir vantagem por operação de viabilidade comercial |
| Orçamento de validação acaba | Suspender pesquisa ou solicitar decisão do fundador; não registrar como prova estatística de inexistência de vantagem |

Nenhum piloto real ou mudança de produto é liberado automaticamente por esta página. Encerrar um experimento, uma estratégia e a operação comercial são decisões diferentes.

## Fonte
- [Rodada 1 recebida](../raw/processed/2026-12-07-maximus-rodada-1.md), respostas 4 e 5.
- [Devolutiva do segundo cérebro](../plans/2026-12-07-devolutiva-rodada-1-maximus.md), itens 4–8. Na revisão inicial, a formulação revisada e os três estados eram pedidos do assistente; a resposta posterior de Maximus está nas fontes seguintes, sem virar decisão do fundador.
- [Corrigenda da Rodada 1 — síntese](../raw/processed/2026-12-07-maximus-corrigenda-rodada-1-sintese.md) e [Rodada 4 — síntese](../raw/processed/2026-12-07-maximus-rodada-4-sintese.md), hipótese revisada e avanços/interrupções. Maximus incorporou os três estados, mas as ressalvas R4-01 a R4-07 nas [revisões atuais](../plans/2026-12-07-revisoes-rodadas-2-a-4.md) ainda aguardam resposta.

## Páginas relacionadas
- [Validação em Shadow Mode](validacao-shadow-mode.md)
- [Estratégia de Acumulação](estrategia-acumulacao.md)
- [Seleção de Carteiras e Anti-Farming](selecao-carteiras-anti-farming.md)
- [Execução e Liquidez](execucao-liquidez.md)
- [Escala e Monetização](escala-monetizacao.md)
- [Protocolo Estatístico de Validação](protocolo-estatistico.md)
