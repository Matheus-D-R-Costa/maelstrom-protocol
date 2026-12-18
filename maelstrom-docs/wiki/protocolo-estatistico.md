---
titulo: "Protocolo Estatístico de Validação"
tipo: wiki
status: draft
atualizado: 2026-12-09
decisoes: []
supersede: []
---

# Protocolo Estatístico de Validação

Avaliar vantagem exige distinguir lucro absoluto, efeito incremental e incerteza, sem usar reamostragem ou múltiplas tentativas como substitutos de evidência nova.

**Hub:** propostas estatísticas das rodadas ainda aguardam especificação e decisões financeiras.

## Duas perguntas e seus limiares
| Pergunta | Quantidade de interesse | O que ainda definir |
|---|---|---|
| A operação é economicamente útil? | Resultado absoluto do portfólio após execução e OPEX | Capital, moeda, horizonte, piso econômico e risco tolerado |
| O grafo merece existir? | Diferença Candidato − B1b, com custos incrementais reais | Unidade/horizonte, efeito mínimo incremental e objetivos de risco |

Superar baseline perdedor não implica lucro. Lucro no braço sem grafo não comprova que o grafo ajuda. Usar o mesmo termo MESE para ambos sem definições permite aprovar uma pergunta com evidência de outra.

Na Rodada 4, o cálculo de poder foi descrito para distinguir um efeito igual ao MESE de zero, mas o critério de aprovação exige limite inferior acima do MESE. A revisão pede alinhar hipótese nula, limiar de decisão e alternativa econômica para cada teste. Poder para superar um limiar depende do efeito verdadeiro considerado acima desse limiar, não só do rótulo “amostra suficiente”.

## Desenvolvimento e tempo
Proposta: burn-in, calibração, validação de candidatos congelados e holdout futuro reservado. Após revisão motivada por holdout, usar período futuro novo. Isso não elimina o orçamento de pesquisa nem garante validade de qualquer exploração anterior.

Purga/embargo precisam impedir uso de resultados desconhecidos nas fronteiras, considerando janelas, maturação de labels e posições. O tamanho sugerido `Tmax+cooldown` é proposta, não prova universal de ausência de vazamento.

## Dependência, concentração e evidência
- Médias por trade sem correlação/caudas podem enganar. Comparações de portfólio por tempo devem incorporar períodos sem operações e custos.
- `1/soma(si²)` é índice de concentração/diversidade econômica, não número automático de observações independentes. Muitos tokens podem compartilhar o mesmo regime.
- Moving block bootstrap e diagnósticos por token/cluster são candidatos metodológicos, não garantias de IC correto em qualquer dependência.
- Reamostragem não cria regimes ou perdas extremas que não existem na amostra. Usá-la para planejar coleta exige ressalvas.
- O [simulador de cenários](../plans/2026-12-09-portfolio-scenarios.md) reamostra janelas contíguas e preserva simultaneidade. Com poucas janelas esparsas, sua frequência de hard kill é condicional ao cenário, não uma probabilidade validada de ruína. Testes sintéticos não são evidência econômica.
- Leave-top-k, concentração e perturbação são diagnósticos. Dependência de grandes vencedores pode ser característica da estratégia, não refutação automática.

## Variantes e avaliações repetidas
Registrar especificações/parametrizações testadas, inclusive descartadas, ajuda a rastrear seleção. `M_total` sozinho não corrige todo ajuste adaptativo. Holm-Bonferroni requer uma família de testes e valores-p adequadamente definidos; aplicar uma penalidade ao contador não resolve qualquer data snooping.

Escolher avaliações econômicas em momentos planejados com controle das múltiplas análises, ou método apropriado para acompanhamento sequencial. Consultar IC convencional repetidamente e parar quando cruza um limiar altera sua interpretação. Limite de perda pode pausar imediatamente por segurança; essa pausa não equivale a refutação estatística.

## Três resultados
Evidência favorável, desfavorável e insuficiente dependem dos limiares/método definidos antes da decisão conclusiva. Não significância não demonstra inexistência de vantagem. Orçamento esgotado pode encerrar pesquisa como inconclusiva sem obrigar uma declaração sobre toda a ideia.

## Fonte
- [Corrigenda da Rodada 1 — síntese](../raw/processed/2026-12-07-maximus-corrigenda-rodada-1-sintese.md), hipóteses/MESE; [Rodada 2 — síntese](../raw/processed/2026-12-07-maximus-rodada-2-sintese.md), braços/estatística.
- [Rodada 4 — síntese](../raw/processed/2026-12-07-maximus-rodada-4-sintese.md), respostas 18–21; [revisões do assistente](../plans/2026-12-07-revisoes-rodadas-2-a-4.md), R4-01 a R4-04. Sem estudo de poder ou método estatístico executado.

## Páginas relacionadas
- [Validação em Shadow Mode](validacao-shadow-mode.md)
- [Critérios de Avanço e Interrupção](criterios-avanco-interrupcao.md)
- [Simulação Contrafactual de Execução](simulacao-contrafactual.md)
- [AFLC — Sinal Candidato de Acumulação](sinal-aflc.md)
- [Premissas Financeiras e Evidência](premissas-financeiras.md)
