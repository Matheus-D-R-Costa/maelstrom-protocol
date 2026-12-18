# Maximus — Resposta da Rodada 1

> Registro criado em 2026-12-07 a partir da resposta atribuída a Maximus e colada pelo fundador no chat. O corpo abaixo preserva a resposta recebida; não é um arquivo original exportado do Maximus nem uma validação de suas alegações. A revisão do segundo cérebro está em documento separado.

---

Antes de responder às cinco perguntas da Rodada 1, cabe uma correção direta sobre o que foi dito nos turnos anteriores.

### Confronto com respostas anteriores

* **Números sem base empírica:** As estimativas anteriores de "25% a 35% de chance de lucro", "+15% a +40% a.m." e "+50% a +300% a.a." **não têm evidência empírica**. Foram heurísticas ilustrativas e devem ser descartadas do planejamento do Maelstrom.
* **Parâmetros arbitrários apresentados como regras:** Valores como "vender 50% em 2x", "trailing stop de 25%", "1/4 de Kelly", "hold-time menor que 2–3 minutos", "janela de 15 a 60 minutos" e "liquidez entre US$ 50k e US$ 300k" **não são ótimos conhecidos** — são parâmetros livres que precisam de calibração fora da amostra (*out-of-sample*).
* **Superestimação do Jupiter DCA:** No turno anterior, tratei rastrear Jupiter DCA como vantagem simples. Erro de análise adversarial: ordens DCA da Jupiter ficam registradas publicamente on-chain e são executadas por *keepers* em intervalos fixos, o que as torna alvo fácil de monitoramento e *front-running* por outros bots.
* **Complexidade prematura na "Escada de 3 Regimes":** Propor migrar de micro-caps para *mid-caps* e depois para LP concentrado na Meteora DLMM mistura três estratégias com fontes de retorno e riscos completamente distintos. O Maelstrom precisa primeiro provar valor esperado líquido positivo ($EV > 0$) em **um único universo**.

---

## 1. Qual é a hipótese mais forte de vantagem do Maelstrom?

### Fatos verificáveis

* **Ambiente altamente adversarial na Solana:** O relatório da Solidus Labs (publicado em maio de 2025, cobrindo janeiro de 2024 a março de 2025) analisou mais de 7 milhões de tokens da Pump.fun com pelo menos 5 trades e constatou que 98,6% ficaram abaixo de US$ 1.000 de liquidez remanescente. O mesmo relatório examinou ~388 mil pools da Raydium V4 e classificou ~93% com características de *soft rug* segundo sua heurística de retirada de liquidez. *Limitações:* liquidez baixa não equivale a fraude legalmente comprovada; a estatística da Pump.fun excluiu tokens migrados para a Raydium; a janela de observação exata da amostra da Raydium não foi divulgada.
* **Compressão severa de retorno entre alvo e seguidor:** O preprint *Resisting Manipulative Bots in Meme Coin Copy Trading* (arXiv:2601.08641v2, janeiro de 2026) avaliou cerca de 4.000 projetos de memecoins na Solana e estimou retorno médio de 14% por trade para carteiras *smart money* filtradas contra cerca de 3% por trade para um seguidor sob fricções realistas de mercado. *Limitações:* trata-se de preprint acadêmico com retorno de seguidor estimado em simulação sobre amostra finita, sem execução de capital real auditada nem garantia de persistência após adaptação dos adversários.
* **O que não tem evidência:** Não existe evidência pública auditada de que um bot de copy trading baseado em grafos de financiamento mantenha $EV > 0$ de forma persistente ao longo de múltiplos regimes de mercado na Solana.

### Hipótese mais forte de vantagem (sequência causal)

A vantagem do Maelstrom **não** é ser mais rápido que o deployer no bloco 0. A hipótese mais defensável é **seleção adversa reversa + leitura de acumulação com saída disciplinada**:

1. **Informação observada:** O módulo off-chain monitora swaps, mudanças de saldo em contas SPL e o grafo de financiamento (*funding graph*) entre carteiras, separando carteiras com histórico consistente de operadores que executam *copy-trader farming* (compras curtas para despejar em cima de seguidores) ou *clusters* Sybil financiados pela mesma origem.
2. **Decisão de entrada:** O sistema rejeita a vasta maioria dos sinais que terminais públicos disparam e só considera entrada quando há evidência de acumulação limpa (ex.: confluência de carteiras provadas independentes no grafo ou construção gradual de posição) **e** o preço atual da pool ainda não absorveu o movimento esperado após simular *price impact* e custos.
3. **Decisão de saída e lucro líquido:** O lucro líquido surge da combinação entre evitar as perdas de cauda (*rugs* técnicos, iscas de *farming* e entradas esticadas) e sair de forma mecânica antes da distribuição final — usando o início da redução de posição do *cluster* rastreado como gatilho prioritário de saída.

