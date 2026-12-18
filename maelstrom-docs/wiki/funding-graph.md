---
titulo: "Funding Graph"
tipo: wiki
status: draft
atualizado: 2026-12-07
decisoes: []
supersede: []
---

# Funding Graph

O grafo de financiamento propõe relacionar carteiras por fluxo de capital para qualificar quem origina movimentos e quem atua em conjunto.

**Hub:** base contextual da seleção, confluência e saída por cluster.

## Ideia
Uma carteira pública pode mudar a cada lançamento; o caminho do dinheiro pode repetir padrões. A proposta é observar financiadores, carteiras recém-criadas e compras associadas a um deployer ou grupo, em vez de manter apenas uma lista estática de endereços.

Maximus sugere investigar hubs financiadores e saques de CEX em janelas curtas que abastecem carteiras novas pouco antes da compra ou lançamento. A definição citada de fresh wallet, menos de dez transações, é heurística, não identidade comprovada.

## Uso proposto
- Distinguir carteiras que iniciam trades de carteiras que apenas seguem com atraso.
- Identificar concentração coordenada e reduzir confluência artificial.
- Relacionar vendas do deployer e do cluster ao risco da posição.
- Acompanhar mudanças de endereços ao reavaliar a watchlist.

## Limites de inferência
Financiamento compartilhado é indício de vínculo, não prova de controle comum. Um saque de uma CEX pode ligar usuários sem relação; ausência de aresta pode refletir histórico incompleto. A documentação não atribui nomes reais ou coordenação criminosa aos endereços.

As rodadas seguintes fornecem um modelo candidato de nós/arestas, mas profundidade, janela, score e implementação ainda não estão aprovados. A menção a PostgreSQL/ClickHouse/Redis na primeira fonte não define armazenamento do sistema.

## Grafo mínimo candidato das Rodadas 2–4
- Nós: carteira, entidade de infraestrutura e origem opaca. Arestas: financiamento direto SOL/WSOL/stables e transferência de token do universo sem swap; coocorrência é feature separada.
- Construção sob demanda para candidatas, janela histórica delimitada e profundidade proposta de um ou dois saltos. Não indexar toda a rede por pressuposto.
- Nós de CEX/bridge/faucet/serviço atuam como barreira de propagação de vínculo; clientes comuns não viram cluster só pela mesma infraestrutura.
- `Cw` mede visibilidade do financiamento recente por valor, com `infra_share` separado. Não é probabilidade de independência.
- `S_link` é score ordinal de relação observada. Ausência de aresta pode ser cegueira do recorte, não ausência de controle comum.

Maximus propõe classes comprovadas, heurísticas fortes/fracas e sintéticas. Após revisão, retira coassinatura e SetAuthority como prova de mesmo controlador. Mesmo nos exemplos públicos, distinguir endereço divulgado, custódia e operador efetivamente conhecido; não fabricar rótulos negativos absolutos a partir de nomes diferentes. Sintéticos testam mecânica, não acurácia econômica real.

Cluster e labels precisam de versão e instante de conhecimento. Mudança de membros pode alterar o inventário observado; não reescrever o passado com vínculo futuro. O efeito econômico é testado por Candidato versus B1b sob as mesmas restrições, não apenas por qualidade visual do grafo.

## Conexão importante
Uma confluência aparentemente forte pode ser apenas uma única entidade com várias carteiras. Por outro lado, excluir todo cluster pode remover carteiras legítimas. Esse trade-off deve aparecer na validação dos sinais, sem converter a heurística em certeza.

## Fonte
- [Primeira conversa com Maximus](../raw/processed/first-conversation-maximus.md), linhas 15–19, 25, 544–545, 1178–1180 e 1209–1211.
- [Rodada 2 — síntese](../raw/processed/2026-12-07-maximus-rodada-2-sintese.md), resposta 8; [Rodada 3 — síntese](../raw/processed/2026-12-07-maximus-rodada-3-sintese.md), reclassificação; [Rodada 4 — síntese](../raw/processed/2026-12-07-maximus-rodada-4-sintese.md), mudança de cluster; [revisões](../plans/2026-12-07-revisoes-rodadas-2-a-4.md).

## Páginas relacionadas
- [Estratégia de Acumulação](estrategia-acumulacao.md)
- [Seleção de Carteiras e Anti-Farming](selecao-carteiras-anti-farming.md)
- [Ingestão de Dados Solana](ingestao-dados-solana.md)
- [Saídas e Desrisco](saidas-desrisco.md)
- [AFLC — Sinal Candidato de Acumulação](sinal-aflc.md)
- [Contabilidade de Posições e Resíduos](contabilidade-posicoes.md)
