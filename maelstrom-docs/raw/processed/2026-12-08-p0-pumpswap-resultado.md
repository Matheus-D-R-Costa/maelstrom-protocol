# P0 — Resultado da Sonda PumpSwap (2026-12-08)

## Proveniência

Relatório técnico produzido pelo assistente a partir da execução local, somente leitura, de `tools/p0_pumpswap/probe.py`. Nenhuma transação foi assinada ou enviada; nenhum capital, chave privada, OCI ou transação foi usado. Não é recomendação de investimento e não demonstra rentabilidade.

- Sondas brutas: [2026-12-08-p0-pumpswap-raw.json.gz](2026-12-08-p0-pumpswap-raw.json.gz)
- Resumo estruturado: [2026-12-08-p0-pumpswap-resultado.json](2026-12-08-p0-pumpswap-resultado.json)
- Código/testes: `tools/p0_pumpswap/` — 20 testes unitários aprovados.
- Programa: `pAMMBay6oceH9fJKBRHGP5D4bD4sWpmSwMn52FMfXEA`.
- Endpoints: `https://api.mainnet-beta.solana.com` e `wss://api.mainnet-beta.solana.com`.
- RPC: `solana-core 4.5.0-rc.1`.

## Comando final

```bash
python3 -B -m tools.p0_pumpswap.probe \
  --duration 60 --enrich-sample 20 --block-samples 5 \
  --rpc-rps 3 --finality-wait 35 \
  --out /tmp/opencode/p0-pumpswap/final3.json
```

## Observação de logs

| Métrica | Valor medido |
|---|---:|
| Janela de observação | 59,924 s |
| Notificações `logsSubscribe` | 42.450 |
| Assinaturas únicas mencionadas | 42.450 |
| Invocações PumpSwap reais | 18.601 |
| Menções sem invocação Pump | 23.849 |
| Invocações Pump com erro | 6.898 (37,08%) |
| Taxa de eventos Pump | 310,410/s (≈26,8 milhões/dia, extrapolação linear) |
| Bytes de notificação | 91.603.374 |
| Taxa de notificação | 1,53 MB/s (≈132,1 GB/dia) |
| Bytes de logs Pump | 67.382.963 |
| Taxa de logs Pump | 1,12 MB/s (≈97,2 GB/dia) |
| Slots observados | 479.069.901 a 479.070.169 |
| Erros de conexão | 0 |

Mais uma vez, `mentions` não significa invocação: 23.849 notificações apenas referenciavam o programa. O filtro pelos logs é obrigatório.

## Dados de swap contidos nos logs

O PumpSwap emite `Program data:` com eventos serializados. A sonda decodificou Buy e Sell:

| Métrica | Valor medido |
|---|---:|
| Transações Pump com Buy/Sell decodificado | 11.928 |
| Eventos Buy | 6.552 |
| Eventos Sell | 6.540 |
| Transações Pump sem Buy/Sell decodificado | 6.673 |
| Linhas `Program data` não reconhecidas | 1.361 |
| Pools distintas nos eventos | 424 |
| Usuários distintos nos eventos | 7.122 |
| Soma base (unidades cruas) | 3.483.635.964.494.497 |
| Soma quote (unidades cruas) | 276.059.329.214.355.537 |
| JSON dos eventos | 10.336.516 B |
| JSON mínimo com assinatura/slot | 11.904.992 B |
| JSON mínimo por dia | ≈17,2 GB/dia |
| JSON somente evento por dia | ≈14,9 GB/dia |

### Cobertura entre transações bem-sucedidas

| Classe | Quantidade |
|---|---:|
| Invocações Pump bem-sucedidas | 11.703 |
| Sucesso com Buy/Sell decodificado | 11.624 (99,33%) |
| Sucesso sem Buy/Sell decodificado | 79 |
| Invocações Pump com erro | 6.898 |
| Erro com algum evento decodificado | 304 |
| Erro sem evento decodificado | 6.594 |

Portanto, **para swaps bem-sucedidos, os logs forneceram eventos em 99,33% das invocações Pump na janela**. As 79 exceções precisam ser investigadas antes de assumir cobertura universal; podem incluir outros eventos, formato novo ou limites de log.

Três eventos amostrados foram conferidos contra `getTransaction`: `pool` e `user` decodificados apareceram entre as contas da transação correspondente. O layout de Buy/Sell usado foi o documentado por implementações independentes e validado por plausibilidade de campos; não é um parser oficial publicado no IDL resumido.

Campos disponíveis incluem timestamp do evento, valores de base e quote, reservas das pools, taxas LP/protocolo, pubkey da pool, pubkey do usuário e contas de token. A documentação do PumpSwap afirma que o stream de eventos permite reconstruir reservas efetivas; isso ainda precisa ser implementado e validado como adaptador completo.

## Ordem intrasslot

A cobertura de assinaturas por slot foi exata, mas a **ordem de chegada no WebSocket não foi a ordem canônica das transações**:

