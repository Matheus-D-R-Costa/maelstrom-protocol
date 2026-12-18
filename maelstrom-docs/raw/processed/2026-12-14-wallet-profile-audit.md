# Diagnóstico point-in-time de perfis de carteira e pools — A0 em W02–W08

## Conclusão principal

**As perdas de A0 em W02–W08 se dividem em dois mecanismos completamente distintos — e ambos explicam por que a seleção simples por atividade no warmup falha:**

1. **Poluição por bots/roteadores de varredura (*spray bots*):** apenas **10 carteiras** geram **24,9% (167/672)** de todos os sinais A0. A carteira mais frequente (`ARu4n5mF...`) apareceu nas **7 janelas**, gerou **71 sinais (10,6%)** operando mediana de **128 pools distintas** e **215 vendas** antes de cada sinal, com retorno negativo (mediana −0,58%, média −2,57%). Carteiras observadas antes do sinal em **≥ 3 pools distintas** (252 sinais) tiveram mediana negativa em todas as faixas (−0,33% a −0,78%) e maior taxa de `last_known` (16%–22%), enquanto carteiras focadas em **1–2 pools** (420 sinais) tiveram mediana **+3,12%** (`priced` +4,04%).
2. **Rugs/perdas severas concentradas em pools rasas/recém-criadas e carteiras descartáveis:** as **47 perdas severas (≤ −50%)** estão espalhadas por **46 carteiras distintas** (quase todas de 1 sinal e 1 pool), nenhuma coincidente com o `creator`/`coin_creator` do `CreatePoolEvent`. Blacklist simples por endereço não alcança esse perfil. Ao mesmo tempo, pools com reserva `< 50 SOL` (79 sinais) tiveram **30,4% de `last_known`** e mediana **−3,27%** (`priced` **−7,05%**), e pools criadas dentro da janela de 20 min (96 sinais) concentraram **42,6% de todas as perdas severas** (taxa de **20,8%** vs. **4,7%** nas pré-existentes).
3. **Contra-intuição importante sobre hold curto:** carteiras com flip pré-sinal `< 15 s` tiveram de fato a maior taxa de venda pós-entrada (**91,0%**) e maior taxa de perda severa (**10,4%**), mas **também** a maior média (+6,22%) e mediana `priced` (+6,18%) nesta amostra — reforçando que regras intuitivas ("banir hold < 15 s") não devem ser presumidas sem teste fora da amostra.

**Escopo e cautela:** diagnóstico 100% offline sobre `W02–W08`, sem chamadas RPC novas, sem retomada de coleta, sem construção de indexador de grafo e sem liberação de capital. Todos os cortes pré-sinal são estritamente *point-in-time* (calculados apenas com eventos anteriores a cada sinal na janela de 20 min), exceto a fatia descritiva `multi_window_wallet`. **Estes cortes são exploratórios e NÃO validam filtros**; qualquer filtro derivado exige pré-registro e teste em dados novos.

---

## 1. Concentração e recorrência de carteiras (`672` sinais em `471` carteiras e `413` pools)

- **Carteiras de 1 janela:** 437 | **Carteiras multi-janela:** 34 (geraram **225/672 = 33,5%** dos sinais).
- **Top 10 carteiras por volume de sinais:** **167/672 (24,9%)** dos sinais; todas operam entre **8 e 128 pools distintas** antes do sinal (perfil de bots/roteadores/market makers), com retornos majoritariamente negativos ou nulos.
- **Dispersão das perdas severas (`47` ops ≤ −50%):** apenas 1 carteira teve 2 perdas severas (`BFWFTgWi...`); as demais 45 ocorreram em **45 carteiras distintas** de 1 único sinal e 1 única pool.
- **Criadores diretos (`wallet_is_creator`):** **0 / 672** — nenhum sinal A0 veio do endereço `creator` ou `coin_creator` registrado no `CreatePoolEvent` local.

### Top 5 carteiras por número de sinais
| Carteira (prefixo) | Sinais | Janelas | `last_known` | Pools pré-sinal (med.) | Vendas pré-sinal (med.) | Mediana | Média |
|---|---:|---:|---:|---:|---:|---:|---:|
| `ARu4n5mF...` | 71 | 7 | 6 | 128 | 215 | −0,58% | −2,57% |
| `2tgUbS9U...` | 28 | 5 | 10 | 29 | 50 | +0,66% | −0,16% |
| `ANRYaJaD...` | 21 | 5 | 5 | 9 | 16 | +0,31% | +0,07% |
| `9S65Cigt...` | 11 | 5 | 4 | 14 | 7 | −1,29% | −1,79% |
| `sssssv2i...` | 8 | 5 | 0 | 10 | 14 | −1,35% | −10,15% |

---

## 2. Cortes point-in-time por perfil observável antes da entrada

