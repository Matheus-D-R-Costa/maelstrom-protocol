# Fase 0 — Viabilidade de Dados do PumpSwap

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [x]`) syntax for tracking.

**Goal:** Descobrir, sem capital e com custo de caixa próximo de zero, se uma rota gratuita consegue observar e reconstruir transações do PumpSwap com lacunas detectáveis e recuperáveis, antes de construir o Maelstrom ou contratar infraestrutura.

**Architecture:** Uma sonda descartável e somente leitura combina `logsSubscribe` para observar assinaturas com `getTransaction` para metadados. Uma segunda fonte de blocos mede lacunas em slots amostrados. O resultado é um relatório de cobertura e capacidade; nenhum sinal, ordem ou contrato é implementado.

**Tech Stack:** Python 3.12, biblioteca padrão, `websockets`, `requests`, JSON-RPC público Solana, unittest.

**Spec:** [Produto e escopo](../wiki/produto-maelstrom.md) · [D-003/D-004](../DECISIONS.md) · [Ingestão de dados](../wiki/ingestao-dados-solana.md) · [Infraestrutura](../wiki/infraestrutura-custos.md).

## Global Constraints

- Somente leitura: nenhuma chave privada, assinatura, transação ou ordem.
- Nenhum gasto, contrato ou instância OCI é criado por esta execução.
- Não presumir cobertura: gaps devem ser medidos e recuperáveis.
- PumpSwap inicial: `pAMMBay6oceH9fJKBRHGP5D4bD4sWpmSwMn52FMfXEA`.
- `maxSupportedTransactionVersion` de leitura: `1`.
- Dados brutos e resultados desta sonda são evidência técnica, não rentabilidade.
- Se a rota falhar, não iniciar coleta longa nem pedir Rodada 6 como substituto.

## Review Focus

- Assinatura recebida mas `getTransaction` indisponível: registrar como lacuna, nunca como sucesso vazio.
- Evento de bloco com versão acima da suportada: tratar erro, não como bloco sem transações.
- PumpSwap em CPI: encontrar programa no nível de topo e nas inner instructions.
- Contas de ALT: incluir `loadedAddresses` na indexação de instruções.
- Reconexão/rate limit: medir e reportar; não preencher silenciosamente.

## Task 1: Registrar decisões e plano

**Files:**
- Modify: `maelstrom-docs/DECISIONS.md`
- Modify: `maelstrom-docs/log.md`
- Modify: `maelstrom-docs/wiki/estrategia-acumulacao.md`
- Modify: `maelstrom-docs/wiki/ingestao-dados-solana.md`
- Modify: `maelstrom-docs/wiki/infraestrutura-custos.md`
- Modify: `maelstrom-docs/wiki/gestao-risco.md`
- Modify: `maelstrom-docs/index.md`
- Create: `maelstrom-docs/plans/2026-12-08-fase-0-pumpswap.md`

**Interfaces:** IDs `D-003` e `D-004`; caminho da sonda `tools/p0_pumpswap/probe.py`; relatório `maelstrom-docs/raw/processed/2026-12-08-p0-pumpswap-resultado.md`.

- [x] Registrar D-003/D-004 com citação do fundador e limites explícitos.
- [x] Reconciliar as páginas afetadas, índice e log.
- [x] Executar `python3 maelstrom-docs/scripts/wiki-lint.py --strict`; esperar zero problemas.

## Task 2: Implementar a sonda mínima

**Files:**
- Create: `tools/p0_pumpswap/probe.py`
- Create: `tools/p0_pumpswap/test_probe.py`
- Create: `tools/p0_pumpswap/README.md`

**Interfaces:**
- `decode_account_keys(tx: dict) -> list[str]` concatena chaves estáticas e `meta.loadedAddresses` na ordem de índice.
- `find_program_signatures(block: dict, program_id: str) -> set[str]` detecta topo/inner instructions.
- `summarize_transaction(tx: dict, program_id: str) -> dict` produz campos de cobertura.
- CLI: `python3 -m tools.p0_pumpswap.probe --duration 60 --enrich-sample 20 --out <path>`.

- [x] Escrever testes para ALT, inner instruction, v1 e bloco vazio/erro.
- [x] Rodar testes e observar falhas iniciais.
- [x] Implementar o menor probe que passe e emita JSON/JSONL.
- [x] Executar `python3 -m unittest tools.p0_pumpswap.test_probe -v`; esperar sucesso.

## Task 3: Executar a sonda P0

**Files:**
- Create: `maelstrom-docs/raw/processed/2026-12-08-p0-pumpswap-resultado.md`
- Create: `maelstrom-docs/raw/processed/p0-pumpswap-<timestamp>.json`

**Interfaces:** O JSON contém duração, slot inicial/final, contagem de notificações, assinaturas únicas, taxa por segundo, amostra enriquecida, erros de RPC, gaps e limites medidos.

- [x] Rodar a sonda por janela curta e limitada; sem retries infinitos.
- [x] Amostrar transações e pelo menos um bloco independente para conferir assinaturas.
- [x] Medir bytes, taxa e pressão de RPC; estimar armazenamento e cobertura.
- [x] Repetir somente se a primeira janela for inválida por falha de rede, não para caçar resultado.

## Task 4: Avaliar o gate e registrar

**Files:**
- Modify: `maelstrom-docs/raw/processed/2026-12-08-p0-pumpswap-resultado.md`
- Modify: `maelstrom-docs/log.md`
- Modify: `maelstrom-docs/DECISIONS.md` (somente se houver decisão explícita do fundador)

- [x] Classificar: viável para coletor mínimo, viável com lacunas recuperáveis, ou inviável na rota gratuita.
- [x] Registrar taxas, erros, limites e ressalvas de OCI Always Free.
- [x] Não criar coletor longo, bot ou contrato.
- [x] Apresentar o próximo gate ao fundador; Rodada 6 não substitui evidência.

## Stop Conditions

- Requer chave, pagamento ou cadastro que o fundador não forneceu.
- Endpoint não oferece assinatura do programa e a sonda não consegue nem medir a lacuna.
- A coleta exigiria tráfego/armazenamento fora do orçamento ou da OCI sem autorização.
- A sonda exigiria transação assinada ou capital.

## Execução em 2026-12-08

- Documentação: D-003/D-004 seladas, wiki reconciliada, lint estrito com 23 páginas sem problemas e testes existentes aprovados.
- Código: `tools/p0_pumpswap/probe.py`, testes e README criados. 20 testes unitários passaram.
- Sonda de fumaça: identificou que `mentions` mistura referências ao programa com invocações; parser e cobertura corrigidos antes da janela final.
- Sonda final: 60 s, 42.450 menções, 18.601 invocações Pump, cobertura exata em 5 slots internos (371/371), Buy/Sell decodificado em 99,33% dos sucessos, 193 inversões de ordem intrasslot, `blockSubscribe` indisponível e `getTransaction` público com 10 sucessos/10 HTTP 429.
- Gate proposto: **rota pública não aprovada para coletor completo contínuo**; útil apenas para amostra curta de eventos, sem ordem intrasslot exata. Provedores gratuitos com conta/chave não testados. Nenhum coletor longo, capital, despesa ou OCI foi criado.
- Evidência: [relatório](../raw/processed/2026-12-08-p0-pumpswap-resultado.md), JSON de resumo e bruto compactado.

## Subetapa P0-A — Amostra limitada (executada)

Autorizada pelo fundador como Opção A. Resultado:

- 60 s concluídos, sem capital e sem OCI;
- amostra limpa final: 12.248 eventos em 3,69 MB gzip; Buy/Sell/CreatePool/Withdraw decodificados e auxiliares preservados brutos;
- 247/247 assinaturas em cinco slots; 0 faltantes e 0 extras;
- 106 inversões de ordem; a limitação intrasslot segue aberta;
- tentativa de 180 s interrompida pelo endpoint em 39,21 s, evidenciando instabilidade sem SLA;
- A2 executado offline: 11.937 Buy/Sell + 2 CreatePool + 1 Withdraw, 450 pools, 5.967 carteiras, 11.299 transições e 2 divergências (0,0177%);
- validação contra vaults reais: 3/3 Buy/Sell e 1/1 Withdraw exatos;
- Deposit real e eventos auxiliares continuam pendentes;
- harness B0/B1/B1b executado offline: B1b médio +0,122% sem custos, mas top 5% concentram 108% do total; com 100 bps ilustrativos, B1b −1,878%. Não é evidência;
- campanha de 3 janelas executada; B1b mediana positiva apenas sem custos e negativa com 100 bps; W3 dominada por outlier;
- próximo gate: ampliar cobertura temporal/regimes sem ajustar o harness nos dados de avaliação.

Artefatos: [relatório](../raw/processed/2026-12-08-p0a-pumpswap-resultado.md), [eventos](../raw/processed/2026-12-08-p0a-pumpswap-events.jsonl.gz) e [resultado](../raw/processed/2026-12-08-p0a-pumpswap-resultado.json).
