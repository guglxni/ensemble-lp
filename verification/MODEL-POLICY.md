# Model policy for this build

- User requirement: **Kimi K3.1 Pro only** for review and continued implementation.
- Coordinator model: `fw-kimi-k31-pro` on `azure-foundry`.
- Delegation configuration was changed with `hermes config set`, not hand-edited: `delegation.model=fw-kimi-k31-pro`, `delegation.provider=azure-foundry`; both values were read back successfully.
- Earlier Luna worker/review outputs remain historical evidence and are not new authorization or acceptance. The active Luna U2 worker was stopped and its partial tree preserved.
- Fresh comprehensive review `verification/KIMI-CODE-REVIEW-01.md` was completed by `fw-kimi-k31-pro` and returned REQUEST_CHANGES against 57 hash-bound baseline files.
- No implementation resumes beyond the assigned Kimi repair work until those findings are repaired and a fresh Kimi review accepts the exact changed snapshot.
