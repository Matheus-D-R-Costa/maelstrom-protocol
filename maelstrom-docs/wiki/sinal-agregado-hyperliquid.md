---
titulo: "Sinal Agregado de Contas Consistentes — Hyperliquid"
tipo: wiki
status: draft
atualizado: 2026-12-21
decisoes: []
supersede: []
---

# Sinal Agregado de Contas Consistentes — Hyperliquid

Hipótese: o sinal útil pode estar no posicionamento conjunto de muitas contas consistentes, e não na escolha dos 10 melhores traders.

**Hipótese sugerida pela IA e registrada a pedido do fundador em 2026-12-21. Não testada, não é estratégia aprovada e não altera nada do que está rodando.** Continua dentro de D-009 (triagem gratuita, sem capital, ordens ou bot).

## A ideia
Em vez de copiar cada operação de 10 traders, olhar dezenas de contas aprovadas (as 93 da v5b, ou mais) e medir a exposição líquida delas por ativo: quantas estão compradas ou vendidas em BTC, ETH, HYPE etc., e quanto mudou. O sinal seria "muitas contas consistentes entraram juntas na mesma direção".

## Por que pode funcionar melhor que escolher indivíduos
- O [Gate v5b](../raw/processed/2026-12-21-hyperliquid-gate-v5b-report.md) não achou poder preditivo no ranking individual, e o erro do escore é grande (ver [H5](sorte-ruido-selecao-hyperliquid.md)). Somar muitas contas reduz o peso do ruído de cada uma.
- Uma posição isolada pode ser hedge de algo fora da Hyperliquid (o problema dos [filtros anti-hedge](rotacao-filtros-hyperliquid.md)); o consenso de muitas contas independentes tem menos chance de ser isso.
- Dá para escolher a hora de agir, em vez de herdar a latência de copiar cada entrada.

## Por que pode falhar
- **Consenso pode ser só *momentum* ou exposição ao mercado:** se todas estão compradas porque o mercado subiu, o sinal não traz nada além de seguir tendência.
- **Contas consistentes podem não ser independentes:** se reagem às mesmas notícias, o "consenso" é uma opinião contada várias vezes.
- **Pode já estar disputado:** painéis públicos de posicionamento de grandes contas da Hyperliquid existem, e o ganho, se houver, tende a ser arbitrado.
- **Selecionar quais contas entram no agregado** traz de volta o problema de [seleção](selecao-carteiras-anti-farming.md): se o filtro não prevê nada, o agregado de aprovados pode não diferir do agregado de quaisquer contas.

## Como testaria (não autorizado)
- O histórico de `portfolio` só tem PnL e saldo, não posições: não dá para reconstruir o consenso passado com os dados já coletados. Os fills históricos são limitados aos 10 mil mais recentes por conta.
- Teste viável: registrar daqui para frente a posição de um conjunto fixo de contas, em intervalos fixos, e medir se a exposição líquida agregada prevê o retorno do ativo nas horas ou dias seguintes, contra um agregado de contas não selecionadas e contra o simples *momentum* do preço.
- Exige nova coleta contínua e, portanto, autorização explícita, além de cuidado com o orçamento de IP dos *shadows* na OCI.

## Fonte
- Proposta do assistente ao fundador em 2026-12-21, após o Gate v5b, registrada como hipótese a pedido do fundador.

## Páginas relacionadas
- [Sorte, Maldição do Vencedor e Ruído na Seleção — Hyperliquid](sorte-ruido-selecao-hyperliquid.md)
- [Rotação Contínua e Filtros Anti-Hedge — Hyperliquid](rotacao-filtros-hyperliquid.md)
- [Seleção de Carteiras e Anti-Farming](selecao-carteiras-anti-farming.md)
- [Validação em Shadow Mode](validacao-shadow-mode.md)
- [Sinal Contrário das Contas Voláteis — Hyperliquid](sinal-contrario-volateis-hyperliquid.md)
- [AFLC — Sinal Candidato de Acumulação](sinal-aflc.md) — outra hipótese de sinal por fluxo observado, em Solana
