# U1 unit-test instructions

Run from the workspace root:

```bash
python -m pytest backend/tests -q
python -m unittest discover -s tools/tests -v
```

Required named behaviors include: canonical initial aggregate centre `0.30`; deliberate change centre `0.35`; exact WAD total `1000000000000000000`; wrong bin count, malformed/nonfinite/excess-precision values, duplicate curator and invalid weight rejection; relative log score and decreasing-loss Hedge update; health/demo responses; structured API errors and explicit execution absence.

Record the actual pytest/unittest versions, collected/passed/failed/skipped counts and exit codes. Empty discovery is failure. Existing helper failures must be reported separately from backend failures; do not edit their assertions to obtain green.
