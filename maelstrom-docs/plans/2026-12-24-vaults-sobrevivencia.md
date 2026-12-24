# Dá para antecipar a quebra de um *User Vault* da Hyperliquid? (100% offline)

**Status:** **executado em 2026-12-24: PARAR; frente encerrada em [D-028](../DECISIONS.md)**, ver [relatório](../raw/processed/2026-12-24-vaults-sobrevivencia-report.md). Pré-registrado em 2026-12-24, **antes** de relacionar qualquer sinal a qualquer desfecho. Autorizado pelo fundador ([D-027](../DECISIONS.md)). Zero consultas: só os dados já em disco do [índice de vaults](2026-12-23-hyperliquid-vault-index.md). Sem capital, contrato, coleta ou serviço; v5b e v6 intocadas.

**O que já se sabia ao escrever:** o retorno médio dos vaults elegíveis é negativo e ~6% dos meses de posição são quebras de −100% ([relatório de D-023](../raw/processed/2026-12-23-hyperliquid-vault-index-report.md)); ~295 vaults já tiveram ≥ US$ 100 mil com 8 pontos de histórico, e 119 deles estão fechados hoje. A contagem de quebras pela definição abaixo não foi vista.

## Pergunta
Com dados disponíveis na data, dá para ordenar os vaults pelo risco de quebra nas 12 semanas seguintes melhor que uma regra boba de queda, e com antecedência útil?

## Cota do depositante (não dólares de PnL)
Pergunta do fundador antes do teste: a queda precisa ser medida na cota, porque o PnL em dólares distorce quando o TVL muda muito. Tudo abaixo usa a cota.
- Entre dois pontos da série `allTime`: fluxo `F = Δvalor − ΔPnL`; retorno por Modified Dietz `r = ΔPnL ÷ (valor inicial + F/2)`, limitado a no mínimo −99%.
- Com valor inicial < US$ 1.000, ou denominador ≤ 0, `r = 0`: evita o artefato da base minúscula visto em D-023.
- A cota é o produto de `1 + r`, começando em 1. É bruta da taxa do líder.
- **Limite:** o horário do fluxo dentro do intervalo é desconhecido. Se o saque vem depois da perda, o Dietz exagera a queda. Sensibilidade: refazer tudo com denominador `valor inicial + max(F, 0)`, que dá a menor perda.

## Amostra
- **Cortes:** 00:00 UTC do dia 1 de cada mês.
- **Elegível no corte:** último ponto com no máximo 21 dias, valor ≥ US$ 100 mil e ≥ 8 pontos anteriores com valor > 0. HLP e *child* fora.
- **Janela do desfecho:** 12 semanas após o corte (principal) e 4 semanas (diagnóstico). Só entram cortes com a janela completa em disco.
- **Treino:** cortes cuja janela de 12 semanas termina até 2025-07-01. **Teste:** cortes a partir de 2025-07-01.

## Desfechos
- **Quebra (decide):** a cota cai ≥ 50% em relação ao corte em algum ponto da janela.
- **Esvaziamento (diagnóstico):** o valor da conta cai ≥ 80% sem quebra. Encerrar em ordem não é quebra.

## Sinais (todos até o corte)
1. Queda atual da cota desde o pico.
2. Volatilidade: desvio de `r ÷ √semanas` nas últimas 26 semanas.
3. Fluxo líquido de 4 semanas ÷ valor da conta no início delas.
4. Pior `r` de um intervalo até ali.
5. Controles: log da idade e log do valor da conta.

Alavancagem, posições, fatia do líder e seguidores no passado não estão em disco; a foto atual não é usada, porque vazaria o futuro.

**Modelo único:** regressão logística com penalidade L2 = 1, variáveis cortadas nos percentis 1 e 99 e padronizadas, tudo ajustado só no treino. Sem busca de parâmetros.

**Regra boba:** alerta se a queda atual da cota > 30%.

## Critério (teste, quebra em 12 semanas)
1. **Captura:** o modelo, alertando os 20% mais arriscados de cada corte, pega ≥ 50% dos pares vault-corte que quebram.
2. **Ganho sobre a regra boba:** com o mesmo número de alertas que ela em cada corte, o modelo captura ≥ 10 pp a mais.
3. **Antecedência:** mediana ≥ 14 dias entre o primeiro alerta do modelo (20%) que antecede a quebra em até 12 semanas e a data dela, nas quebras capturadas.

- **PASSAR:** os três, com IC de 95% do ganho (item 2, *bootstrap* por vault) acima de zero.
- **INCONCLUSIVO:** menos de 20 vaults distintos com quebra no teste, ou os três valem mas o IC inclui zero.
- **PARAR:** o resto.

**Diagnósticos, que não decidem:** cada sinal sozinho com 20% de alertas, precisão, janela de 4 semanas, esvaziamento e a sensibilidade do denominador.

PASSAR indica só que existe previsão; não prova demanda nem autoriza produto. PARAR encerra a previsão, não a hipótese de transparência.

## Nota descritiva à parte (sem veredito)
Roda depois dos vaults, também offline.
- ***Makers* da Polymarket:** os 197 do topo e os 192 do meio do ranking de 2025 excluídos por > 50% *maker*, sem os 14 repetidos.
  - Mercados de teste de 2026. PnL ÷ custo por carteira (≥ 20 posições) e por semestre, mais quantas sumiram.
  - `realized_pnl` vem zerado na maioria das perdedoras não resgatadas. Por isso há dois números: teto (só o realizado) e piso (perda total do custo nelas).
  - Limites: sem *rebates* nem recompensas de liquidez; as carteiras com mais de 5.000 posições ficaram fora do ranking.
- **HLP:** cota pelo mesmo método; piores intervalos, recuperação, coincidência com meses de muitas quebras de vaults, e quantos meses de ganho uma perda de 10% ou 20% apagaria. A série esparsa não mede quedas dentro da semana.

## Execução
```bash
python3 -m tools.hyperliquid.vault_survival vaults
python3 -m tools.hyperliquid.vault_survival hlp
python3 -m tools.polymarket.makers_2026
```
