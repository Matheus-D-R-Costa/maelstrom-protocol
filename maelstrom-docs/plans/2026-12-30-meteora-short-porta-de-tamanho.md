# LP na Meteora com short em perpétuo: a porta de tamanho (D-047)

**Status:** **aprovado pelo fundador em 2026-12-30**, com os quatro pontos de revisão, até o relatório final. **Concluído no mesmo dia: PARAR nos quatro grupos**; ver o [relatório](../raw/processed/2026-12-30-meteora-short-tamanho-report.md). Dezembro, janeiro, v5b, v6 e gravador intocados.

**Script:** [`perp_size.py`](../../tools/meteora/perp_size.py), com [testes](../../tools/meteora/test_perp_size.py), publicado antes da primeira consulta. Detalhes fixados nele:
- o símbolo ignora maiúsculas e um `$` inicial (`$WIF` = `WIF`); o preço continua separando as cópias;
- outros tokens com símbolo SOL são recusados;
- só entram pools fora da lista de bloqueio da Meteora;
- a lista para se passar de 40 páginas ou se não trouxer nenhum pool SOL/USDC.

**Pergunta:** existe taxa suficiente, em pools cujo ativo tem perpétuo, para a nossa parte chegar a US$ 20 mil por mês?

**Esta porta não mede lucro.** Ela só pode encerrar a ideia barato ou liberar a escrita do plano seguinte.

## O que muda em relação à D-029
Em 24/12, a [D-029](../DECISIONS.md) descartou "LP concentrado com hedge". O argumento era que concentrar a liquidez multiplica as taxas e a perda na mesma proporção. **Ele continua valendo:** faixa estreita não cria vantagem.

O que ele não respondeu é se as taxas de cada pool superam essa perda. Isso nunca foi medido no projeto. O pedido explícito do fundador reabre só essa pergunta.

## Os quatro grupos
O fundador propôs incluir os pools em USDC. O agente concorda, com medição separada, porque a proteção é diferente:

| Grupo | Pools | Shorts necessários para um retorno em dólar |
|---|---|---|
| **A. Amostra antiga** | depósitos só com SOL, novembro | dois: a moeda e o SOL |
| **B. SOL/USDC** | todos os pools do par | um: SOL |
| **C. TOKEN/USDC** | token com perpétuo | um: o token |
| **D. TOKEN/SOL** | token com perpétuo | dois: o token e o SOL |

- **Os grupos não se somam.** Cada um tem veredito próprio.
- **A e D se sobrepõem:** A usa os depósitos que já estudamos; D usa os pools inteiros.
- **Pool maior não significa margem maior.** SOL/USDC deve ser o mais disputado por profissionais, e isso a porta de tamanho não enxerga.

## Quais perpétuos contam
**Só os do mercado principal da Hyperliquid.**

