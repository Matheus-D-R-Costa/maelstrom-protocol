# LP só com SOL na Meteora: o ganho sobrevive à venda da memecoin? (D-042, Passo 2B)

**Status:** **aprovado pelo fundador em 2026-12-29**, começando pela Parte 1. O offline **rodou e não acionou a parada** ([relatório](../raw/processed/2026-12-29-meteora-custo-de-venda-offline-report.md)). A **Parte 2 foi autorizada no mesmo dia**, sem mudança na regra, e terminou em **SEGUE líquido** ([relatório](../raw/processed/2026-12-29-meteora-custo-de-venda-report.md)): +0,15% por SOL depositado. v5b, v6 e gravador intocados.

**Pergunta:** os +0,26% por SOL depositado do [Passo 2](../raw/processed/2026-12-28-meteora-lp-realizado-report.md) continuam positivos depois de pagar a rede e vender a memecoin que voltou?

**Script:** [`exit_cost.py`](../../tools/meteora/exit_cost.py), com [testes](../../tools/meteora/test_exit_cost.py), cada parte publicada antes de rodar.

**Escopo:** só a API pública da Meteora, desta máquina. Zero RPC da Solana e nada na OCI. O Passo 3, robô, conta e capital seguem não autorizados.

## Já visto antes da regra
- **Resultado do Passo 2:** +0,26% (intervalo de 95%: +0,17% a +0,38%), com taxas de +1,29% e preço de −1,03%.
- **Conferências posteriores:** com 0,005 SOL por posição, sobram +0,20%. Sem as 20 carteiras que mais contribuem, sobram +0,10% antes de custos.
- **Recortes por depósito, antes de custos:** 1–2, 2–5, 5–20, 20–100 e mais de 100 SOL, todos entre +0,20% e +0,38%.
- **Dados do piloto:** o preço da faixa e o valor da memecoin estão na mesma unidade. Só a razão entre os dois foi vista.
- **Nunca medido:** quanto volta em memecoin.

**Esta não é uma confirmação independente.** A regra nasce depois do resultado e usa a mesma amostra. Um PARAR é forte; um SEGUE líquido ainda pediria carteiras e um período novos.

## Medidas
- **`meme`:** valor em SOL da memecoin que voltou, somando saques e taxas. Nas posições abertas, inclui o saldo e as taxas não sacadas.
- **`f_meme`:** soma ponderada de `meme` ÷ soma ponderada dos depósitos.
- **Resultado líquido da posição:** `pnl − 0,005 SOL − 1% × meme`.
- **Retorno líquido:** soma ponderada do resultado líquido ÷ soma ponderada dos depósitos.

Pesos, fatores e intervalo de 95% são os mesmos do Passo 2: 10 mil reamostragens de carteiras, com a mesma semente.

**Os custos são hipóteses, não medidas.** Uma venda no próprio pool pagaria pelo menos 1%, porque a taxa base mínima da amostra é essa; por outra rota pode sair mais barata. O preço ainda pode cair entre o saque e a venda, e isso não entra na conta.

## Regra do veredito
Vale só para a amostra completa, com 0,005 SOL por posição e venda a 1%.

| Ordem | Veredito | Condição |
|---|---|---|
| 1 | **INCONCLUSIVO** | qualquer trava de dados abaixo falhar |
| 2 | **PARAR** | retorno líquido ≤ 0 |
| 3 | **SEGUE líquido** | intervalo de 95% inteiro acima de zero |
| 4 | **INCONCLUSIVO** | retorno > 0, com intervalo que inclui zero |

Com esses custos, o retorno zera se `f_meme` chegar a cerca de **20%**. Venda a 0,5% e a 2% é só informativa; os pontos de equilíbrio são cerca de 40% e 10%.

**Nenhum recorte ou cenário reverte um PARAR.** SEGUE líquido não é PASSAR e só devolve a decisão ao fundador.

### Travas de dados
1. **Amostra mínima:** ≥ 200 carteiras e ≥ 100 moedas.
2. **Mesmos dados de ontem:** a posição precisa ser achada pelo ID, com depósito e resultado diferindo no máximo 1% do depósito. As que falharem ficam fora da conta e são relatadas. Se somarem mais de 2% do peso ou do depósito ponderado, a trava falha.
3. **Preço da memecoin plausível:** nos saques, o preço implícito é o valor em SOL ÷ a quantidade. Ele não pode passar do **topo** da faixa se também voltou SOL, nem do **fundo** se voltou só memecoin, com tolerância de 5%. Quando passar, refaço a conta com o preço reduzido a esse limite. Se o veredito mudar, a trava falha.