* **Quem paga pelo nosso ganho:** Principalmente **participantes mais lentos da segunda onda** (varejo reagindo a painéis de *trending*, Telegram e X, além de bots de copy trading genéricos sem filtro adversarial) que injetam liquidez depois da fase inicial de acumulação.
* **Por que a oportunidade não desaparece imediatamente (hipótese):** Porque grande parte do fluxo comprador em memecoins reage a estímulos sociais off-chain (atraso de minutos a horas, não de milissegundos), enquanto a maioria dos bots de varejo copia listas públicas contaminadas por *farmers* e sofre erosão constante. Manter um grafo de financiamento vivo, filtrar ataques Sybil e simular impacto real na pool impõe uma barreira técnica que reduz a superlotação do sinal — embora essa barreira seja temporária e sujeita a *alpha decay*.

### Recomendação

Projetar o Maelstrom desde o dia 1 como um **sistema de rejeição rigorosa de sinais tóxicos**, não como um acelerador de entradas.

* **Mecanismo:** Em mercados de cauda pesada negativa, cortar perdas catastróficas e sinais manipulados eleva o $EV$ muito mais do que tentar ganhar 1 slot de latência.
* **Como testar:** Em dados históricos e *shadow mode*, comparar exatamente o mesmo conjunto de carteiras lucrativas sob duas regras idênticas de execução: (A) cópia direta sem filtro de grafo/toxicidade vs. (B) cópia filtrada pelo motor do Maelstrom.
* **O que invalidaria:** Se a versão filtrada não elevar o retorno líquido médio por trade acima de zero após custos reais de execução, ou se o ganho vier apenas de reduzir o tamanho da amostra sem melhora estatística fora da amostra.

---

## 2. Em quais situações seguir acumulação ainda oferece oportunidade depois da compra inicial do alvo?

### Fatos verificáveis

* Em pools AMM (curva $x \cdot y = k$ ou liquidez concentrada), toda compra confirmada já atualizou as reservas e elevou o preço marginal. A primeira perna do alvo **já está precificada** no exato slot em que a observamos.
* Ordens programadas via Jupiter DCA são públicas on-chain e executadas por *keepers*; portanto, não constituem informação privada.

### Hipóteses sobre quando ainda há oportunidade após a primeira compra

1. **Acumulação discricionária em múltiplos lotes:** Um operador grande não consegue alocar o tamanho desejado em uma única transação sem sofrer *price impact* destrutivo. Ele compra de forma fracionada ao longo de vários minutos ou por carteiras separadas. Se observamos a primeira fração antes de o alvo completar sua alocação típica, ainda existe demanda futura do próprio operador.
2. **Entrada antes da difusão narrativa (segunda onda):** O alvo identifica um ativo antes de o fluxo social/varejo perceber. O movimento inicial da carteira-alvo é pequeno diante do fluxo secundário que chega minutos ou horas depois (migração consolidada, listagem em agregadores/CEX, repercussão orgânica).
3. **Absorção após limpeza inicial (*post-shakeout*):** Compradores de bloco 0 realizam lucro, o preço recua, e carteiras de horizonte mais longo absorvem a oferta sem deteriorar a liquidez da pool.

### Como distinguir pressão compradora futura de movimento já precificado (hipóteses)

Não há evidência universal de um indicador único; a distinção precisa combinar quatro verificações:

* **Extensão de preço (*price drift*):** Medir quanto o preço já subiu entre o preço médio de execução do alvo e o preço simulado da nossa entrada no estado atual da pool. Quanto maior o *drift*, maior a parcela do movimento já precificada.
* **Fração do tamanho histórico do alvo:** Comparar o volume recém-comprado pelo alvo com o tamanho típico de posição completa daquela mesma carteira em operações anteriores. Uma compra equivalente a uma fração pequena do padrão histórico sugere acumulação em andamento; uma compra única no teto histórico com histórico de giro rápido sugere fim da entrada ou isca.
* **Superlotação imediata (*crowding*):** Medir se múltiplas carteiras conhecidas de copy trading já entraram entre o slot do alvo e o nosso slot. Se a fila de seguidores já inflamou o preço, o movimento está precificado e vulnerável a despejo do alvo.
* **Fluxo líquido dos grandes detentores anteriores:** Verificar se o bloco 0 / deployer está distribuindo contra a compra do alvo. Compra de um *smart money* sendo absorvida por venda coordenada do cluster inicial tende a ser saída de liquidez, não acumulação limpa.

