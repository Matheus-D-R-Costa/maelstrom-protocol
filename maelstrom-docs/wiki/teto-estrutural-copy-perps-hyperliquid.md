---
titulo: "Teto Estrutural do Copy Trading de Perps e Contradições da v6 — Hyperliquid"
tipo: wiki
status: draft
atualizado: 2026-12-24
decisoes: []
supersede: []
---

# Teto Estrutural do Copy Trading de Perps e Contradições da v6 — Hyperliquid

Análise estrutural do gargalo central da v6 (baixa persistência de retorno passado), duas contradições mecânicas no desenho atual, quatro hipóteses comportamentais alternativas e o checklist forense gratuito para a leitura de 21/01.

**Hub:** conecta previsibilidade, motor de pesos, séries, rotação, confluência e o plano da v6. **Hipóteses e análise crítica recebidas do Maximus em 2026-12-24, registradas a pedido do fundador. Não é decisão selada, não comprova estratégia nem altera a v5b, a v6 ou a pausa até 19–21/01 ([D-012](../DECISIONS.md), [D-029](../DECISIONS.md)).**

## 1. O teto estatístico e econômico de copiar traders individuais de perps

Os resultados do [Gate v5b](../raw/processed/2026-12-21-hyperliquid-gate-v5b-report.md) (ranking `p = 0,54`; reseleção mensal `p = 0,90`; mediana futura ~0 e média truncada a `+100%` negativa nos três cortes) apontam para três limites difíceis de superar apenas com ajustes de ranking:

1. **Relação sinal-ruído (SNR) em amostras finitas:** separar *Sharpe* real de `1,0`–`1,5` de pura sorte exige múltiplos anos em regimes distintos; em perps cripto, até uma carteira acumular 2–3 anos limpos, o regime muda, o operador troca de carteira ou o sinal satura.
2. **Seleção adversa de copiabilidade (`48.354 → 66` contas):** quem tem *alpha* mais estável (formadores de mercado, arbitragem, *basis*) é estruturalmente incopiável; o que sobra após filtrar 99,86% das contas são traders discricionários de *swing*, onde habilidade persistente é rara.
3. **Variância de amostra pequena (`N = 33`) sob cauda pesada:** se toda a esperança positiva do universo depende de poucos *outliers* (`> +100%`), uma cesta sorteada de 33 contas pode passar trimestres sem capturar nenhum enquanto paga custos de rebalanceamento nas demais.

## 2. Duas contradições mecânicas identificadas na v6

1. **Paradoxo do corte de cauda direita:** se a média futura fica negativa ao limitar ganhos individuais em `+100%`, o retorno esperado positivo mora na cauda direita extrema. O Livro A da v6 aplica `1/vol` (penalizando contas assimétricas/voláteis), teto de 20% por ativo, trava de direção de 50%, alvo de vol de 2,1%/dia e rebalanceamento a cada 5 min — arriscando reconstruir artificialmente a distribuição truncada. **Cobertura ao vivo:** o **Livro B** da v6 (pesos iguais, sem trava de direção e sem alvo de vol) já testa esse contraste ao vivo na OCI até 21/01.
2. **Armadilha do colateral volátil no *spot* (conta unificada):** metade das 66 contas da v6 mantém saldo principal no *spot*. Embora `v6_index.py` (linha 62) conte apenas *stablecoins* (`USDC`, `USDT0`, `USDE`, `USDH`) no denominador de saldo efetivo, o motor **não verifica se o trader segura ativos voláteis (`BTC`, `ETH`, `HYPE`) no *spot* contra um *short* perp**. Se houver *hedge* interno via conta unificada, o seguidor herda um *short* direcional nu — possível explicação parcial do beta `−0,29` e da queda sincronizada de `−31 p.p.` em agosto/2026.

## 3. Quatro abordagens comportamentais alternativas (hipóteses não testadas)

Sem recorrer a retorno mensal passado, rebaixamento por perda ([Séries](series-promocao-rebaixamento-hyperliquid.md)) ou pesos multiplicativos ([Motor de Pesos](motor-pesos-hyperliquid.md)):

