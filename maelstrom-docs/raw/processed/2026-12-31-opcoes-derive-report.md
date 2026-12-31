# Vender volatilidade na Derive: resultado da porta (D-058)

**Data:** 2026-12-31. **Plano:** [regra publicada antes da coleta](../../plans/2026-12-31-opcoes-derive-porta.md). Só BTC. **Nenhum retorno foi calculado.**

## Veredito: INCONCLUSIVO, sem nenhum PARAR

| Item | Resultado | Por quê |
|---|---|---|
| 1. O tamanho é estável? | **INCONCLUSIVO** | mediana estimada de US$ 24,0 milhões por mês, acima do corte de 20; o lado baixo da faixa fica em cerca de 15 |
| 2. Dá para vender? | **SEGUE** | cerca de US$ 5,05 milhões nas 3 fotos, contra o mínimo de 0,5 |
| 3. O preço é justo? | **INCONCLUSIVO** | só 6 comparações, e a regra pede 8. O que se viu foi bom |
| 4. A chave pode ficar sem saque? | **SEGUE, com condição** | a chave pode só negociar; o dono da conta precisa ser um contrato nosso |

**Os dois INCONCLUSIVOS vêm da medição, não de sinal ruim.**

## Item 1: prêmios de BTC por mês
Em milhões de dólares. Li 90 das 154 páginas do histórico e estimei o resto.

| Mês | Estimativa | Faixa de 95% | Negociado por cotação privada |
|---|---:|---:|---:|
| Junho | 15,4 | 9,2 a 21,6 | 73% |
| Julho | 9,8 | 7,8 a 11,8 | 71% |
| Agosto | 30,8 | 12,3 a 58,2 | 86% |
| Setembro | 22,8 | 17,5 a 28,5 | 71% |
| Outubro | 25,1 | 17,9 a 33,5 | 66% |
| Novembro | 80,8 | 41,9 a 141,7 | 70% |

- **Na amostra, 73% do prêmio não passa pelo livro aberto.** É cotação privada (RFQ). Nosso US$ 1 milhão por mês seria uns 4% do total mediano, mas perto de 15% do que passa pelo livro. O Vault provavelmente precisaria responder a cotações.
- **Novembro distorce qualquer média.** A mediana é a medida certa.

## Item 2: o que o livro compra
Até 2 pontos de vol abaixo da referência da Derive, em opções de 29/01:

| Foto | Total | Maior opção sozinha |
|---|---:|---:|
| 9h35 | US$ 5,05 milhões | US$ 1,05 milhão |
| 10h05 | US$ 5,05 milhões | US$ 1,05 milhão |
| 10h35 | US$ 5,06 milhões | US$ 1,05 milhão |

- **O total é otimista.** Os lotes se repetem (5; 5,5; 8 BTC): parecem 3 ou 4 formadores cotando tudo ao mesmo tempo. Se um for atingido, pode sair das outras.
- **Mesmo contando uma opção só, passa:** ela compra o dobro do mínimo diário, na véspera de Ano-Novo.
- **A venda de 54.000 ficou sem comprador** dentro dos 2 pontos, nas três fotos.

## Item 3: Derive contra Deribit, no dinheiro
Pontos de vol a menos na Derive. Negativo quer dizer que a Derive paga **mais**.

| Foto | Compra (call) | Venda (put) |
|---|---:|---:|
| 1 | −0,17 | +0,17 |
| 2 | −0,06 | +0,24 |
| 3 | −0,30 | +0,16 |

A mediana é +0,05 ponto, bem abaixo do corte de 1. **É informativo, porque faltaram comparações.**

**Erro meu:** o script escolheu o vencimento de 22/01, já listado mas fechado para negociação até 01/01. Sobrou um vencimento só, e a amostra mínima ficou inalcançável. A regra não foi mudada depois da primeira foto.

## Item 4 e regras dos vaults
- **Chave:** [pode receber só o poder de negociar](https://docs.derive.xyz/authentication/access-scopes.md).
- **Dono:** tem todos os poderes sobre as subcontas dele. Não achei nada que diga se ele pode ou não sacar do vault. Um contrato como dono resolveria, e isso ainda teria de ser provado na rede de testes.
- **Parte da Derive:** **10% das taxas do gestor**, igual nos 11 vaults. Com taxa de 20% sobre o lucro, ficaríamos com 18%. Para US$ 20 mil por mês, o motor precisa render US$ 111 mil.
- **Resgate:** o prazo mínimo após o depósito vai de 1 hora a 7 dias, conforme o vault; o máximo permitido é 7 dias. O gestor tem até **14 dias** para pagar, ou o vault pode ser congelado e retirado da lista.
- **Sem prazo para posições abertas:** o gestor pode ter de desmontar opções para pagar resgates.

## O maior alerta: captação
Os 11 vaults da Derive somam **US$ 0,94 milhão**. O maior tem US$ 310 mil; o Re7 BTC Options Overlay, o mais parecido com a nossa ideia, tem US$ 8,6 mil. **Nossa meta de US$ 10 milhões seria mais de 10 vezes tudo o que existe ali.** Boa parte é recente, então isso mede a largada, não o teto.

## Conferência
- **122 consultas** de 150, sem bloqueio.
- **Conta refeita por outro código** a partir dos dados brutos: prêmios, valor vendável e diferenças de preço bateram.
- **Dados:** [`report.json`](2026-12-31-opcoes-derive/report.json), [`size.json`](2026-12-31-opcoes-derive/size.json) e as três fotos na mesma pasta.
- D-050, v5b, v6 e gravador intocados.

## Para fechar a porta
1. **Item 1:** ler as 64 páginas que faltam. Sem amostra, não há faixa: a mediana decide.
2. **Item 3:** repetir em dia útil. Até meados de janeiro deve haver só um vencimento na faixa, então a repetição precisa comparar os 3 preços de exercício por foto, não só o do dinheiro. **É mudança de regra e exige aprovação antes.**

São cerca de 104 consultas; restam 28 das aprovadas. **Aprovado pelo fundador em 31/12:** veja a [emenda](../../plans/2026-12-31-opcoes-derive-porta.md).
