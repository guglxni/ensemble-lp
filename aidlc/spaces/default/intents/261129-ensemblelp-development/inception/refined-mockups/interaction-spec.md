# Interaction specification

1. Load the canonical demo with abortable fetch and visible loading/error states.
2. Edit exact decimal strings; do not silently normalize or submit.
3. Validate locally for convenience, then call the real preview endpoint.
4. Preserve the last good response during a failed request and identify the failure.
5. Mark prior results stale after edits until a new response arrives.
6. Switch diagnostic views without losing the current response or synthetic boundary.
7. Copy the exact server digest and download the exact response; report clipboard failures.
8. Keep all unavailable execution/economic states textual and accessible.

No wallet, signature, transaction, deposit, withdrawal or external submission control is part of this interaction contract.