1. ***Markout* residual por fill + geometria de payoff:** trocar $N = 12$ retornos mensais por dezenas/centenas de decisões em `userFills`, medindo excesso pós-fill (`+4h`, `+24h`, `+72h`) descontando beta do BTC, mais geometria comportamental (`tempo_vencedor / tempo_perdedor`, piramidagem em lucro vs. *averaging down*). *Risco:* autocorrelação de fills na mesma tendência e atrito *taker*.
2. **Posição líquida real (`spot + perp`) + livro *beta-neutral*:** excluir contas cujo colateral *spot* seja ativo volátil (ou somar o delta *spot*) e neutralizar explicitamente o beta ponderado ao BTC, isolando apostas relativas entre ativos. *Risco:* se o ganho vier de acertar viradas do BTC, neutralizar beta zera o sinal e dobra custo de *hedge*.
3. **Replicação assimétrica (desacoplar entrada de payoff):** usar o filtro da Camada 1 só para evitar quebras, alocar risco igual por sinal/ativo sem aparar vencedores a cada 5 min e recusar adições em prejuízo (*no-add-on-drawdown*). *Risco:* cortar cedo em perps voláteis gera *whipsaw*.
4. **Condicionamento por dispersão e convicção:** sair da exposição contínua e operar apenas deslocamentos raros de concordância entre contas descorrelacionadas e convicção acima da mediana própria, reduzindo giro em ~80%–90% (alinhado a [Confluência e Especialista por Ativo](confluencia-especialista-ativo-hyperliquid.md)). *Risco:* baixa frequência de eventos e *crowding* antes de *squeezes*.

## 4. Viabilidade de teste offline (inventário real em disco em 2026-12-24)

| Item | Testável 100% offline hoje? | O que existe em disco vs. o que falta |
|---|---|---|
| Contradição A (`1/vol` + travas vs. pesos iguais) | **Parcial hoje; completo em 21/01** | `portfolio-perp-pit.json.gz` permite comparar `1/vol` vs. peso igual em retornos mensais (sem travas intradiárias); os logs ao vivo de **Livro A vs. Livro B** na OCI respondem diretamente em 21/01. |
| Contradição B (*spot* volátil contra *short* perp) | **Não hoje** (mas foto custa 66 chamadas) | `watchlist.json` salvou só `spot_stables`, não tokens voláteis; 66 chamadas `spotClearinghouseState` (peso 2) ou a leitura em 21/01 checam isso. Simulação *beta-neutral* sai 100% offline dos logs de posições da v6 em 21/01. |
| Ideia 1 (*Markout* residual por fill + geometria) | **Não hoje** | `v6-triage/evaluated.json` salvou só métricas resumidas, não os `userFills` brutos (que a API limita aos 10.000 mais recentes/conta). Nas 66 contas da v6, o *markout* das entradas de 30 dias sai offline dos logs da OCI em 21/01. |
| Ideias 3 e 4 (Replicação assimétrica e dispersão/convicção) | **Não hoje; sim em 21/01** | `portfolio` histórico não traz posições abertas ao longo do tempo; os logs de estado de 30 dias gravados por `v5b`/`v6` na OCI permitem simular ambos a custo zero em 21/01. |

## 5. Checklist forense gratuito para a leitura de 21/01 (sem alterar `D-012`)

Ao encerrar os 30 dias da v6, além do critério oficial de [D-012](../DECISIONS.md)/[D-013](../DECISIONS.md):
1. Separar contribuição de contas com *spot* volátil (conta unificada) vs. contas puras em *stablecoin*;
2. Comparar **Livro A** (`1/vol` + travas) vs. **Livro B** (pesos iguais sem trava de direção/vol) e contra segurar sem rebalanceamento de 5 min;
3. Medir o *markout* residual por entrada (excesso sobre beta do BTC) das 33 contas do Índice.

## 6. Refinamento “Pod Shop sintético”, Acoplamento das Caudas e bateria `T1–T4` (2026-12-24)

Em resposta à discussão sobre como curar as quebras de `−100%` do [índice de *User Vaults*](../raw/processed/2026-12-23-hyperliquid-vault-index-report.md) (D-024) trazendo controles estilo *Millennium Pod Shop* para o espelhamento sintético da `v6`, o Maximus detalhou dois limites estruturais e uma bateria forense falseável para 21/01:

