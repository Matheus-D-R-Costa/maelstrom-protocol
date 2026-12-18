eu: 
Isso que tais me falando é MEV não? Creio que a questão não seria ser mais rapido que o criador da moeda e sim acompanhar ele, e não quero MEV, quero as memecoins

maximus: 
Sim, a estratégia anterior era MEV puro (arbitragem atômica). Faz total sentido separar as coisas: se o seu objetivo é **capturar os multiplicadores direcionais das memecoins acompanhando o criador ou quem realmente puxa o movimento**, o jogo deixa de ser arbitragem e passa a ser **Inteligência de Grafos On-Chain + Execução Direcional Blindada**.

O motivo pelo qual a estratégia da thread anterior falha não é a ideia de "acompanhar quem ganha", e sim **quem** você acompanha e **como** você entra e sai.

---

## A Estratégia Direcional que Realmente Funciona em Memecoins

Para acompanhar o criador ou *smart money* com alta efetividade sem virar liquidez de saída, você precisa substituir o monitoramento manual de carteiras públicas por um sistema de **3 pilares**:

### 1. Rastrear a Linhagem de Financiamento (*Funding Graph*) e *Master Wallets*

* **Não siga a carteira pública do criador — siga o fluxo de capital dela:** Criadores reincidentes (*serial deployers*) e grupos *insiders* raramente usam a mesma *pubkey* duas vezes. O rastro que eles repetem é o **grafo de financiamento**: um *funder hub* (ou saques de CEX em janelas curtas) abastecendo **fresh wallets** (carteiras novas com menos de 10 transações) minutos antes do lançamento ou da compra.
* **Separe *Master Wallets* de *Copy-Traders*:** Antes de colocar um endereço na sua watchlist, filtre o histórico para garantir que aquela carteira **origina** o trade e não está apenas copiando outra pessoa com 2 slots de atraso. Avalie consistência em janelas móveis de 7 a 30 dias (PnL realizado, *win rate* e tempo médio de retenção), jamais um único acerto isolado.
* **Pipeline de Ingestão Correto:** Use **Yellowstone gRPC (Geyser)** com resolução obrigatória de **Address Lookup Tables (ALTs)** em *Versioned Transactions* — a maioria dos bots amadores quebra aqui porque ignora contas referenciadas via ALT e perde justamente a troca do *insider*.

### 2. Espelhar a Saída do Criador (*Dev-Sell Mirroring*) e Gestão Mecânica

A maioria perde dinheiro em memecoins não na entrada, mas porque entra junto com o *insider* e fica segurando enquanto o *insider* despeja.

* **Regra de saída assimétrica:** Você acompanha o criador/cluster principalmente para **sair**. O seu motor gRPC monitora todas as contas vinculadas ao deployer e ao cluster de bloco 0; no instante em que esse cluster começa a vender acima de um limiar (ex: 15% a 25% do supply deles), seu bot dispara a venda automaticamente (*Dev-Sell Automation*).
* **Regra de banca (desrisco rápido):** Como você está em um ativo direcional de altíssima variância, tire o principal (ex: vender 50% ao bater 2x) e deixe o resto correr com *trailing stop* ou atrelado ao *dev-sell*.

### 3. Firewall On-Chain de Entrada e Controle de Posição (Seu Diferencial de Dev)

Confiar em scanners como RugInspect ou em caches off-chain para comprar memecoins é suicídio operacional: entre a leitura da API e a sua transação entrar no bloco, o criador pode acionar *Freeze Authority*, despejar a liquidez ou usar extensões maliciosas de **Token-2022** (`PermanentDelegate`, `TransferHook`, `TransferFee`).

A solução de engenharia em Solana é colocar um **Program Native Rust (`GuardedMemecoinRouter`)** na frente de toda compra e venda do seu bot:

* **Auditoria do `Mint` no exato slot da compra:** Lê os 82 bytes reais do `Mint` on-chain e **aborta a transação** se `mint_authority` ou `freeze_authority` não estiverem revogadas, ou se o token for Token-2022 não auditado.
* **Anti-Double-Buy Atômico via PDA isolada por Mint:** Cria uma PDA `(authority, token_mint)` na compra. Se o seu stream gRPC reconectar ou 3 carteiras do mesmo cluster comprarem juntas, o contrato **bloqueia compras duplicadas** automaticamente — mantendo paralelismo total no Sealevel para tokens diferentes.
* **Hard Caps de Risco On-Chain:** Limita o gasto máximo de WSOL (`max_wsol_in`) e exige recebimento líquido mínimo (`min_tokens_out`) pós-taxas reais da DEX.
* **Recuperação de Rent:** Ao encerrar a posição no `guarded_sell`, fecha a PDA com segurança (anti-resurrection) e devolve o rent para sua carteira.

---

## 1. Código Final em Rust (Native Solana — Firewall Direcional e PositionGuard)

