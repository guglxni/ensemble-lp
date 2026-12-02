# U4 loop/evidence runner functional design

## Objective

Provide one explicit local command that projects the current source/test manifests, runs the canonical verification commands with bounded timeouts, preserves actual exit codes and test counts, detects source changes during execution, and writes a hash-bound receipt. The runner reports `CHECKS_PASSED` or `CHECKS_FAILED`; it never grants specification, quality, protocol, deployment or economic approval.

## Owned implementation paths

- `tools/development/__init__.py`
- `tools/development/loop_runner.py`
- `tools/tests/test_loop_runner.py`
- `verification/development/` generated receipts/logs (no raw secret-scan output)

The coordinator owns the AIDLC state/audit and independent review records. Existing documentation helpers and their accepted tests are not modified.

## Command and authority

- Manual invocation only; no cron, webhook, watcher, deployment, network API, wallet, credential or chain effect.
- `python -m tools.development.loop_runner verify` runs the canonical helper, backend, frontend test/typecheck/build and documentation-audit commands with `shell=False`, explicit root containment, sanitized environment and per-command timeouts.
- `python -m tools.development.loop_runner manifest` only writes the current first-party source/test hash projection. Dependency/build directories are excluded.
- Every command uses an argv list, never command strings evaluated by a shell. Output is bounded and redacted for known credential-shaped assignments before being stored.

## Evidence and stop conditions

1. Hash every named source/test file before execution and reject missing/outside-root/symlink-escape inputs.
2. Run commands sequentially; stop on the first nonzero exit, timeout, zero-test result, unexpected skip or manifest drift. Preserve the failing exit and write a receipt; a later logging command cannot hide it.
3. Hash the same files after execution and require byte identity.
4. Record runtime, argv, cwd, start/end timestamps, exit codes, bounded stdout/stderr paths, test counts/skips, manifest hashes and unresolved protocol gates.
5. Independent spec and quality reviews remain separate coordinator-managed gates. A green runner receipt is only local execution evidence.

## TDD requirements

Use temporary synthetic commands/files to prove: missing and outside-root rejection; pre/post drift detection; nonzero and timeout stop; zero-test/skip rejection; output truncation/redaction; sanitized environment; deterministic receipt schema; no shell interpretation; and a benign complete fake-command run. Then run the real integrated command once U1–U3 are accepted.
