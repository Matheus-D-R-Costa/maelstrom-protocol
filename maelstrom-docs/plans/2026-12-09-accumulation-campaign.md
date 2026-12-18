# Campanha de Acumulação em Minutos — Pré-Registro

**Status:** pré-registro operacional; execução autorizada pelo fundador em 2026-12-09. Não autoriza capital, shadow ou transação. A janela técnica de 15 min precisa passar antes da campanha.

## Hipótese

A0 (acumulação de carteira em minutos) produz retorno líquido positivo e superior a B0, B1 e ao fluxo agregado da pool, após taxas efetivas, impacto de tamanho e entrada no slot seguinte, no PumpSwap.

## Desenho congelado

- **12 janelas independentes de 20 min**, separadas por 6 h, em 4 faixas UTC (02, 08, 14, 20).
- **Warmup:** 5 min.
- **Horizonte primário:** 5 min; **secundário:** 1 min.
- **Janela de acumulação:** 2 min.
- **A0:** carteira selecionada no warmup, mínimo de 2 compras via swap, zero vendas na janela, fluxo de compras `F_quote >= max(0,05 SOL, 0,1% da reserva quote)`.
- **FLOW:** mesmo limiar de fluxo, agregado por pool, sem identidade de carteira.
- **B1:** compra de carteira ativa no warmup (mínimo 2 compras).
- **B0:** qualquer compra elegível na pool.
- **Entrada:** slot seguinte ao sinal; nunca o mesmo slot.
- **Saída:** primeiro evento da pool após 5 min; 1 min apenas diagnóstico.
- **Deduplicação:** no máximo uma posição por pool por horizonte.
- **Borda:** sem novos sinais após `fim - horizonte`.
- **Custo:** `lp_fee_basis_points + protocol_fee_basis_points` de cada evento; fallback 50 bps por lado.
- **Impacto:** produto constante com `q = 0,1 SOL` na entrada e saída; preço spot reportado separado.
- **Outlier:** `|retorno| > 10` isolado e contado.
- **Missing:** último estado conhecido da pool, marcado separadamente; pool sem evento posterior é `missing_forward`, não descartada silenciosamente.
- **Orientação:** metadados de pool obrigatórios na análise; somente quote WSOL no braço primário.
- **Moeda:** SOL; sem conversão retrospectiva para escolher o melhor resultado.

## Calendário pré-registrado

Datas UTC: 2026-12-09 14:15 e 20:15; 2026-12-10 02:15, 08:15, 14:15 e 20:15; 2026-12-11 02:15, 08:15, 14:15 e 20:15; 2026-12-12 02:15 e 08:15.

Nenhuma janela será escolhida ou descartada pelo resultado.

## Gate técnico

A janela técnica de 15 min deve mostrar:

- conexão e reconexão controlada;
- `gap_fraction <= 5%`;
- nenhum gap contínuo `> 15 s`;
- volume de eventos compatível com a análise.

Se falhar, não iniciar as 12 janelas; corrigir o coletor e repetir o teste técnico.

## Critério de parada antecipada

- Parar se **3 ou mais janelas** tiverem gap acima do teto ou falha técnica.
- Não parar por resultado financeiro intermediário; isso seria optional stopping.

## Falsificação de A0

A0 é falsificado nesta especificação se, nas 12 janelas válidas:

1. o retorno bruto típico não pagar a taxa efetiva real de round trip; **ou**
2. A0 não superar B0 e FLOW na diferença pareada por janela; **ou**
3. o retorno líquido de portfólio for negativo na maioria das janelas com IC entre janelas ≤ 0.

Fica inconclusivo apenas se a estimativa pontual for positiva, mas a variância/dependência fizer o IC cruzar zero.

## Limitações declaradas

- O endpoint público pode fragmentar janelas; gaps serão medidos.
- Sem `tx_index`, a ordem intrasslot continua aproximada.
- O impacto de `q` é determinístico, não uma execução real.
- A taxa de criador pode não estar no evento; será reportada a lacuna.
- Nenhum resultado autoriza capital ou shadow.

## Arquivos

- Coletor: `tools/p0_pumpswap/long_probe.py`.
- Harness: `tools/p0_pumpswap/accumulation_harness.py`.
- Executor: `tools/p0_pumpswap/accumulation_campaign.py`.
- Dados: `maelstrom-docs/raw/processed/2026-12-09-accumulation-campaign/`.
