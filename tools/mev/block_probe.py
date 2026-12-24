"""Sonda forense só leitura de blocos públicos EVM para MEV/competição (D-038).

Mede diretamente em blocos recentes via JSON-RPC público gratuito:
- frequência de arbitragens atômicas cíclicas (separadas de swaps multi-hop de usuários);
- concentração de bots (Top 1 / Top 3 / HHI);
- razão de `effectiveGasPrice` entre arbs e swaps simples (guerra de gás / PGA);
- posição no bloco (`transactionIndex`) e atraso de reversão pós-choque em pools V3/V4;
- eventos de liquidação em protocolos canônicos (Aave V3/Tydro, Morpho Blue, Compound V2).

Plano: maelstrom-docs/plans/2026-12-24-mev-etapa2-blocos.md
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import statistics as st
import sys
import time
import urllib.error
import urllib.request
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

# --- Constantes pré-registradas ---
TOPIC_SWAP_V2 = "0xd78ad95fa46c994b6551d0da85fc275fe613ce37657fb8d5e3d130840159d822"
TOPIC_SWAP_V3 = "0xc42079f94a6350d7e6235f29174924f928cc2ac818eb64fed8004e115fbcca67"
TOPIC_SWAP_V4 = "0x40e9cecb9f5f1f1c5b9c97dec2917b7ee92e57ba5563708daca94dd84ad7112f"
SWAP_TOPICS = (TOPIC_SWAP_V2, TOPIC_SWAP_V3, TOPIC_SWAP_V4)

TOPIC_TRANSFER = "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"
TOPIC_WETH_DEPOSIT = "0xe1fffcc4923d04b559f4d29a8bfc6cda04eb5b0d3c460751c2402c5c5cc9109c"
TOPIC_WETH_WITHDRAWAL = "0x7fcf532c15f0a6db0bd6d0e038bea71d30d808c7d98cb3bf7268a95bf5081b65"

TOPIC_LIQ_AAVE = "0xe413a321e8681d831f4dbccbca790d2952b56f977908e45be37335533e005286"
TOPIC_LIQ_MORPHO = "0xa4946ede45d0c6f06a0f5ce92c9ad3b4751452d2fe0e25010783bcab57a67e41"
TOPIC_LIQ_COMPOUND = "0x298637f684da70674f26509b10f07ec2fbc77a335ab1e7d6215a4b2484d8bb52"
LIQ_TOPICS = (TOPIC_LIQ_AAVE, TOPIC_LIQ_MORPHO, TOPIC_LIQ_COMPOUND)

TARGET_SWAP_BLOCKS = 2_000
MIN_VALID_BLOCKS = 500
MAX_SWAP_LOG_CALLS = 40
TARGET_LIQ_BLOCKS = 20_000
MAX_LIQ_LOG_CALLS = 25
MAX_MULTI_RECEIPTS = 60
MAX_CTRL_RECEIPTS = 30
SHOCK_TICK_DELTA = 20

PASS_MIN_ARBS_COUNT = 10
PASS_MIN_ARBS_PER_HOUR = 15.0
PASS_MAX_TOP1_SHARE = 0.70
PASS_MAX_GAS_RATIO = 3.0
PASS_MAX_TOP_BLOCK_SHARE = 0.70

STOP_LOW_ARBS_PER_HOUR = 3.0
STOP_HIGH_GAS_RATIO = 5.0
STOP_HIGH_TOP1_SHARE = 0.80
STOP_HIGH_TOP_BLOCK_SHARE = 0.80

CALL_CAP_PER_CHAIN = 200
PAUSE_S = 0.35
UA = "maelstrom-mev-block-probe/1 (read-only research)"
DEFAULT_OUT = Path("maelstrom-docs/raw/processed/2026-12-24-mev-etapa2-blocos")

CHAINS = {
    "Ink": {"rpc": "https://rpc-gel.inkonchain.com", "expected_chain_id": 57073},
    "Monad": {"rpc": "https://rpc.monad.xyz", "expected_chain_id": 143},
    "X Layer": {"rpc": "https://rpc.xlayer.tech", "expected_chain_id": 196},
}


# --- Cliente JSON-RPC só leitura ---
class RpcError(Exception):
    def __init__(self, code: Any, message: str):
        super().__init__(f"RPC {code}: {message}")
        self.code = code
        self.message = message


class RpcClient:
    def __init__(self, url: str, cap: int = CALL_CAP_PER_CHAIN, pause_s: float = PAUSE_S):
        self.url = url
        self.cap = cap
        self.pause_s = pause_s
        self.requests: list[dict[str, Any]] = []
        self._last = 0.0
        self._id = 0

    def call(self, method: str, params: list[Any], label: str = "") -> Any:
        if len(self.requests) >= self.cap:
            raise SystemExit(f"STOP {label or method}: teto de {self.cap} chamadas atingido")
        wait = self._last + self.pause_s - time.monotonic()
        if wait > 0:
            time.sleep(wait)
        self._last = time.monotonic()
        self._id += 1
        payload = json.dumps({"jsonrpc": "2.0", "id": self._id, "method": method, "params": params}).encode("utf-8")
        req = urllib.request.Request(
            self.url,
            data=payload,
            headers={"Content-Type": "application/json", "User-Agent": UA, "Accept": "application/json"},
        )
        http_status = 0
        rpc_err = None
        result = None
        for attempt in range(2):
            try:
                with urllib.request.urlopen(req, timeout=45) as resp:
                    http_status = resp.status
                    data = json.loads(resp.read().decode("utf-8"))
                    if "error" in data and data["error"] is not None:
                        rpc_err = data["error"]
                    else:
                        result = data.get("result")
                    break
            except urllib.error.HTTPError as e:
                http_status = e.code
                body = e.read().decode(errors="replace")[:200]
                rpc_err = {"http": http_status, "body": body}
                if http_status == 429:
                    self._log(method, label, http_status, rpc_err)
                    raise SystemExit(f"STOP {label or method}: HTTP 429 ({body})")
                if http_status >= 500 and attempt == 0:
                    time.sleep(3.0)
                    continue
                break
            except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError) as e:
                http_status = 599
                rpc_err = {"exc": repr(e)}
                if attempt == 0:
                    time.sleep(3.0)
                    continue
                break
        self._log(method, label, http_status, rpc_err)
        if rpc_err is not None:
            raise RpcError(rpc_err.get("code", http_status), str(rpc_err.get("message") or rpc_err))
        return result

    def _log(self, method: str, label: str, http_status: int, rpc_err: Any) -> None:
        self.requests.append({
            "n": len(self.requests) + 1,
            "method": method,
            "label": label,
            "http": http_status,
            "error": rpc_err,
            "utc": datetime.now(timezone.utc).isoformat(),
        })


# --- Decodificação pura de logs e classificação determinística ---
def _hex_int(x: str | int | None) -> int:
    if x is None:
        return 0
    if isinstance(x, int):
        return x
    s = x.strip()
    if not s or s.lower() == "0x":
        return 0
    return int(s, 16) if s.lower().startswith("0x") else int(s)


def _signed_word(word_hex: str) -> int:
    v = int(word_hex, 16)
    return v - (1 << 256) if v >= (1 << 255) else v


def pool_key_from_swap_log(log: dict[str, Any]) -> tuple[str, str]:
    """Identifica o pool único do swap (inclui PoolId para Uniswap V4)."""
    addr = str(log.get("address") or "").lower()
    topics = [str(t).lower() for t in (log.get("topics") or [])]
    if topics and topics[0] == TOPIC_SWAP_V4 and len(topics) >= 2:
        return (addr, topics[1])
    return (addr, "")


def decode_v3_v4_swap_tick_and_dir(log: dict[str, Any]) -> tuple[int, int] | None:
    """Extrai (tick, dir_sign) de eventos Swap V3/Slipstream ou V4; None para V2/malformados."""
    topics = [str(t).lower() for t in (log.get("topics") or [])]
    if not topics or topics[0] not in (TOPIC_SWAP_V3, TOPIC_SWAP_V4):
        return None
    raw = str(log.get("data") or "")
    if raw.startswith("0x"):
        raw = raw[2:]
    min_words = 6 if topics[0] == TOPIC_SWAP_V4 else 5
    if len(raw) < min_words * 64:
        return None
    amount0 = _signed_word(raw[0:64])
    tick = _signed_word(raw[4 * 64:5 * 64])
    direction = 1 if amount0 > 0 else (-1 if amount0 < 0 else 0)
    return (tick, direction)


def group_swaps_by_tx(swap_logs: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    by_tx: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for lg in swap_logs:
        txh = str(lg.get("transactionHash") or "").lower()
        if txh:
            by_tx[txh].append(lg)
    return dict(by_tx)


def split_single_and_multipool_txs(by_tx: dict[str, list[dict[str, Any]]]) -> tuple[list[str], list[str]]:
    """Separa txs de 1 único pool (controle de gás) vs. txs em ≥ 2 pools distintos."""
    single, multi = [], []
    for txh, logs in sorted(by_tx.items()):
        pools = {pool_key_from_swap_log(lg) for lg in logs}
        if len(pools) >= 2:
            multi.append(txh)
        elif len(pools) == 1 and len(logs) == 1:
            single.append(txh)
    return single, multi


def deterministic_sample(items: list[str], limit: int) -> list[str]:
    """Amostragem espaçada determinística (preserva cobertura uniforme na janela)."""
    if len(items) <= limit:
        return list(items)
    step = len(items) / limit
    return [items[int(i * step)] for i in range(limit)]


def classify_multipool_receipt(receipt: dict[str, Any]) -> dict[str, Any]:
    """Classifica um recibo multi-pool em `cyclic_arb`, `user_routed_swap`, `other_multi` ou `reverted`.

    Trata `Transfer`, `Deposit` (wrap nativo -> saída de caixa) e `Withdrawal` (unwrap -> entrada de caixa)
    para evitar falsos positivos de compras multi-hop pagas com ETH/MON nativo.
    """
    status = _hex_int(receipt.get("status"))
    tx_from = str(receipt.get("from") or "").lower()
    tx_to = str(receipt.get("to") or "").lower()
    tx_index = _hex_int(receipt.get("transactionIndex"))
    gas_used = _hex_int(receipt.get("gasUsed"))
    eff_gas_price = _hex_int(receipt.get("effectiveGasPrice"))
    block_num = _hex_int(receipt.get("blockNumber"))
    logs = receipt.get("logs") or []

    pools = set()
    swap_count = 0
    for lg in logs:
        topics = [str(t).lower() for t in (lg.get("topics") or [])]
        if topics and topics[0] in SWAP_TOPICS:
            swap_count += 1
            pools.add(pool_key_from_swap_log(lg))

    base = {
        "tx": str(receipt.get("transactionHash") or "").lower(),
        "block": block_num,
        "tx_index": tx_index,
        "from": tx_from,
        "to": tx_to,
        "status": status,
        "gas_used": gas_used,
        "effective_gas_price": eff_gas_price,
        "gas_cost_native": (gas_used * eff_gas_price) / 1e18,
        "swap_count": swap_count,
        "distinct_pools": len(pools),
    }
    if status != 1:
        return base | {"kind": "reverted", "profit_tokens": {}}

    actors = {a for a in (tx_from, tx_to) if a and a != "0x0000000000000000000000000000000000000000"}
    in_actors: dict[str, int] = defaultdict(int)
    out_actors: dict[str, int] = defaultdict(int)
    pool_in: dict[str, int] = defaultdict(int)
    pool_out: dict[str, int] = defaultdict(int)
    net_all: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    pool_addrs = {p[0] for p in pools}
    has_v4 = any(
        (lg.get("topics") or [""])[0].lower() == TOPIC_SWAP_V4
        for lg in logs
    )

    for lg in logs:
        topics = [str(t).lower() for t in (lg.get("topics") or [])]
        if not topics:
            continue
        t0 = topics[0]
        token = str(lg.get("address") or "").lower()
        raw_data = str(lg.get("data") or "0x0")
        if t0 == TOPIC_TRANSFER and len(topics) == 3:
            src = "0x" + topics[1][-40:]
            dst = "0x" + topics[2][-40:]
            val = _hex_int(raw_data)
            if val <= 0:
                continue
            net_all[src][token] -= val
            net_all[dst][token] += val
            if dst in pool_addrs:
                pool_in[token] += val
            if src in pool_addrs:
                pool_out[token] += val
            in_src, in_dst = src in actors, dst in actors
            if in_dst and not in_src:
                in_actors[token] += val
            elif in_src and not in_dst:
                out_actors[token] += val
        elif t0 == TOPIC_WETH_DEPOSIT and len(topics) >= 2:
            val = _hex_int(raw_data)
            if val <= 0:
                continue
            # Caller pagou moeda nativa para cunhar WETH/WMON no fluxo (saída real de caixa)
            out_actors[token] += val
            net_all[tx_from][token] -= val
        # Nota: `Withdrawal` apenas converte WETH/WMON já recebido via Transfer em moeda nativa
        # (fluxo líquido zero no par WETH+nativo; somá-lo novamente duplicaria o valor).

    toks_actor = set(in_actors) | set(out_actors)
    net_actors = {tok: in_actors[tok] - out_actors[tok] for tok in toks_actor}
    pos_actor = {tok: v for tok, v in net_actors.items() if v > 0}
    neg_actor = {tok: v for tok, v in net_actors.items() if v < 0}

    # Ciclo ERC-20 fechado estrito em {from, to}: o MESMO token saiu (>0) e voltou maior (in > out),
    # sem déficit em nenhum outro token (imune a compras com ETH/MON nativo na Uniswap V4).
    closed_pos = {tok: v for tok, v in pos_actor.items() if out_actors[tok] > 0 and in_actors[tok] > out_actors[tok]}
    if len(pools) >= 2 and closed_pos and not neg_actor:
        return base | {"kind": "cyclic_arb", "profit_tokens": {k: str(v) for k, v in closed_pos.items()}}

    if pos_actor and not neg_actor and has_v4:
        return base | {"kind": "native_v4_unverified", "profit_tokens": {}}

    if neg_actor and pos_actor:
        return base | {"kind": "user_routed_swap", "profit_tokens": {}}

    # Diagnóstico: ciclo ERC-20 fechado cujo lucro foi enviado a tesouraria terceira
    # (zero déficit líquido em não-pools e token de lucro circulou nos dois sentidos pelos pools).
    ext_pos: dict[str, int] = defaultdict(int)
    ext_neg = False
    for addr, tmap in net_all.items():
        if addr in pool_addrs or addr == "0x0000000000000000000000000000000000000000":
            continue
        for tok, v in tmap.items():
            if v < 0:
                ext_neg = True
            elif v > 0 and pool_in[tok] > 0 and pool_out[tok] > 0:
                ext_pos[f"{addr}:{tok}"] += v
    if len(pools) >= 2 and ext_pos and not ext_neg:
        return base | {"kind": "other_multi_third_party_profit", "profit_tokens": {k: str(v) for k, v in ext_pos.items()}}

    return base | {"kind": "other_multi", "profit_tokens": {}}


def compute_post_shock_reversal_lags(swap_logs: list[dict[str, Any]], shock_ticks: int = SHOCK_TICK_DELTA) -> dict[str, Any]:
    """Mede atraso em blocos até um swap em direção oposta após choques de `≥ shock_ticks` em pools V3/V4."""
    by_pool: dict[tuple[str, str], list[tuple[int, int, int, int]]] = defaultdict(list)
    for lg in swap_logs:
        dec = decode_v3_v4_swap_tick_and_dir(lg)
        if dec is None:
            continue
        tick, direction = dec
        if direction == 0:
            continue
        pk = pool_key_from_swap_log(lg)
        by_pool[pk].append((_hex_int(lg.get("blockNumber")), _hex_int(lg.get("logIndex")), tick, direction))

    lags: list[int] = []
    unreversed = 0
    for pk, evs in by_pool.items():
        evs.sort()
        for i in range(1, len(evs)):
            b_prev, _, t_prev, _ = evs[i - 1]
            b_cur, _, t_cur, d_cur = evs[i]
            if abs(t_cur - t_prev) < shock_ticks:
                continue
            found = None
            for j in range(i + 1, len(evs)):
                b_next, _, _, d_next = evs[j]
                if d_next == -d_cur:
                    found = b_next - b_cur
                    break
            if found is not None:
                lags.append(found)
            else:
                unreversed += 1
    if not lags:
        return {"shocks": unreversed, "reversed": 0, "unreversed": unreversed, "same_block_share": None, "median_lag_blocks": None}
    return {
        "shocks": len(lags) + unreversed,
        "reversed": len(lags),
        "unreversed": unreversed,
        "same_block_share": sum(x == 0 for x in lags) / len(lags),
        "median_lag_blocks": st.median(lags),
        "p75_lag_blocks": sorted(lags)[int(0.75 * (len(lags) - 1))],
    }


def summarize_chain_probe(
    chain: str,
    chain_id: int,
    block_time_s: float,
    swap_blocks_scanned: int,
    swap_logs: list[dict[str, Any]],
    multi_receipts: list[dict[str, Any]],
    ctrl_receipts: list[dict[str, Any]],
    liq_blocks_scanned: int,
    liq_logs: list[dict[str, Any]],
    total_multi_txs: int,
) -> dict[str, Any]:
    """Consolida métricas determinísticas e aplica o critério pré-registrado de D-038."""
    hours_swap = (swap_blocks_scanned * block_time_s) / 3600.0 if block_time_s > 0 else 0.0
    hours_liq = (liq_blocks_scanned * block_time_s) / 3600.0 if block_time_s > 0 else 0.0

    classified = [classify_multipool_receipt(r) for r in multi_receipts]
    kinds = Counter(c["kind"] for c in classified)
    arbs = [c for c in classified if c["kind"] == "cyclic_arb"]
    third_party = [c for c in classified if c["kind"] == "other_multi_third_party_profit"]

    sample_scale = (total_multi_txs / len(multi_receipts)) if multi_receipts else 1.0
    est_arbs_total = len(arbs) * sample_scale
    arbs_per_hour = (est_arbs_total / hours_swap) if hours_swap > 0 else 0.0

    # Concentração por bot (usando tx.to se for contrato, senão tx.from)
    bot_counts = Counter((a["to"] or a["from"]) for a in arbs)
    eoa_counts = Counter(a["from"] for a in arbs)
    n_arbs = len(arbs)
    top1_share = (bot_counts.most_common(1)[0][1] / n_arbs) if n_arbs else None
    top3_share = (sum(v for _, v in bot_counts.most_common(3)) / n_arbs) if n_arbs else None
    hhi = sum((v / n_arbs) ** 2 for v in bot_counts.values()) if n_arbs else None

    arb_gas = [a["effective_gas_price"] for a in arbs if a["effective_gas_price"] > 0]
    ctrl_gas = [_hex_int(r.get("effectiveGasPrice")) for r in ctrl_receipts if _hex_int(r.get("effectiveGasPrice")) > 0]
    arb_gas_med = st.median(arb_gas) if arb_gas else None
    ctrl_gas_med = st.median(ctrl_gas) if ctrl_gas else None
    gas_ratio = (arb_gas_med / ctrl_gas_med) if (arb_gas_med and ctrl_gas_med) else None
    arb_gas_p90 = sorted(arb_gas)[int(0.9 * (len(arb_gas) - 1))] if arb_gas else None

    tx_idxs = [a["tx_index"] for a in arbs]
    top_block_share = (sum(i <= 1 for i in tx_idxs) / len(tx_idxs)) if tx_idxs else None
    tx_idx_med = st.median(tx_idxs) if tx_idxs else None

    shocks = compute_post_shock_reversal_lags(swap_logs)

    # Liquidações
    liq_by_proto = Counter()
    liq_callers = Counter()
    for lg in liq_logs:
        t0 = str((lg.get("topics") or [""])[0]).lower()
        if t0 == TOPIC_LIQ_AAVE:
            liq_by_proto["aave_v3_or_fork"] += 1
            raw = str(lg.get("data") or "")[2:]
            if len(raw) >= 3 * 64:
                liq_callers["0x" + raw[2 * 64 + 24:3 * 64].lower()] += 1
        elif t0 == TOPIC_LIQ_MORPHO:
            liq_by_proto["morpho_blue"] += 1
            topics = lg.get("topics") or []
            if len(topics) >= 3:
                liq_callers["0x" + str(topics[2])[-40:].lower()] += 1
        elif t0 == TOPIC_LIQ_COMPOUND:
            liq_by_proto["compound_v2"] += 1
            raw = str(lg.get("data") or "")[2:]
            if len(raw) >= 64:
                liq_callers["0x" + raw[24:64].lower()] += 1

    # Veredito pré-registrado
    if swap_blocks_scanned < MIN_VALID_BLOCKS:
        verdict = "INCONCLUSIVO"
        verdict_reason = f"amostra insuficiente ({swap_blocks_scanned} < {MIN_VALID_BLOCKS} blocos)"
    elif (arbs_per_hour < STOP_LOW_ARBS_PER_HOUR and len(liq_logs) == 0):
        verdict = "PARAR"
        verdict_reason = f"fluxo muito baixo ({arbs_per_hour:.1f} arbs/h e 0 liquidações)"
    elif gas_ratio is not None and gas_ratio > STOP_HIGH_GAS_RATIO:
        verdict = "PARAR"
        verdict_reason = f"guerra extrema de gás (razão {gas_ratio:.2f}x > {STOP_HIGH_GAS_RATIO}x)"
    elif (
        top1_share is not None
        and top_block_share is not None
        and top1_share > STOP_HIGH_TOP1_SHARE
        and top_block_share > STOP_HIGH_TOP_BLOCK_SHARE
    ):
        verdict = "PARAR"
        verdict_reason = f"monopólio de topo de bloco (top1={top1_share:.0%}, idx<=1={top_block_share:.0%})"
    else:
        c_flow = n_arbs >= PASS_MIN_ARBS_COUNT or arbs_per_hour >= PASS_MIN_ARBS_PER_HOUR
        c_comp = (
            top1_share is not None
            and top1_share <= PASS_MAX_TOP1_SHARE
            and (gas_ratio is None or gas_ratio <= PASS_MAX_GAS_RATIO)
        )
        med_lag = shocks.get("median_lag_blocks")
        c_pos = (
            (top_block_share is not None and top_block_share <= PASS_MAX_TOP_BLOCK_SHARE)
            or (med_lag is not None and med_lag >= 1)
        )
        if c_flow and c_comp and c_pos:
            verdict = "PASSAR"
            verdict_reason = "fluxo real, competição respirável e janela não travada no topo"
        else:
            verdict = "INCONCLUSIVO"
            verdict_reason = f"intermediário (flow={c_flow}, comp={c_comp}, pos={c_pos}, 3p={len(third_party)})"

    return {
        "chain": chain,
        "chain_id": chain_id,
        "block_time_s": round(block_time_s, 3),
        "swap_window": {
            "blocks": swap_blocks_scanned,
            "hours": round(hours_swap, 3),
            "total_swap_logs": len(swap_logs),
            "total_multipool_txs": total_multi_txs,
            "receipts_checked": len(multi_receipts),
            "ctrl_receipts_checked": len(ctrl_receipts),
        },
        "classification": dict(kinds),
        "arbs": {
            "confirmed_in_sample": n_arbs,
            "estimated_in_window": round(est_arbs_total, 1),
            "estimated_per_hour": round(arbs_per_hour, 2),
            "third_party_profit_in_sample": len(third_party),
            "unique_bot_contracts": len(bot_counts),
            "unique_bot_eoas": len(eoa_counts),
            "top1_share": round(top1_share, 4) if top1_share is not None else None,
            "top3_share": round(top3_share, 4) if top3_share is not None else None,
            "hhi": round(hhi, 4) if hhi is not None else None,
            "top_bots": bot_counts.most_common(5),
        },
        "gas_and_position": {
            "arb_gas_med_gwei": round(arb_gas_med / 1e9, 6) if arb_gas_med else None,
            "arb_gas_p90_gwei": round(arb_gas_p90 / 1e9, 6) if arb_gas_p90 else None,
            "ctrl_gas_med_gwei": round(ctrl_gas_med / 1e9, 6) if ctrl_gas_med else None,
            "gas_ratio_med": round(gas_ratio, 3) if gas_ratio is not None else None,
            "tx_index_median": tx_idx_med,
            "top_block_idx_le_1_share": round(top_block_share, 4) if top_block_share is not None else None,
            "arb_gas_cost_median_native": round(st.median([a["gas_cost_native"] for a in arbs]), 8) if arbs else None,
        },
        "post_shock_reversals": shocks,
        "liquidations": {
            "blocks": liq_blocks_scanned,
            "hours": round(hours_liq, 2),
            "total": len(liq_logs),
            "by_protocol": dict(liq_by_proto),
            "unique_liquidators": len(liq_callers),
            "top_liquidators": liq_callers.most_common(5),
        },
        "verdict": verdict,
        "verdict_reason": verdict_reason,
    }


# --- Coleta adaptativa por chain ---
def probe_chain(name: str, rpc_url: str, expected_chain_id: int, out_dir: Path) -> dict[str, Any]:
    client = RpcClient(rpc_url)
    raw_dir = out_dir / "raw" / name.lower().replace(" ", "_")
    raw_dir.mkdir(parents=True, exist_ok=True)

    cid = _hex_int(client.call("eth_chainId", [], f"{name}:chainId"))
    if cid != expected_chain_id:
        raise SystemExit(f"STOP {name}: chainId esperado {expected_chain_id}, recebido {cid}")

    latest = _hex_int(client.call("eth_blockNumber", [], f"{name}:blockNumber"))
    b_now = client.call("eth_getBlockByNumber", [hex(latest), False], f"{name}:block_now")
    b_old = client.call("eth_getBlockByNumber", [hex(max(1, latest - 200)), False], f"{name}:block_old")
    dt = _hex_int(b_now["timestamp"]) - _hex_int(b_old["timestamp"])
    block_time_s = max(dt / 200.0, 0.05)

    # Descobre o maior lote aceito por eth_getLogs em Swaps
    chunk = 100
    for cand in (500, 200, 100, 50, 20, 10):
        try:
            client.call(
                "eth_getLogs",
                [{"fromBlock": hex(latest - cand + 1), "toBlock": hex(latest), "topics": [list(SWAP_TOPICS)]}],
                f"{name}:probe_chunk_{cand}",
            )
            chunk = cand
            break
        except RpcError:
            continue

    n_chunks = min(MAX_SWAP_LOG_CALLS, max(1, (TARGET_SWAP_BLOCKS + chunk - 1) // chunk))
    swap_blocks = min(TARGET_SWAP_BLOCKS, n_chunks * chunk)
    start_swap = max(1, latest - swap_blocks + 1)

    swap_logs: list[dict[str, Any]] = []
    cur = start_swap
    idx = 0
    while cur <= latest and idx < MAX_SWAP_LOG_CALLS:
        hi = min(latest, cur + chunk - 1)
        try:
            part = client.call(
                "eth_getLogs",
                [{"fromBlock": hex(cur), "toBlock": hex(hi), "topics": [list(SWAP_TOPICS)]}],
                f"{name}:swaps_{idx}",
            )
            swap_logs.extend(part or [])
            cur = hi + 1
            idx += 1
        except RpcError:
            if chunk <= 10:
                break
            chunk = max(10, chunk // 2)
            continue

    actual_swap_blocks = max(0, (cur - 1) - start_swap + 1) if cur > start_swap else 0

    by_tx = group_swaps_by_tx(swap_logs)
    single_txs, multi_txs = split_single_and_multipool_txs(by_tx)
    multi_pick = deterministic_sample(multi_txs, MAX_MULTI_RECEIPTS)
    ctrl_pick = deterministic_sample(single_txs, MAX_CTRL_RECEIPTS)

    multi_receipts: list[dict[str, Any]] = []
    for i, txh in enumerate(multi_pick):
        r = client.call("eth_getTransactionReceipt", [txh], f"{name}:multi_rcpt_{i}")
        if isinstance(r, dict):
            multi_receipts.append(r)

    ctrl_receipts: list[dict[str, Any]] = []
    for i, txh in enumerate(ctrl_pick):
        r = client.call("eth_getTransactionReceipt", [txh], f"{name}:ctrl_rcpt_{i}")
        if isinstance(r, dict):
            ctrl_receipts.append(r)

    # Janela longa de liquidações (tópicos raros -> tenta lotes maiores primeiro)
    liq_chunk = chunk
    for cand in (2000, 1000, 500, 200, 100):
        if cand <= chunk:
            liq_chunk = chunk
            break
        try:
            client.call(
                "eth_getLogs",
                [{"fromBlock": hex(max(1, latest - cand + 1)), "toBlock": hex(latest), "topics": [list(LIQ_TOPICS)]}],
                f"{name}:probe_liq_{cand}",
            )
            liq_chunk = cand
            break
        except RpcError:
            continue

    n_liq_chunks = min(MAX_LIQ_LOG_CALLS, max(1, (TARGET_LIQ_BLOCKS + liq_chunk - 1) // liq_chunk))
    liq_blocks = min(TARGET_LIQ_BLOCKS, n_liq_chunks * liq_chunk)
    start_liq = max(1, latest - liq_blocks + 1)
    liq_logs: list[dict[str, Any]] = []
    cur_l = start_liq
    l_idx = 0
    while cur_l <= latest and l_idx < MAX_LIQ_LOG_CALLS and len(client.requests) < client.cap - 1:
        hi_l = min(latest, cur_l + liq_chunk - 1)
        try:
            part = client.call(
                "eth_getLogs",
                [{"fromBlock": hex(cur_l), "toBlock": hex(hi_l), "topics": [list(LIQ_TOPICS)]}],
                f"{name}:liqs_{l_idx}",
            )
            liq_logs.extend(part or [])
            cur_l = hi_l + 1
            l_idx += 1
        except RpcError:
            break
    actual_liq_blocks = max(0, (cur_l - 1) - start_liq + 1) if cur_l > start_liq else 0

    for fname, obj in (
        ("swap_logs", swap_logs),
        ("multi_receipts", multi_receipts),
        ("ctrl_receipts", ctrl_receipts),
        ("liq_logs", liq_logs),
    ):
        with gzip.open(raw_dir / f"{fname}.json.gz", "wt", encoding="utf-8") as f:
            json.dump(obj, f)

    summary = summarize_chain_probe(
        chain=name,
        chain_id=cid,
        block_time_s=block_time_s,
        swap_blocks_scanned=actual_swap_blocks,
        swap_logs=swap_logs,
        multi_receipts=multi_receipts,
        ctrl_receipts=ctrl_receipts,
        liq_blocks_scanned=actual_liq_blocks,
        liq_logs=liq_logs,
        total_multi_txs=len(multi_txs),
    )
    summary["latest_block"] = latest
    summary["swap_chunk_size"] = chunk
    summary["liq_chunk_size"] = liq_chunk
    summary["rpc_calls"] = len(client.requests)
    return {"summary": summary, "requests": client.requests}


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda: f.read(65536), b""):
            h.update(b)
    return h.hexdigest()


def run_all(targets: list[str], out_dir: Path) -> dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    results: dict[str, Any] = {}
    all_reqs: dict[str, list[dict[str, Any]]] = {}
    for name in targets:
        cfg = CHAINS[name]
        print(f"== Sonda {name} ({cfg['rpc']}) ==", flush=True)
        try:
            r = probe_chain(name, cfg["rpc"], cfg["expected_chain_id"], out_dir)
            results[name] = r["summary"]
            all_reqs[name] = r["requests"]
            print(f"   -> {r['summary']['verdict']}: {r['summary']['verdict_reason']} ({r['summary']['rpc_calls']} calls)", flush=True)
        except Exception as e:
            results[name] = {"chain": name, "error": repr(e), "verdict": "INCONCLUSIVO"}
            all_reqs[name] = []
            print(f"   -> ERRO {name}: {e}", flush=True)

    # Reserva X Layer só se algum dos 2 alvos principais falhou com erro ou < MIN_VALID_BLOCKS
    if set(targets) == {"Ink", "Monad"}:
        failed_primary = [
            n for n in targets
            if "error" in results[n] or (results[n].get("swap_window", {}).get("blocks", 0) < MIN_VALID_BLOCKS)
        ]
        if failed_primary:
            name = "X Layer"
            cfg = CHAINS[name]
            print(f"== Reserva {name} (por falha/amostra curta em {failed_primary}) ==", flush=True)
            try:
                r = probe_chain(name, cfg["rpc"], cfg["expected_chain_id"], out_dir)
                results[name] = r["summary"]
                all_reqs[name] = r["requests"]
            except Exception as e:
                results[name] = {"chain": name, "error": repr(e), "verdict": "INCONCLUSIVO"}
                all_reqs[name] = []

    raw_files = {}
    for p in sorted((out_dir / "raw").glob("*/*.json.gz")):
        rel = str(p.relative_to(out_dir)).replace("\\", "/")
        raw_files[rel] = {"bytes": p.stat().st_size, "sha256": _sha256_file(p)}

    utc = datetime.now(timezone.utc).isoformat()
    payload = {"utc": utc, "chains": results}
    (out_dir / "analysis.json").write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    (out_dir / "requests.json").write_text(json.dumps(all_reqs, indent=2, ensure_ascii=False), encoding="utf-8")
    (out_dir / "manifest.json").write_text(json.dumps({"utc": utc, "files": raw_files}, indent=2), encoding="utf-8")
    return payload


def analyze_offline_dir(out_dir: Path) -> dict[str, Any]:
    """Reanalisa 100% offline todas as chains já gravadas em `out_dir/raw/` (zero RPC)."""
    prev_path = out_dir / "analysis.json"
    prev_chains = json.loads(prev_path.read_text(encoding="utf-8")).get("chains", {}) if prev_path.exists() else {}
    # Tempos de bloco conhecidos por chain (fallback caso a chain anterior tenha falhado antes de gravar block_time_s)
    default_bt = {"Ink": 1.0, "Monad": 0.305, "X Layer": 1.0}
    results: dict[str, Any] = {}
    for name, cfg in CHAINS.items():
        slug = name.lower().replace(" ", "_")
        raw_dir = out_dir / "raw" / slug
        if not (raw_dir / "swap_logs.json.gz").exists():
            continue
        load = lambda fn: json.loads(gzip.open(raw_dir / f"{fn}.json.gz", "rt", encoding="utf-8").read())
        swap_logs = load("swap_logs")
        multi_rcpts = load("multi_receipts")
        ctrl_rcpts = load("ctrl_receipts")
        liq_logs = load("liq_logs")
        prev = prev_chains.get(name, {})
        bt = float(prev.get("block_time_s") or default_bt.get(name, 1.0))
        swap_blocks = int((prev.get("swap_window") or {}).get("blocks") or 0)
        if swap_blocks == 0 and swap_logs:
            bnums = [_hex_int(lg.get("blockNumber")) for lg in swap_logs]
            swap_blocks = max(bnums) - min(bnums) + 1
            # Como o coletor varreu TARGET_SWAP_BLOCKS = 2000 blocos (múltiplo de chunk), usa 2000 se cobriu > 1900
            if swap_blocks >= 1900:
                swap_blocks = TARGET_SWAP_BLOCKS
        liq_blocks = int((prev.get("liquidations") or {}).get("blocks") or 2500)
        _, multi_txs = split_single_and_multipool_txs(group_swaps_by_tx(swap_logs))
        summary = summarize_chain_probe(
            chain=name,
            chain_id=cfg["expected_chain_id"],
            block_time_s=bt,
            swap_blocks_scanned=swap_blocks,
            swap_logs=swap_logs,
            multi_receipts=multi_rcpts,
            ctrl_receipts=ctrl_rcpts,
            liq_blocks_scanned=liq_blocks,
            liq_logs=liq_logs,
            total_multi_txs=len(multi_txs),
        )
        for k in ("latest_block", "swap_chunk_size", "liq_chunk_size", "rpc_calls"):
            if k in prev:
                summary[k] = prev[k]
        results[name] = summary

    utc = datetime.now(timezone.utc).isoformat()
    payload = {"utc": utc, "chains": results}
    (out_dir / "analysis.json").write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return payload


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--chains", nargs="+", default=["Ink", "Monad"], choices=list(CHAINS))
    ap.add_argument("--out-dir", type=Path, default=DEFAULT_OUT)
    ap.add_argument("--offline", action="store_true")
    args = ap.parse_args(argv)
    res = analyze_offline_dir(args.out_dir) if args.offline else run_all(args.chains, args.out_dir)
    print(json.dumps(res, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
