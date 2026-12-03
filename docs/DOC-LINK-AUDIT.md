# Documentation link audit

Command: `python3 tools/audit_docs.py --workspace`

On commit `35131ec6a2e694b5a71e173ad67e9d20686aedc2` the tool scanned 345 Markdown documents, reported 0 fixture problems, and reported 7 document problems. [Issue #4](https://github.com/guglxni/ensemble-lp/issues/4) describes 36 findings, almost all site-root links under `research/uhi11-current/captures/`. That captures directory is not in this commit. `research/uhi11-current/` contains only `ledger.json`.

The 7 findings are below. None of them is a renamed project path. Each site-root link sits inside a retained quotation of an upstream page, and the fence finding is the closing marker of a blockquoted Solidity sample whose opening marker is prefixed with `> "`. `research/artifact-origins.json` can classify captures only under `research/`, so these `verification/` quotations cannot be given an upstream origin through that file. The quoted text was left unchanged. Rewriting it would alter the retained capture in order to silence the checker.

| Document | Line | Code | Target |
|---|---|---|---|
| `verification/HOOK-7-ETHEREUM-SEPOLIA-READINESS.md` | 237 | `unbalanced_code_fences` | closing fence of the quoted Uniswap routing sample |
| `verification/HOOK-8-MULTICHAIN-REACTIVE-RESEARCH.md` | 1496 | `missing_relative_target` | `/run-a-node/arbos-releases/arbos51` |
| `verification/HOOK-8-MULTICHAIN-REACTIVE-RESEARCH.md` | 1497 | `missing_relative_target` | `/run-a-node/arbos-releases/arbos51` |
| `verification/reactive-mcp/keeper/2026-12-02T091850Z-doc-cron.md` | 51 | `missing_relative_target` | `/callback-contracts` |
| `verification/reactive-mcp/keeper/2026-12-02T091850Z-doc-requesting-callbacks.md` | 61 | `missing_relative_target` | `/callback-contracts` |
| `verification/reactive-mcp/keeper/2026-12-02T091850Z-doc-requesting-callbacks.md` | 78 | `missing_relative_target` | `/callback-contracts` |
| `verification/testnet-readiness/ethereum-sepolia/router-abi/uniswap-v4-deployments.md` | 6 | `missing_relative_target` | `/deployments.json` |

The upstream pages named beside those quotations are `https://docs.arbitrum.io/notices/fusaka-upgrade-notice.md`, `https://dev.reactive.network/reactive-contracts`, and the Uniswap v4 deployments capture. Those URLs were not rewritten.

CI still runs this audit with `continue-on-error: true`. Making the step blocking would fail on these seven findings. [Issue #4](https://github.com/guglxni/ensemble-lp/issues/4) stays open: the captures directory it names is absent, the seven remaining findings are unresolved quotations, and the CI step is not a merge gate.
