# Gestor automático de alocação na Aero: Etapas 0 a 2 (D-049)

**Status:** **aprovado pelo fundador** (2026-12-30), nos cinco pontos e com até 300 consultas, até o fim do piloto. Script e testes publicados antes de qualquer consulta de mercado. Executado: [Etapas 0, 1 e piloto](../raw/processed/2026-12-30-aero-gestor-report.md) e [Etapa 2, INCONCLUSIVO](../raw/processed/2026-12-30-aero-gestor-etapa2-report.md). v5b, v6 e gravador intocados.

**Pergunta:** dá para gerir a alocação de donos de sAERO, sem custódia, rendendo o bastante acima do gestor oficial para pagar uma taxa de 10%?

**Meta:** US$ 20 mil por mês com 10% de taxa exigem gerir **US$ 200 mil por mês em renda**, cerca de US$ 46 mil por semana.

## O que mudou desde a conversa
A ideia nasceu para a votação semanal da Aerodrome. **Esse modelo acabou em 21/10/2026.**

| Antes (Aerodrome) | Agora (Aero) |
|---|---|
| Voto semanal, com prazo | alocação contínua; cada posição muda a cada 47 horas |
| Renda paga por semana | renda corre em tempo real para quem está alocado |
| veAERO | sAERO, também um NFT, transferível |
| Relay | **Autopilot**, sucessor oficial do Relay |

