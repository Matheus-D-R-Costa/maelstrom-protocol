# LP só com SOL na Meteora: quem já fez isso ganhou? (D-041)

**Status:** aprovado pelo fundador em 2026-12-28. O piloto **passou** ([relatório](../raw/processed/2026-12-28-meteora-piloto-report.md)). O **Passo 2 foi aprovado no mesmo dia**, com o teto da Meteora em 20 mil consultas, e terminou em **SEGUE** ([relatório](../raw/processed/2026-12-28-meteora-lp-realizado-report.md)): +0,26% por SOL depositado, sem descontar a venda da memecoin. O Passo 3 não está autorizado. v5b, v6 e gravador intocados.

**Script:** [`lp_realized.py`](../../tools/meteora/lp_realized.py), com [testes](../../tools/meteora/test_lp_realized.py), publicado antes da primeira consulta.

**Pergunta:** quem abriu posições só com SOL abaixo do preço, em pools DLMM de memecoins com taxa alta, terminou com mais ou menos SOL, já contando as taxas?

**Escopo:** só os Passos 1 (piloto) e 2 (resultado realizado). O Passo 3 (retratos ao vivo) não está autorizado nem planejado aqui.

**Acesso:** qualquer operação seria feita e estruturada fora do Brasil. Os [termos da Meteora](https://docs.meteora.ag/resources/legal/terms-of-service.md) excluem, entre outros, Estados Unidos e Ilhas Virgens Britânicas, inclusive empresas registradas lá. A validação jurídica vem antes de qualquer conta ou capital.

## Já visto antes da regra
Só documentação e fontes publicadas:
- **Robô aberto com quase a mesma estratégia:** 277 posições, 78% de acerto e −US$ 441. Perdeu US$ 3.990 no preço e recebeu US$ 3.549 em taxas ([relatório do autor](https://github.com/lennybar94/dlmm-bot/blob/main/RAPPORT-20260921.md), não verificado).
- **WETH/USD na Base:** só 1 em cada 6 LPs evita prejuízo ([estudo](https://arxiv.org/abs/2604.22069)).
- **A API não lista os LPs de um pool.** O [resultado por posição](https://docs.meteora.ag/api-reference/dlmm/positions/get-position-pnl-data-open-and-closed-positions-with-on-the-fly-calculation.md) exige o endereço da carteira. As contas de posições fechadas deixam de existir na *blockchain*.

A expectativa, portanto, já é negativa. Os critérios abaixo não mudam por isso.

## Como achar os LPs sem viés
Partir de pools ou carteiras visíveis hoje favorece quem sobreviveu. O sorteio é feito no passado:

1. **Sortear blocos** da Solana, uniformes entre 01/10 e 30/11/2026 (UTC), com semente `20261228`.
2. **Em cada bloco, achar toda criação de posição** no programa DLMM. Ela aparece ali mesmo que o pool tenha morrido, a posição tenha fechado ou o LP tenha desistido.
3. **Para cada carteira sorteada, ler na API todas as posições elegíveis** abertas no período.
4. **Corrigir o peso:** quem abre mais posições tem mais chance de ser sorteado. Cada sorteio conta como a média das posições elegíveis daquela carteira. **Só uma criação elegível dispara o sorteio** (precisão pedida pelo fundador): a criação de uma posição SOL/USDC ou de dois lados não sorteia a carteira. Assim, a chance é proporcional só às posições elegíveis.

O período é anterior às festas e dá pelo menos um mês para a maioria das posições terminar.

## Posição elegível
- Par contra SOL, com taxa base do pool ≥ 1%.
- O outro ativo não é stablecoin, SOL em *staking*, BTC ou ETH embrulhados. A lista fica fixa no script.
- Todos os depósitos foram só em SOL, com pelo menos 1 SOL no total.
- Faixa inteira no preço de abertura ou abaixo dele.
- **Ainda abertas contam**, pelo valor de mercado no dia da leitura mais as taxas não sacadas.

## Passo 1: piloto
**Até 250 consultas:** 150 ao RPC, incluindo cerca de 15 para achar o começo e o fim do período, e 100 à API da Meteora. Slots em que a Solana não produziu bloco não contam como falta de dado. Eu tinha falado em 50, mas criações de posição são raras em cada bloco e 50 não bastariam para medir a frequência.

| Verificação | Segue se |
|---|---|
| Blocos de outubro e novembro estão disponíveis no RPC público | ≥ 95% dos sorteados |
| Pools vistos nos blocos antigos existem na API, vivos ou mortos | ≥ 95% de pelo menos 40 |
| Posições criadas nesses blocos têm resultado na API, abertas ou fechadas | ≥ 95% de pelo menos 15 |
| `pnlSol` bate com saques + taxas + saldo atual − depósitos, tudo em SOL | diferença ≤ 1% do depósito em pelo menos 9 de 10 |
| Projeção para achar 400 carteiras elegíveis | cabe nos limites do Passo 2 |

**Se qualquer uma falhar, a pesquisa para ali e o fundador reavalia.** Nada é relaxado para caber. O piloto não soma resultados; os poucos vistos na conferência serão declarados.

## Passo 2: resultado realizado
**Medida principal:** soma ponderada do resultado em SOL ÷ soma ponderada dos depósitos em SOL, com taxas. O intervalo de 95% reamostra carteiras.

| Veredito | Condição |
|---|---|
| **PARAR** | resultado ≤ 0 |
| **SEGUE** | resultado > 0 e intervalo de 95% inteiro acima de zero |
| **INCONCLUSIVO** | resultado > 0 com intervalo que inclui zero, ou menos de 200 carteiras ou 100 moedas |

- A amostra mínima é conferida primeiro. Abaixo dela, não há PARAR nem SEGUE.
- **SEGUE não é PASSAR.** Não prova lucro nem abre o Passo 3; só devolve a decisão ao fundador.
- **A medida favorece a tese.** A API avalia a memecoin sacada pelo preço de mercado, sem o custo de vendê-la, e deixa de fora as taxas de rede. Por isso, um PARAR é forte.

**Também relatado, sem efeito no veredito:** mediana por posição, % de posições e carteiras no azul, separação entre preço e taxas, resultado sem as 1% maiores posições, posições com faixa de 15% a 40% de profundidade (mais perto da tese) e resultado por mês.

## Diagnóstico: existe um grupo ativo que ganha?
Sugestão do fundador, reportada à parte da regra principal.

**O cuidado:** separar posições pela própria duração engana. Quem fecha cedo muitas vezes fecha *porque* deu certo; quem segura costuma ser quem ficou preso na queda. O grupo curto pareceria bom mesmo sem habilidade.

**A solução:** classificar cada carteira **pelo que fez em outubro** e medir **só as posições abertas em novembro**.

| Grupo | Definição, só com posições abertas e fechadas em outubro |
|---|---|
| **G1: recorrente e ativo** | ≥ 20 posições elegíveis, com duração mediana ≤ 24 horas |
| **G2: G1 que ganhou** | G1 com resultado positivo em SOL em outubro |
| **G3: demais** | todas as outras carteiras com posição em novembro |

- **Leitura:** um grupo só é chamado de "no azul" com ≥ 30 carteiras, resultado > 0 e intervalo de 95% acima de zero em novembro.
- **G2 responde se a habilidade persiste,** o que G1 sozinho não mostra.
- **Um grupo no azul não reverte um PARAR.** Vira hipótese para um plano próprio, se o fundador quiser.
- A tabela por duração da própria posição também sai, com o aviso de que é circular.

## Limites de coleta
- **Fontes, sem conta nem chave:** RPC público da Solana e `dlmm.datapi.meteora.ag`, só desta máquina. Nada na OCI.
- **RPC:** até 10 mil blocos, 1 por segundo e 15 GB de tráfego.
- **Meteora:** até **20 mil** consultas (eram 10 mil; mudança aprovada antes de qualquer resultado), 3 por segundo; o limite publicado é de 30.
- **Carteiras com mais de 40 pools:** o pool do sorteio e mais 39 sorteados, com o peso corrigido.
- **Tempo:** até 10 horas somadas, com retomada. O script não guarda blocos inteiros, só as posições encontradas.
- **HTTP 429 ou bloqueio:** a coleta para e eu aviso. Nada é contornado, e não troco por provedor que exija cadastro.

## Detalhes fixados antes da coleta do Passo 2
- **Blocos:** todos os 10 mil são lidos, sem parar ao chegar em 400 carteiras. Os 141 do piloto são os primeiros do mesmo sorteio e contam. Uma conexão só, como no piloto. A primeira tentativa usou 3 e recebeu HTTP 429 no sétimo bloco; a coleta parou e o fundador aprovou retomar após 30 minutos, com uma conexão e **parada definitiva se vier outro 429**. O segundo 429 veio no sétimo bloco da retomada; o fundador aprovou uma **última tentativa, com 1 bloco a cada 3 segundos**. Um terceiro 429 descarta o RPC público.
- **Carteiras na ordem do sorteio:** se o teto de consultas acabar, vale o que foi lido até ali, que continua sendo uma amostra aleatória.
- **Posições abertas:** resultado refeito com saques, taxas sacadas e não sacadas e saldo atual, menos depósitos. Fechadas usam o `pnlSol` da API.
- **Falhas:** até 3 tentativas. Depois disso, bloco ou carteira fica de fora e é contado no relatório.
- **1% maiores posições:** as de maior depósito.
- **Resultados só no fim:** durante a coleta, acompanho apenas contagens.

## Limites da resposta
- São dois meses de um mercado só; volume e taxas da Meteora caíram cerca de 40% de setembro para outubro.
- Mede LPs reais, não o robô ideal. Por isso existe o diagnóstico de G1 e G2.
- Uma pessoa pode usar várias carteiras; cada uma conta separada.
- O resultado em SOL não inclui a variação do próprio SOL em dólar, que um Vault em dólar teria de carregar ou proteger.

## Execução, depois da aprovação
1. Script e testes do piloto publicados; piloto; relatório curto. **Para aqui se falhar.**
2. Script e testes do Passo 2 publicados antes de qualquer soma; coleta; relatório e *push*.