### Parâmetros que exigem calibração

* `max_price_drift_bps`: deslocamento máximo de preço aceitável entre o sinal e nossa execução.
* `target_position_fraction_range`: faixa de fração do tamanho histórico típico da carteira que melhor prevê compras subsequentes.
* `accumulation_window_slots` e `confluence_window_slots`: janelas temporais para caracterizar acumulação contínua e confluência entre carteiras independentes.
* `crowding_ratio_cap`: limite de volume de seguidores entrando logo após o alvo antes de abortar o sinal.

### Recomendação

Impor um **gate obrigatório de preço máximo (drift cap) e de superlotação (*crowding*)** antes de qualquer entrada, abandonando a ideia de seguir ordens públicas previsíveis (como Jupiter DCA isolado) sem confirmação de fluxo secundário.

* **Mecanismo:** Bloqueia entradas tardias onde o prêmio já foi pago aos *snipers* e evita servir de saída para alvos que já concluíram a compra.
* **Como testar:** No histórico de sinais das carteiras selecionadas, agrupar os eventos em faixas de `price_drift` e de `crowding` observados nos slots seguintes ao alvo e medir o retorno líquido condicional em cada faixa.
* **O que invalidaria:** Se o retorno líquido futuro só for positivo para entradas com `price_drift` praticamente nulo (mesmo slot do alvo), indicando que não existe janela pós-compra explorável fora de MEV/execução atômica.

---

## 3. Qual universo inicial escolher: pré-migração, pós-migração ou memecoins mais líquidas?

### Fatos verificáveis vs. lacuna de evidência

* Na pré-migração (curvas como Pump.fun), a taxa de colapso de liquidez é massiva (98,6% abaixo de US$ 1.000 no recorte jan/2024–mar/2025 da Solidus Labs). Em pools AMM recém-criadas na Raydium V4, o mesmo estudo também encontrou alta prevalência (~93%) de padrões de *soft rug*.
* **Sem evidência comparativa direta:** Não há estudo público confiável comparando o retorno líquido ajustado ao risco de copy trading entre esses três universos com a mesma metodologia de grafos. A tabela abaixo sintetiza propriedades estruturais observáveis e hipóteses de microestrutura.

### Comparação dos três universos

| Dimensão | Curva Pré-Migração | Pós-Migração Recente (AMMs) | Memecoins Mais Líquidas (Estabelecidas) |
| --- | --- | --- | --- |
| **Oportunidade (hipótese)** | Assimetria nominal máxima por acerto, mas expectativa destruída pela taxa extrema de falência e *bundles*. | Média-alta; filtra a maior parte dos lançamentos mortos, ainda capturando expansões relevantes. | Menor multiplicador explosivo por trade, porém ciclos de acumulação reais (minutos a dias). |
| **Competição** | Extrema em latência (bloco 0, *bundlers*, *snipers* de shred/gRPC). | Alta; menos dominada por bloco 0 puro, mas com forte presença de *copy-trader farming* e *dumps* pós-graduação. | Competição mais sofisticada (traders discricionários, *market makers*, arbitragem com CEX), mas muito menos sensível a 1–2 slots. |
| **Qualidade de dados** | Péssima: histórico curtíssimo, *bump bots* distorcendo volume e supply oculto em *bundles*. | Média: já permite auditar o histórico completo da curva anterior e mapear o grafo do bloco 0. | Alta: histórico mais longo de preço/liquidez, menor incidência de *rug* técnico instantâneo e melhor separação de perfil de carteiras. |
| **Execução** | Crítica: atraso de 1–2 slots muda radicalmente o preço; *price impact* severo mesmo em ordens pequenas. | Moderada a difícil: reservas de AMM são simuláveis localmente, mas a volatilidade imediata pós-migração eleva o *slippage*. | Previsível: menor impacto de preço, menos falhas de simulação e viabilidade limpa para validações on-chain. |
| **Capacidade de saída** | Muito baixa: uma venda do cluster inicial seca a curva instantaneamente. | Baixa a média: exige limitar o tamanho da ordem a uma fração rigorosa da liquidez real da pool. | Alta: permite saídas parciais, *stops* executáveis sem destruir o próprio preço e escala real de capital. |

