# U1 backend code-generation plan

- **Unit**: U1-backend
- **Owned source**: `backend/ensemblelp/`
- **Owned tests**: `backend/tests/`
- **Owned dependency/docs files**: `backend/requirements.txt`, `backend/README.md`
- **Forbidden edits**: canonical fixture, `tools/`, existing core specifications, frontend files, AIDLC state/audit
- **Verification**: `python -m pytest backend/tests -q` from workspace root; existing `python -m unittest discover -s tools/tests -v` must remain green
- **Review order**: fresh spec compliance, then fresh quality/security, then coordinator integration

The API contract is the authoritative task specification. Any ambiguity must stop for coordinator clarification rather than inventing fields or chain behavior.
