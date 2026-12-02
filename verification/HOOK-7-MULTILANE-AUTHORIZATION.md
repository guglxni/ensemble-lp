# HOOK-7 multilane testnet authorization record

Recorded at 2026-12-02T09:08:26Z from the user's message: "i am authorizing the other lanes too - need comprehensive deployment of the fully developed submission".

## Interpreted scope

Following the immediately preceding funding/bridge discussion, this authorizes preparation and later gated execution on:

- Ethereum Sepolia `11155111` — first liquidity-deployment lane.
- Unichain Sepolia `1301` — independent liquidity-deployment lane.
- Base Sepolia `84532` — independent liquidity-deployment lane.
- Reactive Lasna `5318007` — optional automation/monitoring lane only; not an EnsembleLP liquidity-deployment lane without a separately proven canonical Uniswap v4 surface.

This does not authorize mainnet, production funds, public repository release, organizer submission, or unreviewed Reactive fund-moving callbacks.

## Binding execution rules

1. Each liquidity lane gets separately deployed disposable test tokens, libraries, Router, canonical Scoring, freshly mined Hook, Vault, PoolKey/PoolId, position salts, epoch configuration, receipts, and finality evidence. No address, salt, inventory, Vault, or receipt is reused across chains.
2. No shared cross-chain Vault, bridge, liquidity transfer, or fund-moving coordination is added to the protocol. Operational funding bridges are separate from EnsembleLP contract logic.
3. The current HOOK-6 acceptance, deployment-design review, writer implementation reviews, chain-specific fork rehearsals, exact live read-only simulations, frozen manifests, and broadcast authorization remain mandatory for every lane.
4. Funding moves only after a reviewed route and chain-specific gas budget exist. Use the smallest practical test amounts and official routes. No transaction is implied by this record.
5. Reactive Lasna requires a separate approved automation design and lREACT budget. Read-only monitoring does not require changing EnsembleLP contracts; a callback keeper remains a separate security/testnet gate.
6. Stop on wrong chain, canonical address/runtime drift, role mismatch, occupied Hook prediction, simulation mismatch, unexpected balance delta, missing finality, or any request to use mainnet.

Current state at recording: all three Ethereum Sepolia roles are funded; Unichain, Base, and Lasna balances are zero. No bridge, deployment, signing, or broadcast has occurred under this authorization.
