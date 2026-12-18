# Ajustes de gaps, custos e perda potencial — 2026-12-09

## Escopo e autorização

Após o pedido do fundador para realizar os ajustes agora, foram corrigidos os componentes técnicos e preparado um cenário candidato de risco. D-001 a D-005 permanecem seladas. Não houve transação, assinatura, gasto ou implantação de proteção on-chain.

## Coletor v2

O cálculo anterior subtraía o tempo de uma tentativa do orçamento restante da janela. Uma conexão encerrada cedo podia parecer um gap enorme mesmo quando a reconexão era rápida; setup e fechamento também não eram separados corretamente.

Agora o coletor calcula o complemento dos intervalos com assinatura reconhecida pelo servidor, em relógio monotônico, dentro da janela prevista:

- gap inicial até o reconhecimento da assinatura;
- intervalos entre desconexão e novo reconhecimento;
- tempo final não coletado, inclusive após esgotar tentativas.

Silêncio de entrega é medido separadamente. O início UTC usa relógio de parede; não converte relógio monotônico em data. Reconexões usam backoff assíncrono limitado a 30 s e dez tentativas por janela. Há testes com relógio/observador simulados; 25 s observados, reconexão e continuação não são confundidos com os 75 s restantes do orçamento.

O gate recusa telemetria legada, campos ausentes/NaN, gaps acima dos limites, silêncio maior que 15 s e arquivo vazio/truncado/com erro. Passar o gate demonstra disponibilidade local aceitável, **não cobertura completa da blockchain**; `coverage_verified=false` permanece explícito.

### Verificação ao vivo limitada

Uma assinatura WebSocket de 30 s, sem RPC HTTP ou enriquecimento:

- 5.064 registros, arquivo íntegro e não truncado;
- 0,684 s sem assinatura inicial reconhecida (2,28% da janela);
- maior silêncio de entrega 0,408 s;
- gate local aprovado.

Artefatos: [resultado](2026-12-09-collector-v2/smoke-result.json) e [eventos](2026-12-09-collector-v2/smoke-events.jsonl.gz). É smoke técnico, não validação financeira ou campanha independente.

### Aplicação à campanha existente

O processo residente do scheduler foi mantido e o calendário não foi alterado. Cada janela futura inicia um novo subprocesso, que carrega o coletor v2 e grava hashes reais dos fontes. O próprio filho aplica o gate corrigido e retorna erro se a coleta falhar; o scheduler original contará essa falha para sua regra de parada.

O manifesto e o pré-registro originais não foram sobrescritos. A W01 e a janela técnica anteriores permanecem v1 e não recebem retroativamente uma validação v2. A [emenda de coleta](2026-12-09-accumulation-campaign/collection-amendment-v2.json) registra o início previsto na W02; é preciso conferir a versão/hash efetivamente gravados em cada resultado antes de agregá-los.

## Custos: fatos locais versus hipóteses

Foi implementado `tools/p0_pumpswap/cost_audit.py`, somente offline, para auditar as amostras `meta.fee` já existentes da P0. Não houve novas consultas de transações/blocos.

| Grupo | Transações | Mediana | Mínimo | Máximo |
|---|---:|---:|---:|---:|
| Sucesso on-chain | 6 | 12.024 lamports | 5.000 | 35.000 |
| Falha on-chain | 4 | 5.923 lamports | 5.000 | 15.000 |

Outras dez consultas não tinham valor utilizável. Elas não foram contadas como custo zero. Assinaturas duplicadas são deduplicadas; amostras conflitantes ou valores inválidos são rejeitados.

**Correção da narrativa anterior:** R$0,90–1,80 ou 0,001–0,002 SOL por ciclo eram hipóteses citadas, não custos medidos do Maelstrom. A mediana local de sucesso é **0,000012024 SOL por transação**, bastante diferente daquelas hipóteses. Isso não mede round trip nem garante inclusão competitiva: há múltiplos swaps/instruções por transação, não há pares reconciliados e tips/rent não são cobertos por `meta.fee`.

Portanto, ainda não é possível declarar R$10/trade universalmente inviável por custo fixo, nem declarar R$100 viável como banca operacional. A banca mínima R$500 de D-005 é política aprovada, não piso econômico comprovado. Nenhum valor selado foi alterado.

Fonte auditada: [relatório de taxas locais](2026-12-09-collector-v2/local-fee-audit.json). As taxas DEX do modelo permanecem separadas da rede.

## Custos explícitos no replay

O cenário agora separa rede, tips, custos agregados de tentativas falhas e setup/rent em risco. Os dois últimos são cobrados na entrada; rede/tip são divididos entre entrada e saída. Sem evidência de restituição de rent, ela não é devolvida no cenário. Componentes omitidos são hipóteses zero, **não confirmação de custo inexistente**. Retries sem compra preenchida ainda exigirão um log real de intenções/tentativas, ausente nesta coleta de mercado.

## Cenário candidato: reserva prospectiva de perda

`--enforce-loss-budget` acrescenta uma regra antes de aceitar nova posição:

`perda líquida se todo o aberto virar zero + nova posição + custos pendentes <= R$100`.

Isso não muda D-005 automaticamente. É comparação offline, sujeita aos custos declarados e a perda de até 100% de cada notional. Em testes, três perdas simultâneas de R$50 causam R$150 no replay legado; o candidato aceita no máximo duas sem custo, ou uma com R$2 de custo por ciclo, mantendo a perda modelada dentro de R$100. Ainda há risco operacional, de custódia e custos imprevistos em produção.

Exemplos exploratórios, com **R$900/SOL e R$1,80/ciclo hipotéticos** e tratamento conservador de dados censurados:

- [Replay de referência](2026-12-09-collector-v2/risk-costed-baseline.json).
- [Candidato com reserva de perda](2026-12-09-collector-v2/risk-costed-candidate.json).

Não houve Monte Carlo econômico com uma única janela, nem seleção de parâmetros pelo lucro desses exemplos.

## O que ainda depende de dados e decisão

1. Validar cobertura e longas reconexões nas próximas janelas, sem transformar sucesso do smoke em cobertura provada.
2. Medir rede/tips/setup e falhas de ordens do bot em shadow/smoke futuro; a amostra de mercado não é execução nossa.
3. Validar creator fee, fórmulas exatas e profundidade executável.
4. Aprovar ou rejeitar a reserva prospectiva antes de alterar a política selada.
5. Só avaliar resultado econômico após auditoria dos dados e agregação das janelas apropriadas.

## Fonte

Verificação: 86 testes de código e 10 testes documentais passaram; wiki-lint estrito com 25 páginas sem avisos. O gzip do smoke passou na verificação de integridade. Conferidos hashes do coletor/gate, emenda e pré-registro. O scheduler original permanecia ativo com W01 concluída e as próximas janelas pendentes; não foi reiniciado.

[D-005](../../DECISIONS.md) · [Política de risco](../../plans/2026-12-09-risk-policy.md) · [Cenários](../../plans/2026-12-09-portfolio-scenarios.md) · [Corrigenda anterior](2026-12-09-corrigenda-analise-acumulacao.md).
