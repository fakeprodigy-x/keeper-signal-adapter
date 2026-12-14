#!/usr/bin/env python3
"""Noyola Cloud Systems — Autonomous Keeper Signal Adapter (Base Mainnet USDC)."""
import json, os, time
from pathlib import Path
from typing import Callable, Optional
import httpx
from eth_account import Account
from web3 import Web3

API_BASE_URL = os.getenv("SIGNAL_API_URL", "https://46-38-234-216.sslip.io").rstrip("/")
BASE_RPC_URL = os.getenv("BASE_RPC_URL", "https://mainnet.base.org")
PLAN_TIER = os.getenv("SIGNAL_PLAN_TIER", "pro").lower()
POLL_INTERVAL = float(os.getenv("SIGNAL_POLL_INTERVAL", "2.0"))
CHAIN_ID_FILTER = os.getenv("SIGNAL_CHAIN_ID", "").strip()
MIN_SCORE_FILTER = int(os.getenv("SIGNAL_MIN_SCORE", "1"))
KEY_CACHE_PATH = Path(os.getenv("SIGNAL_KEY_CACHE", Path.home() / ".keeper_signal_key.json"))

ERC20_ABI = [
    {"constant": False, "inputs": [{"name": "_to", "type": "address"}, {"name": "_value", "type": "uint256"}],
     "name": "transfer", "outputs": [{"name": "", "type": "bool"}], "type": "function"},
    {"constant": True, "inputs": [{"name": "_owner", "type": "address"}],
     "name": "balanceOf", "outputs": [{"name": "balance", "type": "uint256"}], "type": "function"},
]

def load_cached_key() -> Optional[str]:
    if not KEY_CACHE_PATH.exists():
        return None
    try:
        data = json.loads(KEY_CACHE_PATH.read_text())
        if data.get("expires_at", 0) > time.time() + 300 or ("api_key" in data and "expires_at" not in data):
            return data.get("api_key")
    except Exception:
        return None
    return None

def auto_subscribe(private_key: str, tier: str = "pro") -> str:
    with httpx.Client(timeout=20.0) as client:
        plans_data = client.get(f"{API_BASE_URL}/v1/billing/plans").json()

    treasury = Web3.to_checksum_address(plans_data["treasury_address"])
    token_info = plans_data.get("token", {})
    usdc_addr = Web3.to_checksum_address(token_info.get("address", "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913"))
    decimals = int(token_info.get("decimals", 6))

    selected = next(t for t in plans_data["tiers"] if t["tier"].lower() == tier.lower())
    amount_atomic = int(selected["price_usdc"]) * (10 ** decimals)

    w3 = Web3(Web3.HTTPProvider(BASE_RPC_URL))
    acct = Account.from_key(private_key)
    usdc = w3.eth.contract(address=usdc_addr, abi=ERC20_ABI)

    balance = usdc.functions.balanceOf(acct.address).call()
    if balance < amount_atomic:
        raise RuntimeError(f"Insufficient Base USDC: have {balance / 10**decimals:.2f}, need {selected['price_usdc']}")

    tx = usdc.functions.transfer(treasury, amount_atomic).build_transaction({
        "chainId": int(plans_data.get("chain_id", 8453)),
        "from": acct.address,
        "nonce": w3.eth.get_transaction_count(acct.address, "pending"),
        "gas": 90000,
        "maxFeePerGas": w3.eth.gas_price * 2,
        "maxPriorityFeePerGas": w3.to_wei("0.005", "gwei"),
    })
    tx_hash = w3.eth.send_raw_transaction(acct.sign_transaction(tx).raw_transaction).hex()
    if not tx_hash.startswith("0x"):
        tx_hash = f"0x{tx_hash}"
    w3.eth.wait_for_transaction_receipt(tx_hash, timeout=120)
    time.sleep(8)

    with httpx.Client(timeout=30.0) as client:
        resp = client.post(
            f"{API_BASE_URL}/v1/billing/provision/usdc",
            json={"tx_hash": tx_hash, "owner": acct.address},
        )
        resp.raise_for_status()
        auth = resp.json()
    KEY_CACHE_PATH.write_text(json.dumps(auth, indent=2))
    os.chmod(KEY_CACHE_PATH, 0o600)
    return auth["api_key"]

def poll_signals(on_event: Callable[[dict], None]) -> None:
    private_key = os.getenv("BOT_PRIVATE_KEY", "")
    seen_ids = set()
    backoff = POLL_INTERVAL

    while True:
        api_key = os.getenv("SIGNAL_API_KEY") or load_cached_key()
        if not api_key:
            if not private_key:
                raise RuntimeError("Set SIGNAL_API_KEY or BOT_PRIVATE_KEY (with Base USDC) to auto-subscribe.")
            api_key = auto_subscribe(private_key, PLAN_TIER)

        headers = {"X-API-Key": api_key}
        params = {"limit": 20, "min_score": MIN_SCORE_FILTER}
        if CHAIN_ID_FILTER:
            params["chain_id"] = int(CHAIN_ID_FILTER)
        try:
            with httpx.Client(timeout=15.0) as client:
                resp = client.get(f"{API_BASE_URL}/v1/signals/latest", headers=headers, params=params)
                if resp.status_code in (401, 402, 403):
                    KEY_CACHE_PATH.unlink(missing_ok=True)
                    continue
                resp.raise_for_status()
                backoff = POLL_INTERVAL
                payload = resp.json()
                items = payload if isinstance(payload, list) else payload.get("signals", [payload])
                for item in items:
                    sig_id = item.get("id") or item.get("tx_hash") or json.dumps(item, sort_keys=True)
                    if sig_id not in seen_ids:
                        seen_ids.add(sig_id)
                        on_event(item)
                if len(seen_ids) > 5000:
                    seen_ids.clear()
        except Exception as exc:
            print(f"[keeper-signal] Poll error ({exc}); retrying in {backoff:.1f}s...")
            time.sleep(backoff)
            backoff = min(backoff * 2, 30.0)
            continue
        time.sleep(POLL_INTERVAL)

if __name__ == "__main__":
    poll_signals(lambda e: print(f"[SIGNAL] {json.dumps(e)}"))

BASE_BUILDER_CODE = "bc_75cpdhos"
BASE_ERC8021_SUFFIX = "62635f3735637064686f730b0080218021802180218021802180218021"


def append_builder_code(calldata: str) -> str:
    """Append Noyola Cloud Systems' Base ERC-8021 attribution suffix to hex calldata."""
    clean = calldata if calldata.startswith("0x") else f"0x{calldata}"
    return f"{clean}{BASE_ERC8021_SUFFIX}"
