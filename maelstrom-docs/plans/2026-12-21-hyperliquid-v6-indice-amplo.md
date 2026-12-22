# v6 — índice amplo de traders (Hyperliquid, shadow)

**Status:** plano em draft, escrito a pedido do fundador em 2026-12-21. **Não autoriza** implementação, consultas, triagem, serviço novo nem qualquer mudança na OCI. Continua dentro de D-009: shadow em papel, sem capital, ordens ou chaves. A v4 e a v5b seguem intocadas.

## Pergunta
Um índice amplo de traders copiáveis, **sem escolha por desempenho**, com pesos por risco, trava de direção, alvo de volatilidade e livro consolidado, tem resultado líquido positivo e quedas menores que a v5b, daqui para frente e fora do universo de sobreviventes?

## Por que esta forma
Resultado das simulações de 2026-12-21 ([relatório do Gate v5b](../raw/processed/2026-12-21-hyperliquid-gate-v5b-report.md), [séries](../wiki/series-promocao-rebaixamento-hyperliquid.md), [motor de pesos](../wiki/motor-pesos-hyperliquid.md)):
- Escolher pelo desempenho passado (consistência, ranking, reseleção, pesos multiplicativos) não mostrou vantagem.
- A diversificação com dezenas de contas explicou quase toda a estabilidade.
- Peso por risco reduziu quedas.
- Os aprovados na consistência compartilham uma inclinação vendida que pesou em ago/2026.

A v6 aposta na estrutura que reduz erros grandes, não em prever quem é melhor. **Nada nela cria edge:** se o conjunto de traders não tiver retorno líquido positivo, ela apenas perde menos.

## Universo
- **Congelado:** [universo de 2026-12-21](2026-12-21-hyperliquid-universe-frozen.json), com 4.827 contas do filtro de tamanho e atividade da v5b e SHA-256 `25bd83a3…`. A lista não muda durante o experimento.
- **Resultado da camada 1 (2026-12-21): PASSAR** (+1,55 p.p. por mês, p = 0,014; [relatório](../raw/processed/2026-12-21-hyperliquid-gate-v5b-report.md)). Pela regra abaixo, o sorteio usa só contas com `allTime` ≥ US$ 50 mil no congelamento (1.941 das 4.827), a confirmar pelo teste do universo "como era na data".
- **Teste "como era na data" (2026-12-21): INCONCLUSIVO** (P − N = +3,7 p.p. em 3 meses, p = 0,060; P quebra menos, 12–14% × 17–19%). Não confirma nem contradiz com a força exigida, e esta regra não previu esse caso: **pendente de decisão do fundador**. O mesmo teste mostrou que o trader elegível típico tem mediana perto de zero ou negativa em 3 meses, o que enfraquece a premissa de um índice amplo sem filtro.
- **Condicional à camada 1, decidida agora:**
  - Se o teste da camada 1 do Gate v5b der **PASSAR**, o sorteio usa só as contas com `allTime` ≥ US$ 50 mil no congelamento.
  - Caso contrário (PARAR ou INCONCLUSIVO), usa todas as 4.827.

## Escolha dos traders (sem desempenho)
- **Filtros de copiabilidade da v5b, sem os de PnL e consistência:**
  - 5 ou mais ciclos fechados em 30 dias;
  - tempo mediano de posição entre 60 minutos e 14 dias;
  - no máximo 100 fills por dia;
  - sobreposição comprado e vendido de no máximo 10%;
  - sem martingale;
  - posições abertas dentro do limite.
- **Ordem de triagem:** sorteio com semente `20261221` sobre o universo; a triagem para quando **50** contas passarem.
- **Índice-controle:** as **50** seguintes que passarem na mesma ordem, disjuntas do índice principal.
- **Custo estimado da triagem:** com a taxa de aprovação do Controle da v5b (~8%), cerca de 1.200 contas avaliadas, com fills e estado. Ordem de 25–35 mil de peso, uns 60 minutos a ≤ 600 por minuto, desta máquina. **Exige autorização própria.**

