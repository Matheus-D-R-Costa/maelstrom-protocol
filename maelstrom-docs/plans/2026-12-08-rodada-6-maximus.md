# Rodada 6 — Revisão Adversarial do Protocolo

## Mensagem para enviar ao Maximus

Estamos encerrando a fase de exploração inicial do Maelstrom. O objetivo desta rodada **não é gerar uma nova arquitetura nem código**. É revisar criticamente a evidência e o protocolo de avaliação antes de coletar mais dados.

### O que foi executado

- Sonda somente leitura no PumpSwap público.
- 60 s de amostra limpa com 12.248 eventos, 6.208 Buy, 5.729 Sell, 2 CreatePool e 1 Withdraw.
- Cobertura de assinaturas: 247/247 em cinco slots, sem faltantes ou extras, com 106 inversões de ordem intrasslot.
- Adaptador offline: 450 pools, 11.299 transições de reservas, 2 divergências (0,0177%).
- Validação contra vaults reais: 3/3 Buy/Sell e 1/1 Withdraw exatos.
- Harness B0/B1/B1b: três janelas consecutivas de 60 s, mesma sessão.
- Sem custos, B1b teve medianas positivas nas três janelas (+0,814%, +0,007%, +0,002%), mas em duas delas praticamente zero.
- Com 100 bps ilustrativos, B1b teve mediana negativa nas três janelas (−1,186%, −1,993%, −1,998%).
- Uma janela teve média de B0/B1 acima de 3.700% por um outlier extremo, enquanto a mediana era negativa.

Isso é evidência de engenharia, não de rentabilidade. A mina de dados ainda é curta, da mesma sessão e sem ordem intrasslot exata.

### Protocolo que queremos revisar

1. **12 janelas independentes de 60 s**, em pelo menos 3 dias e 4 faixas de horário, sem escolher janela por resultado.
2. Harness congelado: aquecimento 30 s, horizonte 10 s, acumulação 15 s, mínimo de 1 compra anterior.
3. Unidade de evidência: **janela**, não trade individual.
4. Mediana líquida por sinal como métrica primária; média aparada, p10, hit rate, `missing_forward`, concentração e `main_driver` como secundárias.
5. Custo: 0 bps diagnóstico e 100 bps por round trip como estresse conservador ilustrativo.
6. Meta proposta de edge: `max(0,25% líquido por trade; 2 × custo round-trip medido no futuro)`.
7. Meta de negócio proposta: ≥1% ao mês líquido sobre capital alocado, depois de OPEX, com drawdown a definir.
8. Moeda: edge primário em SOL; reportar USD e BRL pelas conversões reais; decisão de negócio na moeda de financiamento.
9. Favorável preliminar somente se B1b superar B0/B1 e tiver mediana/aparada positivas em pelo menos 8 de 12 janelas, sem concentração dominante.
10. Qualquer resultado favorável autoriza apenas desenhar shadow; capital real exige shadow, micro-piloto, custos reais e decisão explícita do fundador.

## Perguntas objetivas

1. **Interpretação:** quais conclusões sobre B1b são inválidas, exageradas ou ainda impossíveis de tirar com essa amostra? O que os três resultados medianos realmente permitem dizer?

2. **Métrica:** a proposta de usar B1b como mediana líquida por trade e janela como unidade de evidência é correta? Onde ela ainda mistura dependência, sobreposição ou seleção?

3. **Meta por trade:** `0,25% líquido + 2× custo round-trip` é um critério razoável de pesquisa, ou ainda é arbitrário? Como você formularia um MESE que não dependa de um número inventado?

4. **Meta de negócio:** 1% ao mês líquido sobre capital alocado após OPEX é uma meta coerente para um projeto com banca inicial de R$ 100? Como separar teste técnico, meta de negócio e retorno sobre tempo de engenharia?

5. **Moeda:** avaliar edge em SOL e reportar USD/BRL é suficiente? Em que ponto a variação cambial deve reprovar uma estratégia que é positiva em SOL?

6. **Protocolo de 12 janelas:** 12 janelas em 3 dias e 4 faixas é suficiente para uma primeira decisão? O que deve ser pré-registrado para evitar escolher janelas, tokens ou horários depois do resultado?

7. **Agregação:** como comparar janelas sem transformar trades correlacionados em evidência falsa? Mediana das medianas, block bootstrap, contagem de janelas vencedoras ou outro desenho? Quais limitações?

8. **Outliers e concentração:** além de média aparada e top 5%, que regra objetiva deve impedir que um único token/carteira/window determine a conclusão?

9. **Leakage e confounders:** quais vazamentos e vieses ainda restam no harness (entrada na próxima observação, ausência de `tx_index`, seleção de carteiras por atividade, B1b por janela, sobrevivência de pools)? Como corrigir sem fingir precisão que os dados não têm?

10. **Custo e execução:** qual modelo mínimo de custos devemos exigir antes de chamar qualquer resultado de “economicamente interessante”? Como incorporar slippage, impacto, prioridade e falhas sem inventar parâmetros?

11. **Dados gratuitos:** dado o volume de ~85–305 MB por poucos minutos, instabilidade do endpoint público e falta de SLA, qual é o plano mais honesto para obter 12 janelas em dias distintos sem coleta contínua nem gasto? O que deve ser registrado como lacuna?

12. **Regra de decisão:** diferencie claramente:
    - resultado bom que autoriza shadow;
    - resultado bom que autoriza microcapital;
    - resultado negativo;
    - resultado inconclusivo;
    - limite de governança por tempo/orçamento.

13. **O que você mudaria no protocolo?** Aponte apenas o que é material. Não acrescente novas camadas de arquitetura.

14. **O que faria você dizer para parar o projeto?** Defina sinais que não possam ser explicados indefinidamente como “falta de otimização”.

## Formato da resposta

Responda com:

1. correções objetivas ao protocolo;
2. lista de riscos/confounders ainda abertos;
3. proposta de regra de decisão (sem inventar probabilidades);
4. o que deve ser decidido pelo fundador;
5. apenas então, sugestões de próximo experimento.

Não gere código. Não use novos números como fatos sem fonte. Não trate recomendações como decisões aprovadas.
