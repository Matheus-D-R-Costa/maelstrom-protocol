# Carteiras candidatas — observação exploratória de copy

## Origem e escopo

Em 2026-12-18, o fundador forneceu três endereços e solicitou investigar seleção de carteiras e riscos de tokens, incluindo possíveis rugs. A primeira carteira foi apresentada numa captura local do GMGN chamada `Captura de tela de 2026-12-18 13-14-41.png`; o arquivo permanece no computador do fundador e não foi alterado. A captura é fonte da interface, não comprovação independente da contabilidade.

- `2MpbvBtL8duQcuK653pq1piUj2KEoTzokpYdpDE7Fuzv`
- `Bwdh18LjinKvmaaygPVukBpjisPy1VkrnzKUAYuzHuNc`
- `35oQzQoNaDpsjvCnaWzFSPXXddb22pQM4UUAqBaUqgCo`

O fundador pediu esta investigação offline limitada. D-007 permanece selada: esta investigação não reabre silenciosamente o projeto, não retoma coleta e não autoriza bot, contratos, shadow ou capital.

## O que a captura mostra

Para a primeira carteira, a interface exibe `7D Realized PnL +167,89% / +$226K`, `Win Rate 100%`, `7D Cost $132.9K`, duração média 58 min e distribuição em 16 tokens. A plataforma também apresenta compras médias em tokens na faixa de market cap de $0–$100 mil. Esses são valores atribuídos ao GMGN; a definição do denominador, o tratamento de transferências, marcação, cobertura e cálculo ainda não foram verificados. Market cap não é liquidez executável.

A página pública da ferramenta retornou HTTP 403 à consulta anterior. O horário da janela de sete dias deve ser verificado na fonte; a data do nome do arquivo não estabelece, sozinha, o horário do servidor. Não copiar uma taxa de retorno da carteira para o seguidor.

## O que os dados locais mostram

Consulta somente aos eventos PumpSwap bem-sucedidos W02–W08; não se pesquisou W09 incompleta nem se retomou a campanha. [Dados reproduzíveis e hashes](2026-12-18-wallet-candidates.json).

| Carteira | Eventos nativos observados | Recorte | Interpretação |
|---|---:|---|---|
| `2Mpbv…7Fuzv` | 2 Buy e 51 Sell | duas pools, W02 e W07 | compras e múltiplas vendas observadas em janelas curtas |
| `Bwdh1…zHuNc` | 0 | W02–W08 | nenhuma coincidência no recorte, não prova inatividade |
| `35oQz…UqgCo` | 0 | W02–W08 | nenhuma coincidência no recorte, não prova inatividade |

Os eventos são decodificados do log, não contabilidade completa. Um campo `user` igual ao endereço não identifica a pessoa nem prova controle econômico sobre outras contas. Há lacunas de horas entre janelas, sem transferências, saldos iniciais, outras DEXs, custo de rede completo ou marcação de posições. Não é possível reconciliar um PnL de sete dias com esse recorte.

Para as duas pools observadas da primeira carteira, o endereço não coincide com `creator` ou `coin_creator` no cache de metadados. Isso **não exclui** vínculos indiretos, coordenação, alterações históricas ou risco de rug.

### Fluxos indicados pelos eventos — não PnL reconciliado

Nas duas pools, quote é WSOL e o campo decodificado `user_quote_amount` indica, em cada compra, cerca de **201,79 SOL**. A soma do mesmo campo nas vendas observadas é ~**549,99 SOL** em W02 e ~**451,99 SOL** em W07. Nas mesmas janelas, as quantidades de base vendidas somam aproximadamente 98,9% e 98,1% da quantidade da compra observada, respectivamente. Os registros usam a mesma conta de token por pool e o evento de compra indica saldo inicial de base zero.

Essas são **somas parciais dos campos de eventos, não lucro reconciliado**. Precisamos verificar os saldos e as transações diretamente, transferências e outros fluxos fora da janela, semântica de cada variante, taxas de rede e residual. Os dois eventos de compra, em tokens distintos, têm valores numéricos de compra/reservas exatamente iguais; isso é uma anomalia a conferir na fonte primária, não prova de erro, fraude ou relação de controle.

Isso mostra uma explicação plausível para valores financeiros elevados: se confirmados, os fluxos brutos envolvem centenas de SOL e saídas em muitos lotes. O seguidor que compra depois pode pegar outro preço e não recebe o lucro anterior à sua entrada.

## Comparação ilustrativa de duas observações

Comparação retrospectiva, escolhida depois de ver a carteira, com as mesmas reservas do modelo aproximado anterior, q hipotético = 0,1 SOL, taxas LP/protocolo e impacto de produto constante. A primeira política compra no evento observado a partir de `slot+1` e vende **100% após a primeira venda do alvo**, no evento seguinte a partir de outro `slot+1`. A segunda usa o mesmo preço de entrada e vende após cinco minutos. **Não é cópia proporcional de vendas parciais.**

| Recorte | Entrada observada após o sinal | Alvo: primeira venda | Saída após primeira venda | Saída fixa 5 min |
|---|---:|---:|---:|---:|
| W02 | ~0,058 s | ~28,84 s após compra observada | **+2,68% modelado** | **−56,90% modelado** |
| W07 | ~0,235 s | ~58,13 s após compra observada | **−0,58% modelado** | **−69,52% modelado** |

Os atrasos até o evento seguinte à primeira venda foram ~0,17 s e ~0,26 s, respectivamente. São timestamps de chegada do coletor e uma escolha otimista de próximo slot, **não latência conseguida pelo Maelstrom**. A captura mostra média de 58 min em sete dias; esses dois recortes não estabelecem a distribuição de duração da carteira inteira.

Não há rede/tips, creator fee completa, inclusão, arredondamento exato, falhas, execução no estado observado, nem efeito da nossa presença sobre outros participantes. A investigação de 2026-12-18 também encontrou formatos de BuyEvent com campos de quantidade/fee que precisam de validação; estes percentuais não devem ser tratados como PnL real ou prova de vantagem. Duas observações retrospectivas não permitem inferência estatística.

## Riscos para o filtro

- Histórico de carteira deve ser reconstruído point-in-time: saldos iniciais, ATAs, transferências, custo de aquisição, posições abertas, todas as rotas relevantes, taxas e falhas.
- Uma carteira escolhida por destaque retrospectivo é hipótese; é preciso compará-la com controles e usar período futuro não visto.
- Autoridades de mint/freeze, Token-2022 e suas extensões, permissões de transferência/venda, fees alteráveis, liquidez executável e suas mudanças precisam ser avaliados no instante da entrada.
- Histórico de deployer, concentrações e funding graph são indícios sujeitos a cobertura e falsos vínculos; nenhuma aresta conhecida não prova independência.
- Sair após o alvo depende de latência, inclusão, estado, liquidez e custo; `min_out` ou stop podem falhar. O montante alocado pode ser perdido integralmente.
- Risco de creator, liquidez ou rentabilidade não pode ser decidido pelos nomes, pelo badge, pelo market cap ou pelo win rate de uma plataforma isolada.

## Próximo desenho

Ver [protocolo proposto](../../plans/2026-12-18-copy-carteiras-candidatas.md): primeiro verificar histórico e dados necessários, depois congelar seleção point-in-time, saída, custos, universo e controles; por fim avaliar em período futuro separado. Como as janelas atuais não sustentam um histórico contínuo de sete dias, nem um replay de vendas parciais completo e validado, nenhuma rentabilidade de copy é reportada como conclusão.
