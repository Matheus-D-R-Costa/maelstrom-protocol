# LP só com SOL na Meteora: entrar quando o pool está pagando muito (D-048)

**Status:** **aprovado pelo fundador em 2026-12-30**, com os três pontos de revisão, até o relatório final e com zero consultas. **Concluído no mesmo dia: PARAR**; ver o [relatório](../raw/processed/2026-12-30-meteora-taxa-recente-report.md). Dezembro, janeiro, v5b, v6 e gravador intocados.

**Script:** [`recent_fee.py`](../../tools/meteora/recent_fee.py), com [testes](../../tools/meteora/test_recent_fee.py), publicado antes de qualquer retorno. Usa as contas e o veredito da D-046. A exigência de medida em ≥ 70% dos depósitos vale também em novembro.

**Pergunta:** quando um pool acabou de pagar muita taxa por SOL e por hora, vale a pena entrar?

**É o último item da [lista fechada](2026-12-30-meteora-mecanica.md#lista-fechada-da-meteora).** Se der PARAR, a Meteora se encerra.

## O que os dados em disco permitem
| Informação | Em disco? |
|---|---|
| Taxa base de cada pool | sim, a de 29/12 |
| **Taxa dinâmica no momento da entrada** | **não** |
| Movimento e volume na hora anterior | sim, já testados na [D-045](2026-12-30-meteora-escolha-de-moeda.md): PARAR |
| **Quanto o pool acabou de pagar aos LPs** | **sim, a partir das posições já fechadas** |

**A taxa dinâmica em si não está em disco.** Ela é a taxa base mais uma parte variável, que cresce quando o preço atravessa muitos bins em pouco tempo ([fórmula oficial](https://docs.meteora.ag/core-products/dlmm/formulas)).

**O plano testa o efeito dela no bolso do LP.** A taxa cobrada é só um fator: taxa alta sem volume, ou com liquidez demais, paga pouco. O que interessa a um robô é quanto o pool está pagando.

## A medida: taxa recente
Para cada entrada, junto as posições da amostra que **fecharam no mesmo pool nos 60 minutos anteriores**, de qualquer carteira:

> taxa recente = soma das taxas ÷ soma de (SOL depositado × horas aberta)

- **Só usa o passado:** posições já fechadas quando a nova abre.
- **Um robô poderia medir,** porque as taxas do pool são públicas.
- **Posição que durou menos de 1 minuto** conta como 1 minuto.

### Ela descreve o pool?
Conferido só em outubro, sem retorno:

| Verificação | Resultado |
|---|---|
| Entradas com medida | 88% dos depósitos em outubro, 87% em novembro |
| Posições de carteiras diferentes concordam sobre o pool estar na metade alta ou baixa | **76%** dos depósitos (acaso: 50%) |
| Correlação de ordem entre elas | 0,65 |
| Corrigir pela largura da faixa muda algo? | não |
| Movimento mediano na hora anterior, metade alta × baixa | **36% × 10%** |

A última linha é o que se espera da taxa dinâmica: ela sobe quando o preço se mexe. Mas mostra também que a medida se parece com o movimento de preço, que já falhou sozinho.

## Uma candidata só
**Taxa recente alta:** na metade de cima dos depósitos de outubro. O corte é **0,614% por hora**, calculado sem ver retorno, e vale igual para novembro.

- **Por que uma só:** nas nove candidatas da D-045, a melhor vantagem aparecia por acaso em 41% das vezes. Aqui não há escolha entre variantes.
- **Por que metade:** com terços, várias candidatas da D-045 morreram por tamanho.
- **Contra quem compara:** a metade de baixo. Entradas sem medida ficam fora dos dois lados.

| | Outubro | Novembro |
|---|---|---|
| Parte dos depósitos na metade alta | 44% | 41% |
| Carteiras | 329 | 279 |
| Moedas | 495 | 314 |
| Com par na mesma moeda e dia | 83% | 79% |

## Como o resultado é medido
Igual à Hipótese 2 da [D-046](2026-12-30-meteora-mecanica.md#como-o-resultado-é-medido), por perna:
- **Custos:** 0,005 SOL de rede e 1% da memecoin que voltou.
- **Diluição:** pior caso (9,1% das taxas), 3% e nenhuma.
- **Vantagem:** simples e pareada na mesma moeda e dia.
- **Intervalos de 95%** por carteira e por moeda, 10 mil reamostragens cada; vale o pior.
- **Sem extremos:** sem as 5 melhores carteiras e, à parte, sem as 5 melhores moedas.
- **Nossa parte:** 10% dos depósitos da candidata, com régua de 340 SOL por mês.

## Regra
### Outubro propõe
Com diluição de 3%, a candidata precisa ter:
- medida em ≥ 70% dos depósitos, ≥ 30 carteiras e ≥ 50 moedas;
- retorno e vantagem > 0;
- retorno > 0 sem as 5 melhores carteiras e sem as 5 melhores moedas;
- nossa parte ≥ 340 SOL por mês.

Se falhar, **PARAR**, e novembro não é calculado.

### Novembro testa
| Ordem | Veredito | Condição |
|---|---|---|
| 1 | **INCONCLUSIVO** | medida ou amostra insuficiente |
| 2 | **PARAR** | a 3%: retorno ≤ 0, vantagem ≤ 0 ou nossa parte < 340 SOL |
| 3 | **PASSA** | no pior caso: dois intervalos do retorno acima de zero; retorno > 0 sem as 5 carteiras e sem as 5 moedas; vantagem > 0 em ≥ 90% das reamostragens, dos dois jeitos; vantagem pareada > 0; nossa parte ≥ 340 SOL |
| 4 | **SINAL, FALTA MEDIR A DILUIÇÃO** | cumpre tudo isso a 3%, mas não no pior caso |
| 5 | **INCONCLUSIVO** | o resto |

### O que acontece depois
| Veredito | Consequência |
|---|---|
| **PARAR** | a lista inteira falhou; **a Meteora se encerra** |
| **PASSA** ou **SINAL** | a regra pode disputar a única vaga de janeiro, com plano e ok próprios; não autoriza robô nem capital |
| **INCONCLUSIVO** | nada mais a testar em disco; o fundador decide se encerra |

### Informativos, sem efeito no veredito
- **Só outras carteiras:** a medida sem as posições da própria pessoa. Separa "o pool paga" de "essa pessoa já vinha ganhando aqui".
- **Dentro da mesma taxa base:** 1% a 2% e 2% a 5%. É o mais perto que o disco chega de isolar a parte variável.
- **Dentro do mesmo movimento de preço:** os terços da D-045. Mostra se a medida acrescenta algo ao que já falhou.
- **Janela de 30 minutos,** com corte refeito em outubro.
- **Rede de 0,002 SOL** e retorno por SOL e por dia.

## Chances
**Baixas, e é melhor dizer antes:**
- Movimento e volume, os dois motores da taxa dinâmica, já falharam na D-045.
- Taxa alta costuma vir com preço violento, que é o que tira dinheiro de quem compra na queda.
- **A régua é dura:** com os depósitos de novembro, a candidata precisa render cerca de 0,23% líquido. O mercado inteiro, a 3% de diluição, rendeu 0,11% em outubro e novembro.

## O que já foi visto
- **Novembro não é cego:** conhecemos o retorno geral e por vários recortes.
- **Nunca calculado:** retorno por taxa recente.
- **Visto para este plano:** cobertura, concordância, corte e tamanho dos grupos. Outras duas janelas foram olhadas do mesmo jeito; escolhi 60 minutos porque cobre mais.

## Limites
- **Não isola a parte variável da taxa.** A medida mistura taxa base, taxa variável, volume e liquidez.
- **Só vê LPs da nossa amostra,** não o pool inteiro.
- **Posição longa** que acabou de fechar conta a média da vida dela, não só da última hora.
- **PARAR significaria** que a regra não foi demonstrada, não que o efeito seja zero.

## A alternativa que não recomendo agora
A taxa cobrada de fato pode ser obtida de graça: o histórico da Meteora traz taxas e volume a cada 5 minutos, e a divisão dá a taxa média do período. Seriam cerca de 7.800 consultas, se couberem 100 intervalos por resposta, o que não foi testado.

**Por que não agora:** ela mede um fator só, e o teste em disco já mede o resultado dos fatores juntos. **O preço dessa escolha:** um PARAR encerraria a Meteora sem nunca termos medido a taxa dinâmica isolada.

## Pontos para o fundador revisar
1. **Taxa recente** no lugar da taxa dinâmica, que não está em disco.
2. **Uma candidata só,** a metade alta.
3. **PARAR encerra a Meteora** mesmo sem a medida isolada.

## Execução, depois do ok
1. Script e testes com dados simulados, publicados antes de qualquer retorno.
2. Outubro calculado, com resultado gravado e publicado antes de novembro.
3. Novembro, só se outubro permitir.
4. Conferência por código separado, relatório e parada.
