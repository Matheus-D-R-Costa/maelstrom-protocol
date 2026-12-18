# Maximus — Rodada 2 (síntese)

## Proveniência e limites
Registro por síntese elaborado pelo assistente em 2026-12-07 a partir da mensagem do fundador iniciada por “Convenções Metodológicas Transversais (Aplicadas a toda a Rodada 2)”, contendo respostas 6–11. **Não é transcrição literal nem arquivo original do Maximus.** A íntegra permanece no chat. As propostas abaixo são atribuídas a Maximus, sem aprovação técnica do fundador. A revisão está no [registro separado](../../plans/2026-12-07-revisoes-rodadas-2-a-4.md).

## Convenções propostas
- Evento precisa preceder a decisão na cadeia e ter sido recebido/processado até `t_dec`. Em histórico sem `t_recv`, aproximar chegada por atraso parametrizado, preservando ordem intrasslot.
- Profundidade depende do programa: reservas em produto constante, ticks em CLMM, bins em DLMM; não usar TVL ou `x*y=k` universalmente.
- Universo e limites financeiros seguem abertos.

## 6. Descoberta de carteiras
Propõe descoberta contínua `C(t)` em pools elegíveis `U(t)`, após burn-in `W_hist`. Candidata precisa de `N_min` compras em `K_min` tokens, sem filtro de lucro futuro.

Perdedoras permanecem; inativas saem apenas da elegibilidade de sinais após `W_inativa`, não do histórico; posições sem saída continuam contabilizadas. Excluir contas de pool/programa/roteador e perfis técnicos de arbitragem atômica; a identificação correta de usuário exige resolver titular/autoridade da conta de tokens, não apenas fee payer.

Features PIT: contagens, tamanho típico/dispersão, hold de operações encerradas e idade observável no recorte. Consultas de histórico recente só sob demanda para candidatas. Histórico fora do universo, labels pagos e rede inteira podem esperar.

Limites admitidos: truncamento anterior/fora do recorte, exclusão de burners sem histórico e atribuição errada via intermediários. Registrar `observação_incompleta` e universo excluído.

## 7. Três níveis de desempenho e contabilidade
1. Histórico do alvo é feature, não ganho do seguidor.
2. Seguidor usa atraso, tamanho, profundidade e custos próprios sob política congelada.
3. Retorno condicionado inclui todos os eventos que satisfaziam o padrão antes da decisão, inclusive perdedores.

Propõe custo médio em quote para par carteira/cluster+mint; FIFO seria alternativa a fixar. Separar realizado e liquidação executável não realizada. Swaps não se confundem com transferências: entradas não compradas recebem `unpriced_inflow`; vendas delas ficam fora do ROI de compras. Transferências internas preservam base de custo; saídas desconhecidas recebem `transferred_out_unknown` e opacidade, sem inventar preço ou perda integral. Posições abertas ao fim são liquidadas sinteticamente; na mensagem, sem saída é valor zero.

Métricas: retorno %/SOL, mediana/percentis, drift bps, patrimônio pós-OPEX, drawdown/exposição, falhas e sem saída, concentração de lucro e frequência.

### Exemplo ilustrativo, não resultado do produto
Produto constante com taxa de 0,25% fora da curva, `k=400.000.000`; início 200 SOL/2.000.000 X. Alvo compra 10 SOL; outro compra 10 SOL; seguidor compra 2 SOL no slot seguinte e recebe aproximadamente 16.346,83 X. Fluxo posterior leva a pool a 250 SOL/1.600.000 X; alvo vende; vendedor posterior leva a 228,5714 SOL/1.750.000 X; seguidor vende no próximo slot. Inclusão: 0,005 SOL por perna.

Maximus reporta alvo +39,80% antes de inclusão e seguidor +0,1001 SOL/+4,99%, drift de aproximadamente 16,25%. O assistente conferiu em sessão: +0,1000972485 SOL/+4,992381%, drift 16,244321%; diferença de apresentação/arredondamento. A trajetória de terceiros é assumida, não previsão.

## 8. Grafo mínimo
Nós `Wallet`, `InfraEntity`, `OpaqueSource`; arestas `DIRECT_FUNDING` (SOL/WSOL/stables com piso de dust) e `TOKEN_TRANSFER` (mint do universo sem swap). Janela `W_grafo`, profundidade candidata 1–2. Coocorrência fica como feature separada.

`InfraEntity` é barreira: não propagar vínculo entre clientes da mesma CEX/bridge/faucet/serviço. Cobertura `Cw` por valor de entradas recentes rastreadas ou classificadas, com `infra_share` separado e fontes opacas explícitas; não é probabilidade calibrada.

