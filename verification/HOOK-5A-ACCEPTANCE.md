# HOOK-5A local acceptance

**Status: ACCEPTED within the reviewed local two-token IDLE-deposit scope.**

## Immutable reviewed snapshot

- Review manifest: `verification/HOOK-5A-REVIEW-MANIFEST-02.json`
- Manifest SHA-256: `10919c138cacaee9b337ceccc8cc30a1c923b0efa9a1937536a9f89c15ab1525`
- Specification review: `verification/HOOK-5A-SPEC-REVIEW-02.md`
- Specification review SHA-256: `1215ad499a0cd8d4151db186078a7d45ca36973448fe1d8f25844926e12d702b`
- Quality/security review: `verification/HOOK-5A-QUALITY-REVIEW-02.md`
- Quality/security review SHA-256: `5ce6db184d32e5ba3ca38669b7f868082bc2f683684584f01d36ae571f09f8c8`

Both independent Kimi K3.1 Pro reviews passed with zero CRITICAL or IMPORTANT findings. The quality/security review also reported zero MINOR findings.

## Verified behavior

- Custom two-token ERC20 accounting shares; no ERC-4626 claim.
- IDLE-only cash deposits with exact depositor and Router balance-delta checks.
- Independent actual and synthetic later-deposit issuance using pinned `FullMath.mulDiv` with one final floor.
- The real non-divisible NAV regression mints 100 shares, not the defective 150, and preserves holder entitlements.
- Deposit remainders are exact quoteAtomic-times-share numerator residues, not spendable quote balances.
- Inception, later deposits, fresh-generation re-inception, passive benchmark accounting, previews, events and receipts are covered.

## Execution evidence

- **190/190 Forge tests:** all 188 prior identities plus exactly two authorized repair additions.
- **77/77 Python helper tests.**
- **13/13 demo regression tests.**
- Formatting and forced Solc 0.8.26 build/sizes passed.
- Vault runtime: **10,319 bytes**; Hook **23,980**; Router **21,116**.
- **56/56** HOOK-5A/preflight/accepted-HOOK-4C2 hashes matched before and after review.
- Five independent repaired-quality adversarial probes passed with benign controls.

## Explicit residuals

This acceptance does not approve production exits, cash synchronization after owner removal, authenticated valuation marks, deployment, economic performance, publication or submission. HOOK-5B must reconcile actual Router cash and implement authenticated all-phase exits without changing the accepted deposit accounting semantics. Production exit remains **NOT_IMPLEMENTED** at this boundary.