```rust
use solana_program::{
    account_info::{next_account_info, AccountInfo},
    clock::Clock,
    entrypoint,
    entrypoint::ProgramResult,
    instruction::{AccountMeta, Instruction},
    program::{invoke, invoke_signed},
    program_error::ProgramError,
    pubkey,
    pubkey::Pubkey,
    rent::Rent,
    system_instruction, system_program,
    sysvar::Sysvar,
};

extern crate alloc;
use alloc::vec::Vec;

entrypoint!(process_instruction);

// ============================================================================
// INVARIANTES EM TEMPO DE COMPILAÇÃO (ZERO ESTADO GLOBAL = PARALELISMO TOTAL)
// ============================================================================

/// Carteira executora do seu bot de tracking (única autoridade permitida).
const AUTHORIZED_BOT: Pubkey = pubkey!("11111111111111111111111111111111"); // Substitua pela sua pubkey

/// SPL Token Program clássico (bloqueia por padrão armadilhas de Token-2022 como
/// PermanentDelegate, TransferHook e DefaultAccountState::Frozen).
const SPL_TOKEN_PROGRAM_ID: Pubkey = pubkey!("TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA");
const WSOL_MINT: Pubkey = pubkey!("So11111111111111111111111111111111111111112");

/// Allowlist estrita de DEXs permitidas para CPI (previne CPI Injection).
const ALLOWED_DEX_PROGRAMS: [Pubkey; 5] = [
    pubkey!("675kPX9MHTjS2zt1qfr1NYHuzeLXfQM9H24wFSUt1Mp8"), // Raydium AMM v4
    pubkey!("CPMMoo8L3F4NbTegBCKVNunggL7H1ZpdTHKxQB5qKP1C"), // Raydium CPMM
    pubkey!("LBUZKhRxPF3XUpBCjp4YzTKgLccjZhTSDM9YuVaPwxo"),  // Meteora DLMM
    pubkey!("whirLbMiicVdio4qvUfM5KAg6Ct8VwpYzGff3uctyCc"),  // Orca Whirlpool
    pubkey!("pAMMBay6oceH9fJKBRHGP5D4bD4sWpmSwMn52FMfXEA"),  // PumpSwap AMM
];

// Layout determinístico de SPL Token Mint (82 bytes).
const SPL_MINT_LEN: usize = 82;
const MINT_AUTH_TAG_OFFSET: usize = 0;    // u32 LE: 0 = None, 1 = Some
const MINT_INITIALIZED_OFFSET: usize = 45; // u8: 1 = true
const FREEZE_AUTH_TAG_OFFSET: usize = 46; // u32 LE: 0 = None, 1 = Some

// Layout determinístico de SPL Token Account (165 bytes).
const SPL_ACCOUNT_LEN: usize = 165;
const ACC_MINT_OFFSET: usize = 0;
const ACC_OWNER_OFFSET: usize = 32;
const ACC_AMOUNT_OFFSET: usize = 64;
const ACC_STATE_OFFSET: usize = 108;
const ACC_STATE_INITIALIZED: u8 = 1;

// Layout fixo da PDA PositionGuard (97 bytes, sharded por authority + mint).
// [0..8]   discriminator: [u8; 8] = b"POSGRD01"
// [8]      bump: u8
// [9..41]  authority: [u8; 32]
// [41..73] mint: [u8; 32]
// [73..81] wsol_spent: u64
// [81..89] tokens_bought: u64
// [89..97] entry_slot: u64
const POS_SEED: &[u8] = b"pos";
const POS_DISCRIMINATOR: [u8; 8] = *b"POSGRD01";
const POSITION_LEN: usize = 97;

// Opcodes
const OP_GUARDED_BUY: u8 = 0;
const OP_GUARDED_SELL: u8 = 1;

// Códigos de erro customizados (zero alocação de strings/logs)
const ERR_UNAUTHORIZED: u32 = 0x2001;
const ERR_INVALID_IX_DATA: u32 = 0x2002;
const ERR_UNSAFE_MINT_PROGRAM: u32 = 0x2003;
const ERR_MINT_AUTH_NOT_REVOKED: u32 = 0x2004;
const ERR_FREEZE_AUTH_NOT_REVOKED: u32 = 0x2005;
const ERR_INVALID_TOKEN_ACCOUNT: u32 = 0x2006;
const ERR_UNTRUSTED_DEX: u32 = 0x2007;
const ERR_INVALID_PDA: u32 = 0x2008;
const ERR_POSITION_ALREADY_OPEN: u32 = 0x2009;
const ERR_MAX_WSOL_EXCEEDED: u32 = 0x200A;
const ERR_SLIPPAGE_EXCEEDED: u32 = 0x200B;
const ERR_INVALID_POSITION_STATE: u32 = 0x200C;

pub fn process_instruction(
    program_id: &Pubkey,
    accounts: &[AccountInfo],
    instruction_data: &[u8],
) -> ProgramResult {
    let (&opcode, payload) = instruction_data
        .split_first()
        .ok_or(ProgramError::Custom(ERR_INVALID_IX_DATA))?;

    match opcode {
        OP_GUARDED_BUY => process_guarded_buy(program_id, accounts, payload),
        OP_GUARDED_SELL => process_guarded_sell(program_id, accounts, payload),
        _ => Err(ProgramError::Custom(ERR_INVALID_IX_DATA)),
    }
}

/// Compra direcional blindada:
/// Payload: [0..8] max_wsol_in (u64) | [8..16] min_tokens_out (u64) | [16..] dex_ix_data
fn process_guarded_buy(
    program_id: &Pubkey,
    accounts: &[AccountInfo],
    payload: &[u8],
) -> ProgramResult {
    if payload.len() <= 16 {
        return Err(ProgramError::Custom(ERR_INVALID_IX_DATA));
    }

    let max_wsol_in = u64::from_le_bytes(payload[0..8].try_into().unwrap());
    let min_tokens_out = u64::from_le_bytes(payload[8..16].try_into().unwrap());
    let dex_ix_data = &payload[16..];

    let account_iter = &mut accounts.iter();
    let authority = next_account_info(account_iter)?;
    let token_mint = next_account_info(account_iter)?;
    let wsol_ata = next_account_info(account_iter)?;
    let token_ata = next_account_info(account_iter)?;
    let position_pda = next_account_info(account_iter)?;
    let dex_program = next_account_info(account_iter)?;
    let system_prog = next_account_info(account_iter)?;
    let dex_accounts = account_iter.as_slice();

    // 1. Validação de autoridade, programas e mint seguro (anti-rug no slot atual)
    if !authority.is_signer || !authority.is_writable || *authority.key != AUTHORIZED_BOT {
        return Err(ProgramError::Custom(ERR_UNAUTHORIZED));
    }
    if *system_prog.key != system_program::ID {
        return Err(ProgramError::IncorrectProgramId);
    }
    if !dex_program.executable || !ALLOWED_DEX_PROGRAMS.contains(dex_program.key) {
        return Err(ProgramError::Custom(ERR_UNTRUSTED_DEX));
    }
    if *token_mint.key == WSOL_MINT {
        return Err(ProgramError::Custom(ERR_UNSAFE_MINT_PROGRAM));
    }

    verify_safe_spl_mint(token_mint)?;

    // 2. Anti-Double-Buy via PDA sharded por (authority, token_mint)
    let (expected_pda, bump) = Pubkey::find_program_address(
        &[POS_SEED, authority.key.as_ref(), token_mint.key.as_ref()],
        program_id,
    );
    if *position_pda.key != expected_pda || !position_pda.is_writable {
        return Err(ProgramError::Custom(ERR_INVALID_PDA));
    }
    if position_pda.owner != &system_program::ID || !position_pda.data_is_empty() {
        return Err(ProgramError::Custom(ERR_POSITION_ALREADY_OPEN));
    }

    // 3. Leitura segura dos saldos antes da CPI (escopos curtos liberam RefCell)
    let wsol_before = read_verified_token_balance(wsol_ata, &WSOL_MINT, authority.key)?;
    let token_before = read_verified_token_balance(token_ata, token_mint.key, authority.key)?;

    // 4. Execução da compra via CPI na DEX da allowlist
    execute_dex_cpi(dex_program.key, dex_accounts, dex_ix_data)?;

    // 5. Auditoria determinística de gasto real e slippage real pós-CPI
    let wsol_after = read_verified_token_balance(wsol_ata, &WSOL_MINT, authority.key)?;
    let token_after = read_verified_token_balance(token_ata, token_mint.key, authority.key)?;

    let wsol_spent = wsol_before
        .checked_sub(wsol_after)
        .ok_or(ProgramError::Custom(ERR_MAX_WSOL_EXCEEDED))?;
    if wsol_spent == 0 || wsol_spent > max_wsol_in {
        return Err(ProgramError::Custom(ERR_MAX_WSOL_EXCEEDED));
    }

    let tokens_received = token_after
        .checked_sub(token_before)
        .ok_or(ProgramError::Custom(ERR_SLIPPAGE_EXCEEDED))?;
    if tokens_received < min_tokens_out {
        return Err(ProgramError::Custom(ERR_SLIPPAGE_EXCEEDED));
    }

    // 6. Criação da PositionGuard PDA imune a PDA Pre-Funding DoS
    let rent_lamports = Rent::get()?.minimum_balance(POSITION_LEN);
    let current_lamports = position_pda.lamports();
    if current_lamports < rent_lamports {
        let diff = rent_lamports.saturating_sub(current_lamports);
        invoke(
            &system_instruction::transfer(authority.key, position_pda.key, diff),
            &[authority.clone(), position_pda.clone(), system_prog.clone()],
        )?;
    }

    let signer_seeds: &[&[u8]] = &[
        POS_SEED,
        authority.key.as_ref(),
        token_mint.key.as_ref(),
        &[bump],
    ];
    invoke_signed(
        &system_instruction::allocate(position_pda.key, POSITION_LEN as u64),
        &[position_pda.clone(), system_prog.clone()],
        &[signer_seeds],
    )?;
    invoke_signed(
        &system_instruction::assign(position_pda.key, program_id),
        &[position_pda.clone(), system_prog.clone()],
        &[signer_seeds],
    )?;

    // 7. Serialização zero-copy da posição
    let entry_slot = Clock::get()?.slot;
    let mut pda_data = position_pda.try_borrow_mut_data()?;
    pda_data[0..8].copy_from_slice(&POS_DISCRIMINATOR);
    pda_data[8] = bump;
    pda_data[9..41].copy_from_slice(authority.key.as_ref());
    pda_data[41..73].copy_from_slice(token_mint.key.as_ref());
    pda_data[73..81].copy_from_slice(&wsol_spent.to_le_bytes());
    pda_data[81..89].copy_from_slice(&tokens_received.to_le_bytes());
    pda_data[89..97].copy_from_slice(&entry_slot.to_le_bytes());

    Ok(())
}

/// Venda direcional blindada (saída parcial ou fechamento com recuperação de rent):
/// Payload: [0..8] min_wsol_out (u64) | [8] close_position (u8: 0 ou 1) | [9..] dex_ix_data
fn process_guarded_sell(
    program_id: &Pubkey,
    accounts: &[AccountInfo],
    payload: &[u8],
) -> ProgramResult {
    if payload.len() <= 9 {
        return Err(ProgramError::Custom(ERR_INVALID_IX_DATA));
    }

    let min_wsol_out = u64::from_le_bytes(payload[0..8].try_into().unwrap());
    let close_position = payload[8] == 1;
    let dex_ix_data = &payload[9..];

    let account_iter = &mut accounts.iter();
    let authority = next_account_info(account_iter)?;
    let token_mint = next_account_info(account_iter)?;
    let wsol_ata = next_account_info(account_iter)?;
    let token_ata = next_account_info(account_iter)?;
    let position_pda = next_account_info(account_iter)?;
    let dex_program = next_account_info(account_iter)?;
    let dex_accounts = account_iter.as_slice();

    if !authority.is_signer || !authority.is_writable || *authority.key != AUTHORIZED_BOT {
        return Err(ProgramError::Custom(ERR_UNAUTHORIZED));
    }
    if !dex_program.executable || !ALLOWED_DEX_PROGRAMS.contains(dex_program.key) {
        return Err(ProgramError::Custom(ERR_UNTRUSTED_DEX));
    }

    // 1. Validação rigorosa da PositionGuard PDA usando o bump armazenado (economiza CUs)
    if position_pda.owner != program_id || !position_pda.is_writable {
        return Err(ProgramError::Custom(ERR_INVALID_POSITION_STATE));
    }
    {
        let data = position_pda.try_borrow_data()?;
        if data.len() != POSITION_LEN || data[0..8] != POS_DISCRIMINATOR {
            return Err(ProgramError::Custom(ERR_INVALID_POSITION_STATE));
        }
        let bump = data[8];
        if &data[9..41] != authority.key.as_ref() || &data[41..73] != token_mint.key.as_ref() {
            return Err(ProgramError::Custom(ERR_INVALID_POSITION_STATE));
        }
        let expected_pda = Pubkey::create_program_address(
            &[POS_SEED, authority.key.as_ref(), token_mint.key.as_ref(), &[bump]],
            program_id,
        )
        .map_err(|_| ProgramError::Custom(ERR_INVALID_PDA))?;
        if *position_pda.key != expected_pda {
            return Err(ProgramError::Custom(ERR_INVALID_PDA));
        }
    }

    // 2. Valida contas SPL e mede WSOL antes da venda
    let wsol_before = read_verified_token_balance(wsol_ata, &WSOL_MINT, authority.key)?;
    let _token_before = read_verified_token_balance(token_ata, token_mint.key, authority.key)?;

    // 3. Execução da venda via CPI
    execute_dex_cpi(dex_program.key, dex_accounts, dex_ix_data)?;

    // 4. Garante retorno mínimo em WSOL (evita despejo em pool drenada)
    let wsol_after = read_verified_token_balance(wsol_ata, &WSOL_MINT, authority.key)?;
    let wsol_received = wsol_after
        .checked_sub(wsol_before)
        .ok_or(ProgramError::Custom(ERR_SLIPPAGE_EXCEEDED))?;
    if wsol_received < min_wsol_out {
        return Err(ProgramError::Custom(ERR_SLIPPAGE_EXCEEDED));
    }

    // 5. Fechamento seguro da PDA com recuperação de rent (anti-resurrection)
    if close_position {
        let pda_lamports = position_pda.lamports();
        **authority.try_borrow_mut_lamports()? = authority
            .lamports()
            .checked_add(pda_lamports)
            .ok_or(ProgramError::ArithmeticOverflow)?;
        **position_pda.try_borrow_mut_lamports()? = 0;

        {
            let mut data = position_pda.try_borrow_mut_data()?;
            data.fill(0);
        }
        position_pda.realloc(0, false)?;
        position_pda.assign(&system_program::ID);
    }

    Ok(())
}

/// Audita a conta Mint diretamente no runtime:
/// - Owner deve ser o SPL Token clássico (exclui extensões maliciosas de Token-2022)
/// - Deve estar inicializada
/// - Mint Authority DEVE ser None (tag == 0)
/// - Freeze Authority DEVE ser None (tag == 0)
#[inline(always)]
fn verify_safe_spl_mint(mint_info: &AccountInfo) -> ProgramResult {
    if mint_info.owner != &SPL_TOKEN_PROGRAM_ID {
        return Err(ProgramError::Custom(ERR_UNSAFE_MINT_PROGRAM));
    }
    let data = mint_info.try_borrow_data()?;
    if data.len() != SPL_MINT_LEN || data[MINT_INITIALIZED_OFFSET] != 1 {
        return Err(ProgramError::Custom(ERR_UNSAFE_MINT_PROGRAM));
    }

    let mint_auth_tag = u32::from_le_bytes(
        data[MINT_AUTH_TAG_OFFSET..MINT_AUTH_TAG_OFFSET + 4]
            .try_into()
            .unwrap(),
    );
    if mint_auth_tag != 0 {
        return Err(ProgramError::Custom(ERR_MINT_AUTH_NOT_REVOKED));
    }

    let freeze_auth_tag = u32::from_le_bytes(
        data[FREEZE_AUTH_TAG_OFFSET..FREEZE_AUTH_TAG_OFFSET + 4]
            .try_into()
            .unwrap(),
    );
    if freeze_auth_tag != 0 {
        return Err(ProgramError::Custom(ERR_FREEZE_AUTH_NOT_REVOKED));
    }

    Ok(())
}

/// Valida owner, comprimento, estado inicializado, mint e titularidade da conta SPL Token.
#[inline(always)]
fn read_verified_token_balance(
    ata_info: &AccountInfo,
    expected_mint: &Pubkey,
    expected_owner: &Pubkey,
) -> Result<u64, ProgramError> {
    if ata_info.owner != &SPL_TOKEN_PROGRAM_ID || !ata_info.is_writable {
        return Err(ProgramError::Custom(ERR_INVALID_TOKEN_ACCOUNT));
    }
    let data = ata_info.try_borrow_data()?;
    if data.len() != SPL_ACCOUNT_LEN || data[ACC_STATE_OFFSET] != ACC_STATE_INITIALIZED {
        return Err(ProgramError::Custom(ERR_INVALID_TOKEN_ACCOUNT));
    }
    if &data[ACC_MINT_OFFSET..ACC_MINT_OFFSET + 32] != expected_mint.as_ref()
        || &data[ACC_OWNER_OFFSET..ACC_OWNER_OFFSET + 32] != expected_owner.as_ref()
    {
        return Err(ProgramError::Custom(ERR_INVALID_TOKEN_ACCOUNT));
    }
    Ok(u64::from_le_bytes(
        data[ACC_AMOUNT_OFFSET..ACC_AMOUNT_OFFSET + 8]
            .try_into()
            .unwrap(),
    ))
}

#[inline(always)]
fn execute_dex_cpi(
    dex_program_id: &Pubkey,
    cpi_accounts: &[AccountInfo],
    ix_data: &[u8],
) -> ProgramResult {
    let mut metas = Vec::with_capacity(cpi_accounts.len());
    for acc in cpi_accounts {
        metas.push(AccountMeta {
            pubkey: *acc.key,
            is_signer: acc.is_signer,
            is_writable: acc.is_writable,
        });
    }
    let ix = Instruction {
        program_id: *dex_program_id,
        accounts: metas,
        data: ix_data.to_vec(),
    };
    invoke(&ix, cpi_accounts)
}

```

