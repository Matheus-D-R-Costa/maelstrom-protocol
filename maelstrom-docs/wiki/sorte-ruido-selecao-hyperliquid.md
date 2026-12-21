---
titulo: "Sorte, Maldição do Vencedor e Ruído na Seleção — Hyperliquid"
tipo: wiki
status: draft
atualizado: 2026-12-21
decisoes: []
supersede: []
---

# Sorte, Maldição do Vencedor e Ruído na Seleção — Hyperliquid

Escolher traders pelo desempenho passado pode premiar sorte junto com habilidade; estas hipóteses explicam por que a seleção da v5b precisa de teste fora da amostra antes de ser chamada de boa.

**Hub:** conecta a seleção de carteiras, o protocolo estatístico, a rotação de filtros da Hyperliquid e a validação em *shadow mode*. **Todas as afirmações abaixo são hipóteses e estimativas aproximadas, não fatos medidos sobre os traders; nenhuma decisão selada é implementada aqui.**

## H1 — Um filtro de consistência também aprova sorte
Se cada mês fosse cara ou coroa (nenhuma habilidade), a chance de uma conta ter ≥ 8 meses positivos em 12 seria **19,4%**. Sobre 1.970 contas, centenas passariam por acaso num critério de "≥ 60% de meses positivos". Na v5b passaram 93 (4,7%), menos do que esse acaso puro, o que é compatível com traders reais terem deriva negativa por custos. **Isso não prova que os 93 sejam sorte**: mostra que o filtro sozinho não distingue habilidade de acaso. A distinção exige teste fora da amostra.

## H2 — O Maelstrom não é um S&P 500 de traders
O S&P 500 escolhe empresas por tamanho e carrega o mercado; não afirma escolher vencedores. Selecionar "os melhores traders" por PnL passado se parece mais com escolher gestores de fundos pelo histórico recente, prática em que a persistência de desempenho costuma ser fraca. A analogia de índice vale para a **diversificação e a rotação por regras**, não para a premissa de que o passado escolhe o futuro.

## H3 — Maldição do vencedor
Ao escolher os 10 melhores de muitos por uma métrica ruidosa, os escolhidos tendem a ser os que tiveram mais sorte somada a algum talento; no futuro, o resultado deles tende a voltar em direção à média. Filtro rigoroso ajuda quando o critério mede habilidade e piora quando mede ruído. Hoje não se sabe em qual caso a v5b está.

## H4 — Mês negativo não é, sozinho, sinal de edge acabando
Somando a chance de mês negativo de cada trader do Principal da v5b (pela fração histórica de meses positivos na watchlist congelada), o esperado num mês qualquer é **≈ 3,2 traders negativos**; no congelamento havia **4** com PnL perp negativo na janela de 30 dias do leaderboard. É compatível com ruído normal. Remover traders por um mês ruim pode virar rotação que compra topo e vende fundo; manter quem perdeu o edge custa dinheiro. Qualquer regra de remoção precisa ser testada antes.

## H5 — O ranking por `consistency_score` é ruidoso
O escore é mediana mensal dividida pelo desvio, calculado com 12 a 30 meses por trader. Aproximando pelo erro padrão de um índice de Sharpe com retornos independentes e normais, o erro fica entre **≈ 0,18 e 0,31** nos 10 do Principal, cujos escores vão de 0,11 a 0,66. A diferença entre o 3º (0,288) e o 10º (0,112) cabe em cerca de um erro padrão. A ordem entre os 10, e entre eles e os 83 aprovados não escolhidos, é em boa parte ruído. A aproximação é grosseira: o escore usa mediana e desvio populacional, não média e desvio amostral.

## H6 — Ajustes sem teste não têm benefício evidente
Exigir mais ciclos, punir forma recente ou trocar o ranking pode ajudar ou piorar; mexer sem medir vira mais uma rodada de ajuste sobre o mesmo histórico, o mesmo problema de H1. A ordem proposta: testar a regra atual fora da amostra e só então testar variações **no mesmo teste**, mantendo apenas as que melhorarem o resultado fora da amostra. O desenho está em [Gate v5b — persistência da seleção](../plans/2026-12-21-hyperliquid-gate-v5b.md), ainda não aprovado.

## Resultado do Gate v5b (2026-12-21)
O [Gate v5b](../raw/processed/2026-12-21-hyperliquid-gate-v5b-report.md) aplicou a regra de consistência em três cortes de 2026 sobre as 1.970 contas e terminou **INCONCLUSIVO**: aprovados ficaram +2,5 e +2,4 p.p./mês acima dos reprovados nos dois primeiros cortes e −4,0 p.p. no terceiro (agregado +0,29 p.p., p = 0,54). A correlação entre `consistency_score` e resultado futuro dentro dos aprovados ficou perto de zero (+0,02, +0,10, −0,11), o que é compatível com H5. Não houve mês em que quase todos os aprovados perdessem (máximo de 41% negativos), o que é compatível com H4. H1 e H3 seguem sem refutação nem confirmação: a regra não mostrou vantagem confiável, o que não prova que seja inútil.

**Camada 1 (2026-12-21):** o pré-filtro de PnL acumulado ≥ US$ 50 mil, aplicado sem olhar o futuro, deu PASSAR (+1,55 p.p./mês, p = 0,014), ao contrário da consistência e do ranking. Ainda num universo com viés de sobrevivência.

**Universo "como era na data" (2026-12-21):** sem viés de sobrevivência, a camada 1 ficou INCONCLUSIVO (+3,7 p.p. em 3 meses, p = 0,060), na mesma direção mas abaixo do limiar; a consistência não pôde ser testada (poucos aprovados). O trader elegível típico teve mediana perto de zero ou negativa, e cerca de 1 em 6 quebrou. Ver [relatório](../raw/processed/2026-12-21-hyperliquid-gate-v5b-report.md).

## Fonte
- Watchlist congelada [v5b](../plans/2026-12-20-hyperliquid-shadow-watchlist-v5b.json) (`positive_month_frac`, `active_months`, `consistency_score`, `perp_month_pnl`) e regra de consistência em `tools/hyperliquid/shadow_select.py`.
- Estimativas e argumentos apresentados pelo assistente ao fundador em 2026-12-21, registrados a pedido do fundador como hipóteses.

## Páginas relacionadas
- [Troca de Carteiras e Traders que Somem — Hyperliquid](troca-carteiras-hyperliquid.md)
- [O Que É Previsível na Cópia de Traders — Hyperliquid](o-que-e-previsivel-hyperliquid.md)
- [Seleção de Carteiras e Anti-Farming](selecao-carteiras-anti-farming.md)
- [Protocolo Estatístico de Validação](protocolo-estatistico.md)
- [Rotação Contínua e Filtros Anti-Hedge — Hyperliquid](rotacao-filtros-hyperliquid.md)
- [Validação em Shadow Mode](validacao-shadow-mode.md)
- [Sinal Agregado de Contas Consistentes — Hyperliquid](sinal-agregado-hyperliquid.md)