### Anatomia das quebras e *Behavioral Freeze* (`reduce-only`)
- **Imunidade por *notional* travado:** no espelhamento sintético com *notional* limitado (ex.: `≤ 1×` por *pod*), uma queda de `−10%` que liquida um trader em `10×` vira apenas `−10%` no *pod*, sem precisar de *stop* curto.
- **Anatomia A (espiral comportamental / *tilt*):** aumento de alavancagem ativa no prejuízo ($\Delta L_{\text{ativo}} = L(t) - L_{\text{passivo}}(t) > \theta_{\text{tilt}}$ com `uPnL < 0`), *averaging down* ou retirada de colateral no vermelho. **Ação candidata sem *whipsaw*:** travar o *pod* em **`reduce-only` (*Behavioral Freeze*)** — ignorar 100% das adições em prejuízo e copiar apenas reduções/saídas, preservando a mão inicial caso reverta.
- **Anatomia B (quebra passiva / *short squeeze*):** posição mantida sem adições até `liquidationPx` (compatível com D-027). Monitorável via distância normalizada em volatilidade ($Z_{\text{liq}} = \vert P_{\text{mark}} - P_{\text{liq}} \vert / (P_{\text{mark}} \cdot \sigma_{\text{pos}})$), mas com trade-off inevitável de *whipsaw* em *liquidity hunts* e oscilação de `liquidationPx` em margem cruzada.

### Teorema da Parada Opcional e Acoplamento das Caudas
- Travas de risco e neutralização de beta **remodelam a distribuição, mas não criam esperança matemática positiva** a partir de um processo com $\mathbb{E}[\Delta P] \le 0$.
- Como na Camada 1 a média futura truncada em `+100%` foi negativa nos três cortes (`−4,9%`, `−1,3%`, `−12,6%`), toda a esperança positiva vem da cauda direita (`> +100%`). Há risco concreto de **acoplamento das caudas (*Right-Tail / Left-Tail Coupling*)**: selecionar por baixa alavancagem + travas de risco + neutralização de beta pode apagar os `+200%` junto com os `−100%`, devolvendo o retorno à mediana (`~0%`) menos custos.
- Em entradas direcionais, ordens passivas **`ALO`** sofrem seleção adversa (preenchem nos perdedores e perdem rompimentos vencedores), sendo candidatas apenas a *hedge* de beta e rebalanceamentos não urgentes (ver [Execução com Identidade de Carteira e Alpha Skew](execucao-identidade-carteira-skew-hyperliquid.md)).

### Bateria forense `T1–T4` (100% offline em 21/01, `R$ 0`)