---

## 2. Validação Completa de Accounts Explicada

1. **`authority` (Signer, Writable):** Checada com `is_signer`, `is_writable` e igualdade contra `AUTHORIZED_BOT`. Impede que terceiros invoquem seu contrato ou criem PDAs usando seu namespace.
2. **`token_mint` (Read-only):** Passa por `verify_safe_spl_mint`, validando que `owner == SPL_TOKEN_PROGRAM_ID`, `data.len() == 82`, `is_initialized == 1`, `mint_authority == None` (offset 0..4 igual a zero) e `freeze_authority == None` (offset 46..50 igual a zero), além de bloquear `token_mint == WSOL_MINT`.
3. **`wsol_ata` e `token_ata` (Writable):** Ambas passam por `read_verified_token_balance`, verificando `owner == SPL_TOKEN_PROGRAM_ID`, 165 bytes, estado `Initialized` (bloqueia contas congeladas), `mint` exato e `owner_field == authority.key`.
4. **`position_pda` (Writable):**
* No `guarded_buy`: derivada com `Pubkey::find_program_address` (bump canônico), exigindo `owner == system_program::ID` e `data_is_empty()`. Se já existir posição aberta para aquela memecoin, aborta com `ERR_POSITION_ALREADY_OPEN`.
* No `guarded_sell`: exige `owner == program_id`, discriminador `b"POSGRD01"`, igualdade de `authority` e `mint` internos e validação via `create_program_address` usando o `bump` persistido.


5. **`dex_program` (Executable):** Validada contra `.executable` e a constante `ALLOWED_DEX_PROGRAMS`.
6. **`system_prog` (Read-only):** Comparada explicitamente com `system_program::ID` no `guarded_buy` antes de qualquer CPI de transferência/alocação.

---

## 3. Análise de Segurança (Específica para Solana)

* **Zero Confiança em Scanners Externos:** Sites como RugInspect operam fora da cadeia e têm atraso. Como `verify_safe_spl_mint` lê o estado do `Mint` diretamente do runtime no slot da execução, é impossível cair em *race condition* onde o criador ativa *freeze* ou emite tokens entre o alerta e o seu swap.
* **Proteção contra PDA Pre-Funding DoS:** Em vez de chamar `system_instruction::create_account` (que falha se um atacante doar 1 lamport para o endereço da sua PDA antes da compra), o contrato transfere apenas a diferença até `Rent::minimum_balance` e executa `allocate` + `assign` via `invoke_signed`.
* **Fechamento Imune a Resurrection Attack:** Ao encerrar a posição no `guarded_sell`, o programa drena os lamports, **zera os 97 bytes** (`data.fill(0)`), faz `realloc(0, false)` e reatribui o owner para `system_program::ID`. Mesmo que outra instrução na mesma transação reenvie lamports para a conta, ela nunca volta como posição válida.
* **Drop Explícito de `RefCell` antes de CPI:** Todas as leituras em `wsol_ata`, `token_ata` e `position_pda` ocorrem dentro de funções ou blocos `{ ... }` encerrados antes de `execute_dex_cpi`, evitando pânicos de `AccountBorrowFailed`.

---

## 4. Análise de Compute Units (CU)

* **Overhead do `guarded_buy`:** ~8.000 a 12.000 CUs adicionais sobre o swap da DEX (incluindo `find_program_address`, leitura de `Mint` e duas ATAs em zero-copy, e as CPIs de `transfer` + `allocate` + `assign`).
* **Overhead do `guarded_sell`:** ~3.000 a 4.500 CUs adicionais (usa `create_program_address` com o bump salvo na PDA em vez de iterar o SHA-256 de `find_program_address`, além de fechamento direto sem CPI para o System Program).
* **Impacto prático em estratégia direcional:** Diferente de MEV puro, onde 5.000 CUs definem se você vence um leilão de 0,001 SOL, na entrada direcional em memecoins esse custo é desprezível diante de um *priority fee* normal — e paga a si mesmo na primeira armadilha que bloquear.
* **Dica de ajuste:** Configure `SetComputeUnitLimit` explicitamente na transação (ex: `swap_est + 15_000` CUs) e envie via conexão **SWQoS** ou **Jito tip** moderada para entrar no mesmo slot ou no slot imediatamente seguinte ao sinal do cluster.

---

## 5. Trade-offs (Paralelismo vs Simplicidade vs Estado)

| Decisão de Arquitetura | Benefício Obtido | Trade-off Assumido |
| --- | --- | --- |
| **PDA Sharded por `(authority, mint)**` | **Paralelismo máximo no Sealevel** (zero conta global de configuração mutável). Comprar 5 memecoins distintas no mesmo slot não gera contenção de write-lock e impede *double-buy* por moeda. | Ocupa ~0,00156 SOL temporário de rent por posição aberta (100% recuperado ao fechar a posição no `guarded_sell`). |
| **Bloquear Token-2022 por padrão** | Elimina em 200 CUs toda a classe de rugs modernos (`PermanentDelegate`, `TransferHook`, taxas ocultas mutáveis). | Ignora memecoins legítimas eventualmente lançadas em Token-2022 (para aceitá-las, basta estender `verify_safe_spl_mint` com parser TLV dos bytes após o offset 165). |
| **Native Rust sem Borsh** | Controle total sobre fechamento anti-resurrection, validação direta por offset e binário enxuto. | Exige manter um pequeno módulo SDK em Rust no seu bot off-chain para serializar o payload Little-Endian com os mesmos offsets. |
| **Sem Oráculo de Preço On-Chain** | Execução determinística sem risco de manipulação de oráculo em ativos ilíquidos. | O cálculo de `min_tokens_out` e `min_wsol_out` depende do seu motor off-chain (Yellowstone gRPC) ler as reservas atuais da pool antes de montar a transação. |

---

## 6. Vetores de Ataque Considerados

1. **Honeypot por `FreezeAuthority` / Rug por `MintAuthority`:** Bloqueados no slot exato da compra via inspeção binária do `Mint`.
2. **Armadilhas de Token-2022 (`PermanentDelegate`, `TransferHook`, `TransferFee`):** Bloqueadas na raiz pela exigência `mint_info.owner == SPL_TOKEN_PROGRAM_ID`.
3. **Bug de Compra Duplicada (Replay / Confluência de Cluster / Reconexão gRPC):** Neutralizado atomicamente pela existência da `position_pda`; a segunda transação para a mesma moeda falha com `ERR_POSITION_ALREADY_OPEN` antes de tocar na DEX.
4. **CPI Injection (Roubo da WSOL ATA):** Bloqueada pela constante `ALLOWED_DEX_PROGRAMS`.
5. **Account Spoofing (Mint ou ATA falsos):** Neutralizado checando `owner == SPL_TOKEN_PROGRAM_ID`, tamanho exato (82/165 bytes), `state == Initialized`, `mint` e `owner_field`.
6. **PDA Pre-Funding DoS:** Neutralizado pelo fluxo `transfer(diff)` + `allocate` + `assign` no lugar de `create_account`.
7. **Resurrection Attack no fechamento da PDA:** Neutralizado por `lamports = 0` + `data.fill(0)` + `realloc(0)` + `assign(system_program::ID)`.
8. **Execução em Vela Esticada / Sandwich contra sua entrada:** Se o preço disparou entre a detecção do *insider* e a execução, `tokens_received` cai abaixo de `min_tokens_out` e a compra reverte atomicamente sem te prender no topo.

---

## 7. Sugestões de Testes (Incluindo Testes Concorrentes)

1. **Testes Unitários de Invariantes de Mint e Payload (Mollusk / LiteSVM):**
* Tente executar `guarded_buy` com um `Mint` que tenha `mint_authority = Some(...)` (deve retornar `ERR_MINT_AUTH_NOT_REVOKED`).
* Repita com `freeze_authority = Some(...)` (deve retornar `ERR_FREEZE_AUTH_NOT_REVOKED`).
* Repita passando um `Mint` pertencente ao programa Token-2022 (deve retornar `ERR_UNSAFE_MINT_PROGRAM`).
* Teste um `Mint` falso criado por um programa mock com 82 bytes zerados (deve retornar `ERR_UNSAFE_MINT_PROGRAM`).


2. **Testes Adversariais de Ciclo de Vida da PDA:**
* **Pre-Funding DoS:** Transfira `10_000` lamports para a `position_pda` antes de chamar `guarded_buy` e valide que a compra completa normalmente com o rent exato.
* **Anti-Resurrection:** Na mesma transação do `guarded_sell(close_position = 1)`, adicione uma instrução seguinte reenviando rent para a `position_pda` e tentando um segundo `guarded_sell` — confirme que falha com `ERR_INVALID_POSITION_STATE`.
* **Hard Cap de Banca e Slippage:** Simule um swap que tenta consumir `max_wsol_in + 1` ou entregar `min_tokens_out - 1` e confirme reversão completa sem criar a PDA.