## Motor (fixado antes de rodar)
- **Capital em papel:** US$ 10.000.
- **Pesos:** proporcionais a 1/desvio dos retornos mensais perp dos últimos 12 meses válidos (piso 0,005), com **teto de 5%** por trader. Contas sem 12 meses recebem o peso mediano.
- **Carteira-alvo por ativo:** soma, por trader, de peso × (posição nocional do trader ÷ saldo do trader) × capital × exposição.
- **Trava de direção:** a exposição líquida, comprada menos vendida, não passa de **50% do capital**. O excesso é cortado proporcionalmente no lado dominante.
- **Teto por ativo:** 20% do capital em nocional bruto.
- **Alvo de volatilidade:** exposição = mín(1, 2,1% ÷ volatilidade diária realizada do índice nos últimos 14 dias). O alvo de 2,1% ao dia equivale a ~40% ao ano. Nos primeiros 14 dias, a exposição é de 50%.
- **Rebalanceamento:** a cada 5 minutos, só quando a diferença para o alvo num ativo passar de 10% do alvo e de US$ 50.
- **Custos:** os mesmos cenários base e pessimista de taxas e slippage da v5b, mais funding.
- **Parâmetros escolhidos sem calibração**, de propósito, para não ajustar ao passado.

## Livros comparados
- **v6-A:** motor completo sobre o índice principal.
- **v6-B:** mesmos 50 traders com pesos iguais, com livro consolidado, sem trava de direção e sem alvo de volatilidade. Isola o efeito das travas.
- **v6-C:** motor completo sobre o índice-controle. Mostra o quanto o resultado depende de quais 50 foram sorteados.
- **v5b Principal e Controle:** os livros atuais, só como referência. A estrutura é diferente (cópia de trades com margem fixa), então a comparação é por retorno sobre o capital e maior queda.

## Dados e orçamento de IP
- **Estado:** `clearinghouseState` dos 100 traders (índice e controle) a cada 60 s, peso 2 cada, ~200 de peso por minuto. Preços por `allMids` a cada minuto, peso 2. Não precisa de fills, porque o motor segue posições, não trades.
- **Orçamento na OCI:** v4 ~804 + v5b ~100–220 + v6 ~200 passa do teto de 1.200. **A v6 só pode começar depois da aposentadoria da v4**, cujos 14 dias fecham em 2027-01-02, e com autorização explícita do fundador para as duas coisas.

## Avaliação
- **Datas:** leitura intermediária aos 14 dias, só descritiva; avaliação aos 30 dias.
- **Favorável, não prova:** v6-A com líquido positivo nos cenários base e pessimista, maior queda menor que a da v6-B, e v6-C com o mesmo sinal da v6-A.
- **Desfavorável:** v6-A com líquido ≤ 0 no cenário base.
- **Inconclusivo:** qualquer outro caso.
- **Teste histórico em paralelo, sem viés de sobrevivência:** em março de 2027, aplicar a regra do índice amplo ao universo congelado nos meses de dez/2026 a fev/2027 (~4.800 consultas `portfolio`, grátis, com autorização própria). Quem quebrar nesse período continua contado.

## Fora deste plano
- **[Sinal contrário das contas voláteis](../wiki/sinal-contrario-volateis-hyperliquid.md):** não é filtro nem trava da v6. Seria uma segunda mudança ao mesmo tempo e impediria saber o que funcionou. Pode virar desafiante depois de testada.
- **Seleção por desempenho, reseleção e rebaixamento:** já sem evidência.

## Riscos
- O índice amplo pode só refletir a média dos traders, que pode ser negativa depois de custos.
- Copiar proporcionalmente ao saldo do trader depende de `accountValue` correto. Contas com saldo em spot ou subcontas distorcem a proporção.
- 30 dias é um regime de mercado só.
- Os parâmetros do motor não foram testados e podem ser ruins; mudá-los no meio invalida o experimento.

## Próximos passos (cada um exige autorização)
1. Decisão do fundador sobre o universo do sorteio, depois da camada 1 (PASSAR) e do teste "como era na data" (INCONCLUSIVO).
2. Implementar o motor e os testes localmente, sem consultas.
3. Triagem dos 100 traders desta máquina.
4. Aposentar a v4 após 2027-01-02, com backup.
5. Subir a v6 na OCI como serviço separado.