A checagem 3 só pega preço **alto demais**, o erro que favorece a tese. Preço baixo demais não é detectável assim.

**As 12 posições abertas ontem:** o resultado fica com o valor de ontem, e só o `meme` usa a releitura. Para elas, a trava 2 confere ID e depósito.

## Parte 1: offline, zero consultas
Usa só o `draws.jsonl` já salvo.

1. **Por tamanho de depósito:** 1–5, 5–20, 20–50, 50–200 e mais de 200 SOL. Mostra o retorno com 0,005 SOL por posição, no geral e em G2 em novembro.
2. **Top 20 de outubro:** as 20 carteiras com maior ganho estimado em SOL nas posições abertas e fechadas em outubro, **medidas só em novembro**. Mostra depósito mediano, duração, profundidade, posições por mês, SOL por mês e retorno. É descritivo: 20 carteiras não bastam para chamar o grupo de "no azul".
3. **Perda de preço:** fração das posições e dos depósitos com `pnl − taxas < 0`.
4. **Teto aproximado para `f_meme`:** onde houve perda de preço, no máximo o depósito menos a perda voltou em memecoin; onde não houve (até 0,01% do depósito), conta como zero. Taxas pagas em memecoin ficam fora desse teto.
5. **Sinal de distorção:** com depósito só em SOL, a parte de preço não deveria ser positiva.

**Parada:** se posições com ganho de preço acima de 1% do depósito somarem mais de 5% do depósito ponderado, paro e aviso antes de qualquer coleta. Fora isso, o offline não dá veredito nem muda a regra.

## Parte 2: coleta, só com novo ok
1. **Achar os pares carteira e pool.** O registro de consultas cortou os caminhos em 70 caracteres e deixou só 5 ou 6 do endereço da carteira. O script exige que cada prefixo corresponda a **uma única** carteira entre todas as sorteadas e **para se houver colisão**. Conferência de hoje: nenhuma, entre as 1.073 sorteadas.
2. **Reler as posições desses pares.** Só contam os IDs já salvos, com os pesos de ontem. Posição nova ou de outro dono não entra.
3. **Gravar por posição:** `withdraw_sol`, `withdraw_meme_sol`, `fees_sol`, `fees_meme_sol`, a quantidade de memecoin, a faixa de preço e o pool.
4. **Ler a taxa base** dos pools com posição da amostra. Vem por último: se faltar, só o diagnóstico por taxa fica incompleto. É a taxa de hoje, que pode ter mudado.

### Limites
- **Todas as 364 carteiras.** Estimativa: cerca de 14,6 mil consultas de posições e até 2,1 mil de pools. **Teto: 19 mil.**
- **Ritmo:** até 3 consultas por segundo e 4 conexões, como no Passo 2. Tempo esperado de 2 a 2,5 horas; máximo de 5.
- **Falhas passageiras:** até 3 tentativas. Se o processo cair, retoma de onde parou.
- **HTTP 401, 403 ou 429:** a coleta para e eu aviso. Nada é contornado.
- **Durante a coleta,** acompanho só contagens.
- **Dados brutos** ficam fora do Git; o resumo entra.

## Diagnósticos, sem efeito no veredito
Cada recorte mostra **retorno líquido, intervalo de 95%, `f_meme`, carteiras e posições**.

| Recorte | Divisão |
|---|---|
| Grupos do Passo 2, medidos em novembro | G1, G2 e G3, com as mesmas definições |
| Profundidade da faixa | 15% a 40% |
| Depósito | 1–5, 5–20, 20–50, 50–200 e > 200 SOL |
| Taxa base do pool | 1% a < 2%, 2% a < 5% e ≥ 5% |

- **Menos de 30 carteiras:** sai como "amostra insuficiente".
- **"No azul":** só com ≥ 30 carteiras e intervalo de 95% inteiro acima de zero.
- **São 12 recortes:** algum pode parecer bom por acaso. Um recorte no azul é hipótese para outro plano, não resultado.

## Fora deste plano
- **Cotações da Jupiter:** só existiriam para moedas que sobreviveram, e o custo pareceria menor do que foi. Se o resultado for SEGUE líquido, podem servir para mostrar que 1% é otimista, nunca para afrouxar a regra.
- **Custo real de rede,** atraso até a venda e efeito de um capital maior sobre as próprias taxas.

## Execução
1. Fundador revisa este plano.
2. Com ok para o offline: script e testes publicados antes; depois a Parte 1 e um relatório curto. **Para aqui.**
3. Com novo ok: script e testes da coleta publicados antes; depois a Parte 2, uma conferência por código separado, o relatório e o *push*.