3. **Testes Concorrentes no Sealevel (Tokio + Local Validator / Surfpool com pools clonadas):**
* **Corrida de Cluster (Mesmo Mint):** Dispare 4 chamadas simultâneas de `guarded_buy` para a **mesma memecoin** (simulando 4 carteiras *insiders* comprando juntas no mesmo bloco). Valide que exatamente **1 transação passa** e as outras 3 revertem limpas com `ERR_POSITION_ALREADY_OPEN`.
* **Paralelismo Cross-Mint:** Dispare simultaneamente `guarded_buy` para **4 memecoins distintas** usando a mesma carteira `authority` (ou subcarteiras segregadas) e confirme que não há bloqueio global entre PDAs de mints diferentes.
* **Backtest / Shadow Mode no Pipeline Off-Chain:** Antes de liberar capital real, rode o rastreador de *funding graph* + Yellowstone gRPC (com resolução de ALTs) em modo simulação por 7 dias, medindo dois números objetivos: o **atraso em slots** entre a transação do *insider* e a montagem do seu `guarded_buy`, e o PnL líquido real descontando taxas de DEX + *slippage* no preço do slot seguinte ao sinal.

eu: 

Da para ficar rico com isso? qual a arquitetura do negocio? Fale em componentes, vamos precisar de modulo off-chain. precisa de um RPC dedicado? se sim fica caro. vejo moedas no pump.fun subindo 30% em 1 hora

maximus:

**Sim, dá para ganhar dinheiro sério — mas quase nunca da forma que o gráfico de "+30% em 1 hora" do Pump.fun faz parecer.** Se você tentar ficar milionário apenas operando banca própria em curvas rasas de memecoin, você vai bater em um **teto físico de liquidez**. Quem constrói patrimônio real de escala nesse mercado usa essa engenharia de duas formas: primeiro multiplica uma banca inicial com execução automatizada e risco travado, e depois **transforma a própria arquitetura em produto** (bot/terminal cobrando 0,5% a 1% sobre volume, ou assinatura de dados de grafos *insider*/Sybil) — ganhando dinheiro em todo fluxo do cassino, independentemente de a moeda zerar depois.

---

## A ilusão dos "+30% em 1 hora" no Pump.fun

Ver uma moeda subir 30% em 1 hora na tela cria três armadilhas matemáticas que destroem quem não modela a microestrutura:

* **Viés de sobrevivência:** Você enxerga a moeda que subiu 30%, não as milhares que morreram na mesma hora. A sua expectativa matemática ($EV$) depende da taxa de acerto multiplicada pelo ganho médio menos a perda média — não de um recorte isolado.
* **Restrição de capacidade (*Price Impact* na Bonding Curve):** A curva do Pump.fun usa produto constante com reservas virtuais ($x \cdot y = k$). Quando uma moeda ainda está na curva com 15 a 30 SOL de liquidez real, uma única entrada de 3 a 5 SOL gera aquela vela de +30%. Se você tentar alocar 20 SOL para "fazer dinheiro de verdade", a sua própria compra empurra seu preço médio para cima e a sua venda derruba a curva. O "+30%" do gráfico vira empate ou prejuízo real.
* **Fricção invisível:** Desconte ~1% na entrada + ~1% na saída de taxa da plataforma, mais *slippage* real e *priority fees* / *Jito tips*. Para lucrar líquido em escala, você precisa de entradas com assimetria real (2x a 10x acompanhando fluxo de *insiders* antes da migração) e saída mecânica antes do despejo, nunca caçando velas de 30% no meio do ruído.

---

## Arquitetura do Negócio (6 Componentes: Off-Chain + On-Chain)

Sim, **mais de 80% da inteligência do negócio vive no módulo off-chain**. A Solana executa e aplica travas de segurança de forma determinística, mas não faz análise de grafos nem escuta mempool sozinha. A arquitetura de produção se divide em seis blocos desacoplados:

1. **Ingestão On-Chain (Off-Chain — Rust/Tokio):** Conecta-se via **Yellowstone gRPC (Geyser)** (ou LaserStream) assinando instruções dos programas do Pump.fun, PumpSwap, Raydium e Meteora. Resolve obrigatoriamente **Address Lookup Tables (ALTs)** em *Versioned Transactions* para não perder compras de carteiras *insiders*.
2. **Motor de Grafos & Sinais (Off-Chain — Rust + PostgreSQL/ClickHouse + Redis):** Mantém em memória o **Funding Graph** (quem financiou quem nos últimos dias), detecta *fresh wallets* ligadas a criadores reincidentes (*serial deployers*), mede concentração de bloco 0 (*Jito bundles*) e dispara dois eventos: sinal de entrada (confluência limpa) e **sinal de *Dev-Sell*** (saída imediata quando o cluster começa a despejar).
3. **Simulador Local & Gestão de Risco (Off-Chain — Rust):** Roda a matemática da curva do Pump.fun e das pools AMM direto em RAM (sem chamar `simulateTransaction` por RPC). Calcula o *price impact* exato antes de mandar a ordem, limita o tamanho da posição a uma fração pequena da liquidez real da pool e controla metas parciais (ex: tirar o principal em 2x).
4. **Roteador de Execução (Off-Chain — Rust):** Monta *Versioned Transactions* com `ComputeUnitLimit` enxuto, busca o `blockhash` mantido em cache local (atualizado via stream) e dispara a transação em paralelo por **conexões SWQoS (Staked)** e **Jito Bundles** para garantir inclusão no mesmo slot ou no slot seguinte.
5. **Cofre & Firewall On-Chain (Solana Program em Native Rust):** Fica entre a chave quente do seu servidor off-chain e a sua banca real. Garante que um bug no off-chain ou a invasão da sua VPS **não consigam drenar o capital**, além de validar `MintAuthority` e `FreezeAuthority` no exato slot da compra.
6. **Telemetria & Shadow Mode (Off-Chain):** Grava todos os sinais detectados, o atraso em slots até a execução e o PnL simulado pós-taxas. Você **nunca** coloca SOL real antes de 7 dias de *Shadow Mode* com expectativa positiva comprovada.

---

## Precisa de RPC Dedicado? Quanto Custa na Prática?

**Não precisa de RPC dedicado para começar.** Um nó dedicado bare-metal da Solana exige máquinas pesadas (como 128 vCPUs e 512 GB a 1 TB de RAM) e só faz sentido quando a operação já gera caixa suficiente para pagar a conta ou quando seu volume estoura os planos compartilhados.

| Estágio da Operação | Infraestrutura Recomendada | Custo Mensal Estimado | Quando Usar |
| --- | --- | --- | --- |
| **1. Validação & Shadow Mode** | **Chainstack Growth** (US$ 49/mês) + add-on **Yellowstone gRPC** (US$ 49/mês para 2 streams); ou **Alchemy PAYG** (gRPC a partir de US$ 75/TB); ou **Triton PAYG** (depósito mínimo de US$ 125 + US$ 0,08/GB de stream) | **~US$ 98 a US$ 150/mês** | Construir o motor de grafos, filtrar carteiras e rodar backtest ao vivo com filtros bem fechados no gRPC (quanto menor o filtro, menos GB você paga). |
| **2. Produção Direcional** | **Helius Business** (inclui LaserStream gRPC e conexões *staked*) ou **QuickNode Scale** (inclui Solana gRPC) | **~US$ 499/mês** | Operação 24/7 com capital real acompanhando *insiders* e executando *dev-sell* com envio via conexões *staked*/Jito. |
| **3. Escala / Produto B2C** | **Nó Dedicado Bare-Metal** (RPC Fast Light a partir de US$ 2.200/mês; Helius a partir de US$ 2.900/mês; Chainstack ~US$ 3.577/mês + plano Pro de US$ 199) | **US$ 2.200 a US$ 3.776+/mês** | Quando você atender múltiplos usuários, precisar de streams sem limite de filtro ou ultrapassar o ponto de equilíbrio de tráfego (~177 RPS sustentados em chamadas simples). |

---

## Módulo On-Chain Crítico: `SessionCircuitBreaker` (Blindando o Bot Off-Chain)

O maior perigo real de rodar um bot off-chain 24/7 em memecoins não é errar um trade — é um **loop infinito no código off-chain ou vazamento da chave da VPS zerar sua carteira em 15 segundos**. A solução cypherpunk é tirar a custódia da chave quente: o capital em WSOL fica em uma ATA pertencente a uma **PDA (`SessionVault`)** controlada pela sua carteira fria (`COLD_OWNER`). A chave quente do bot (`bot_signer`) só consegue acionar DEXs da allowlist respeitando um **teto por trade** e um **circuit breaker de gasto por janela de slots**.

### 1. Código Final em Rust (Native Solana — Cofre com Circuit Breaker por Janela)