| Slot | Canônicas | Observadas | Faltando | Extras | Inversões de ordem |
|---|---:|---:|---:|---:|---:|
| 479.069.902 | 39 | 39 | 0 | 0 | 13 |
| 479.069.968 | 101 | 101 | 0 | 0 | 45 |
| 479.070.035 | 86 | 86 | 0 | 0 | 81 |
| 479.070.102 | 62 | 62 | 0 | 0 | 21 |
| 479.070.168 | 83 | 83 | 0 | 0 | 33 |
| **Total** | **371** | **371** | **0** | **0** | **193** |

`logsSubscribe` informa slot, assinatura, erro e logs; não fornece `tx_index`. Usar a ordem de chegada como ordem de execução produziria sequência incorreta. Isso limita reconstruções PIT que dependem da ordem exata de eventos dentro do mesmo slot. Um adaptador baseado em logs pode operar em granularidade de slot, mas não deve fingir ordem intrasslot comprovada.

## Enriquecimento HTTP

Amostra uniforme de 20 assinaturas Pump:

- **10 sucessos**, incluindo transações legacy, v0 e v1;
- **10 falhas**, todas `HTTP 429 — Too many requests for a specific RPC call`;
- nenhuma resposta nula entre os sucessos nesta execução.

O endpoint público não sustentou 20 `getTransaction` espaçados a 3 req/s. O padrão observado nas execuções foi sucesso nas primeiras ~10 consultas e recusa posterior. Não é o limite de todos os provedores, mas impede depender dele para enriquecer milhões de eventos por dia.

## `blockSubscribe`

`-32601 — Method not found` no endpoint público. O método é instável e pode exigir configuração do validador; não é base confiável.

## Limites econômicos e operacionais

Cálculos lineares a partir da janela, não garantias:

- Helius free anuncia 1M créditos/mês e 2 créditos por 0,1 MB de stream. Na taxa bruta medida, 1M créditos cobririam cerca de **9,1 horas/mês**.
- Um mês contínuo de stream bruto exigiria ≈**79,2 milhões de créditos** na taxa medida. O plano Business de US$ 499/mês anuncia 100M créditos, mas não está contratado e filtros podem alterar o consumo.
- O stream bruto foi ≈132 GB/dia; os logs Pump ≈97 GB/dia. A OCI Always Free tem 200 GB de block storage. Mesmo armazenando somente JSON de eventos, ≈17,2 GB/dia consumiriam os 200 GB em ~11,6 dias sem compressão, índices, backup ou outros dados. Compressão pode reduzir, mas não foi medida.
- O horário de recebimento foi medido localmente; a OCI Always Free pode recuperar instância ociosa e não oferece SLA de produção.
- A janela de 60 s não mede estabilidade, reconexões nem variação entre regimes.

## Interpretação do gate

| Dimensão | Resultado |
|---|---|
| Observar assinaturas Pump | **Passou** na janela de 60 s; `mentions` exige filtro por log |
| Cobertura de assinaturas por slot | **Passou** em 5 slots internos, 371/371 |
| Dados de swap por log | **Parcial/forte**: 99,33% dos sucessos com Buy/Sell, campos úteis presentes |
| Ordem exata intrasslot | **Falhou**: WebSocket não entrega `tx_index`; ordem variou |
| Enriquecimento por `getTransaction` gratuito | **Falhou**: HTTP 429 após ~10 consultas |
| `blockSubscribe` | **Indisponível** no endpoint testado |
| Coleta contínua 21–30 dias | **Não demonstrada / inviável na rota gratuita metrificada** por quota, armazenamento e SLA |

**Status:** a rota pública gratuita serve para uma **amostra de eventos de swaps**, mas não foi aprovada como coletor completo contínuo. A cobertura de eventos e a utilidade do payload tornam um dataset limitado tecnicamente interessante; a ordem intrasslot e a operação 24/7 continuam lacunas. Provedores gratuitos com cadastro/chave não foram testados.

## O que não foi validado

- Adaptador completo de estado PumpSwap, `virtual_quote_reserves`, LP, fee tiers e eventos diferentes de Buy/Sell.
- Reconstrução de reservas por evento contra blocos (parcial; só três pubkeys conferidas e campos decodificados).
- Todos os 79 sucessos sem Buy/Sell; formato de logs truncados ou outros eventos.
- Ordem intrasslot por outra fonte, reconciliação de forks, reconexão e 24/7.
- Cotações/preços de provedores pagos e filtros server-side.
- Estratégia, AFLC, retorno líquido ou viabilidade financeira.
- OCI Always Free: nenhuma instância provisionada.

## Próximos caminhos possíveis

1. **Amostra limitada sem gasto:** usar logs públicos em janelas curtas, armazenar eventos decodificados e validar o adaptador; aceitar explicitamente a ausência de ordem intrasslot exata e não avançar para shadow.
2. **Conta gratuita com chave:** testar provedor e limites reais; a quota de stream continua sendo o gargalo.
3. **Pago:** obter cotação, verificar filtros server-side e capacidade de `tx_index`; só com decisão explícita do fundador.
4. **Encerrar coleta contínua:** manter o projeto como pesquisa limitada e não operar.

Nenhuma escolha acima foi aprovada. Nenhuma decisão nova foi selada neste relatório.
