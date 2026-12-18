# Maximus — Rodada 5 (síntese)

## Proveniência e limites

Registro por síntese elaborado pelo assistente em 2026-12-08 a partir da resposta da Rodada 5 colada pelo fundador no chat. **Não é transcrição literal nem exportação do original.** A íntegra permanece na conversa. As propostas abaixo são de Maximus; nenhuma foi selada como decisão do fundador.

A Rodada 5 respondeu às perguntas 22–26 (banca, risco e capacidade) e incluiu uma Parte 0 de correções da Rodada 4. Não foi usado capital real, OCI ou teste de execução nesta resposta.

## Parte 0 — Correções da Rodada 4

- **Rentabilidade absoluta versus benefício do grafo:** propõe dois testes separados, com limiares e cálculos de poder próprios. O Teste A exige que o limite inferior do IC supere `MESE_abs`; o Teste B mede a diferença pareada `Candidato − B1b` contra um `MESE_grafo` que cubra o custo incremental.
- **Herfindahl:** mede concentração econômica; não é número de observações independentes. Dependência deve ser estimada separadamente por tempo, token/cluster e regimes.
- **Boas práticas de avaliação:** exploração só na calibração; variantes congeladas antes de validação/holdout; qualquer ajuste após olhar a janela consome aquela janela; para shadow/piloto, propõe limites sequenciais ou sequências de confiança sempre válidas.
- **Live-to-sim:** propõe decomposição sequencial/telescópica entre timing/inclusão, taxas/execução e residual; residual começa não explicado. Reação adversarial exige experimento causal separado.
- **Dados por programa:** PumpSwap/Raydium/CLMM/DLMM têm estados e fórmulas próprios; saldos de vault não são suficientes universalmente.
- **Replay:** shadow deve gravar o log exato recebido, com payloads, tempo monotônico, commitment e ALTs; o replay precisa reproduzir bit a bit e a ingestão deve ser comparada aos blocos finalizados.
- **Emergência/fatiamento:** venda integral e fatiamento são políticas candidatas, não regra universal; devem ser testadas sob estresse de liquidez.
- **Sizing simples:** `q = min(q_plano, f_trade·B_risco, β_liq·D_exec)`, com piso econômico; Kelly fracionado só após evidência multi-regime e teste de portfólio.

## 22 — Sizing enquanto a vantagem é incerta

Recomenda limites simples e três travas:
- tamanho fixo do degrau experimental;
- fração máxima do capital de risco;
- fração da profundidade executável da pool.

Inclui `q_min` e descarta o sinal se o custo fixo tornar a ordem antieconômica. Separa controles operacionais de hipóteses de desempenho. Kelly só seria admitido após lucro absoluto comprovado, operação live sem gap crítico, estabilidade multi-regime, poder preditivo da variável de modulação e comparação direta de portfólio. A função exata de `D_exec` e os parâmetros continuam abertos.

## 23 — Limites além do tamanho por trade

Propõe:
- teto total e `K_max`, incluindo ordens reservadas/incertas, com reserva de SOL para taxas;
- exposição por token, pool, carteira-alvo, deployer, cluster e narrativa;
- dimensionamento pelo pior caso de correlação;
- pacing temporal de entradas;
- pausa por perda conjunta em tempo real;
- reconhecimento explícito do fator comum SOL.

Classifica cluster e narrativa como experimentais. A pausa por perda conjunta depende de dados/marcação off-chain.

## 24 — Gasto, exposição e perda

Separa:
1. **Gasto:** capital bruto que sai em compras, independentemente de retorno.
2. **Exposição:** posições abertas + ordens reservadas/em voo/incertas, a custo ou a valor de liquidação.
3. **Perda:** variação de patrimônio, realizada + executável não realizada + taxas + write-offs, contra capital inicial ou high-water mark.

Sugere on-chain sem oráculo: teto de gasto por trade, teto por janela, piso de caixa da vault, allowlist de DEX, isolamento de saque.
Off-chain: exposição a valor executável, PnL/drawdown em SOL e USD, limites de cluster/regime. O piso de caixa não mede desvalorização de tokens; não equivale a limite total de perda.

## 25 — Capacidade financeira

Propõe:
- estimativa pré-live com S1/S2/S3 em uma grade de `q` e tetos de capital;
- observar lucro líquido marginal e divergência entre cenários contrafactuais;
- medir capacidade no ponto em que o retorno marginal não compensa risco/custo;
- testar escala em degraus com A/B contemporâneo e comparação entre `q_k` e `q_{k+1}`;
- parar de subir quando lucro marginal ≤0, drawdown de estresse piora, reação adversa aparece ou a frequência/utilização satura.

A alegação de que o A/B elimina confounding por regime é uma proposta; a execução e o impacto entre as duas ordens ainda precisam de desenho cuidadoso.

## 26 — Redução, pausa e retomada

Propõe diagnóstico diferencial:
1. defeito operacional/engenharia → hard stop imediato e correção;
2. falha de dados/ingestão → pausa de entradas e fallback;
3. perda normal da estratégia → não pausar por ruído; reduzir só em degraus pré-registrados;
4. mudança de regime/degradação de alpha → redução/pausa conforme variável exógena ou limite estatístico.

Mantém shadow ativo durante pausas, retomada por normalização do ambiente ou novo ciclo de pesquisa, histerese e teste de regras de retomada como hipótese. O limite de perda máximo do piloto é reservado ao fundador.

## Decisões ainda reservadas ao fundador

Capital de risco, primeiro degrau, grade de capacidade, kill-switch, moeda-base, `MESE_abs`, `MESE_grafo`, retorno marginal mínimo, orçamento de OPEX, preferência por micro-sonda durante reduções e governança de tentativas.

O fundador respondeu nesta sessão que **R$ 100** é a perda máxima aceita em eventual teste técnico e **R$ 500** é referência de planejamento, não verba comprometida. A meta financeira ainda precisa de unidade e horizonte; a sugestão inicial de 1–2% por trade foi apresentada como alvo, mas o fundador pediu uma recomendação melhor.