### Recomendação de recorte inicial

**Excluir totalmente a curva pré-migração no V1.** Escolher como universo inicial **memecoins pós-migração que já superaram a fase mais caótica de graduação e possuem liquidez real estabelecida** (incluindo a transição para *mid-caps* líquidas), dividindo o primeiro teste *shadow* em dois sub-recortes claros para decisão baseada em dados:

* **Sub-recorte A:** Pós-migração sobrevivente (já passou pela janela inicial de despejo pós-graduação e tem histórico auditável de distribuição).
* **Sub-recorte B:** Memecoins mais líquidas/estabelecidas em AMMs da Solana (onde o jogo de acumulação em múltiplos lotes é estruturalmente mais real).

Se for obrigatório fixar **um único foco** para reduzir risco de seleção adversa desde a primeira linha de especificação: **começar pelo Sub-recorte B (memecoins mais líquidas pós-migração)**, porque a tese do Maelstrom é leitura de grafo e acumulação, não guerra de milissegundos em curvas rasas.

* **Mecanismo:** Elimina a maior fonte de morte instantânea (*soft rugs* de curva e *bundles* opacos), dá tempo computacional para o motor de grafos operar com rigor e garante liquidez real na saída.
* **Como testar:** Rodar o mesmo experimento de persistência de carteiras e simulação de execução com atraso $+k$ slots em ambos os sub-recortes (A e B) sobre o mesmo período histórico de 30–60 dias e comparar retorno líquido, *drawdown* máximo e capacidade de capital.
* **O que invalidaria:** No Sub-recorte B, se a eficiência de mercado (incluindo arbitragem com CEXs) eliminar qualquer poder preditivo das carteiras on-chain. No Sub-recorte A, se o *slippage* de saída e os *rugs* tardios zerarem o ganho bruto mesmo após filtrar o grafo do bloco 0.

### Parâmetros que exigem calibração

* `min_pool_liquidity_sol`: piso de liquidez real da pool para separar A e B.
* `min_post_migration_age_slots`: tempo mínimo após a graduação para evitar o ruído imediato da migração.
* `min_recent_volume_sol`: filtro de atividade mínima para evitar pools "zumbis".
* `max_order_to_liquidity_ratio`: teto de tamanho da nossa ordem relativo à profundidade da pool.

---

## 4. Quais três hipóteses essenciais precisam ser verdadeiras — e o experimento mais barato para refutar cada uma?

A ordem abaixo vai do experimento mais barato ao mais exigente. Se a primeira falhar, **não faz sentido construir o restante**.

### Hipótese 1 — Persistência de habilidade identificável fora da amostra (*Skill Persistence*)

* **O que precisa ser verdade:** Existe um conjunto identificável de carteiras ou *clusters* de financiamento cujo desempenho histórico (após remover *farming* e *bundling*) prevê retorno bruto positivo em trades **futuros**, e a rotatividade de carteiras desses operadores não é rápida demais para inviabilizar o rastreamento.
* **Experimento mais barato para refutar:** **Backtest simples dividido no tempo (*walk-forward* off-chain), sem bot e sem gRPC em tempo real.** Coletar 60 dias de swaps históricos do universo escolhido (via indexador/dataset histórico de baixo custo). Usar os dias 1–30 para aplicar as regras de grafo e selecionar as carteiras/clusters; medir o retorno bruto dessas mesmas carteiras nos dias 31–60 (usando o preço real de entrada e saída delas) e comparar contra um baseline aleatório de compras no mesmo universo e janela.
* **Refutação:** Se as carteiras selecionadas nos dias 1–30 não superarem o baseline aleatório nos dias 31–60 (ou tiverem retorno bruto médio $\le 0$), a seleção está apenas capturando sorte passada (*overfitting*).

### Hipótese 2 — Sobrevivência do retorno após atraso e fricção real (*Execution Survival*)