```rust
use solana_program::{
    account_info::{next_account_info, AccountInfo},
    clock::Clock,
    entrypoint,
    entrypoint::ProgramResult,
    instruction::{AccountMeta, Instruction},
    program::{invoke, invoke_signed},
    program_error::ProgramError,
    pubkey,
    pubkey::Pubkey,
    rent::Rent,
    system_instruction, system_program,
    sysvar::Sysvar,
};

extern crate alloc;
use alloc::vec::Vec;

entrypoint!(process_instruction);

// ============================================================================
// INVARIANTES EM TEMPO DE COMPILAÇÃO (CUSTÓDIA SEPARADA DA CHAVE QUENTE)
// ============================================================================

/// Carteira fria (Hardware Wallet). Única capaz de configurar limites e sacar WSOL.
const COLD_OWNER: Pubkey = pubkey!("11111111111111111111111111111111"); // Substitua pela sua pubkey fria

/// SPL Token Program clássico (bloqueia extensões perigosas de Token-2022 na compra).
const SPL_TOKEN_PROGRAM_ID: Pubkey = pubkey!("TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA");
const WSOL_MINT: Pubkey = pubkey!("So11111111111111111111111111111111111111112");

/// Allowlist estrita de DEXs AMM baseadas em WSOL (NUNCA inclua SPL Token Program aqui).
const ALLOWED_DEX_PROGRAMS: [Pubkey; 4] = [
    pubkey!("pAMMBay6oceH9fJKBRHGP5D4bD4sWpmSwMn52FMfXEA"), // PumpSwap AMM
    pubkey!("675kPX9MHTjS2zt1qfr1NYHuzeLXfQM9H24wFSUt1Mp8"), // Raydium AMM v4
    pubkey!("CPMMoo8L3F4NbTegBCKVNunggL7H1ZpdTHKxQB5qKP1C"), // Raydium CPMM
    pubkey!("LBUZKhRxPF3XUpBCjp4YzTKgLccjZhTSDM9YuVaPwxo"),  // Meteora DLMM
];

// Layout SPL Token Mint (82 bytes) e Account (165 bytes)
const SPL_MINT_LEN: usize = 82;
const MINT_AUTH_TAG_OFFSET: usize = 0;
const MINT_INITIALIZED_OFFSET: usize = 45;
const FREEZE_AUTH_TAG_OFFSET: usize = 46;

const SPL_ACCOUNT_LEN: usize = 165;
const ACC_MINT_OFFSET: usize = 0;
const ACC_OWNER_OFFSET: usize = 32;
const ACC_AMOUNT_OFFSET: usize = 64;
const ACC_STATE_OFFSET: usize = 108;
const ACC_STATE_INITIALIZED: u8 = 1;

// Layout fixo da PDA SessionVault (81 bytes, sharded por chave quente do bot):
// [0..8]   discriminator: [u8; 8] = b"SESSGRD1"
// [8]      bump: u8
// [9..41]  bot: [u8; 32]
// [41..49] max_per_trade: u64
// [49..57] max_per_window: u64
// [57..65] window_slots: u64
// [65..73] window_start_slot: u64
// [73..81] window_spent: u64
const SESSION_SEED: &[u8] = b"session";
const SESSION_DISCRIMINATOR: [u8; 8] = *b"SESSGRD1";
const SESSION_LEN: usize = 81;

const OP_INIT_SESSION: u8 = 0;
const OP_BOT_BUY: u8 = 1;
const OP_OWNER_WITHDRAW: u8 = 2;

const ERR_UNAUTHORIZED: u32 = 0x3001;
const ERR_INVALID_IX_DATA: u32 = 0x3002;
const ERR_INVALID_PDA: u32 = 0x3003;
const ERR_INVALID_SESSION_STATE: u32 = 0x3004;
const ERR_UNTRUSTED_DEX: u32 = 0x3005;
const ERR_UNSAFE_MINT: u32 = 0x3006;
const ERR_INVALID_TOKEN_ACCOUNT: u32 = 0x3007;
const ERR_TRADE_CAP_EXCEEDED: u32 = 0x3008;
const ERR_WINDOW_CIRCUIT_BREAKER: u32 = 0x3009;
const ERR_SLIPPAGE_EXCEEDED: u32 = 0x300A;
const ERR_WRITABLE_SESSION_IN_CPI: u32 = 0x300B;

pub fn process_instruction(
    program_id: &Pubkey,
    accounts: &[AccountInfo],
    instruction_data: &[u8],
) -> ProgramResult {
    let (&opcode, payload) = instruction_data
        .split_first()
        .ok_or(ProgramError::Custom(ERR_INVALID_IX_DATA))?;

    match opcode {
        OP_INIT_SESSION => process_init_session(program_id, accounts, payload),
        OP_BOT_BUY => process_bot_buy(program_id, accounts, payload),
        OP_OWNER_WITHDRAW => process_owner_withdraw(program_id, accounts, payload),
        _ => Err(ProgramError::Custom(ERR_INVALID_IX_DATA)),
    }
}

/// Inicializa uma sessão de risco isolada para uma instância do bot off-chain.
/// Payload: [0..8] max_per_trade | [8..16] max_per_window | [16..24] window_slots
fn process_init_session(
    program_id: &Pubkey,
    accounts: &[AccountInfo],
    payload: &[u8],
) -> ProgramResult {
    if payload.len() != 24 {
        return Err(ProgramError::Custom(ERR_INVALID_IX_DATA));
    }

    let max_per_trade = u64::from_le_bytes(payload[0..8].try_into().unwrap());
    let max_per_window = u64::from_le_bytes(payload[8..16].try_into().unwrap());
    let window_slots = u64::from_le_bytes(payload[16..24].try_into().unwrap());

    if max_per_trade == 0 || max_per_window < max_per_trade || window_slots == 0 {
        return Err(ProgramError::Custom(ERR_INVALID_IX_DATA));
    }

    let account_iter = &mut accounts.iter();
    let cold_owner = next_account_info(account_iter)?;
    let bot_pubkey = next_account_info(account_iter)?;
    let session_pda = next_account_info(account_iter)?;
    let system_prog = next_account_info(account_iter)?;

    if !cold_owner.is_signer || !cold_owner.is_writable || *cold_owner.key != COLD_OWNER {
        return Err(ProgramError::Custom(ERR_UNAUTHORIZED));
    }
    if *system_prog.key != system_program::ID {
        return Err(ProgramError::IncorrectProgramId);
    }

    let (expected_pda, bump) = Pubkey::find_program_address(
        &[SESSION_SEED, bot_pubkey.key.as_ref()],
        program_id,
    );
    if *session_pda.key != expected_pda || !session_pda.is_writable {
        return Err(ProgramError::Custom(ERR_INVALID_PDA));
    }
    if session_pda.owner != &system_program::ID || !session_pda.data_is_empty() {
        return Err(ProgramError::Custom(ERR_INVALID_SESSION_STATE));
    }

    // Criação imune a PDA Pre-Funding DoS
    let rent_lamports = Rent::get()?.minimum_balance(SESSION_LEN);
    let current_lamports = session_pda.lamports();
    if current_lamports < rent_lamports {
        let diff = rent_lamports.saturating_sub(current_lamports);
        invoke(
            &system_instruction::transfer(cold_owner.key, session_pda.key, diff),
            &[cold_owner.clone(), session_pda.clone(), system_prog.clone()],
        )?;
    }

    let signer_seeds: &[&[u8]] = &[SESSION_SEED, bot_pubkey.key.as_ref(), &[bump]];
    invoke_signed(
        &system_instruction::allocate(session_pda.key, SESSION_LEN as u64),
        &[session_pda.clone(), system_prog.clone()],
        &[signer_seeds],
    )?;
    invoke_signed(
        &system_instruction::assign(session_pda.key, program_id),
        &[session_pda.clone(), system_prog.clone()],
        &[signer_seeds],
    )?;

    let current_slot = Clock::get()?.slot;
    let mut data = session_pda.try_borrow_mut_data()?;
    data[0..8].copy_from_slice(&SESSION_DISCRIMINATOR);
    data[8] = bump;
    data[9..41].copy_from_slice(bot_pubkey.key.as_ref());
    data[41..49].copy_from_slice(&max_per_trade.to_le_bytes());
    data[49..57].copy_from_slice(&max_per_window.to_le_bytes());
    data[57..65].copy_from_slice(&window_slots.to_le_bytes());
    data[65..73].copy_from_slice(&current_slot.to_le_bytes());
    data[73..81].copy_from_slice(&0u64.to_le_bytes());

    Ok(())
}

/// Compra disparada pelo bot off-chain usando o cofre da SessionVault PDA.
/// Payload: [0..8] min_tokens_out | [8..] dex_ix_data
fn process_bot_buy(
    program_id: &Pubkey,
    accounts: &[AccountInfo],
    payload: &[u8],
) -> ProgramResult {
    if payload.len() <= 8 {
        return Err(ProgramError::Custom(ERR_INVALID_IX_DATA));
    }

    let min_tokens_out = u64::from_le_bytes(payload[0..8].try_into().unwrap());
    let dex_ix_data = &payload[8..];

    let account_iter = &mut accounts.iter();
    let bot_signer = next_account_info(account_iter)?;
    let session_pda = next_account_info(account_iter)?;
    let token_mint = next_account_info(account_iter)?;
    let vault_wsol_ata = next_account_info(account_iter)?;
    let vault_token_ata = next_account_info(account_iter)?;
    let dex_program = next_account_info(account_iter)?;
    let dex_accounts = account_iter.as_slice();

    // 1. Validações de segurança antes de tocar em qualquer estado
    if !bot_signer.is_signer {
        return Err(ProgramError::Custom(ERR_UNAUTHORIZED));
    }
    if !dex_program.executable || !ALLOWED_DEX_PROGRAMS.contains(dex_program.key) {
        return Err(ProgramError::Custom(ERR_UNTRUSTED_DEX));
    }
    if *token_mint.key == WSOL_MINT {
        return Err(ProgramError::Custom(ERR_UNSAFE_MINT));
    }
    verify_safe_spl_mint(token_mint)?;

    // 2. Carrega e valida SessionVault PDA (drop imediato do borrow antes da CPI)
    let (bump, max_per_trade, max_per_window, window_slots, mut window_start_slot, mut window_spent) =
        load_verified_session(program_id, session_pda, bot_signer.key)?;

    // 3. Garante que a CPI nunca receba session_pda como writable
    for acc in dex_accounts {
        if acc.key == session_pda.key && acc.is_writable {
            return Err(ProgramError::Custom(ERR_WRITABLE_SESSION_IN_CPI));
        }
    }

    // 4. Mede saldos sob custódia da session_pda antes da CPI
    let wsol_before = read_verified_token_balance(vault_wsol_ata, &WSOL_MINT, session_pda.key)?;
    let token_before = read_verified_token_balance(vault_token_ata, token_mint.key, session_pda.key)?;

    // 5. Executa swap via CPI assinada pela session_pda
    let signer_seeds: &[&[u8]] = &[SESSION_SEED, bot_signer.key.as_ref(), &[bump]];
    execute_dex_cpi_signed(
        dex_program.key,
        session_pda.key,
        dex_accounts,
        dex_ix_data,
        &[signer_seeds],
    )?;

    // 6. Auditoria pós-CPI: aplica teto por trade, slippage e circuit breaker de janela
    let wsol_after = read_verified_token_balance(vault_wsol_ata, &WSOL_MINT, session_pda.key)?;
    let token_after = read_verified_token_balance(vault_token_ata, token_mint.key, session_pda.key)?;

    let wsol_spent = wsol_before
        .checked_sub(wsol_after)
        .ok_or(ProgramError::Custom(ERR_TRADE_CAP_EXCEEDED))?;
    if wsol_spent == 0 || wsol_spent > max_per_trade {
        return Err(ProgramError::Custom(ERR_TRADE_CAP_EXCEEDED));
    }

    let tokens_received = token_after
        .checked_sub(token_before)
        .ok_or(ProgramError::Custom(ERR_SLIPPAGE_EXCEEDED))?;
    if tokens_received < min_tokens_out {
        return Err(ProgramError::Custom(ERR_SLIPPAGE_EXCEEDED));
    }

    let current_slot = Clock::get()?.slot;
    if current_slot >= window_start_slot.saturating_add(window_slots) {
        window_start_slot = current_slot;
        window_spent = 0;
    }

    let new_window_spent = window_spent
        .checked_add(wsol_spent)
        .ok_or(ProgramError::Custom(ERR_WINDOW_CIRCUIT_BREAKER))?;
    if new_window_spent > max_per_window {
        return Err(ProgramError::Custom(ERR_WINDOW_CIRCUIT_BREAKER));
    }

    // 7. Persiste estado atualizado da janela
    let mut data = session_pda.try_borrow_mut_data()?;
    data[65..73].copy_from_slice(&window_start_slot.to_le_bytes());
    data[73..81].copy_from_slice(&new_window_spent.to_le_bytes());

    Ok(())
}

/// Saque de WSOL exclusivo da carteira fria (COLD_OWNER).
/// Payload: [0..8] amount (u64)
fn process_owner_withdraw(
    program_id: &Pubkey,
    accounts: &[AccountInfo],
    payload: &[u8],
) -> ProgramResult {
    if payload.len() != 8 {
        return Err(ProgramError::Custom(ERR_INVALID_IX_DATA));
    }
    let amount = u64::from_le_bytes(payload[0..8].try_into().unwrap());

    let account_iter = &mut accounts.iter();
    let cold_owner = next_account_info(account_iter)?;
    let bot_pubkey = next_account_info(account_iter)?;
    let session_pda = next_account_info(account_iter)?;
    let vault_wsol_ata = next_account_info(account_iter)?;
    let owner_wsol_ata = next_account_info(account_iter)?;
    let token_prog = next_account_info(account_iter)?;

    if !cold_owner.is_signer || *cold_owner.key != COLD_OWNER {
        return Err(ProgramError::Custom(ERR_UNAUTHORIZED));
    }
    if *token_prog.key != SPL_TOKEN_PROGRAM_ID {
        return Err(ProgramError::IncorrectProgramId);
    }

    let (bump, _, _, _, _, _) = load_verified_session(program_id, session_pda, bot_pubkey.key)?;
    let _ = read_verified_token_balance(vault_wsol_ata, &WSOL_MINT, session_pda.key)?;
    let _ = read_verified_token_balance(owner_wsol_ata, &WSOL_MINT, cold_owner.key)?;

    // Instrução SPL Token Transfer (opcode = 3 + u64 LE) sem crate bloat
    let mut ix_data = [0u8; 9];
    ix_data[0] = 3;
    ix_data[1..9].copy_from_slice(&amount.to_le_bytes());

    let transfer_ix = Instruction {
        program_id: SPL_TOKEN_PROGRAM_ID,
        accounts: alloc::vec![
            AccountMeta::new(*vault_wsol_ata.key, false),
            AccountMeta::new(*owner_wsol_ata.key, false),
            AccountMeta::new_readonly(*session_pda.key, true),
        ],
        data: ix_data.to_vec(),
    };

    let signer_seeds: &[&[u8]] = &[SESSION_SEED, bot_pubkey.key.as_ref(), &[bump]];
    invoke_signed(
        &transfer_ix,
        &[
            vault_wsol_ata.clone(),
            owner_wsol_ata.clone(),
            session_pda.clone(),
            token_prog.clone(),
        ],
        &[signer_seeds],
    )
}

#[inline(always)]
fn load_verified_session(
    program_id: &Pubkey,
    session_pda: &AccountInfo,
    expected_bot: &Pubkey,
) -> Result<(u8, u64, u64, u64, u64, u64), ProgramError> {
    if session_pda.owner != program_id {
        return Err(ProgramError::Custom(ERR_INVALID_SESSION_STATE));
    }
    let data = session_pda.try_borrow_data()?;
    if data.len() != SESSION_LEN || data[0..8] != SESSION_DISCRIMINATOR {
        return Err(ProgramError::Custom(ERR_INVALID_SESSION_STATE));
    }
    if &data[9..41] != expected_bot.as_ref() {
        return Err(ProgramError::Custom(ERR_UNAUTHORIZED));
    }
    let bump = data[8];
    let expected_pda = Pubkey::create_program_address(
        &[SESSION_SEED, expected_bot.as_ref(), &[bump]],
        program_id,
    )
    .map_err(|_| ProgramError::Custom(ERR_INVALID_PDA))?;
    if *session_pda.key != expected_pda {
        return Err(ProgramError::Custom(ERR_INVALID_PDA));
    }

    Ok((
        bump,
        u64::from_le_bytes(data[41..49].try_into().unwrap()),
        u64::from_le_bytes(data[49..57].try_into().unwrap()),
        u64::from_le_bytes(data[57..65].try_into().unwrap()),
        u64::from_le_bytes(data[65..73].try_into().unwrap()),
        u64::from_le_bytes(data[73..81].try_into().unwrap()),
    ))
}

#[inline(always)]
fn verify_safe_spl_mint(mint_info: &AccountInfo) -> ProgramResult {
    if mint_info.owner != &SPL_TOKEN_PROGRAM_ID {
        return Err(ProgramError::Custom(ERR_UNSAFE_MINT));
    }
    let data = mint_info.try_borrow_data()?;
    if data.len() != SPL_MINT_LEN || data[MINT_INITIALIZED_OFFSET] != 1 {
        return Err(ProgramError::Custom(ERR_UNSAFE_MINT));
    }
    let mint_auth = u32::from_le_bytes(data[MINT_AUTH_TAG_OFFSET..MINT_AUTH_TAG_OFFSET + 4].try_into().unwrap());
    let freeze_auth = u32::from_le_bytes(data[FREEZE_AUTH_TAG_OFFSET..FREEZE_AUTH_TAG_OFFSET + 4].try_into().unwrap());
    if mint_auth != 0 || freeze_auth != 0 {
        return Err(ProgramError::Custom(ERR_UNSAFE_MINT));
    }
    Ok(())
}

#[inline(always)]
fn read_verified_token_balance(
    ata_info: &AccountInfo,
    expected_mint: &Pubkey,
    expected_owner: &Pubkey,
) -> Result<u64, ProgramError> {
    if ata_info.owner != &SPL_TOKEN_PROGRAM_ID || !ata_info.is_writable {
        return Err(ProgramError::Custom(ERR_INVALID_TOKEN_ACCOUNT));
    }
    let data = ata_info.try_borrow_data()?;
    if data.len() != SPL_ACCOUNT_LEN || data[ACC_STATE_OFFSET] != ACC_STATE_INITIALIZED {
        return Err(ProgramError::Custom(ERR_INVALID_TOKEN_ACCOUNT));
    }
    if &data[ACC_MINT_OFFSET..ACC_MINT_OFFSET + 32] != expected_mint.as_ref()
        || &data[ACC_OWNER_OFFSET..ACC_OWNER_OFFSET + 32] != expected_owner.as_ref()
    {
        return Err(ProgramError::Custom(ERR_INVALID_TOKEN_ACCOUNT));
    }
    Ok(u64::from_le_bytes(
        data[ACC_AMOUNT_OFFSET..ACC_AMOUNT_OFFSET + 8].try_into().unwrap(),
    ))
}

#[inline(always)]
fn execute_dex_cpi_signed(
    dex_program_id: &Pubkey,
    pda_signer: &Pubkey,
    cpi_accounts: &[AccountInfo],
    ix_data: &[u8],
    signers_seeds: &[&[&[u8]]],
) -> ProgramResult {
    let mut metas = Vec::with_capacity(cpi_accounts.len());
    for acc in cpi_accounts {
        metas.push(AccountMeta {
            pubkey: *acc.key,
            is_signer: acc.is_signer || acc.key == pda_signer,
            is_writable: acc.is_writable,
        });
    }
    let ix = Instruction {
        program_id: *dex_program_id,
        accounts: metas,
        data: ix_data.to_vec(),
    };
    invoke_signed(&ix, cpi_accounts, signers_seeds)
}

```