| Teste | O que mede | Critério de refutação |
|---|---|---|
| **T1 — Acoplamento das Caudas** | Separa contas por anatomia prévia de risco (baixa alavancagem e zero *averaging down* vs. alavancados/*martingale*) e mede média, mediana, `% > +100%` e `% de quebras`. *(Ressalva de dados: `portfolio-perp-pit.json.gz` só tem saldo/PnL; a anatomia real de alavancagem e *averaging down* sai dos logs de 30 d da `v5b`/`v6` em 21/01.)* | Anatomia limpa reduz quebras mas perde a cauda direita, ficando com média futura $\le 0$. |
| **T2 — Decomposição `spot + perp` e $\alpha_{\text{rel}}$** | Nos 30 d da `v6` (+ foto opcional de `spotClearinghouseState` das 66 contas), separa falsos *shorts* de *spot* volátil, beta de BTC/ETH e alfa puro de seleção relativa ($\alpha_{\text{rel}}$) já descontando custo/*funding* do *hedge*. | $\alpha_{\text{rel}} \le 0$ ou sem superar o Controle de 33 contas. |
| **T3 — Ablação *Behavioral Freeze*** | Replay nos snapshots da `v6` comparando `R0` (Livro B bruto), `R1` (`R0` + `reduce-only` em $\Delta L_{\text{ativo}}$ / *averaging down*), `R2` (`R1` + corte em $Z_{\text{liq}}$ extremo) e `R3` (Livro A atual). | `R1`/`R2` não melhora retorno líquido nem *MaxDD* sobre `R0`, ou todas fecham negativas/indistinguíveis do Controle. |
| **T4 — Seleção Adversa do `ALO`** | Replay realista exigindo cruzamento estrito do preço limite para preencher em `R1`, comparando trades preenchidos vs. não preenchidos. | Trades perdidos concentram o ganho e preenchidos ficam negativos após custos. |

Se em 21/01 a `v6` reprovar em [D-012](../DECISIONS.md) e **`T1 + T2`** confirmarem acoplamento das caudas e $\alpha_{\text{rel}} \le 0$, o problema das quebras fica encerrado como limite estrutural do universo de traders copiáveis, sem justificar nova engenharia.

## 7. Hipóteses de ajuste de giro e ruído na `v6` — e seus *trade-offs* (2026-12-24)

**Hipóteses arquiteturais em `draft` (não testadas; não alteram a `v6` em execução na OCI nem `D-012`).** No código atual (`tools/hyperliquid/v6_index.py`), o motor rebalanceia a cada `5 min` (`REBALANCE_S = 300`), com banda de `10%` (`REBALANCE_REL = 0,10`) e piso de `US$ 50` (`0,5%` da banca), pagando `~19,5 bps`/lado (`base`) inclusive quando o desvio vem apenas de oscilação de preço (`positionValue / av`). Nos primeiros 2,1 dias na OCI, esse giro já projetava `~1,0%–1,5%/mês` de custo no `A|base` (e o dobro no `B|base`) contra `+1,55%/mês` brutos da Camada 1.

### Soluções candidatas para o giro (custo de execução)

| Ajuste candidato | O que resolve | Consequência / onde pode **reduzir rendimento** ou criar risco |
|---|---|---|
| **A1. Espaçar rebalanceamento (`5 min` → `1 h`, `4 h` ou `1×/dia`)** | Corta `50%–80%` das taxas e *slippage* (`~+0,5%` a `+1,2%/mês` economizados) e reduz cortes prematuros em vencedores. | Aumenta o atraso de saída (*tracking error*): se um trader fecha antes de uma reversão brusca, o índice devolve o ganho até o próximo ciclo; também atrasa reação a colapsos (exige gatilho de emergência separado para `reduce-only` / $Z_{\text{liq}}$). |
| **A2. Alargar banda de inércia (*deadband*: `10%` → `25%–35%` e piso `≥ 2%` da banca)** | Ignora micro-ajustes dos 33 traders, reduzindo giro desnecessário. | Gera **deriva de carteira (*drift*)**: o livro fica `20%–30%` desalinhado do alvo por dias, sub-alocando o início de trades vencedores ou carregando resíduos de posições já abandonadas. |
| **A3. Rebalancear só em mudança real de `szi` (não por variação de preço)** | Elimina o “giro fantasma” quando nenhum trader operou mas o preço oscilou `+12%`, preservando a cauda direita (Contradição A). | Permite que uma moeda vencedora cresça além do peso planejado (ex.: `15% → 30%+`), **elevando concentração e *drawdown*** em reversões; exige manter uma trava de teto máximo de emergência por ativo (válvula de segurança, não rebalanceamento contínuo). |

### Soluções candidatas para o ruído (volatilidade e poder estatístico)

| Ajuste candidato | O que resolve | Consequência / onde pode **reduzir rendimento** ou criar risco |
|---|---|---|
| **B1. Corrigir conta unificada (`spot + perp` real ou excluir *spot* volátil)** | Remove falsos *shorts* de quem faz *hedge* contra *spot* (`BTC`, `ETH`, `HYPE`), cortando choques espúrios de beta negativo. | **Excluir** contas com *spot* volátil reduz o universo elegível (menos diversificação); **somar** o delta *spot* pode importar *holdings* passivos de longo prazo do trader, injetando beta *long* indesejado no índice. |
| **B2. Neutralização central de beta ao BTC/ETH (*Center Book*)** | Reduz fortemente a volatilidade mensal e impede quedas sincronizadas (como ago/2026 `−31 p.p.`), isolando seleção relativa ($\alpha_{\text{rel}}$). | **Pode apagar o próprio lucro** se a habilidade real dos traders for acertar a direção do BTC/ETH (*market timing*), além de somar custo de execução e *funding* da perna de *hedge*. Só justificável se `T2` provar $\alpha_{\text{rel}} > 0$. |
| **B3. Ampliar o número de contas (`33` → `60–100`)** | Reduz ruído idiossincrático na proporção $1/\sqrt{N}$ e aumenta o *netting* natural entre contas, baixando o giro líquido. | **Diluição do sinal:** ampliar a cesta pode exigir relaxar filtros ou incluir contas menos ativas/mais próximas da média do mercado (`~0%`), além de dobrar o consumo de peso na API da Hyperliquid. |
| **B4. Alongar janela de validação (`30 d` → `90–180 d`)** | Único remédio real contra o ruído estatístico intrínseco de 1 mês (mesmo um motor de Sharpe `1,5` tem `~33%` de chance de fechar um mês isolado negativo, mas `~77%–85%` positivo em 3–6 meses). | **Custo de tempo e mudança de regime:** atrasa decisões em 3–6 meses, período em que o regime de mercado ou a composição dos traders pode mudar. |

### Regra de calibração e disciplina
Nenhuma combinação `A1–A3` + `B1–B4` cria retorno positivo se o sinal subjacente for nulo (Teorema da Parada Opcional, Seção 6). Todos os ajustes acima ficam condicionados à leitura oficial de 19–21/01 (`D-012`/`D-013`) e ao raio-X **`T1–T4`**, e qualquer teste futuro exigirá pré-registro em amostra nova (sem otimizar banda ou frequência sobre os mesmos 30 dias da `v6`).

**Nota contextual sobre a conclusão do Maximus:** na mesma troca, o Maximus voltou a sugerir V1 (opções binárias Polymarket × HL), V3 (LP concentrado + *hedge*) e HLP (+17,2% a.a., queda < 1%) como planos B. Esses pontos já haviam sido atualizados/refutados na análise paralela de 2026-12-24: spread cripto na Polymarket já em `1,0¢` contra `1,05¢/min` no BTC (V1), concentração `21×` multiplicando taxas e LVR igualmente (V3), HLP com `+10%` nos últimos 12 meses e queda de `−5,9%` em 2023, e V4 encerrado na porta de entrada por amostra insuficiente (`22` *cliffs* contra `200` exigidos, [D-029](../DECISIONS.md)).

## Fonte

- Resposta técnica do Maximus em 2026-12-24 sobre o problema central da v6 (em continuidade à análise de vetores [resposta-maximus-vetores-2026-12-24.md](../raw/processed/resposta-maximus-vetores-2026-12-24.md)), verificada contra `tools/hyperliquid/v6_index.py` e o cache local em 2026-12-24.
- Segunda resposta técnica do Maximus em 2026-12-24 sobre a hipótese “Pod Shop sintético” (*Behavioral Freeze* `reduce-only`, Acoplamento das Caudas e bateria forense `T1–T4`), com ressalva de cobertura de dados do cache `portfolio-perp-pit.json.gz`.
- Discussão de 2026-12-24 sobre os parâmetros reais de giro em `tools/hyperliquid/v6_index.py` (`REBALANCE_S = 300`, `REBALANCE_REL = 0,10`, `REBALANCE_MIN_USD = 50`) e trade-offs de redução de giro e ruído (`A1–A3`, `B1–B4`).

## Páginas relacionadas

- [O Que É Previsível na Cópia de Traders — Hyperliquid](o-que-e-previsivel-hyperliquid.md)
- [Motor de Pesos do Índice de Traders — Hyperliquid](motor-pesos-hyperliquid.md)
- [Séries de Promoção e Rebaixamento de Carteiras — Hyperliquid](series-promocao-rebaixamento-hyperliquid.md)
- [Rotação Contínua e Filtros Anti-Hedge — Hyperliquid](rotacao-filtros-hyperliquid.md)
- [Confluência de Alta Convicção e Especialista por Ativo — Hyperliquid](confluencia-especialista-ativo-hyperliquid.md)
- [Motor Consolidado Multi-Bloco e Empilhamento de Yield — Hyperliquid](motor-consolidado-multibloco-hyperliquid.md)
- [Sorte, Maldição do Vencedor e Ruído na Seleção — Hyperliquid](sorte-ruido-selecao-hyperliquid.md)
- [Execução com Identidade de Carteira e Alpha Skew — Hyperliquid](execucao-identidade-carteira-skew-hyperliquid.md)
