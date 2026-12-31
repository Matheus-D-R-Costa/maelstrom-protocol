# Bilhetes da Polymarket contra opções da Deribit: estão caros?

**Status:** **aprovado na íntegra pelo fundador** (2026-12-31). Ele autorizou a **Etapa 1**, com até 300 consultas. A Etapa 2 só começa se a 1 passar, e com nova aprovação. **Etapa 1 executada: PARAR.** Veja o [relatório](../raw/processed/2026-12-31-polymarket-bilhetes-report.md). A Etapa 2 não começa.

**Pergunta:** quem compra um bilhete de até 15 centavos de "BTC acima de X" paga mais do que as opções dizem que ele vale, depois dos custos? E isso soma dinheiro suficiente?

## Três achados que mudam o desenho
1. **O volume parece ser contado em contratos, não em dólares.** A [documentação da Polymarket](https://docs.polymarket.com/api-reference/markets/get-live-volume-for-an-event.md) diz que, na API de dados, volume é em *shares*. O campo usado na [D-060](../raw/processed/2026-12-31-polymarket-limiar-report.md) é de outra API e não traz unidade, mas deve ser igual. **Se for, US$ 1,7 milhão em bilhetes de 7 centavos são 24 milhões de contratos: quase metade de tudo o que se negocia.** A folga da D-060 pode sumir.
2. **Doze datas são poucas.** Com 12, só enxergo um excesso de 13% se o resultado variar até 15 pontos de uma data para outra. Com 24, o limite cai para 9%. Por isso, uso 2025 e 2026.
3. **O histórico de negócios não filtra por data** quando se busca por contrato. É preciso ler de trás para a frente, o que encarece a comparação.

**Consequência:** duas etapas, a barata primeiro. **Acho provável que pare na Etapa 1.**

## Etapa 1: quanto dinheiro há nos bilhetes? (até 300 consultas)
Sorteio 60 contratos "acima de X" de BTC e ETH, de setembro a novembro, com chance proporcional ao volume. Eles já estão listados no disco. Leio todos os negócios de cada um, contados uma vez, pelo lado de quem tomou a oferta.

**Medida:** dólares pagos em compras de até 15 centavos, do SIM ou do NÃO, com 24 horas ou mais até a resolução. Projeto para o mês, com faixa de 95%.

| Veredito | Condição |
|---|---|
| **PARAR** | o lado alto da faixa fica abaixo de **US$ 1,7 milhão por mês** |
| **PASSA** | o lado baixo fica em US$ 1,7 milhão ou mais |
| **INCONCLUSIVO** | o resto, ou mais de 6 contratos sem leitura completa |

**Sempre relatar:** a unidade real do campo de volume, a divisão por faixa de preço e quanto do volume acontece no último dia.

**Como o script aplica** (`tools/polymarket/ticket_size.py`, com 8 testes, publicado antes da coleta):
- 20 sorteios por mês, com reposição e semente fixa. Contrato sorteado duas vezes conta duas vezes.
- Só contratos de BTC e ETH com 1 dia ou mais. O SOL, cerca de 1% do volume, fica de fora.
- Até 15 páginas de mil negócios por contrato. Acima disso, conta como não lido.
- A faixa de 95% vem de sortear de novo os contratos dentro de cada mês.

**Referência do fundador:** US$ 1,7 milhão serve a um Spoke ou banca própria. Um Vault que renda US$ 20 mil por mês com 20% de taxa precisaria de perto de US$ 8 milhões nessa faixa.

## Etapa 2: os bilhetes estão caros? (só se a 1 passar)
**Orçamento e autorização próprios,** com o custo por contrato já medido na Etapa 1.

### Dados
- **Datas:** o dia 1º de cada mês, de janeiro de 2025 a dezembro de 2026: 24 datas.
- **Opções:** compra e venda da Deribit no [Tardis](https://docs.tardis.dev/historical-data-details/deribit.md), das 0h às 2h UTC.
- **Bilhetes:** compras de até 15 centavos nas mesmas duas horas, com 24 a 168 horas até a resolução.

### Preço justo do bilhete
| Passo | Como | Por que importa |
|---|---|---|
| **1. Hora certa** | interpolo a variância total entre o vencimento anterior e o seguinte da Deribit (8h UTC) até a resolução (meio-dia de Nova York, 16h ou 17h UTC) | **Ignorar isso muda um bilhete de 8¢ para 5¢** a 1,4 dia, ou para 7,1¢ a 4,4 dias |
| **2. Inclinação real** | o bilhete vale a inclinação do preço dos calls no ponto X. Uso *call spreads* com os preços de exercício vizinhos, sem volatilidade plana | Vale até meio centavo em 8¢, para cima ou para baixo |
| **3. Moeda certa** | converto X pela diferença entre o BTC/USDT da Binance e o índice em dólar da Deribit no mesmo minuto | 0,1% de diferença muda 0,2 a 0,5¢ |
| **4. Mesma hora** | uso a cotação anterior mais próxima, com até 60 segundos | Evita comparar com preço velho |

- **O preço justo usa o lado caro das opções:** compra no preço de venda e vende no de compra. Só chamo de caro o que excede isso.
- **Sem extrapolar:** se não houver opções dos dois lados de X e do prazo, o bilhete fica fora e é contado.
- **Regra de resolução:** o contrato diário usa o fechamento do minuto do meio-dia de Nova York no BTC/USDT da Binance, segundo [páginas da Polymarket](https://polymarket.com/event/bitcoin-above-on-december-22). Confiro o texto em cada data.

### Conta
```text
excesso líquido = (preço pago − preço justo − hedge) / preço pago
hedge           = 3 × delta × 5 bps
lucro mensal    = 10% do mercado × prêmio da Etapa 1 × excesso líquido
```
O hedge custa de 4% a 9% do preço do bilhete, maior nos prazos curtos. O maker não paga taxa na Polymarket.

### Veredito
Cada data é uma observação. A faixa de 95% é calculada **entre datas**, não entre negócios.

| Veredito | Condição |
|---|---|
| **SEGUE** | excesso líquido com faixa acima de zero, **lucro de US$ 20 mil por mês ou mais**, positivo em 2025 e em 2026, e os dois controles limpos |
| **PARAR** | excesso médio ≤ 0, ou lucro abaixo de US$ 20 mil mesmo no lado alto da faixa |
| **INCONCLUSIVO** | o resto, menos de 18 datas úteis, ou o controle de 40 a 60¢ falhou |

### Controles
1. **Bilhetes de 40 a 60 centavos:** a diferença média deve ficar até 2 centavos. Se passar, meu preço justo está errado.
2. **Uma hora depois:** o excesso precisa continuar contra a opção 60 minutos mais tarde. Se sumir, era só cotação parada, e nós seríamos a vítima.

### Estresse, sempre relatado
- **Manhã de Nova York agitada:** o trecho das 8h às 17h UTC pode concentrar mais volatilidade que as outras horas. Dar a ele metade da variância do dia, em vez de 37,5%, leva 8¢ a 8,9¢ a 1,4 dia. **Esse erro faria o bilhete parecer caro sem estar.** Se o SEGUE depender disso, vira INCONCLUSIVO.
- Hedge a 10 bps.
- Vender pelo preço de quem compra na hora, em vez de esperar como maker.

## O que nem um SEGUE provaria
1. **Que seríamos executados.** Supor 10% do mercado é otimismo; já há makers lá.
2. **Que o dia 1º é um dia comum.**
3. **O risco de salto.** Um movimento de 30% atravessa todos os X de um lado, e o hedge não acompanha.
4. **O capital preso.** Vender um bilhete de 8¢ trava 92¢ até a resolução.

SEGUE leva só a um teste ao vivo, sem dinheiro.

## Limites
Só fontes gratuitas. HTTP 401, 403 ou 429: paro e aviso. Regra, script e testes vão para o repositório antes de cada etapa. D-050, D-058, v5b, v6 e gravador intocados.