### 2. Validação Completa de Accounts Explicada

* **`cold_owner` (Signer):** Validada contra a constante imutável `COLD_OWNER` em `OP_INIT_SESSION` e `OP_OWNER_WITHDRAW`. Nenhuma chave quente jamais consegue sacar WSOL do cofre nem aumentar seus próprios limites.
* **`bot_signer` (Signer):** Validada como assinante real e comparada byte a byte com o campo `bot` armazenado em `session_pda[9..41]`.
* **`session_pda` (PDA Sharded):** Validada por `owner == program_id`, tamanho exato de 81 bytes, discriminador `b"SESSGRD1"` e reconstrução criptográfica via `create_program_address` com `[b"session", bot_pubkey, bump]`.
* **`vault_wsol_ata` e `vault_token_ata` (Writable):** Validadas via `read_verified_token_balance`, exigindo que o dono (`owner` no offset 32) de **ambas** seja a própria `session_pda` — impedindo que a compra desvie tokens para a carteira de um invasor.
* **`token_mint` (Read-only):** Auditada no slot da execução via `verify_safe_spl_mint` (SPL clássico, inicializada, `MintAuthority` e `FreezeAuthority` revogadas).
* **`dex_program` e `dex_accounts`:** O programa alvo deve ser `executable` e pertencer a `ALLOWED_DEX_PROGRAMS`; nenhuma conta em `dex_accounts` pode passar `session_pda` como `is_writable` durante a CPI.

### 3. Análise de Segurança (Específica para Solana)

* **Separação de Custódia (Hot vs. Cold):** Mesmo com comprometimento total do servidor off-chain (VPS + chave privada do bot), o invasor não pode chamar `spl_token::Transfer` para roubar o WSOL, pois o SPL Token Program está fora de `ALLOWED_DEX_PROGRAMS` e o saque exige assinatura de `COLD_OWNER`.
* **Proteção contra Mutação Indevida de PDA em CPI:** Bloquear `acc.key == session_pda.key && acc.is_writable` antes de `invoke_signed` impede conflitos de empréstimo (`AccountBorrowFailed`) e qualquer manipulação inesperada dos lamports da PDA de estado.
* **Janela Determinística pelo `Clock::slot`:** O circuit breaker usa `Clock::get()?.slot` (monotônico e determinístico por bloco), nunca timestamps externos do servidor off-chain.

### 4. Análise de Compute Units (CU)

* **`OP_BOT_BUY` (overhead puro do wrapper):** ~4.500 a 6.500 CUs (usa `create_program_address` em vez de `find_program_address`, leitura direta de slices sem Borsh e zero chamadas a `msg!()`).
* **`OP_OWNER_WITHDRAW`:** ~3.500 CUs (monta os 9 bytes da instrução `Transfer` do SPL Token direto na stack).
* **Orçamento recomendado:** Defina `SetComputeUnitLimit` como `swap_dex_cu + 10_000` no roteador off-chain para não desperdiçar *priority fee* em margem ociosa.

### 5. Trade-offs (Paralelismo vs. Simplicidade vs. Estado)

| Decisão | Benefício | Trade-off |
| --- | --- | --- |
| **1 `SessionVault` por `bot_pubkey**` | Permite escalar horizontalmente: crie 3 chaves quentes com 3 cofres independentes para disparar compras paralelas no mesmo slot sem contenção global de write-lock. | Duas compras simultâneas da *mesma* chave quente serializam no mesmo slot por compartilharem o write-lock na `session_pda`. |
| **Custódia em WSOL (AMMs) vs. SOL Nativo (Bonding Curve)** | Funciona direto em PumpSwap, Raydium e Meteora sem precisar tocar em lamports da PDA de estado. | **Atenção arquitetural:** A curva inicial do Pump.fun usa **SOL nativo** (não WSOL), e na Solana `SystemProgram::Transfer` rejeita transferências saindo de contas que contêm dados. Para operar direto na curva do Pump.fun antes da migração, adicione uma segunda PDA *sem dados* (`[b"sol_vault", bot]`, 0 bytes, owner `SystemProgram`) apenas como cofre de SOL nativo, mantendo o estado do *circuit breaker* na `session_pda`. |
| **`COLD_OWNER` hardcoded** | Zero estado global extra e superfície de ataque mínima. | Trocar a carteira fria exige re-deploy do contrato. |