### A. Dispersão de pools da carteira antes do sinal (`pre_distinct_pools`)
| Faixa | Ops | `last_known` | Mediana geral | Média geral | Mediana `priced` | Taxa perda | Perda ≤ −50% | Alvo vendeu após |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Focada (1–2 pools) | 420 | 9,5% | **+3,12%** | +2,27% | **+4,04%** | 33,1% | 8,3% (35) | 68,8% |
| Moderada (3–5 pools) | 54 | 22,2% | **−0,78%** | −1,64% | −0,78% | 57,4% | 13,0% (7) | 55,6% |
| Ampla (6–15 pools) | 79 | 19,0% | **−0,39%** | +7,21% | −0,33% | 51,9% | 2,5% (2) | 26,6% |
| Spray (16+ pools) | 119 | 16,0% | **−0,33%** | −3,20% | −0,36% | 53,8% | 2,5% (3) | 41,2% |

### B. Reserva quote da pool na entrada (`entry_quote_reserve_sol`)
| Faixa de reserva quote | Ops | `last_known` | Mediana geral | Média geral | Mediana `priced` | Taxa perda | Perda ≤ −50% |
|---|---:|---:|---:|---:|---:|---:|---:|
| `< 50 SOL` | 79 | **30,4%** | **−3,27%** | −9,42% | **−7,05%** | **58,2%** | **11,4% (9)** |
| `50–150 SOL` | 192 | 13,5% | +2,40% | +11,55% | +3,43% | 43,2% | 7,8% (15) |
| `150–500 SOL` | 293 | 10,6% | +3,55% | −0,92% | +4,67% | 35,2% | 6,8% (20) |
| `≥ 500 SOL` | 108 | **4,6%** | +1,02% | −1,39% | +1,11% | 39,8% | **2,8% (3)** |

### C. Idade local da pool (`CreatePoolEvent` antes do sinal na janela)
| Faixa | Ops | `last_known` | Mediana geral | Média geral | Taxa perda | Perda ≤ −50% | Alvo vendeu após |
|---|---:|---:|---:|---:|---:|---:|---:|
| Pool pré-existente | 576 | 12,3% | +1,42% | +0,56% | 41,0% | **4,7% (27)** | 54,3% |
| Pool criada na janela (< 20 min) | 96 | 15,6% | +4,01% | +7,60% | 40,6% | **20,8% (20)** | 79,2% |

### D. Tempo de flip pré-sinal da carteira (`pre_median_hold_s`)
| Faixa | Ops | `last_known` | Mediana geral | Média geral | Mediana `priced` | Perda ≤ −50% | Alvo vendeu após |
|---|---:|---:|---:|---:|---:|---:|---:|
| Flip `< 15 s` | 134 | 15,7% | +2,78% | +6,22% | +6,18% | 10,4% (14) | **91,0%** |
| Flip `15–60 s` | 142 | 7,0% | +2,89% | +2,03% | +2,98% | 4,9% (7) | 68,3% |
| Flip `≥ 60 s` | 225 | 15,1% | +0,62% | −0,06% | +0,87% | 5,8% (13) | 58,2% |
| Sem flip pré-sinal | 171 | 12,3% | +0,31% | −0,32% | +0,69% | 7,6% (13) | 22,8% |

### E. Diagnóstico descritivo multi-janela *(não point-in-time)*
- **Carteiras multi-janela (225 sinais):** mediana **−0,28%**, média **−1,45%**, `loss_rate` **52,9%**, `last_known` **15,6%**.
- **Carteiras de janela única (447 sinais):** mediana **+2,59%**, média **+3,09%**, `loss_rate` **34,9%**, `last_known` **11,4%**, mas com **8,3%** de perdas severas (37/47).

---

## 3. Implicações para seleção, grafo e capacidade (Frente 4)

1. **Hipótese barata antes de construir grafo completo:** excluir carteiras com perfil de varredura (*spray* multi-pool) e pools rasas (`< 50 SOL`) é testável sem indexador de grafo nem custo de RPC adicional — mas **precisa de nova amostra fora da amostra** para evitar sobreajuste a `W02–W08`.
2. **Onde o Funding Graph faria sentido (e onde não faz):** o grafo não serve para substituir um filtro básico de *spray bots* ou liquidez rasa. Seu único caso de uso justificado pelos dados seria detectar **carteiras descartáveis de 1 uso** que causam as 45 perdas severas dispersas (ligando-as ao deployer/financiador em pool nova) — mas isso só deve ser construído se o núcleo sem grafo demonstrar viabilidade econômica depois dos custos reais.
3. **Próximo diagnóstico pendente (Frente 4):** verificar capacidade econômica no tamanho de capital real (D-005: R\$ 500 / R\$ 50 por trade) combinando as taxas reais não modeladas da Frente 1 com o número de oportunidades executáveis.

---

## Limitações e reprodução

- Perfis pré-sinal enxergam apenas a janela local de 20 min, não o histórico de 7–30 dias da blockchain.
- Sem grafo de financiamento: carteiras distintas de 1 sinal podem pertencer ao mesmo controlador.
- Executor: `tools/p0_pumpswap/wallet_audit.py` · Testes: `tools/p0_pumpswap/test_wallet_audit.py` · Dados completos: [2026-12-14-wallet-profile-audit.json](2026-12-14-wallet-profile-audit.json).

```bash
python3 -B -m tools.p0_pumpswap.wallet_audit \
  --out maelstrom-docs/raw/processed/2026-12-14-wallet-profile-audit.json
```
