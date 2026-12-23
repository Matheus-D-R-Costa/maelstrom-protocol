# Índice curado de *User Vaults* contra 100% HLP, 2023–2026 (Hyperliquid)

**Status:** **executado em 2026-12-23: PARAR; frente encerrada pelo fundador ([D-024](../DECISIONS.md)).** V0 −76,2%, V1 −29,6% e V2 −24,9% a.a., contra +17,2% a.a. do HLP. Veja o [relatório](../raw/processed/2026-12-23-hyperliquid-vault-index-report.md). Plano pré-registrado em 2026-12-23 **antes** de baixar qualquer dado de vaults e antes de qualquer simulação. Frente nova *kill-fast* autorizada pelo fundador ([D-023](../DECISIONS.md)). Não altera D-012 nem as frentes encerradas (D-016, D-018, D-020, D-022). v5b e v6 não são tocadas. Papel, R$ 0, sem capital, contrato nem ordens (D-009).

## Pergunta
Um Meta-Vault na HyperEVM (depósitos via `CoreWriter.vaultTransfer`, sem *slippage* de copy trading) que escolhe *User Vaults* da HyperCore por regras objetivas, sem olhar o futuro e incluindo os vaults fechados ou quebrados, rende com folga mais que deixar 100% no HLP, já pagando taxa dupla (vault subjacente + Meta-Vault)?

## Dados
- **Lista de vaults:** 1 download de `https://stats-data.hyperliquid.xyz/Mainnet/vaults`.
  - Exclui `relationship.type == "child"` (sub-vaults internos do HLP).
  - O vault com `relationship.type == "parent"` é o HLP, usado como referência.
- **Detalhes:** POST `/info` `{"type": "vaultDetails"}` para o HLP e para cada vault que não é *child* com max(|PnL `allTime`|) ≥ US$ 10 mil **ou** TVL ≥ US$ 10 mil.
  - Se passar de 1.500 vaults, o corte sobe para US$ 25 mil.
  - A contagem é medida e registrada aqui (emenda) antes de baixar os detalhes.
- **Coleta desta máquina local**, com IPv4 distinto da OCI: só endpoints públicos gratuitos, teto de **960 de peso por minuto**, parada no primeiro erro ou HTTP 429.
- **Piloto:** 2 vaults (1 aberto e 1 fechado) antes da coleta completa. Confirma o formato de `portfolio` e a resolução da série `allTime` (`accountValueHistory` e `pnlHistory`).
  - Se a série for mais grossa que mensal, o cálculo mensal é revisto **em emenda antes de qualquer simulação**.
- **Brutos fora do git** (pasta `raw/processed/2026-12-23-hyperliquid-vault-index/`, subpastas `stats/` e `details/`). Versionados: `manifest.json` (SHA-256), `requests.json` e os resumos.

## Emenda antes da coleta dos detalhes (2026-12-23)
Contagem medida na lista baixada (1 GET, HTTP 200), antes de qualquer `vaultDetails`:
- 9.482 linhas: 9.474 normais, 7 *child* e 1 *parent* (HLP, `0xdfc24b07…`, TVL US$ 136,7 mi).
- Corte de coleta de US$ 10 mil: **1.255 vaults**, HLP incluído e **623 fechados**. Abaixo de 1.500, então o corte fica em US$ 10 mil (com US$ 25 mil seriam 765).
- Custo estimado: 1.255 consultas `vaultDetails`, ~25.100 de peso, ~30 minutos a 960 por minuto.

## Emenda depois do piloto, antes de qualquer simulação (2026-12-23)
Piloto com 2 consultas `vaultDetails`, ambas 200: Wizbot (fechado) e winning fortunes (aberto).
- **Resolução:** `allTime` tem um ponto por semana (intervalo mediano de 7 dias). É mais fina que mensal, então o cálculo mensal fica.
- **Vault fechado:** a série **não termina**, continua com pontos semanais com valor da conta 0. Por isso:
  - **Denominador do retorno:** média dos pontos do mês (com o valor no corte inicial) **com valor > 0**, ou seja, o capital enquanto a conta existe. Com os zeros, o mês do fechamento ficaria inflado: o Wizbot perdeu US$ 47 mil com US$ 241 mil na conta, o que dá −58% com zeros e −19% sem.
  - **Elegibilidade:** valor da conta no corte > 0 (conta viva). O TVL médio ≥ US$ 100 mil continua sendo a média de **todos** os pontos do mês anterior, zeros incluídos.
  - **Fechamento:** o primeiro ponto com valor 0 depois de valor > 0. Isso já está no retorno do mês, e o resto do mês fica em caixa.
- **Campos atuais:** `leaderCommission` veio 0,1 nos dois. O fechado mostra `allowDeposits = true`, então o filtro de diagnóstico pode não separar os fechados.

## Séries e retorno mensal
- **Cortes:** 00:00 UTC do dia 1 de cada mês. Mês m vai do corte m ao corte m + 1.
- **Valor numa data:** último ponto da série `allTime` em ou antes da data. Antes do primeiro ponto, sem dado.
- **Retorno do vault no mês:**
  - Δ PnL acumulado no mês dividido pelo **valor da conta médio** do mês (pontos dentro do mês mais o valor no corte inicial);
  - limitado a **−100%**;
  - média ≤ 0 deixa o mês sem retorno, e o vault não é elegível nele.