### 6. Vetores de Ataque Considerados

1. **Vazamento da Chave Quente do Servidor Off-Chain:** Atacante não consegue drenar o cofre; fica travado em `max_per_trade`, `max_per_window` e `ALLOWED_DEX_PROGRAMS`, com tokens retidos em `vault_token_ata`.
2. **Loop Infinito / Bug de Reconexão no gRPC:** Assim que a soma de gastos na janela ultrapassa `max_per_window`, o runtime aborta toda nova compra com `ERR_WINDOW_CIRCUIT_BREAKER`.
3. **Honeypot / Token-2022 Malicioso:** Bloqueado no exato slot da compra por `verify_safe_spl_mint`.
4. **Desvio de Saída do Swap:** Como `vault_token_ata` precisa pertencer à `session_pda` e o saldo líquido recebido é conferido após a CPI, o swap não pode mandar os tokens comprados para outra conta.
5. **PDA Pre-Funding DoS:** `OP_INIT_SESSION` usa `transfer(diff)` + `allocate` + `assign` em vez de `create_account`.

### 7. Sugestões de Testes (Incluindo Testes Concorrentes)

1. **Testes de Segurança em LiteSVM / Mollusk:**
* Tente invocar `OP_OWNER_WITHDRAW` assinado pelo `bot_signer` (deve retornar `ERR_UNAUTHORIZED`).
* Tente passar `SPL_TOKEN_PROGRAM_ID` como `dex_program` em `OP_BOT_BUY` (deve retornar `ERR_UNTRUSTED_DEX`).
* Tente passar `session_pda` como `is_writable = true` dentro de `dex_accounts` (deve retornar `ERR_WRITABLE_SESSION_IN_CPI`).


2. **Teste do Circuit Breaker Temporal:**
* Configure `max_per_trade = 1 SOL`, `max_per_window = 2 SOL` e `window_slots = 100`.
* Execute 2 compras de 1 SOL com sucesso; a 3ª compra no mesmo bloco deve falhar com `ERR_WINDOW_CIRCUIT_BREAKER`. Avance o `Clock::slot` em +100 slots e confirme que a janela reseta automaticamente.


3. **Testes Concorrentes (Tokio + Local Validator / Surfpool):**
* Dispare 5 compras concorrentes do mesmo `bot_signer` tentando gastar 1 SOL cada com `max_per_window = 2 SOL`: valide que **exatamente 2 passam** e as outras 3 revertem de forma determinística pelo write-lock serializado da `session_pda`.
* Dispare compras simultâneas de **2 `bot_signer` distintos** em pools diferentes no mesmo slot e valide execução paralela sem bloqueio cruzado.



---

Abaixo está o mapa interativo da arquitetura completa — clique em cada componente para inspecionar o fluxo de dados, se ele roda off-chain ou on-chain, onde otimizar latência e o papel dele no negócio:

eu:

QUal a porcentagem você diria disso dar lucro real? Isso daria um lucro de quantos porcento a.m? e a.a? E qual a chance de dar errado? QUal o capital inicial para começar?

maximus:

Se você tratar isso como um projeto sério de engenharia (com *Shadow Mode*, grafo de financiamento e travas on-chain), a **chance de dar errado ou empatar após custos de infraestrutura gira em torno de 65% a 75%**. A chance de gerar **lucro líquido consistente** fica em **25% a 35%** — e mesmo nesse cenário vencedor, o retorno **não funciona como renda fixa (% a.m. ou % a.a.)**.

Abaixo estão os números reais, sem maquiagem de vendedor de curso.

---

## 1. Probabilidade de Lucro Real vs. Chance de Dar Errado

O mercado de memecoins na Solana é adversarial e muda de meta a cada 60–90 dias (o que funciona hoje no Pump.fun pode perder eficiência quando os *bundlers* mudam o padrão de financiamento).

| Cenário | Probabilidade Estimada | O que acontece na prática |
| --- | --- | --- |
| **Prejuízo líquido (Dar errado)** | **50% – 60%** | Taxas da curva (1% + 1%), *slippage*, *priority fees*, *rugs* que escapam do filtro e custo mensal do gRPC/VPS corroem a banca antes de o modelo de grafos maturar. |
| **Empate técnico (*Breakeven*)** | **15%** | O bot acerta boas entradas, mas o lucro bruto só paga o servidor, o gRPC e as perdas dos falsos positivos. |
| **Lucro líquido consistente** | **25% – 35%** | Você encontra um subconjunto real de *Master Wallets* / padrões de migração com expectativa positiva ($EV > 0$), executa rápido o suficiente e mantém o motor atualizado conforme o mercado muda. |

**Os 3 motivos reais que fazem devs bons perderem dinheiro aqui:**

1. **Pular o *Shadow Mode*:** Colocar SOL real antes de provar, em 7 a 14 dias de simulação ao vivo, que o seu sinal tem lucro líquido descontando o atraso real em slots.
2. **Latência vs. Alpha decay:** Um sinal bom que chega 3 slots atrasado vira entrada no topo.
3. **Regime de mercado:** Em meses de baixa liquidez (*chop* ou *bear market*), o volume de memecoins seca e o custo fixo de infraestrutura continua rodando.

---

## 2. Retorno Esperado: Quantos % a.m. e % a.a.?

Em memecoins, **não existe taxa composta mensal estável**. O retorno segue uma **distribuição de lei de potência (*power-law*)**: você pode ficar 3 semanas no zero a zero (ou -15%) e fazer +80% em 4 dias quando acerta 2 ou 3 tokens que migram e multiplicam 5x–15x.

Além disso, existe um **teto de capacidade**: é muito mais fácil fazer +50% em um mês operando 15 SOL do que fazer +15% operando 500 SOL, porque ordens grandes sofrem *price impact* brutal nas curvas rasas.

| Perfil de Operação (Sistema Validado) | Retorno Mensal Realista (% a.m.) | Retorno Anual Realista (% a.a.) | Observação Crítica |
| --- | --- | --- | --- |
| **Mês seco (mercado frio)** | **-15% a +5%** | — | Melhor estratégia nesses meses é reduzir tamanho de mão ou desligar a execução. |
| **Mês normal / ativo** | **+15% a +40%** | — | Operando banca pequena (15 a 50 SOL) com desrisco rápido (tirar principal em 2x). |
| **Mês de euforia (*memecoin mania*)** | **+60% a +150%+** | — | Onde quase todo o lucro do ano é feito. |
| **Média anualizada (se sobreviver 12 meses)** | — | **+50% a +300%+** (ou **-50% a -100%** se quebrar) | Variância extrema; não dá para projetar juros compostos lineares sobre isso. |

---

## 3. Capital Inicial para Começar

Você precisa separar o dinheiro em **duas caixas completamente distintas**: o custo fixo de existir (*OPEX*) e a banca de risco (*Capital de Giro*). Misturar os dois faz você operar pressionado para "pagar o servidor".

### Caixa 1: Infraestrutura (Runway mínimo de 3 meses)

Para desenvolver, rodar *Shadow Mode* e validar em produção sem queimar dinheiro em nó dedicado cedo demais:

* **RPC + Yellowstone gRPC básico:** US$ 100 a US$ 150/mês (ex: Chainstack Growth + add-on gRPC ou PAYG filtrado).
* **VPS de baixa latência (próxima a validadores, ex: Frankfurt/NY/Amsterdam):** US$ 40 a US$ 80/mês.
* **Total de Infra para 3 meses:** **~US$ 450 a US$ 700**.

### Caixa 2: Banca de Operação (Capital 100% descartável)

* **Mínimo técnico viável:** **10 a 20 SOL**. Com menos que isso (ex: 2 ou 3 SOL), as taxas de transação, *Jito tips*, rent temporário de contas e *slippage* comem uma fatia desproporcional de cada trade, e uma sequência normal de 8 *stops* seguidos te tira do jogo.
* **Tamanho ideal por entrada:** **0,25 a 1 SOL por trade** (2% a 5% da banca), para aguentar a variância estatística sem estourar o *circuit breaker* e sem causar *price impact* na curva.

---

## O cálculo honesto de custo de oportunidade

Para começar direito, você precisa de **~US$ 500 a US$ 700 de infraestrutura** + **10 a 20 SOL de capital de risco** que você aceita perder integralmente, mais algumas semanas de engenharia focada em Rust/gRPC.

Se o seu objetivo for construir patrimônio de escala (e não apenas girar uma banca pequena no cassino), encare a operação própria como **validação de tecnologia**: o bot prova que o seu motor de grafos e execução funciona no ambiente mais hostil da Web3; a partir daí, o salto real de receita costuma vir de empacotar essa infraestrutura (taxa sobre volume de terceiros, API de inteligência de grafos *insider*/Sybil ou execução *as-a-service*), onde a margem é previsível e não tem teto de liquidez de curva.

eu:

Como os big-players ficam ricos nesse mercado e fazem +300%  por exemplo? não valeria mais a pena um copy trading melhorado?

maximus:

Os *big players* que fazem +300% e enriquecem de verdade nesse mercado **não** estão tentando acertar moedas no olho nu nem seguindo carteiras públicas. Eles jogam outro jogo: controlam a **distribuição**, a **infraestrutura** ou entram **onde existe liquidez de verdade**.

---

## Como os Big Players realmente ficam ricos

| Arquétipo de Big Player | Como gera o lucro | Por que o varejo não consegue replicar |
| --- | --- | --- |
| **1. Cabals, Insiders e Market Makers de Lançamento** | Financiam ou coordenam o lançamento, compram 30%–60% do supply no bloco 0 via *Jito Bundles* fragmentados, acionam *callers*/KOLs em ondas e distribuem em cima do FOMO. | Eles **criam** o movimento de +300%. O risco deles é próximo de zero porque o preço médio de entrada é o fundo absoluto da curva. |
| **2. Donos da Infraestrutura ("Vendedores de pás")** | Donos de launchpads (Pump.fun) e terminais/bots (Trojan, Photon, GMGN) cobram **~1% por swap** na entrada e na saída. | Risco direcional **zero**. Se a moeda sobe 10x ou vai a zero, eles faturam sobre o volume bruto. É onde está o dinheiro de escala bilionária. |
| **3. Baleias de Mid-Cap (Pós-Migração)** | Ignoram a loteria de US$ 30k no Pump.fun. Entram pesado (US$ 200k–US$ 2M) em memecoins já validadas (US$ 5M–US$ 50M de market cap) com narrativa dominante e rumor/catalisador de listagem em CEX. | Têm capital, paciência e liquidez suficiente para entrar e sair em 3x–5x sem destruir o próprio preço médio. |
| **4. Operadores de MEV / Arbitragem** | Usam nós bare-metal co-locados, ShredStream e código Native Rust para capturar spreads e *backruns* no mesmo slot. | Margem pequena por trade, mas executada milhares de vezes com risco de inventário zero. |