* **O que precisa ser verdade:** O retorno bruto observado nos alvos da Hipótese 1 sobrevive em terreno positivo depois de descontar o atraso real em slots até nossa entrada e saída, o *price impact* do nosso tamanho de ordem nas reservas reais da pool, taxas da DEX e *priority fees*/*Jito tips*.
* **Experimento mais barato para refutar:** **Simulação fiel de microestrutura + *Shadow Mode* com stream básico, zero capital real.** Pegar cada sinal da Hipótese 1 e simular nossa entrada no estado real da pool com atraso de $+k$ slots (testando uma grade de latências realistas do pipeline, ex.: de 1 até vários slots) e nossa saída também com atraso $+k$ slots após o gatilho de saída, aplicando a equação exata da pool AMM e as taxas efetivas do período.
* **Refutação:** Se o retorno líquido cair para zero ou negativo já na latência mínima alcançável pela nossa infraestrutura (ou exigir latência de mesmo slot), a vantagem não é transferível para um seguidor.

### Hipótese 3 — Robustez contra manipulação e seleção adversa (*Adversarial Robustness*)

* **O que precisa ser verdade:** Nossos filtros de grafo e de comportamento conseguem manter a frequência de *copy-trader farming*, *Sybil clusters* forjados e *rugs* tardios baixa o suficiente para que a cauda negativa não engula os lucros — inclusive quando operamos com capital real (onde nossa própria transação fica visível para adversários).
* **Experimento mais barato para refutar:** **Auditoria adversarial em *Shadow Mode* seguida de piloto com micro-capital.** Primeiro, no *shadow mode*, inspecionar 100% dos piores trades simulados para medir qual fração veio de manipulação não detectada pelos filtros. Só se H1 e H2 passarem, rodar um piloto restrito com capital mínimo e comparar sistematicamente o resultado realizado contra o *shadow mode* simultâneo (*live-to-sim gap*) para checar se nossa entrada está sofrendo *front-run* ou *farming* reativo.
* **Refutação:** Se a taxa de armadilhas que furam o filtro destruir o $EV$, ou se o piloto real degradar de forma persistente frente ao *shadow mode* por reação adversarial às nossas ordens.

---

## 5. O que faria você concluir que devemos abandonar ou reformular essa estratégia?

Para evitar cair na armadilha de "só falta mais uma otimização", os critérios abaixo devem ser travados **antes** de escrever o bot:

1. **Ausência de persistência *out-of-sample* repetida (Refutação de H1):** Em múltiplas janelas deslizantes independentes (por exemplo, 3 blocos consecutivos de treino/teste), nenhum critério reproduzível de grafo + histórico gera retorno bruto futuro acima do acaso. *Por que não é "falta de otimização":* Se o alvo não tem *alpha* persistente antes dos nossos custos, código mais rápido ou proteção on-chain não criam vantagem do nada.
2. **Penhasco de latência no slot 0 (*Zero-Slot Cliff*, Refutação de H2):** O $EV$ líquido é positivo apenas se copiarmos no mesmo slot do alvo e já fica negativo em `+1` ou `+2` slots, mesmo nas memecoins mais líquidas. *Por que não é "falta de otimização":* Indica que o retorno depende de execução atômica/MEV, exigindo reformular completamente o projeto ou abandoná-lo.
3. **Fronteira de Pareto negativa entre filtro e volume (Refutação de H3):** Apertar os filtros anti-Sybil e anti-farming reduz o número de sinais a quase zero (sem significância estatística), enquanto afrouxá-los traz de volta perdas de cauda que tornam o $EV$ negativo. Nenhum ponto de calibração produz $EV > 0$ com amostra útil.
4. **Divergência estrutural entre *Shadow Mode* e capital real (*Live-to-Sim Gap*):** Mesmo após passar no *shadow mode*, o piloto real apresenta custo de execução ou comportamento adverso do alvo significativamente pior do que o simulado, de forma persistente após corrigir bugs triviais de montagem de transação.
5. **Capacidade econômica abaixo do custo de existir:** O lucro líquido esperado no teto de capital suportado pelo universo (sem que o nosso próprio *price impact* mate a estratégia) não paga o custo recorrente de infraestrutura RPC/VPS mais o custo contínuo de engenharia para manter o sistema contra adversários que se adaptam.
6. **Esgotamento do orçamento de validação pré-definido:** Definir antes de começar um teto fixo de iterações de hipótese (parâmetro de governança do projeto — ex.: número máximo de rodadas de ajuste de modelo e tempo máximo de validação sem $EV > 0$ fora da amostra). Atingido esse limite sem aprovação em H1, H2 e H3, a decisão padrão é **encerrar o copy trading proprietário** ou **reformular o negócio** (por exemplo, redirecionar o motor de grafos e detecção adversarial para um produto de inteligência/dados ou infraestrutura com receita não-direcional).

Quando quiser avançar, pode enviar a **Rodada 2** tomando essas definições como base.
