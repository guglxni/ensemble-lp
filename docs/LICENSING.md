# License

The repository license is the MIT License ([LICENSE](../LICENSE)).

Every Solidity file under `protocol/src` (26 files) still carries `SPDX-License-Identifier: UNLICENSED`. Those headers were not changed. Review manifests bind the exact source bytes, so replacing the identifier would make the retained hashes invalid.

`protocol/script/TestnetDemo.s.sol` already uses `SPDX-License-Identifier: MIT`. That file is a testnet script. It is not one of the retained `protocol/src` sources, and its header was left as it is.

[Issue #2](https://github.com/guglxni/ensemble-lp/issues/2) asks for the headers to be changed in one reviewed commit, the affected review manifests to be regenerated, and the specification and quality/security reviews to be re-run on the resulting hashes. This note does not do that work, and it does not close the issue.

Dependency notices stay in [protocol/NOTICE.md](../protocol/NOTICE.md) and [protocol/dependencies.lock.json](../protocol/dependencies.lock.json).
