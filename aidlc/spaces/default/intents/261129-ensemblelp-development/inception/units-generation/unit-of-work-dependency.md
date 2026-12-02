# Unit-of-work dependency graph

```text
U0 contracts/design
  └── U1 backend domain + HTTP API
        └── U2 frontend shell + forecast studio
              └── U3 observation/calibration/economics/evidence views
                    └── U4 manual loop + integrated verification

U5 real v4 adapter: blocked on source/license/compiler/accounting gates
U6 wallet/testnet/deployment: blocked on U5 and new explicit authorization
```

U1–U4 are serial unit-major construction work. U5/U6 are not started and cannot be inferred from local UI labels.