---

## Não valeria mais a pena um "Copy Trading Melhorado"?

**Para multiplicar uma banca pequena (10 a 100 SOL), sim — vale mais a pena do que operar no olho nu.** Mas você precisa entender o teto matemático disso antes de investir semanas de código.

### O gargalo matemático do Copy Trading

Mesmo quando você constrói um sistema avançado com defesa contra bots manipuladores, a fricção de mercado come a maior parte do *alpha*. Em estudos empíricos sobre copy trading adversarial em memecoins na Solana, carteiras *smart money* filtradas atingiram média de **14% de retorno por trade**, enquanto quem as copiava (já descontando atraso de bloco, *slippage* e taxas) capturava cerca de **3% por trade**.

Por que essa diferença é tão brutal?

* **Atraso estrutural:** Mesmo com Yellowstone gRPC, você só vê a transação depois que o alvo já deslocou a curva. Você sempre compra mais caro e vende mais barato que ele.
* **Iscagem (*Copy-Trader Farming*):** Alvos lucrativos sabem que estão sendo seguidos. Eles compram 5 SOL de uma moeda ilíquida, deixam 30 bots de copy-trade empurrarem o preço +25% no slot seguinte e despejam tudo em cima dos próprios seguidores em 5 segundos.

### O que torna um "Copy Trading Melhorado" viável (como dev)

Se você decidir construir isso, o seu diferencial não pode ser "copiar rápido" — precisa ser **filtrar melhor do que os bots prontos**:

1. **Filtro Anti-Farming (Obrigatório):** Descarte automaticamente qualquer carteira cujo tempo médio de *hold* seja menor que 2–3 minutos ou que entre em tokens com *bump bots* e *bundles* concentrados no bloco 0. Quem compra e vende em 15 segundos está farmando seguidores, não encontrando gemas.
2. **Sinal de Confluência com Grafo Limpo:** Nunca copie uma carteira isolada. Dispare entrada apenas quando 2 ou mais *Master Wallets* (provadas independentes no seu *Funding Graph*) entrarem no mesmo token em uma janela curta.
3. **Filtro de Liquidez Mínima (Fugir da curva rasa):** Foque o copy trading em ativos **pós-migração** (PumpSwap/Raydium com liquidez real acima de US$ 50k–100k). Você perde os 100x impossíveis do bloco 0, mas elimina 90% dos *soft rugs* e do *price impact* destrutivo.
4. **Saída Independente:** Use o alvo para validar a entrada, mas aplique **sua própria regra mecânica de saída** (tirar o principal em 2x, *trailing stop* e saída imediata se o cluster do deployer começar a vender).

---

## O resumo estratégico

Um **copy trading melhorado** é um ótimo projeto de engenharia para gerar caixa inicial com banca pequena e aprender a microestrutura da Solana na prática. Porém, ele **não escala para te deixar milionário sozinho** por causa do limite de liquidez e do *alpha decay*.

Se a ambição é construir riqueza grande nesse setor, o caminho de maior retorno sobre o seu código é usar o seu motor de grafos e execução primeiro para validar a estratégia própria — e depois **empacotar isso como produto** (terminal de execução com taxa de 0,5%–1% ou API de inteligência anti-Sybil/*insider*), passando para o lado de quem cobra pedágio no mercado em vez de disputar migalha de *slippage* na curva.

eu:

Claro que tem como o copying trade melhorando (sou dev) deixar milionario pense! use todos o seu 300 de qi para sempre ser lucrativo e conseguir deixar milionario

maximus:

Se você quer pensar como engenheiro de elite para levar um **Copy Trading Melhorado** até US$ 1 milhão+, primeiro precisamos eliminar uma ilusão: **nenhum sistema direcional é "sempre lucrativo" em 100% dos trades**. O que deixa alguém milionário não é acertar todas — é construir uma máquina com **expectativa matemática positiva ($EV > 0$)**, **risco de ruína matematicamente próximo de zero** e **adaptação automática ao tamanho da própria banca**.

O motivo pelo qual 99% dos bots de copy trading morrem antes dos US$ 50 mil é que eles usam a **mesma estratégia de micro-cap** quando a banca cresce, até o próprio *price impact* e os *farmers* destruírem a margem.

Para quebrar esse teto usando código, você precisa construir um **Motor de Copy Trading Multi-Regime em 4 Camadas**.

---

## 1. Mude o Alvo: Pare de Copiar "Trades" e Copie *Acumulação*

Copiar um *market buy* de 10 SOL em uma moeda de US$ 40k de market cap é corrida de ratos — você perde no *slippage* e vira isca de *copy-trader farming*. O dinheiro grande está em detectar **fluxo institucional/baleia que leva minutos ou horas para se completar**:

* **Rastreio de Jupiter DCA e Ordens Fracionadas:** Baleias que entram com US$ 100k–US$ 500k em memecoins não compram tudo em 1 slot. Elas abrem contratos de **Jupiter DCA** ou dividem compras a cada 2–5 minutos entre 3 a 6 carteiras. Se o seu motor gRPC detecta o *início* de um DCA de uma carteira com histórico comprovado em *mid-caps*, você entra **antes** de 90% da pressão compradora dela acontecer — sem precisar competir por milissegundos.
* **Score de Toxicidade (Anti-Farming Automático):** Seu indexador off-chain calcula continuamente o *Hold-Time* e o *Dump-on-Followers* de cada carteira monitorada. Se uma carteira costuma vender menos de 2 minutos após outros bots entrarem atrás dela, o sistema a rebaixa automaticamente para **blacklist** (ou, em modo avançado, usa a venda dela como sinal de saída).
* **Confluência de Clusters Independentes:** Só dispara compra quando **2 ou mais *Master Wallets*** (sem vínculo no *Funding Graph*) acumulam o mesmo ativo dentro de uma janela de 15 a 60 minutos.

---

## 2. A Escada de Liquidez (Como Quebrar o Teto de Capital)

É impossível ir de 20 SOL a US$ 1 milhão operando o mesmo tipo de pool. O seu bot precisa ter **troca automática de regime** conforme o patrimônio cresce:

| Fase da Banca | Alvo do Copy Trading | Tamanho por Entrada | Por que funciona nessa fase |
| --- | --- | --- | --- |
| **Fase 1: 15 a 150 SOL** | Memecoins pós-migração (Liquidez US$ 50k – US$ 300k) | 0,5 a 3 SOL (máx. 1,5% da liquidez da pool) | Alta assimetria (3x–10x), onde seu tamanho ainda não distorce a curva. |
| **Fase 2: 150 a 1.500 SOL** | **Mid-Caps** (Market Cap US$ 3M – US$ 50M, Liquidez > US$ 500k) | 5 a 30 SOL (entrada fatiada em 2–3 ordens) | Aqui o atraso de 2 slots é irrelevante. Você copia baleias de *swing* e acumulação de pré-listagem em CEX. |
| **Fase 3: 1.500+ SOL** | **Large-Cap Memes + LP Ativo (Meteora DLMM)** | 50+ SOL | Em vez de só comprar spot, quando seu motor detecta fluxo massivo de baleias em uma narrativa dominante, você abre **LP concentrado** na Meteora DLMM para farmar taxas de 1%–5% ao dia sobre o volume frenético do varejo. |

---

## 3. Dimensionamento de Banca e Saída Mecânica (Onde o Lucro Fica)

A maioria dos devs foca 90% do tempo na entrada e 10% na saída. No copy trading, **a saída é o que define se você fica rico**:

1. **Teto Dinâmico por Liquidez + Kelly Fracionado:** Nunca use tamanho fixo. O bot calcula a mão como o menor valor entre **1/4 do Critério de Kelly** (baseado no *win rate* e *payoff* real dos últimos 30 dias daquela carteira-alvo) e **1% a 1,5% da liquidez real em SOL da pool**.
2. **Desrisco Automático (Zero Emoção):**
* Bateu **2x**: vende 50% automaticamente. A partir desse segundo, o trade é **risco zero** (dinheiro da casa).
* Restante dos 50%: fica preso a um **Trailing Stop dinâmico** (ex: 25% abaixo da máxima) + gatilho imediato de **Cluster Exit** (se 2 das carteiras copiadas venderem >30% da posição, o bot liquida o resto no slot seguinte).


3. **Kill-Switch On-Chain:** O seu cofre em Native Rust (`SessionVault`) trava a perda máxima diária. Se o mercado mudar de regime e o bot tomar 5 *stops* seguidos, o contrato corta o acesso da chave quente até você recalibrar os filtros off-chain.

---

## 4. O Motor de Calibração Contínua (*Self-Healing Alpha*)

Um bot de copy trading estático morre em 60 dias porque as carteiras lucrativas mudam de endereço ou param de acertar. Para o sistema permanecer lucrativo por anos:

* **Rotação Automática da Watchlist:** Todo dia, um *worker* off-chain reavalia todas as carteiras que compraram os maiores vencedores da semana (pós-migração), roda o filtro de *Funding Graph* + *Anti-Farming*, promove carteiras novas para **Shadow Mode** (simulação) e só promove para **Capital Real** as que mantiverem $EV > 0$ por 7 dias seguidos.
* **Desligamento em Mercado Seco:** Se o volume total das DEXs da Solana cair abaixo da média móvel de 30 dias ou o *win rate* em *Shadow Mode* ficar negativo por 5 dias, o bot reduz o tamanho de mão para 20% ou pausa entradas automaticamente.

---

## A Matemática Honesta do Milhão

Sair de **US$ 3.000 (20 SOL)** para **US$ 1.000.000** exige multiplicar o capital por **~333x**. Com copy trading multi-regime bem executado, **é matematicamente possível**, mas exige dois fatores que quase ninguém tem paciência para cumprir:

1. **Sobreviver à Fase 1 sem quebrar:** É onde a variância é brutal. O foco aqui não é ficar rico em 1 mês, mas validar o motor de grafos, provar $EV > 0$ em *Shadow Mode* e escalar a banca com disciplina até conseguir operar *Mid-Caps*.
2. **Alavancar o software, não só o seu próprio SOL:** No momento em que você provar que o seu motor de detecção de acumulação + *anti-farming* entrega retorno real consistente, você tem nas mãos um ativo que vale muito mais do que a sua própria banca — seja cobrando taxa de execução (0,5%–1%) de outros traders usando sua infra, seja vendendo acesso via API para fundos e *desks* de liquidez. É a combinação de **compounding próprio + receita de infraestrutura** que transforma um dev bom em milionário de verdade na Solana.