- **Fechamento no meio do mês** (`isClosed` e série encerrada): o retorno vai até o último ponto e o resto do mês fica em **caixa (0%)** até o próximo corte.
- **HLP:** mesma conta, sem taxa extra (a série já é líquida para quem deposita).

## Universo elegível em cada corte (point-in-time)
- Não é *child* nem o HLP.
- Pelo menos **3 retornos mensais completos** antes do corte.
- **Valor da conta médio no mês anterior ao corte ≥ US$ 100 mil.**
- **`allowDeposits`:** o campo mostra só o estado de hoje. Aplicá-lo no passado tiraria justamente os vaults que fecharam (viés de sobrevivência). Por isso:
  - a **rodada principal, que decide, não usa esse filtro**;
  - o diagnóstico com `allowDeposits == true` é reportado ao lado.

## Variantes (troca mensal, sem calibrar)
- **V0 (todos os elegíveis):** pesos iguais, peso = mín(1/n, 20%). A sobra vai para o HLP.
- **V1 (PnL acumulado > 0, peso 1/vol):**
  - só elegíveis com PnL `allTime` > 0 no corte;
  - peso ∝ 1/desvio dos últimos até 6 retornos mensais (mínimo 3; desvio zero fica fora);
  - teto de 20% por vault, sem redistribuir o excesso;
  - a sobra (inclusive com menos de 5 elegíveis) vai para o HLP.
- **V2 (Top 10 por retorno/risco, peso 1/vol):** entre os elegíveis da V1, os até 10 maiores por média / desvio dos mesmos meses, com peso 1/vol, teto de 20% e sobra no HLP.

## Taxas
- **Vault subjacente:** `leaderCommission` informado em `vaultDetails` ou, sem ele, **10%** do lucro.
  - Cobrado por posição, com *high-water mark* aproximado mensal: só sobre o ganho que leva o índice bruto da posição acima do seu máximo anterior.
  - O índice começa em 1 a cada nova entrada no vault.
- **Meta-Vault:**
  - **1% a.a. de gestão** (1/12 ao mês sobre a carteira inteira, HLP incluído);
  - **5% de performance** sobre o ganho mensal acima do *high-water mark* da carteira.
- **100% HLP:** sem taxa extra.

## Medidas
- Para V0, V1, V2 e HLP, retornos mensais líquidos:
  - CAGR, retorno total, Sharpe (√12), maior queda;
  - CAGR das duas metades e retorno por ano;
  - vault com maior fatia do ganho líquido;
  - número médio de vaults e fração no HLP;
  - quantos vaults escolhidos fecharam depois e o resultado deles.
- Diagnóstico com `allowDeposits`.
- **Período avaliado:** do primeiro corte com **≥ 5 vaults elegíveis** até o último mês completo. **Meses válidos** são os cortes com ≥ 5 elegíveis.

## Critério pré-registrado (rodada principal)
- **PASSAR** (justifica estudar o contrato `ERC-7540` + `CoreWriter.vaultTransfer`): alguma variante com, ao mesmo tempo:
  - **≥ 12 meses válidos**;
  - CAGR líquido ≥ **HLP + 5 p.p. a.a.** e ≥ **15% a.a.**;
  - Sharpe ≥ **1,0**, **ou** Sharpe acima do HLP com maior queda ≤ **25%**;
  - CAGR positivo nas **duas metades**;
  - nenhum vault acima de **40%** do ganho líquido.
- **PARAR:** nenhuma variante é viável. Viável significa, ao mesmo tempo:
  - CAGR ≥ HLP + 3 p.p.;
  - Sharpe ≥ o do HLP;
  - nenhum vault acima de 50% do ganho líquido.
- **INCONCLUSIVO:** os demais casos, inclusive quando nenhuma variante chega a 12 meses válidos.

Leitura do critério do fundador: "fica abaixo do HLP em retorno/Sharpe" foi lido como reprovar a variante cujo Sharpe fica abaixo do HLP. O retorno já é coberto pelo piso de HLP + 3 p.p.

## Limites esperados
- `vaultDetails` traz só o estado atual de `allowDeposits`, `leaderCommission` e `isClosed`.
- O PnL da série é do vault inteiro (líder incluído). O retorno do depositante é aproximado por Δ PnL / valor médio.
- A seleção para coleta usa o PnL `allTime` e o TVL de hoje. Vaults antigos com TVL ≥ US$ 100 mil e |PnL| sempre abaixo do corte ficam fora.
- Sem custo de entrada/saída nem prazo de resgate (o HLP tem 4 dias de *lock-up*; vaults de usuário, 1 dia). Capacidade limitada ao TVL do vault subjacente não é modelada.

## Próximos passos
1. Commitar este plano, depois o script e os testes.
2. Baixar a lista, registrar a contagem; piloto de 2 vaults; coleta.
3. Rodar a análise, escrever o relatório, atualizar wiki e log, rodar testes e `wiki-lint --strict` e commitar no main.
