# HOOK-10 monitor repair03 coordinator addendum

The coordinator independently reran the full suite without the worker's explicit scratch `TMPDIR` override and reproduced **24 failures**. All failing CLI fixtures used Python's default macOS temporary directory beneath `/var`, which is a symlink to `/private/var`. The new descriptor-contained loader correctly rejects symlinked ancestors, so the fixtures could not load their own generated bundles.

The production no-follow security check was not weakened. `CliTests.setUp` now creates its temporary directories under a symlink-free home-directory path and documents why the default `/var` path is unsuitable for these fixtures.

Final coordinator rerun:

```text
/usr/local/bin/python3 -m compileall -q tools/reactive
PASS

/usr/local/bin/python3 -m unittest discover -s tools/reactive/tests -v
Ran 120 tests in 2.205s
OK
0 skipped
```

The 16-file candidate and this environment correction are frozen in `verification/HOOK-10-MONITOR-MANIFEST-04.json`. Fresh independent specification review and quality/security review remain required. No live network, deployment, wallet, signing, or broadcast occurred.
