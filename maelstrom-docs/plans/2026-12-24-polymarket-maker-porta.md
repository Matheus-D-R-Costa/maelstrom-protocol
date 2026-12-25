# Porta de entrada: Vault de *market making* na Polymarket (D-036)

**Status:** executado, **PARAR** ([relatório](../raw/processed/2026-12-24-polymarket-maker-porta-report.md)). Aprovado pelo fundador em 2026-12-24 e congelado depois do piloto e antes dos seis retratos. v5b e v6 intocadas.

**Pergunta:** fora de cripto, as recompensas de liquidez são grandes o bastante para sustentar um Vault que cota os dois lados, depois de diluir a própria fatia e absorver os saltos de preço?

**Premissa de acesso:** o fundador informou que qualquer operação seria estruturada e feita fora do Brasil, que está na [lista de restrição da Polymarket](https://docs.polymarket.com/api-reference/geoblock). A validação jurídica vem antes de qualquer conta, capital ou lançamento. Esta porta só lê dados públicos.

## Já visto antes da regra
Só documentação e estudos:
- O programa de cripto de US$ 1 milhão acabou em agosto. Não achei o total oficial dos demais.
- O *rebate* padrão é 0% abaixo de US$ 200 mil ponderados em 30 dias e chega a 15% em US$ 10 milhões. **Entra como zero.**
- [Na Kalshi](https://conference.nber.org/conf_papers/f243677.pdf), *makers* ganharam de 0,82¢ a 1,91¢ por contrato até a liquidação, já com as perdas dos saltos e antes de taxas.

## Meta de referência
US$ 20 mil por mês com taxa de 20% sobre o lucro exige **US$ 1,2 milhão por ano**, ou US$ 3.288 por dia.

## Critérios

| Etapa | PASSAR | PARAR |
|---|---|---|
| **2. Bolo** de recompensas fora de cripto, por dia | ≥ US$ 33 mil | **< US$ 10 mil** |
| **3. Capacidade:** rendimento bruto anual das recompensas com US$ 1 milhão, já diluído | ≥ 20% na conta conservadora | < 20% até na conta favorável |
| **4. Saltos:** recompensa diária da etapa 3 contra a perda estimada | ≥ 2× o topo do intervalo de 95% da perda | < 2× a perda média |

- **PASSAR:** as três. **PARAR:** qualquer uma. **INCONCLUSIVO:** o resto.
- As etapas 2 e 3 são sempre calculadas e relatadas, mesmo com PARAR. A etapa 4 só roda se nenhuma delas parar.

**Por que dois pisos na etapa 2:**
- US$ 33 mil é o bolo em que uma fatia de 10% paga a meta sozinha, sem *spread*.
- Usar só esse número como corte ignoraria o *spread*. Por isso o PARAR automático cai para US$ 10 mil.
- Com US$ 10 mil, a fatia de 10% cobre só 30% da meta. O resto exigiria de 120 mil a 279 mil cotas executadas por dia, com os ganhos da Kalshi. A tese viraria *market making* puro, que esta porta não consegue testar.
- Entre os dois pisos, o veredito final é no máximo INCONCLUSIVO, e o relatório mostra quantas cotas por dia faltariam.

**O *spread* não soma ponto em nenhuma etapa.** Os ganhos da Kalshi já descontam os saltos; somá-los e depois descontar os saltos de novo misturaria as contas.

## Coleta
- **Fontes, sem conta nem chave:** `clob.polymarket.com/rewards/markets/current` (nativas e patrocinadas), `/rewards/markets/multi` (nomes, categorias e volume) e `/books`.
- **Quando:** seis retratos, um a cada 4 horas. O valor de cada medida é a mediana dos seis.
- **Limites:** até 1.500 consultas no total e 2 por segundo, só desta máquina. Se houver 429 ou bloqueio, a coleta para e eu aviso. Nada é contornado.
- **Piloto:** uma página de cada fonte, para conferir campos, unidades e se o livro de `YES` já inclui as ordens de `NO`.
- **Categorias:** pelas etiquetas da Polymarket. Cripto fica fora. Finanças e esportes entram no total e também aparecem separados.

### Piloto (18 consultas, antes de congelar)
- O livro de `YES` já espelha o de `NO`: lê-se só um lado.
- `v` vem em centavos, e as recompensas, em dólares por dia (USDC.e ou pUSD).
- `/books` aceita 500 mercados por lote. A lista de mercados ordena por recompensa, então a leitura para quando ela acaba.
- Uma página de recompensas foi vista, sem somar o bolo.

Script: [`maker_gate.py`](../../tools/polymarket/maker_gate.py).

## Etapa 2: bolo
Soma das recompensas diárias ativas, nativas mais patrocinadas, em mercados abertos. O relatório traz o total exato, a divisão por categoria, o número de mercados e quanto fica nos dez maiores. O valor configurado é um teto, não uma promessa de pagamento.

## Etapa 3: capacidade
- **Pontuação oficial:** `((v − s) ÷ v)²` por cota, com `v` a distância máxima do meio e `s` a distância da ordem. Ordens de um lado só valem um terço entre 10¢ e 90¢, e zero fora disso.
- **O Vault:** cota os dois lados no melhor preço atual, ou a `v/2` se ele estiver mais longe. Cada par de cotas usa US$ 1. O capital não é reutilizado entre mercados.
- **Alocação:** US$ 1 milhão distribuído para maximizar a recompensa, com até US$ 50 mil por mercado. Jogos já iniciados ficam fora.
- **Concorrência:** o livro não diz de quem é cada ordem. Com `A` e `B` sendo os pontos dos dois lados, a soma dos rivais fica entre `max((A + B) ÷ 4, maior ÷ 3)` (conta favorável; mínimo exato apontado pelo fundador) e `(2 × menor + maior) ÷ 3` (conta conservadora). Fora de 10¢–90¢, usa-se o menor lado nas duas. A conta favorável ignora ordens menores que o mínimo e supõe zero rivais quando falta um lado do livro; a conservadora deixa esses mercados de fora.
- **Também relatado:** capital já elegível nos livros, rendimento desse capital e rendimento com US$ 100 mil e US$ 6 milhões. O último é o TVL da meta a 20% a.a.

## Etapa 4: saltos
- **Dados:** os 1.062 mercados de D-025 em disco, sem cripto. Jogos só até o início marcado, pelo filtro do [plano de CLV](2026-12-24-polymarket-clv.md).
- **Simulação:** a cada minuto, o Vault renova uma ordem de cada lado, na distância mediana da etapa 3 (arredondada a 0,5¢, entre 0,5¢ e 3¢). O preço justo segue o plano de CLV; sem negócio recente, vale o último conhecido.
- **Atropelo:** a ordem é executada inteira quando o próximo negócio passa do preço dela em 1¢ ou mais. O resultado é medido contra o preço justo 30 minutos depois. No máximo uma execução por lado a cada 30 minutos. Num vaivém, os dois lados podem ser atropelados.
- **Perda:** centavos por par de cotas por dia, que equivale a % do capital por dia. O intervalo reamostra mercados.
- **Se a perda média for zero ou negativa,** a etapa não passa sozinha: fica INCONCLUSIVA, porque o modelo não enxergou o risco.
- **Também relatado:** frequência de saltos de 5¢ e 10¢ em até 5 minutos, por categoria, e o rendimento mínimo para sobreviver a eles.

## Limites
- **Semana de festas:** os livros podem estar mais vazios, o que infla o rendimento. Um PASSAR só vale se repetido numa semana normal de janeiro. Um PARAR na etapa 3 fica mais forte.
- Os mercados em disco têm US$ 500 mil ou mais de volume. A cauda média de verdade pode saltar mais.
- O disco só tem compras *taker*, sem fila nem livro histórico. A etapa 4 é uma estimativa grosseira.
- Se a Polymarket permitir reutilizar colateral entre mercados, a capacidade seria maior. A documentação fala em saldo menos ordens abertas, e o plano segue isso.
- PASSAR não prova lucro e não autoriza conta, ordens, contrato, *shadow* nem capital.

## Execução, depois da aprovação
1. Piloto, script e testes publicados antes dos seis retratos.
2. Coleta de 24 horas, relatório e *push*.
