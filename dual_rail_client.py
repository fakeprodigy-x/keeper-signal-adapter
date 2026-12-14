"""
Dual-Rail Hybrid Client (keeper-x402-signals) — Noyola Cloud Systems
Supports:
  Rail 1: x402 v2 per-call Base USDC micropayments ($0.05 signals, $0.25 Parquet)
  Rail 2: Monthly Base USDC subscriptions ($49 Starter / $149 Pro via X-API-Key)
Network: Base Mainnet (eip155:8453) | ERC-8021 Builder Code: bc_75cpdhos
"""

import base64
import json
import os
import secrets
import time
from typing import Any, Optional

import httpx
from eth_account import Account
from eth_account.messages import encode_typed_data

BASE_URL = os.getenv("NCS_SIGNAL_URL", "https://46-38-234-216.sslip.io")
BASE_USDC = "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913"
TREASURY = "0x46981bf6ECB5fF7F65966e90Cfd1f1D41943b8A2"
BUILDER_CODE = "bc_75cpdhos"


class DualRailSignalClient:
    def __init__(
        self,
        base_url: str = BASE_URL,
        api_key: Optional[str] = None,
        private_key: Optional[str] = None,
        timeout: float = 15.0,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key or os.getenv("NCS_API_KEY")
        self.private_key = private_key or os.getenv("AGENT_BASE_WALLET_KEY")
        self.account = Account.from_key(self.private_key) if self.private_key else None
        self.http = httpx.Client(base_url=self.base_url, timeout=timeout)

    def _sign_x402_v2(self, payment_required_b64: str) -> str:
        if not self.account:
            raise RuntimeError("Set AGENT_BASE_WALLET_KEY for automatic x402 v2 Base USDC settlement")

        terms = json.loads(base64.b64decode(payment_required_b64).decode("utf-8"))
        accept = terms["accepts"][0]
        now = int(time.time())
        nonce = "0x" + secrets.token_hex(32)

        auth = {
            "from": self.account.address,
            "to": accept["payTo"],
            "value": int(accept["amount"]),
            "validAfter": now - 30,
            "validBefore": now + int(accept.get("maxTimeoutSeconds", 300)),
            "nonce": nonce,
        }

        typed_data = {
            "types": {
                "EIP712Domain": [
                    {"name": "name", "type": "string"},
                    {"name": "version", "type": "string"},
                    {"name": "chainId", "type": "uint256"},
                    {"name": "verifyingContract", "type": "address"},
                ],
                "TransferWithAuthorization": [
                    {"name": "from", "type": "address"},
                    {"name": "to", "type": "address"},
                    {"name": "value", "type": "uint256"},
                    {"name": "validAfter", "type": "uint256"},
                    {"name": "validBefore", "type": "uint256"},
                    {"name": "nonce", "type": "bytes32"},
                ],
            },
            "primaryType": "TransferWithAuthorization",
            "domain": {
                "name": accept.get("extra", {}).get("name", "USD Coin"),
                "version": accept.get("extra", {}).get("version", "2"),
                "chainId": 8453,
                "verifyingContract": accept["asset"],
            },
            "message": auth,
        }

        signed = self.account.sign_message(encode_typed_data(full_message=typed_data))
        sig_hex = signed.signature.hex()
        if not sig_hex.startswith("0x"):
            sig_hex = "0x" + sig_hex

        payload = {
            "x402Version": 2,
            "scheme": accept["scheme"],
            "network": accept["network"],
            "payload": {
                "signature": sig_hex,
                "authorization": {
                    "from": auth["from"],
                    "to": auth["to"],
                    "value": str(auth["value"]),
                    "validAfter": str(auth["validAfter"]),
                    "validBefore": str(auth["validBefore"]),
                    "nonce": auth["nonce"],
                },
            },
            "extensions": {"builderCode": BUILDER_CODE},
        }
        return base64.b64encode(json.dumps(payload, separators=(",", ":")).encode("utf-8")).decode("utf-8")

    def _request(self, method: str, path: str, **kwargs: Any) -> httpx.Response:
        headers = dict(kwargs.pop("headers", {}))
        if self.api_key:
            headers["X-API-Key"] = self.api_key

        resp = self.http.request(method, path, headers=headers, **kwargs)
        if resp.status_code == 402 and "PAYMENT-REQUIRED" in resp.headers:
            headers["PAYMENT-SIGNATURE"] = self._sign_x402_v2(resp.headers["PAYMENT-REQUIRED"])
            resp = self.http.request(method, path, headers=headers, **kwargs)
        resp.raise_for_status()
        return resp

    def get_demo(self) -> dict[str, Any]:
        return self.http.get("/v1/demo").json()

    def get_plans(self) -> dict[str, Any]:
        return self.http.get("/v1/billing/plans").json()

    def provision_subscription(self, tx_hash: str, owner: str) -> dict[str, Any]:
        resp = self.http.post(
            "/v1/billing/provision/usdc",
            json={"tx_hash": tx_hash, "owner": owner},
        )
        resp.raise_for_status()
        data = resp.json()
        if data.get("api_key"):
            self.api_key = data["api_key"]
        return data

    def get_latest_signals(
        self, limit: int = 20, chain_id: Optional[int] = None, min_score: int = 1
    ) -> dict[str, Any]:
        params: dict[str, Any] = {"limit": limit, "min_score": min_score}
        if chain_id is not None:
            params["chain_id"] = chain_id
        return self._request("GET", "/v1/signals/latest", params=params).json()

    def download_daily_parquet(self, out_path: str = "daily-archive.parquet") -> str:
        resp = self._request("GET", "/v1/datasets/daily-archive.parquet")
        with open(out_path, "wb") as f:
            f.write(resp.content)
        return out_path

    def mcp_call(self, tool_name: str, arguments: Optional[dict[str, Any]] = None) -> dict[str, Any]:
        body = {
            "jsonrpc": "2.0",
            "id": int(time.time()),
            "method": "tools/call",
            "params": {"name": tool_name, "arguments": arguments or {}},
        }
        return self._request("POST", "/x402/mcp", json=body).json()


if __name__ == "__main__":
    client = DualRailSignalClient()
    print("Demo:", json.dumps(client.get_demo(), indent=2))
    print("Plans:", json.dumps(client.get_plans(), indent=2))
