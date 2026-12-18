---
titulo: "Execução e Liquidez"
tipo: wiki
status: draft
atualizado: 2026-12-07
decisoes: []
supersede: []
---

# Execução e Liquidez

A execução proposta deve estimar o custo de entrar e sair com nosso tamanho, usando limites de swap e medindo a inclusão real.

**Hub:** a capacidade de execução conecta alpha, risco e tamanho da banca.

## Pipeline sugerido
Ler o estado das pools, estimar price impact localmente, definir limites, montar versioned transaction com blockhash recente e orçamento de compute, enviar e confirmar. A fonte sugere SWQoS e Jito como canais de envio e cache de blockhash atualizado pelo stream.

Jito/SWQoS não garantem inclusão no mesmo slot ou no seguinte. O envio por mais de um canal exige acompanhar uma única intenção de ordem e reconciliar o resultado antes de repetir. Isso é lacuna de especificação, não implementação existente.

## Mesmo slot, atomicidade e orçamento de latência
A Rodada 1 associa retorno restrito ao mesmo slot a dependência de MEV/execução atômica. A revisão do segundo cérebro contesta essa equivalência: um slot pode conter transações distintas; coincidir o slot não cria atomicidade entre elas nem classifica sozinho a estratégia como MEV.

O critério proposto é comparar a sensibilidade ao atraso com a distribuição de observação, montagem e inclusão efetivamente alcançável, além da posição intrasslot e custo. Deslocamento de preço não equivale a contagem de slots: há variação de preço dentro do slot e intervalos entre slots com pouco movimento. Não presumir também que entrar no mesmo slot seja viável com o feed contratado.

Se o sinal só funciona com execução inalcançável ao custo aceitável, isso pode invalidar aquele sinal para nossa infraestrutura. Não transforma automaticamente a tese em MEV ou refuta todo o produto.

A corrigenda da Rodada 1 aceita a distinção: deixa de equiparar mesmo slot a MEV/atomicidade. A viabilidade de inclusão reativa continua dependendo do feed, estado conhecido, ordenação e custo reais, não demonstrados nesta base.

## Simulação local
Maximus propõe reproduzir a matemática da curva/pool em RAM, evitando uma chamada RPC de simulação por ordem. Para servir como estimativa, o modelo precisa refletir as taxas, arredondamentos, estado, tipo de pool e unidades corretas. O cálculo local não comprova que todas as instruções serão aceitas pelo runtime.

As Rodadas 2–4 especificam profundidade por tipo de pool e cenários com nossa participação. [Simulação contrafactual](simulacao-contrafactual.md) é o lugar canônico das hipóteses S1/S2/S3 e seus limites. Reservas de quote ou TVL isoladas não são uma medida universal de saída executável em ticks/bins.

## Ordem e preço executável
As Rodadas 3–4 separam sinal, intenção, assinatura e posição. Invalidação não cancela ordem em voo; timeout não prova ausência. [Ciclo de vida de ordens](ciclo-vida-ordens.md) registra retransmissão, novas assinaturas e reconciliação.

O indicador aditivo `E_prem` da Rodada 3 foi contestado como identidade de retorno. A Rodada 4 separa custo/quantidade exatos, drift/impacto/taxas como características e estimativa estatística de futuro. O valor líquido de saída usa a quantidade de tokens adquirida, não o q em SOL de entrada. Nenhum gate garante movimento restante lucrativo.

## Microestrutura e capacidade
Uma alta de 30% no gráfico não representa ganho disponível para qualquer ordem. Nossa própria compra muda o preço médio; a venda sofre impacto na direção oposta. Liquidez, reservas e market cap são medidas distintas.

A fonte usa como ilustração curvas com 15–30 SOL e entradas de 3–5 SOL, e diz que operar 20 SOL nesse ambiente pode consumir a margem. As reservas, taxas e números são exemplos históricos não verificados, não descrição vigente de todos os mercados.

## Fronteira WSOL / SOL nativo
Os exemplos protegidos medem contas SPL de WSOL e tokens. A própria fonte reconhece que a curva inicial do Pump.fun usa SOL nativo e sugere um cofre SOL separado, sem dados e pertencente ao System Program. Esse caminho não foi implementado nos exemplos. Uma allowlist de AMMs não equivale a suporte completo a pré-migração.

## Custos e medições
Incluir taxas de DEX/plataforma, priority fees, tips, rent imobilizado e custo de ordens que falham. A fonte estima overhead de 8–12 mil CUs na primeira compra protegida, 3–4,5 mil na venda e 4,5–6,5 mil no bot buy de sessão. Não há benchmark fornecido: medir a transação completa antes de escolher orçamento de compute.

## Fonte
- [Primeira conversa com Maximus](../raw/processed/first-conversation-maximus.md), linhas 467–483, 530–549, 1025–1036 e 1165–1181.
- [Rodada 1 recebida](../raw/processed/2026-12-07-maximus-rodada-1.md), resposta 2 e critério de abandono 2; [devolutiva](../plans/2026-12-07-devolutiva-rodada-1-maximus.md), item 1. A distinção conceitual e o critério revisado são análise do assistente; não há medição de latência nesta base.
- [Corrigenda da Rodada 1 — síntese](../raw/processed/2026-12-07-maximus-corrigenda-rodada-1-sintese.md); [Rodada 3 — síntese](../raw/processed/2026-12-07-maximus-rodada-3-sintese.md); [Rodada 4 — síntese](../raw/processed/2026-12-07-maximus-rodada-4-sintese.md); [revisões](../plans/2026-12-07-revisoes-rodadas-2-a-4.md). Não há adaptador de execução implementado.

## Páginas relacionadas
- [Estratégia de Acumulação](estrategia-acumulacao.md)
- [Gestão de Risco](gestao-risco.md)
- [Saídas e Desrisco](saidas-desrisco.md)
- [Ingestão de Dados Solana](ingestao-dados-solana.md)
- [Validação em Shadow Mode](validacao-shadow-mode.md)
- [Critérios de Avanço e Interrupção](criterios-avanco-interrupcao.md)
- [Ciclo de Vida e Reconciliação de Ordens](ciclo-vida-ordens.md)
- [Simulação Contrafactual de Execução](simulacao-contrafactual.md)
