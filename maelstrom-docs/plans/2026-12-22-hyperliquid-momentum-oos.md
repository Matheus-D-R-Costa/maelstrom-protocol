# Momentum fora da amostra, 2023–2026, com universo point-in-time (Hyperliquid)

**Status:** **executado em 2026-12-22, veredito PARAR** ([relatório](../raw/processed/2026-12-22-hyperliquid-momentum-oos-report.md)): Top 10 no custo base, M1 −5,7% a.a. e M2 +1,1% a.a. Plano pré-registrado em 2026-12-22 **antes** de qualquer coleta. O fundador autorizou reabrir a pesquisa **só** para este teste ([D-017](../DECISIONS.md)). D-012 segue intacta para copy trading direcional; v5b e v6 não são tocadas. Execução desta máquina local (IPv4 distinto da OCI), só com POST `/info` gratuito. Papel, R$ 0, sem capital nem ordens (D-009).

## Pergunta
As mesmas M1 e M2 que passaram em 192 dias dos 10 perps de hoje ([relatório](../raw/processed/2026-12-22-hyperliquid-momentum-report.md)) continuam passando de 2023 a 2026, num universo escolhido **na data**, sem saber quais moedas sobreviveriam?

## Coleta (por etapas, teto de 600 de peso/min, para no primeiro erro ou HTTP 429)
1. **`meta`, 1 consulta:** lista de todos os perps, inclusive os marcados `isDelisted: true`.
2. **Piloto de velas diárias:** `candleSnapshot` 1d de BTC e de uma moeda delistada, para confirmar o tamanho do histórico e se moedas delistadas ainda devolvem dados.
3. **Velas diárias de todos os perps:** 1 consulta por moeda, do início de 2023 até o último dia UTC completo.
   - Moeda delistada sem dados na API vira limite declarado no relatório, com a contagem de quantas faltaram. É viés de sobrevivência residual.
4. **Universo calculado offline:** a partir das velas, calcula-se em quais dias cada moeda esteve no Top 20 da data.
5. ***Funding* só onde precisa:** `fundingHistory` apenas das moedas que entraram no Top 20 em algum dia, e só nos períodos em que poderiam estar na carteira (do dia seguinte à entrada no Top 20 até 3 dias depois da saída, juntando intervalos próximos).
   - Antes dessa etapa, o número de páginas é estimado e informado no log. A coleta segue no mesmo teto.

## Universo point-in-time
- **Elegibilidade na decisão do dia t:** a moeda precisa ter fechamento diário nos 30 dias até t (inclusive).
- **Ordenação:** volume em dólar dos últimos 30 dias, Σ(fechamento × volume) até t.
- **Oficial:** **Top 10**. **Diagnóstico:** Top 20.
- **Início da avaliação:** primeiro dia em que o Top 10 tem 10 moedas elegíveis. As M1 e M2 só usam dias com o histórico de 14 dias completo.

## Regras (iguais às já testadas, sem calibrar)
- **M1 e M2:** as mesmas do [plano anterior](2026-12-22-hyperliquid-momentum.md):
  - retorno de 14 dias e volatilidade de 14 dias;
  - alvo de 2,1%/dia, com 0,5 de exposição nos primeiros 14 dias;
  - teto bruto de 100%;
  - faixa de 10%;
  - M2 refeita a cada 3 dias, com 3 compradas e 3 vendidas e 1/6 cada.
  - A diferença é que só entram moedas do universo do dia. Uma moeda que sai do universo vai a zero na M1 e sai na próxima troca da M2.
- **Preço e *funding*:** preço ausente no dia seguinte conta retorno 0. *Funding* ausente num dia de posição conta 0 e é contado e reportado.
- **Custos oficiais:** base de 19,5 bps por lado (39 bps ida e volta) e pessimista de 54,5 bps por lado (109 bps).
- **Diagnóstico de custo maker:** 5 bps por lado (10 bps ida e volta).
- **Referências:**
  - comprar e segurar BTC;
  - cesta igual point-in-time: comprada nas 10 moedas do universo do dia, refeita a cada 3 dias, sem alvo de volatilidade.
- **Período completo:** o funding vale com as mesmas regras de dia UTC usadas antes. Um dia de posição recebe ou paga as taxas horárias que vencem dentro dele.

## Medidas
- **Período completo:** CAGR líquido, Sharpe anualizado (√365) e maior queda.
- **Metades:** CAGR das duas metades do período completo, divididas pelo ponto médio do calendário.
- **Anos:** retorno de cada ano civil, reportando 2023 parcial e 2024, 2025 e 2026.
- **Diagnósticos:** contribuição das pontas comprada e vendida, e fatia da maior moeda no ganho.

## Critério pré-registrado (custo base, Top 10, período completo)
- **PASSAR:** M1 ou M2 com, ao mesmo tempo:
  - CAGR ≥ **15% a.a.**;
  - Sharpe ≥ **0,8**;
  - retorno positivo em **pelo menos 2 de 3 anos** (2024, 2025, 2026) **ou** CAGR positivo nas **duas metades**;
  - nenhuma moeda acima de **50%** do ganho.
- **PARAR:** M1 e M2 falham as duas, cada uma por pelo menos um destes motivos:
  - CAGR < **8% a.a.**;
  - retorno negativo em **2 ou mais** dos 3 anos.
- **INCONCLUSIVO:** os demais casos.

O Top 20, o custo pessimista, o maker e as referências são reportados, mas não decidem o veredito.

## Limites esperados
- **Delistadas sem dados:** se a API não devolver velas de moedas delistadas, o viés de sobrevivência fica parcialmente.
- **Volume da vela:** é o volume da Hyperliquid, não o do mercado inteiro.
- **Execução:** fechamento diário, sem *stops* nem o caminho dentro do dia.

## Próximos passos
1. Executar a coleta e a análise acima (autorizado).
2. Se passar, um shadow em papel exigiria autorização própria e respeitaria D-012.
