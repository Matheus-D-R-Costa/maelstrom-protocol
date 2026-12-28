# Piloto: LP só com SOL na Meteora (D-041, Passo 1) — PASSOU

**Data:** 2026-12-28. **Plano:** [LP só com SOL na Meteora](../../plans/2026-12-28-meteora-lp-realizado.md). **Script:** [`lp_realized.py`](../../../tools/meteora/lp_realized.py), com 9 testes. **Resultado bruto:** [`pilot.json`](2026-12-28-meteora-piloto/pilot.json).

O piloto só testa se dá para medir. **Nenhum ganho ou perda de LP foi somado ou olhado.** O Passo 2 exige nova aprovação.

| Verificação | Resultado | Regra |
|---|---|---|
| Blocos de outubro e novembro disponíveis | 141 de 141 | ≥ 95% |
| Pools dos blocos antigos na API | 45 de 45 | ≥ 95% de 40 |
| Posições criadas com resultado na API | 20 de 20, todas já fechadas | ≥ 95% de 15 |
| `pnlSol` refeito com diferença ≤ 1% | 10 de 10 | ≥ 9 de 10 |
| Projeção para 400 carteiras | 8.952 blocos, 8,5 GB, 6 horas | até 10 mil, 15 GB e 10 horas |

**Pools mortos não somem da API:** dos 18 lidos em detalhe, 10 não tinham volume em 24 horas e 8 tinham menos de US$ 100.

## Ressalvas
- **A projeção é apertada.** Ela parte de só 6 carteiras elegíveis. Pela incerteza da contagem, lendo os 10 mil blocos o esperado é de 459 carteiras, com intervalo de 95% de 186 a 921. A chance estimada de atingir 400 é de 63%; a de atingir o mínimo de 200, de 97%. Carteiras repetidas reduzem um pouco esses números.
- **Uma posição não foi conferida:** a carteira tem 2.502 posições no mesmo pool, e a busca não cabia no teto do piloto.
- **O limite de 10 mil consultas à Meteora não foi testado.** Com 400 carteiras e até 40 pools em cada, ele pode não bastar.

De 20 criações conferidas, 6 eram elegíveis. As outras: 6 com menos de 1 SOL, 4 com taxa abaixo de 1%, 3 com depósito que não era só em SOL e 1 em par sem SOL.

## Execução
- **237 consultas** de 250: 150 ao RPC da Solana e 87 à Meteora, todas aceitas.
- **O script quebrou uma vez.** A API envia `pnlSol` como texto, ao contrário da documentação. As 47 respostas da Meteora daquela execução não tinham sido guardadas. A correção passou a guardá-las e reaproveitou do registro a existência dos 45 pools, para não passar do teto. As regras não mudaram.
- As respostas da API ficam fora do git, por conterem resultados individuais ainda não analisados.
- v5b, v6 e gravador não foram tocados.