Score ordinal: forte para financiamento direto relevante, médio para financiador comum não-infra em um salto com penalização por grau, fraco para ancestral em dois saltos ou transferência seguida de venda; zero significa nenhum vínculo observado, não independência.

Separa rótulos supostamente comprovados, heurísticos e sintéticos. **Nesta rodada, ainda inclui coassinatura e SetAuthority como exemplos de comprovação; o assistente contesta, e a Parte 0 da Rodada 3 os reclassifica.** Teste econômico: mesma seleção/acumulação com e sem grafo.

## 9. AFLC — Acumulação Fracionada Líquida com Continuidade
- `F_quote = SOL gasto em compras − SOL recebido em vendas` na janela `W_acum`.
- `I_liq = F_quote / D_exec` dentro de impacto de referência; direções e unidades precisam de especificação.
- Sem grafo: carteira individual; com grafo: consolidação de vínculos e desconto por cobertura.
- Só swaps contam como compra; transferência externa não cria acumulação, saída torna posição incerta.
- Exige lotes separados ou grupos sem vínculo, fluxo positivo, retenção e limite de queda de profundidade. Histórico insuficiente não recebe score neutro.
- **Fórmula original defeituosa:** `R_ret = tokens atuais / tokens comprados na janela`. Foi contestada por incluir estoque antigo e depois reformulada.
- Nasce quando o último evento recebido satisfaz condições e simulação; expira por TTL, faixa de drift, venda, profundidade ou condição técnica.

Exemplo de fluxo: carteira elegível compra 4,5 SOL e depois 5 SOL; com limiar ilustrativo de 8 SOL/2 lotes, forma sinal. Transferência recebida por outra carteira é ignorada. Compra de terceiros ou queda de LP pode invalidar. **A tabela ainda sugere cancelamento/reversão automática da ordem enviada; o assistente contesta e a Rodada 3 separa sinal de transação.**

Parâmetros livres: janelas, lotes/intervalos, fluxo/intensidade, vínculo/cobertura, retenção/distribuição, profundidade, TTL e drift/slippage.

## 10. Incompatibilidade e farming
Features prévias: hold histórico, vendas após fluxo secundário, simetria/tamanho de entrada/saída, pools rasas e contra-fluxo ligado. Eventos posteriores servem apenas à avaliação daquele sinal. Intenção não é conhecida; scalpers/MMs podem ser incompatíveis sem manipulação.

Propõe rótulo operacional de reversão rápida em janela anterior, score contínuo na maioria dos casos e blacklist para casos ditos estruturais. Filtro inicial: hold mediano em M operações ou frequência de quick-dump, todos thresholds livres.

Sugere simular aceitos/rejeitados separadamente. **Afirma que rejeitados com retorno positivo refutam o filtro; o assistente contesta e a Rodada 3 corrige para comparação de portfólios sob o mesmo capital e restrições.**

## 11. Escada de comparação e experimentos
| Braço | Componentes |
|---|---|
| B0 | Preço, volume, profundidade e idade |
| B1 | Compra simples por carteira selecionada PIT |
| B1b | Carteira + AFLC, sem grafo |
| Candidato | B1b + grafo/cluster/cobertura/contra-fluxo |

Condições comuns: período/universo, caixa inicial, sizing, execução/saída, limites de exposição, fila de capital e custos, acrescidos do OPEX incremental real. Comparações isolam efeito de cada degrau **no simulador e sob suas hipóteses**, não comprovam causalidade econômica universal.

Separar delta do grafo de retorno absoluto pós-OPEX, capacidade, frequência e risco. Propõe IC por diferenças diárias pareadas, moving block bootstrap e checagem por token/cluster; poucas variantes/holdout. Reconhece limite de caudas/regimes e reação live desconhecida.

Experimentos: M0 dados/simulador; M1 grafo/rótulos; M2 braços; M3 capacidade/latência/saídas; M4 forward shadow. No fechamento, recomenda testar B0/B1/B1b antes de construir grafo, embora a tabela liste M1 como dependência de M2 completo. A distinção entre M2 parcial/completo precisa ficar explícita.

## Fechamento e decisões abertas
Sinal candidato: elegibilidade, AFLC, camada opcional de grafo e simulação. Dados mínimos delimitados às pools e candidatas, mortos incluídos. Admite custo maior de CLMM/DLMM, ausência de timestamps reais históricos e labels de infraestrutura incompletos; sugere considerar produto constante primeiro.

Sem evidência de execução: lucratividade, ganho incremental do grafo, cobertura, formatos drift/crowding e taxa de falhas são hipóteses. Universo/programas, MESE/moeda/OPEX/dados, banca/grade de q, família de saída, risco e número de revisões seguem decisões do fundador.
