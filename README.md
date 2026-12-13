# Keeper Signal Adapter (fakeprodigy-x/keeper-signal-adapter)

Autonomous Python client for **Noyola Cloud Systems — Hybrid Keeper Signal API** — real-time Base (8453) and Arbitrum (42161) DeFi liquidation telemetry (`hf:alerts`), Morpho Blue / Beefy yield harvest triggers, and DeSec anomaly alerts.

## Quickstart

    pip install -r requirements.txt
    curl -s https://46-38-234-216.sslip.io/v1/demo | jq .
    export BOT_PRIVATE_KEY="0x..."
    export SIGNAL_PLAN_TIER="pro"          # "starter" (49 USDC / 60 RPM) or "pro" (149 USDC / 240 RPM)
    export BASE_RPC_URL="https://mainnet.base.org"
    python3 keeper_signal_adapter.py

## Live Endpoints

| Endpoint | Auth / Payment | Description |
| :--- | :--- | :--- |
| `GET /v1/demo` | Free | Public sample signal preview |
| `GET /v1/billing/plans` | Free | Active Base USDC tiers (49 USDC Starter / 149 USDC Pro) |
| `POST /v1/billing/provision/usdc` | `{"tx_hash", "owner"}` | Provisions an API key from a Base USDC transfer |
| `GET /v1/signals/latest` | `X-API-Key` header | Latest scored signals (`?limit=20&chain_id=8453&min_score=60`) |
| `GET /v1/signals/{chain_id}/{address}` | API Key | Targeted signal lookup by chain and contract/account |
| `POST /v1/webhooks` | API Key | Push webhook delivery (`url`, `min_risk_score`, `chain_ids`) |

## Terms of Use & Disclaimer

- **Software Telemetry Only:** Noyola Cloud Systems provides automated on-chain data feeds and JSON event streams for informational and software integration purposes only. Nothing in this repository or API constitutes financial, investment, legal, or tax advice.
- **Non-Custodial & As-Is:** Users retain sole custody of their wallets and keys. Signals are provided **AS IS** without warranty of uptime, accuracy, or trading profitability. Bot operators execute on-chain transactions solely at their own risk and gas expense.
- **Compliance:** Users are responsible for complying with all applicable laws and sanctions regulations.
