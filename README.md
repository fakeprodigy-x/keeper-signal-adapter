# Keeper Signal Adapter (fakeprodigy-x/keeper-signal-adapter)

Autonomous Python client for **Noyola Cloud Systems Keeper Signal API** — real-time Base and Arbitrum DeFi liquidation telemetry (`hf:alerts`), Morpho Blue / Beefy yield harvest triggers, and DeSec anomaly alerts over Server-Sent Events (SSE).

## Quickstart

    pip install -r requirements.txt
    curl -s https://46-38-234-216.sslip.io/v1/signals/delayed | jq .
    export BOT_PRIVATE_KEY="0x..."
    export SIGNAL_PLAN_TIER="pro"
    export BASE_RPC_URL="https://mainnet.base.org"
    python3 keeper_signal_adapter.py

## Endpoints

| Endpoint | Auth / Payment | Description |
| :--- | :--- | :--- |
| `GET /v1/signals/delayed` | Free | 30-second delayed JSON preview feed |
| `GET /v1/billing/plans` | Free | Active Base USDC tiers (49 USDC Starter / 149 USDC Pro) |
| `POST /v1/billing/verify-tx` | Base USDC Tx Hash | Mints a 30-day API key after 3+ Base confirmations |
| `GET /v1/signals/stream` | `Bearer <api_key>` | Real-time SSE signal stream |
| `GET /v1/signals/instant` | x402 (0.05 Base USDC) | Pay-per-call HTTP 402 endpoint for AI agents |

## Terms of Use & Disclaimer

- **Software Telemetry Only:** Noyola Cloud Systems provides automated on-chain data feeds and JSON event streams for informational and software integration purposes only. Nothing in this repository or API constitutes financial, investment, legal, or tax advice.
- **Non-Custodial & As-Is:** Users retain sole custody of their wallets and keys. Signals are provided **AS IS** without warranty of uptime, accuracy, or trading profitability. Bot operators execute on-chain transactions solely at their own risk and gas expense.
- **Compliance:** Users are responsible for complying with all applicable laws and sanctions regulations.
