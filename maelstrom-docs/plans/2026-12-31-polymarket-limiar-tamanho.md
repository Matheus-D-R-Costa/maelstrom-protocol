# Bilhetes de preço de cripto na Polymarket: porta de tamanho (D-060)

**Status:** **executado** (2026-12-31): **PASSA.** Veja o [relatório](../raw/processed/2026-12-31-polymarket-limiar-report.md). Regra, script e testes publicados antes da coleta.

**Ideia, do [Motor 1](../raw/processed/2026-12-31-quinto-cerebro-motores-fora-da-caixa.md):** vender contratos baratos do tipo "BTC acima de X na data D", com o preço justo tirado das opções e o risco travado em perp.

**Pergunta desta porta:** ainda existe volume? Nos mercados acima de US$ 500 mil que a D-025 listou, ele caiu de US$ 127 milhões em fevereiro para até US$ 2 milhões por mês desde julho. Falta ver os menores.

## Regra
Contratos de BTC, ETH e SOL encerrados em setembro, outubro e novembro de 2026, **sem piso de volume**.

| Veredito | Condição |
|---|---|
| **PARAR** | todos os contratos "acima ou abaixo de X" somam, em média, menos de **US$ 1,7 milhão por mês** |
| **PASSA** | os que duram 1 dia ou mais somam US$ 1,7 milhão ou mais **em cada um dos 3 meses** |
| **INCONCLUSIVO** | o resto, ou a listagem não terminou, ou reapareceram menos de 95% dos 71 mercados grandes que já conhecemos |

- **De onde vem o corte:** US$ 1,7 milhão é o prêmio mensal de que o motor precisa **só em bilhetes de até 15 centavos**. Usar o volume total é um teste generoso.
- **PASSA não quer dizer que há prêmio.** A etapa seguinte separa a faixa de até 15 centavos e compara o preço com o das opções na mesma hora. Ela exige plano e aprovação próprios.
- **Volume:** o campo que a própria Polymarket publica, atribuído ao mês em que o contrato termina.

## Informativo, sem efeito no veredito
Contratos "tocar em X", contratos de faixa ("entre X e Y") e dezembro, que está incompleto.

## Como o script aplica
`tools/polymarket/threshold_size.py`, com 6 testes simulados.
- Lista os eventos encerrados com a etiqueta de cripto, sem os de "sobe ou desce".
- **Teto de 100 consultas,** até 2 por segundo. HTTP 401, 403 ou 429: para e avisa.
- Classifica pelo texto da pergunta. O relatório mostra os maiores de cada tipo, para achar erro de classificação.

D-050, D-058, v5b, v6 e gravador intocados.
