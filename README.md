# Dual-Rail Hybrid (`keeper-x402-signals`) — Noyola Cloud Systems

Real-time Base & Arbitrum DeFi liquidation triggers, Morpho Blue / Beefy vault harvest readiness signals, and rolling Parquet telemetry snapshots served over two native Base Mainnet (`eip155:8453`) USDC payment rails:

1. **Rail 1 — `x402` v2 Per-Call Micropayments** (Autonomous AI agents, MCP tools, scanners)
   - `GET /v1/signals/latest` — `$0.05` (`50000` Base USDC) via `PAYMENT-SIGNATURE`
   - `GET /v1/datasets/daily-archive.parquet` — `$0.25` (`250000` Base USDC) via `PAYMENT-SIGNATURE`
2. **Rail 2 — Monthly Base USDC Subscriptions** (DeFi/DeSec keeper bot operators)
   - `GET /v1/billing/plans` — `$49/mo` Starter · `$149/mo` Pro (30-day access via `X-API-Key`)
   - `POST /v1/billing/provision/usdc` — Self-service key provisioning with a Base USDC transfer hash

## Endpoints (`https://46-38-234-216.sslip.io`)
- `GET /.well-known/x402` & `/.well-known/x402.json` — x402 v2 discovery manifest
- `GET /llms.txt` — LLM & agent discovery summary
- `GET /v1/demo` — Free sample signal payload (unauthenticated)
- `GET /v1/signals/latest` — Live signals (`X-API-Key` or `x402` Base USDC)
- `GET /v1/datasets/daily-archive.parquet` — 24h rolling Parquet dataset (`X-API-Key` or `x402` Base USDC)

## Settlement & Attribution
- **Network:** Base Mainnet (`eip155:8453`)
- **Asset:** USDC (`0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913`)
- **Treasury:** `0x46981bf6ECB5fF7F65966e90Cfd1f1D41943b8A2`
- **ERC-8021 Builder Code:** `bc_75cpdhos`

- `POST /x402/mcp` — Streamable HTTP MCP JSON-RPC 2.0 server (`get_latest_signals`, `get_daily_parquet_snapshot`)
