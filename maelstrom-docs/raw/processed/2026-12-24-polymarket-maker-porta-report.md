# Relatório: porta do Vault de *market making* na Polymarket (D-036) — PARAR

**Data:** 2026-12-25. **Plano:** [Vault de *market making* na Polymarket](../../plans/2026-12-24-polymarket-maker-porta.md). **Script:** [`maker_gate.py`](../../../tools/polymarket/maker_gate.py), com 14 testes, publicado antes dos retratos. **Resultado bruto:** [`result.json`](2026-12-24-polymarket-maker-porta/result.json).

## Veredito pré-registrado: **PARAR**
O bolo existe e cabe US$ 1 milhão nele. **O que reprova são os saltos:** o Vault receberia cerca de US$ 24,5 mil por dia em recompensas e perderia cerca de US$ 29,3 mil com ordens atropeladas.

| Etapa | Medido | Regra | Resultado |
|---|---|---|---|
| **2. Bolo** fora de cripto | **US$ 69.132 por dia** | PASSAR ≥ 33 mil | **PASSAR** |
| **3. Capacidade** com US$ 1 milhão, já diluída | **895% a.a.** na conta conservadora; 1.099% na favorável | PASSAR ≥ 20% | **PASSAR** |
| **4. Saltos** | recompensa de **2,45%** do capital por dia; perda de **2,93%** (IC 95% 2,39% a 3,61%) | PARAR se < 2× a perda média | **PARAR:** 0,84× |

Na conta favorável, a recompensa sobe para 3,01% por dia: 1,03× a perda, ainda longe de 2×.

**895% não é o retorno do Vault.** É a recompensa bruta, antes dos saltos. Só para empatar com a perda média, ela teria de render cerca de 1.070% ao ano.

## Bolo, por categoria

| Categoria | Bolo por dia | Recompensa do Vault com US$ 1 milhão |
|---|---|---|
| Finanças | US$ 17.947 | US$ 5.536 |
| Política | US$ 15.378 | US$ 4.044 |
| Geopolítica | US$ 8.293 | US$ 3.633 |
| Clima | US$ 6.555 | US$ 4.020 |
| Economia | US$ 5.472 | US$ 1.605 |
| Esportes | US$ 5.310 | US$ 1.346 |
| Cultura pop | US$ 4.306 | US$ 2.680 |
| Tecnologia | US$ 3.590 | US$ 1.545 |
| Outros | US$ 674 | US$ 180 |
| *Cripto (fora da conta)* | *US$ 2.718* | — |

Cada linha é a mediana dos seis retratos, por isso a soma não bate exatamente com o total.

- São **6.989 mercados**. Os dez maiores somam 9% do bolo; quase 80% dos mercados pagam menos de US$ 10 por dia.
- Os seis retratos foram de US$ 65 mil a US$ 89 mil. O maior, das 23h58, inclui US$ 22,6 mil por dia de um único jogo de futebol americano em andamento, Texans × Eagles. A etapa 3 exclui jogos já iniciados.
- É o valor configurado: um teto, não uma promessa de pagamento.

## Por que o rendimento parece tão alto
- **O capital que já está nos livros recebe cerca de 60% ao ano:** US$ 40 milhões dividem o bolo.
- **O cálculo foge dos livros cheios.** Ele espalha US$ 1 milhão por cerca de 3.600 mercados. O mercado mediano tem só **US$ 421** em ordens elegíveis, e em 1.365 não há rival nenhum pela conta conservadora.
- **A conta supõe que ninguém reage.** Na prática, outros *makers* também podem entrar nesses mercados.
- O número de rivais estimado concorda na ordenação com o campo de concorrência da própria Polymarket (correlação de postos de 0,77). A escala desse campo não é documentada, então isso não valida o valor absoluto.

## Leituras descritivas, feitas depois do resultado
Não mudam o veredito. Script: [`maker_gate_audit.py`](../../../tools/polymarket/maker_gate_audit.py); saída: [`audit.json`](2026-12-24-polymarket-maker-porta/audit.json).

**O PARAR não depende da distância das ordens nem de poucos mercados ruins:**

| Perda simulada | Por dia | Recompensa ÷ perda |
|---|---|---|
| Ordens a 1¢ do meio | 4,90% | 0,50× |
| **Ordens a 2¢ (regra)** | **2,93%** | **0,84×** |
| Ordens a 3¢ | 2,05% | 1,19× |
| A 2¢, sem os dez mercados com maior perda | 2,22% | 1,10× |

A recompensa foi mantida em 2,45% em todas as linhas. A 3¢ ela seria menor, então o 1,19× é otimista.

**O tamanho muda a conta:**

| Capital | Recompensa por dia (conservadora) | Perda estimada por dia | Recompensa ÷ perda |
|---|---|---|---|
| US$ 100 mil | US$ 12.766 | US$ 2.933 | 4,35× |
| **US$ 1 milhão (regra)** | **US$ 24.517** | **US$ 29.331** | **0,84×** |
| US$ 6 milhões | US$ 38.032 | US$ 175.983 | 0,22× |

**US$ 100 mil não é um achado aprovado.** A regra foi escrita para US$ 1 milhão, e a relação de 4,35× junta dois grupos diferentes:
- a **recompensa** vem de cerca de 1.900 mercados pequenos e quase vazios, com uns US$ 50 em cada;
- a **perda** foi medida em mercados com US$ 500 mil ou mais de volume. Ninguém mediu os saltos nos pequenos, que podem ser menores (menos negócios) ou maiores (menos gente para absorver o choque).

**Saltos, por tipo de mercado:** em média, 0,68 salto de 5¢ e 0,21 de 10¢ por mercado por dia. Jogos antes do início perdem 1,00% ao dia; os demais, 3,36%. Esportes não salvam a tese: o bolo deles, US$ 5,3 mil por dia, fica sozinho abaixo do piso de US$ 10 mil.

## O que este teste não prova
- **Não prova que todo *maker* perde.** O *spread* das execuções normais ficou fora, como previsto. O robô simulado só renova a cada minuto e não para antes de notícias. Um profissional mais rápido perderia menos.
- **A perda é uma estimativa grosseira:** 643 mercados, só compras *taker*, sem fila nem livro histórico.
- **Semana de festas:** os livros podem estar mais vazios, o que infla a recompensa. Isso torna a reprovação mais forte, não mais fraca.

## Coleta
- **449 consultas** de 1.500 permitidas, contando 18 do piloto. As 431 da coleta responderam 200, sem limite nem bloqueio.
- Seis retratos a cada 4 horas, das 11h57 de 24/12 às 7h57 de 25/12 (Brasília).
- O computador ficou sem memória às 14h36 de 24/12 e o coletor foi encerrado. Foi religado antes do retrato seguinte; nenhum horário se perdeu.
- **Correção antes de calcular qualquer resultado:** o formato de data da API, que quebraria a análise, foi ajustado depois do primeiro retrato (*commit* `7ebf2cf`). As regras não mudaram.
- Os retratos brutos ficam fora do git; os *hashes* estão no [`manifest.json`](2026-12-24-polymarket-maker-porta/manifest.json).
- v5b e v6 não foram tocadas.