- **Binance e Bybit:** fora, porque exigem KYC e o projeto pede operação sem KYC.
- **Drift:** fora. Foi atacada em abril de 2026, com perda de cerca de US$ 285 milhões ([análise da TRM](https://www.trmlabs.com/resources/blog/north-korean-hackers-attack-drift-protocol-in-285-million-heist)). Segundo [fonte secundária](https://cryptobriefing.com/velocitydex-resumes-trading-insurance-fund-bug/), voltou como VelocityDEX, com novos cadastros pausados. A situação atual não foi confirmada.
- **Mercados HIP-3:** fora desta porta.

### Como ligar o perpétuo à moeda certa
Nome igual não basta, porque há muitas cópias. Todas as condições valem:
1. mesmo símbolo do perpétuo, ou `k` + símbolo quando o contrato vale 1.000 unidades;
2. token marcado como verificado pela Meteora;
3. preço na Meteora a até 3% do preço do perpétuo;
4. perpétuo ativo, não removido.

**Equivalências fixadas agora:** SOL embrulhado = SOL; cbBTC e WBTC = BTC; WETH = ETH. Tokens de staking, como JitoSOL, ficam fora.

## A conta
**Taxas dos LPs em novembro**, de 1 a 30:
- **B, C e D:** histórico diário de cada pool, já sem a parte do protocolo.
- **A:** taxas dos depósitos da amostra em disco, com os pesos da D-041, só nas moedas com perpétuo.

**Nossa fatia:** 10%, menor se o perpétuo não comportar. O short máximo é a nossa liquidez inteira convertida no ativo, e ele não pode passar de **5% das posições abertas** daquele perpétuo.
- Em B, C e D, a liquidez é o TVL atual, somado por ativo dentro do grupo.
- Em D, o SOL também precisa caber nos 5%.
- Em A não há medida de liquidez simultânea comparável, então a fatia fica em 10%. É um favorecimento declarado.

**Fração necessária** = US$ 20 mil ÷ (nossa fatia × taxas do mês). É quanto das taxas teria de sobrar depois de **todos** os custos.

*Exemplo:* se o grupo paga US$ 2 milhões por mês e temos 10%, recebemos US$ 200 mil. Precisaria sobrar 10%.

## Regra, igual para os quatro grupos
| Ordem | Veredito | Condição |
|---|---|---|
| 1 | **INCONCLUSIVO** | alguma verificação dos dados falhou |
| 2 | **CABE** | fração necessária ≤ 25% |
| 3 | **PARAR** | fração necessária > 25% |

**De onde vêm os 25%:** na amostra antiga, depois da perda de preço sobraram **20%** das taxas em outubro e novembro, e 24% só em novembro, antes de rede, venda e diluição. É outro mercado e sem proteção, então serve de referência, não de previsão.

**Em taxas:** com a fatia cheia de 10%, o grupo precisa pagar ao menos **US$ 800 mil por mês** aos LPs. No grupo A, isso equivale a cerca de **28%** das taxas de novembro virem de moedas com perpétuo. O SOL é convertido a US$ 58,79, preço já salvo.

**Se todos derem PARAR,** o item 2 da lista fechada da Meteora acaba aqui. Se algum der INCONCLUSIVO e nenhum couber, o fundador decide.

### Informativos, sem efeito no veredito
- **Capital necessário:** nossa liquidez mais um terço como margem do short, e o retorno mensal sobre ele. Um pool pode caber na régua e exigir milhões que não temos.
- **Concentração:** resultado sem o maior ativo e sem o maior pool.
- **Atualidade:** taxas das últimas 24 horas contra a média diária de novembro.
- **Volume diário** de cada perpétuo.

## Verificações dos dados
Qualquer falha torna o grupo INCONCLUSIVO:
- **Cobertura:** ao menos 95% do TVL do grupo em pools com histórico lido. Pool criado depois de novembro conta como lido, com zero.
- **Taxa do protocolo:** a documentação não diz se `fees` já exclui a parte dela. O script subtrai sempre, o que erra no máximo cerca de 11% para baixo, ou 25% em pools de lançamento. Se isso mudar o veredito, INCONCLUSIVO.
- **Unidade das posições abertas:** a documentação não informa. O script supõe unidades do ativo e confere se BTC × preço fica entre US$ 500 milhões e US$ 20 bilhões.

## Consultas
| Fonte | Para quê | Teto |
|---|---|---|
| Hyperliquid, pública | lista, preço e posições abertas | 2 |
| Meteora, lista de pools | TVL ≥ US$ 10 mil, até 1.000 por página | 40 |
| Meteora, histórico diário | só pools ligados a um perpétuo | 400 |

- **Total:** até 442, a no máximo 5 por segundo; o limite publicado da Meteora é 30.
- **Tudo desta máquina,** depois de confirmar que o IP é diferente do da OCI. Sem chave, conta, custo ou RPC da Solana.
- **429, 403 ou outro bloqueio:** para e avisa. Se passar de 400 pools, também para.

## Se couber: o que decide de verdade
O fundador apontou que o short precisa acompanhar a posição, e está certo. O LP compra na queda e vende na alta; o short tem de fazer o contrário: aumentar depois de cair e reduzir depois de subir.

**Um ponto a mais:** essa perda não é só corretagem. Mesmo com ajuste grátis e instantâneo, o LP perde para quem negocia contra ele com preço mais novo. É a perda conhecida como [LVR](https://arxiv.org/abs/2208.06046). O short tira a direção, **não tira essa perda**.

| Entra | Sai |
|---|---|
| taxas da Meteora | perda para preço mais novo (LVR) |
| funding, quando pago ao short | funding, quando cobrado do short |
| | taxas e derrapagem de cada ajuste |

**Esboço do teste seguinte, ainda não autorizado:** comparar cada troca do pool com o preço do perpétuo logo depois. Isso mede o pool inteiro, sem depender de escolher LPs vencedores. Os ajustes entrariam com a taxa básica da Hyperliquid, de 0,045% para ordem imediata ([tabela oficial](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/fees)).

**Funding não pode carregar o resultado:** o ganho só com ele foi encerrado na [D-016](../DECISIONS.md).

## Limites
- **CABE não significa lucro.** Um grupo pode pagar milhões em taxas e perder tudo em LVR.
- **Só pools vivos hoje.** Pools esvaziados desde novembro somem, o que reduz as taxas medidas.
- **Taxas de novembro com TVL e perpétuos de hoje.** Um perpétuo listado em dezembro conta como se já existisse.
- **10% das taxas** supõe liquidez tão bem posicionada quanto a média e não desconta a diluição.
- **Volume artificial** pode inflar taxas.

## Pontos para o fundador revisar
1. **Corte de 25%** das taxas.
2. **Só Hyperliquid,** sem Binance, Bybit e Drift.
3. **Quatro grupos separados,** com SOL/USDC à parte de TOKEN/USDC.
4. **Reabertura parcial da D-029,** limitada a esta pergunta.

## Execução, depois do ok
1. Script e testes com dados simulados, publicados antes da primeira consulta.
2. Coleta dentro do teto e verificações.
3. Conferência por código separado, relatório e parada. O teste seguinte exige plano e ok próprios.
