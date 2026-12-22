---
titulo: "Infraestrutura e Custos"
tipo: wiki
status: draft
atualizado: 2026-12-22
decisoes: []
supersede: []
---

# Infraestrutura e Custos

A fonte propõe começar com serviço compartilhado e stream filtrado, separando custo de infraestrutura da banca de negociação.

**Hub:** custos dependem do universo monitorado, tráfego, histórico e latência medida.

## Estimativas históricas atribuídas a Maximus
Os números abaixo são transcrição resumida de propostas, sem cotação ou checagem externa nesta ingestão. A data original da conversa não é informada.

| Estágio sugerido | Provedores citados | Estimativa na fonte |
|---|---|---|
| Validação | Chainstack Growth US$ 49 + add-on Yellowstone US$ 49/2 streams; Alchemy PAYG a partir de US$ 75/TB; Triton com depósito mínimo US$ 125 e US$ 0,08/GB | US$ 98–150/mês, dependendo da opção e do consumo |
| Produção direcional | Helius Business/LaserStream/staked; QuickNode Scale/gRPC | Cerca de US$ 499/mês |
| Nó dedicado | RPC Fast Light, Helius ou Chainstack | US$ 2.200–3.776+/mês |
| VPS | Proximidade a validadores, exemplos Frankfurt/NY/Amsterdam | US$ 40–80/mês |

O texto também arredonda RPC/gRPC para US$ 100–150/mês e estima US$ 450–700 de infraestrutura para três meses. O extremo inferior desse total é aproximado em relação às parcelas citadas; não é orçamento aprovado. A sugestão de hardware de 128 vCPUs e 512 GB–1 TB de RAM e o ponto de equilíbrio de ~177 RPS não vêm acompanhados de dimensionamento demonstrado.

## Questões antes de contratar
Verificar produtos e preços vigentes, limites de streams/filtros, cobrança de tráfego, acesso ao histórico, região, compromisso dos eventos e modalidade de envio. Serviços de nomes semelhantes não têm capacidades necessariamente equivalentes.

Um nó dedicado não é requisito confirmado do Maelstrom. A decisão depende de medição de consumo e lacunas do serviço compartilhado, e não apenas do número de usuários ou da promessa de velocidade.

## OPEX e banca
OPEX paga a continuidade da coleta e avaliação; banca suporta risco de mercado. A fonte sugere banca técnica de 10–20 SOL e considera 2–3 SOL apertados para custos e perdas. Isso não demonstra um mínimo universal: custos proporcionais, frequência, tamanho, liquidez e preço do SOL precisam ser medidos.

Rust/Tokio, PostgreSQL/ClickHouse e Redis são tecnologias citadas, sem stack de implantação aprovada. Nenhuma dependência ou contrato de provedor foi criado nesta ingestão.

## Fase 0 — orçamento e infraestrutura aprovados

D-004 fixa a política da fase atual:
- até **R$ 100** de perda aceita em eventual teste técnico futuro, sem autorização de gasto imediato;
- **R$ 500** como referência, não verba comprometida;
- coleta em OCI Always Free ou VPS de baixo custo;
- aportes adicionais condicionados a evidência observada;
- desenvolvimento sem cobrança tem caixa zero, mas não custo econômico zero.

A [OCI Always Free](https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm), consultada em 2026-12-08, oferece até 2 OCPUs/12 GB A1, 200 GB de block volume e 10 TB/mês de saída, no home region e sujeita à capacidade. A própria Oracle informa que instâncias ociosas podem ser recuperadas quando CPU, rede e memória ficam abaixo dos limites durante sete dias. **Não é um host de produção garantido e não valida latência para shadow.**

As [páginas da Helius](https://www.helius.dev/pricing) consultadas em 2026-12-08 indicam free com 1M créditos, 10 req/s e LaserStream gRPC mainnet apenas em Business de US$ 499/mês. A [Chainstack](https://docs.chainstack.com/docs/yellowstone-grpc-geyser-plugin) exige Growth e add-on para Yellowstone; o changelog registra tier de US$ 49/mês por add-on, não o custo total. Preços mudam e não foram contratados.

Portanto, R$ 500 não asseguram stream de baixa latência nem coleta completa. A sonda P0 medirá o que free/baixo custo realmente entrega antes de qualquer gasto.

## P0 medido — 2026-12-08

A [sonda PumpSwap](viabilidade-coleta-p0.md) observou ≈132,1 GB/dia de notificações brutas e ≈97,2 GB/dia de logs Pump na janela medida. O endpoint público ainda passou a responder HTTP 429 em `getTransaction` após ~10 enriquecimentos, e `blockSubscribe` retornou “method not found”.

Na Helius free, 1M créditos cobririam apenas cerca de **11,4 horas/mês** da stream bruta medida. Eventos decodificados ocupariam ≈16,8 GB/dia em JSON sem compressão; a OCI de 200 GB comportaria ≈11,9 dias, não 30. O stream bruto medido foi ≈105 GB/dia. A amostra A limpa mediu **3,69 MB gzip para 12.248 eventos em 60 s**, ou ≈5,33 GB/dia — cerca de 37,5 dias teóricos nos 200 GB, sem sistema, índices, logs ou backups. Isso não aprova um coletor contínuo gratuito; não contrata nem descarta provedores pagos, que exigem nova decisão e cotação. Ver [amostra A](amostra-p0a-pumpswap.md).

## Sensibilidade OPEX × banca medida em W02–W08 (2026-12-14)
A [auditoria de capacidade econômica](../raw/processed/2026-12-14-capacity-audit.md) quantificou o break-even mensal sob as proporções de D-005 (posição = 10% da banca):
- Em **R$500 de banca** (posição R$50), OPEX de R$100/mês exige **+20%/mês** líquidos só para empatar, R$600/mês (~US$110) exige **+120%/mês** e R$2.750/mês (~US$500) exige **+550%/mês**; além disso, um custo de rede/tip de R$1,80/ciclo já equivale a **3,60% por operação**.
- Em **R$5.000 de banca** (posição R$500), o break-even cai para 2%/mês (VPS R$100) ou 12%/mês (R$600), mas acima de R$1.500/posição o *price impact* na curva PumpSwap já torna negativa a mediana de A0.

Esses valores mostram que OPEX pode exigir retornos altos para a banca de referência; não demonstram que toda infraestrutura paga seja inviável em qualquer estratégia. As conclusões são condicionadas aos custos, frequência, tamanhos e cenários auditados.

## Fonte
- [Primeira conversa com Maximus](../raw/processed/first-conversation-maximus.md), linhas 540–561 e 1115–1138.
- [Auditoria de capacidade econômica](../raw/processed/2026-12-14-capacity-audit.md) e [dados JSON](../raw/processed/2026-12-14-capacity-audit.json).
- [Aprovação do fundador e limites da Fase 0](../log.md#fase-0-e-pumpswap) · [D-004](../DECISIONS.md) · [plano](../plans/2026-12-08-fase-0-pumpswap.md).
- [Resultado da P0](../raw/processed/2026-12-08-p0-pumpswap-resultado.md), execução local em 2026-12-08; as taxas por dia são extrapolações lineares da janela de 60 s, não promessas.

## Páginas relacionadas
- [Ingestão de Dados Solana](ingestao-dados-solana.md)
- [Arquitetura do Sistema](arquitetura-sistema.md)
- [Validação em Shadow Mode](validacao-shadow-mode.md)
- [Premissas Financeiras e Evidência](premissas-financeiras.md)