Fontes: [guia de migração](https://aero.xyz/aero-upgrade/), [documentação do Autopilot](https://app.aero.xyz/docs/features/autopilot/) e [contratos públicos](https://github.com/dromos-labs/metadex-public) (versão `2ce1816`, de 04/11).

**Consequência:** o histórico de voto semanal não serve para testar o sistema atual. Há cerca de oito semanas úteis, desde o lançamento do Autopilot, por volta de 01/11.

## Etapa 0: contrato e concorrência
### Dá para operar sem poder de saque?
| Caminho | O que o código mostra | Situação |
|---|---|---|
| **1. Criar uma opção no Autopilot oficial** | exige o papel `RELAY_DEPLOYER_ROLE`, dado pela equipe | **fora:** depende de permissão |
| **2. Ser operador da posição** | o dono nomeia um operador por rede, que aloca e coleta, mas **não transfere o NFT** | limpo, com duas ressalvas |
| **3. Escrow imutável** | o NFT é transferível, e quem o detém pode alocar e coletar | **viável pelo código lido** |

**Ressalvas do operador:**
- Ele pode mandar a **renda** para qualquer endereço. Teria de ser um contrato imutável que só paga o dono.
- A alocação por operador depende de uma chave da governança (`localVotingEnabled`), **desligada por padrão**. O estado atual não foi lido.

**Escrow, como o fundador sugeriu:** não é motivo de PARAR. Só o dono original saca o NFT; o robô só aloca e coleta. Se as pessoas aceitam depositar é assunto da Etapa 4.

### O gestor oficial paga renda líquida?
**Sim.** O Autopilot tem dois modos: **Compounder**, que reinveste em sAERO, e **Converter**, que troca a renda por um token, em geral USDC. A comparação principal continua contra ele.

- **Taxa:** cada opção pode ter a sua, legível no contrato. O valor atual não foi lido.
- **Custódia:** o depósito entra num pool; o NFT original fica zerado e serve de chave de saque.

### Já existem concorrentes
| Quem | O que faz | Preço |
|---|---|---|
| [40acres](https://docs.40acres.finance/relayera) | alocação automática e empréstimo | cobra por renda processada; valor não achado |
| [Juice](https://juice-vote.pages.dev/) | **a nossa ideia:** NFT na carteira do dono, renda em USDC | **10%** |
| [Aero Allocator](https://aeroallocator.app/) | ranking de pools e transação pronta | sem taxa informada |
| [Aerostrategy](https://www.aerostrategy.finance/learn/allocate-saero) | planejador de alocação | grátis |

**Dois sinais contra, sem confirmação independente:**
- A Juice anuncia **+9,8%** sobre o voto ingênuo. Para o cliente só empatar com uma taxa de 10%, é preciso render **+11,1%**.
- Um gestor independente anterior, também chamado Autopilot, aparecia na DefiLlama com cerca de US$ 65 mil de TVL. A Juice o descreve como encerrado.

### O que falta para fechar a Etapa 0
Poucas leituras on-chain:
1. O código publicado é o que está em uso?
2. A chave do operador está ligada?
3. Quais são as opções do Autopilot, suas taxas e tamanhos?
4. O intervalo de 47 horas continua valendo?

**PARAR** se nem operador nem escrow funcionarem sem permissão da equipe e sem poder de saque.

## Etapa 1: tamanho
**Medida:** renda semanal paga a quem tem sAERO, em taxas e incentivos, nas oito semanas de 02/11 a 27/12. Uso a **mediana semanal**.

| Veredito | Condição |
|---|---|
| **SEGUE** | US$ 46 mil são até 5% da renda, ou seja, mediana ≥ **US$ 923 mil por semana** |
| **PARAR** | menos que isso |
| **INCONCLUSIVO** | duas fontes diferem em mais de 20% e isso muda o veredito |

**Informativos:** renda sem a parte da Fundação, parte já no Autopilot, tendência e parte de cada rede.

## Etapa 2: teto com previsão perfeita
**Medida:** divido o período em janelas de 48 horas. Em cada uma, calculo a melhor alocação possível **sabendo a renda futura de cada pool**.

- **Nosso tamanho:** poder de alocação equivalente a US$ 46 mil por semana na renda média. A diluição que causamos entra na conta.
- **Comparação principal:** média das opções do Autopilot, ponderada pelo tamanho, por unidade de poder de alocação.
- **Contra o votante médio:** informativo, como o fundador pediu. Também a melhor opção oficial.
- **Sem extremos:** resultado sem os 5 melhores pools.
- **Generosidade declarada:** sem custo de gás, mensagens entre redes ou troca, e sem reação dos outros.

### O teto sozinho é fraco
Quem sabe o futuro quase sempre ganha muito. Por isso acrescento uma **regra simples**: a mesma conta, com a renda das **48 horas anteriores** no lugar da futura. Não tem parâmetro para ajustar.

### Quanto precisa sobrar
O cliente deve ganhar **pelo menos 3,5% a mais, já descontadas as duas taxas**. Se o oficial não cobrar nada, isso equivale aos +15% combinados (1,15 × 0,90 = 1,035). Se ele cobrar, a exigência cai na proporção.

| Veredito | Condição |
|---|---|
| **PARAR** | o teto não alcança a exigência, ou não alcança sem os 5 melhores pools |
| **SEGUE** | o teto alcança, e a regra simples rende mais que o oficial, antes da nossa taxa |
| **INCONCLUSIVO** | o teto alcança, mas a regra simples não supera o oficial; ou dados insuficientes |

**Dados suficientes:** ≥ 24 das 28 janelas e ≥ 90% da renda do período em pools lidos.

**SEGUE não autoriza produto.** Só permite propor as Etapas 3 (regra real, fora da amostra) e 4 (demanda).

## Consultas
| Parte | Fonte | Teto |
|---|---|---|
| **Etapa 0, o que falta** | RPC público da Base | 60 |
| **Etapa 1** | DefiLlama e uma conferência on-chain | 40 |
| **Etapa 2, só piloto** | RPC público: dá para reconstruir renda e alocação passadas? | 200 |

- **Depois do piloto, paro** e apresento o custo da Etapa 2 completa para nova aprovação.
- **Gratuito, desta máquina,** depois de confirmar IP diferente do da OCI. Sem conta nem chave; Dune fica fora porque a API pede chave.
- **429, 403 ou outro bloqueio:** para e avisa.
- **Ordem:** a primeira etapa que der PARAR encerra.

## Chances, com franqueza
**Piores do que quando sugeri a ideia.** O sistema novo ataca justamente a falha que exploraríamos: voto lento e por hábito. O gestor oficial já paga em USDC, há ferramenta grátis e há um concorrente com o mesmo produto e o mesmo preço.

**O que ainda pode salvar:** o sistema tem dois meses, e a previsão de renda por pool pode estar imatura. É barato descobrir.

## Riscos fora destas etapas
- **Confiança:** alguém precisa entregar renda ou NFT a um contrato novo e anônimo.
- **Regras mudam:** a equipe pode alterar o intervalo, as chaves e o próprio Autopilot.
- **Licença:** o código da Aero proíbe uso em produção e serviços substitutos. Não copiaríamos nada, mas usar os contratos com um serviço concorrente precisa de análise jurídica.
- **Renda em dólar oscila** com o volume e com o preço dos incentivos.
- **Operação fora do Brasil,** com validação jurídica antes de contrato, conta ou lançamento.

## Fora do escopo
Outros protocolos ve(3,3), compra de AERO, empréstimo contra sAERO e qualquer contrato nosso.

## Pontos para o fundador revisar
1. **Seguir mesmo com o modelo mudado,** agora sobre a Aero.
2. **Operador ou escrow imutável** aceitos; opção dentro do Autopilot fora.
3. **Exigência de 3,5% líquidos** para o cliente, igual aos +15% se o oficial for grátis.
4. **Regra simples** acrescentada ao teto.
5. **Parada após o piloto** da Etapa 2.

## Regras do script, fixadas antes dos dados
Código em `tools/aero/gate.py`, com 20 testes simulados.

- **Etapa 0:** o código de `Voter`, `VotingEscrow` e `LeafVoter` em uso precisa ser igual ao repositório público; senão, INCONCLUSIVO. O escrow é viável se até 3 donos reais conseguem passar o NFT a um contrato em **simulação**, sem enviar nada à rede.
- **Etapa 1:** renda paga aos donos de sAERO segundo a DefiLlama, só nos pools novos. Pools antigos entram como informativo, para não contar duas vezes incentivos trazidos deles. Dia faltando dá INCONCLUSIVO.
- **Conferência:** refaço a semana de 21 a 27/12 na Base direto dos contratos. Os preços vêm da mesma fonte; as quantias, não. Token sem preço vale zero.
- **Fatia da Fundação:** não será medida nesta etapa.
- **Piloto:** não calcula margem nem teto. "Reconstruível" exige redes com ≥ 90% da renda legíveis, registro de no máximo 12 horas nas bordas de três janelas para ≥ 90% da renda, e votos do Autopilot refeitos com erro de até 10%.
- **Só SEGUE** libera a etapa seguinte.

## Etapa 2 completa: regras fixadas antes dos dados
Aprovada pelo fundador em 2026-12-30, com até 2.900 consultas. Código em `tools/aero/ceiling.py`, com 16 testes simulados.

- **Comparação principal:** as três opções públicas **"Maxi"**, somadas: renda total por voto alocado. As "Internal", cada "Maxi" e o votante médio são informativos.
- **Mesmas redes para os dois lados:** Base, Robinhood e Ethereum. Só contam os votos que o Maxi tem nelas.
- **Conta exata:** cada taxa é dividida pelos votos que existiam naquele registro. Nossa entrada dilui o pool.
- **Nosso tamanho:** a fatia dos votos que renderia US$ 46 mil por semana na renda média medida.
- **5 melhores pools:** os que mais renderam ao nosso teto no período. Saem dos dois lados, e a alocação é refeita.
- **Janela válida:** Maxi com pelo menos 1 milhão de votos alocados. São necessárias 24 das 28.
- **Regra simples:** a melhor alocação para as 48 horas anteriores, aplicada às seguintes.
- **Preço:** no meio de cada janela. Sem preço, ou com confiança abaixo de 0,9, vale zero.
- **INCONCLUSIVO** também se a renda medida diferir da DefiLlama em mais de 20%.
- **Exigência:** 15%, porque o Maxi cobra 0%.
