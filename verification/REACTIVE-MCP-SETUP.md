# Reactive MCP setup receipt

Date: 2026-12-02

## Configuration

Reactive MCP was added through Hermes's supported CLI, not by hand-editing configuration:

```bash
printf 'n\nY\n' | hermes mcp add reactive-mcp \
  --url https://mcp.rnk.dev/mcp --connect-timeout 60
hermes mcp test reactive-mcp
```

Verified final state:

- Server name: `reactive-mcp`
- Transport: public HTTP `https://mcp.rnk.dev/mcp`
- Authentication: none
- Tools discovered and enabled: 14/14
- Hermes configuration: `/Volumes/MacExt/Backups/dotfiles/hermes/config.yaml`
- Native Hermes tools require a new session or `/reload-mcp`; ad-hoc `mcporter` calls work in the current session.

The endpoint is used for read-only network diagnosis, documentation lookup, planning, templates and static source checks. No private key, keystore password, transaction or deployment is sent to it.

## Live read-only verification

Command:

```bash
npx --yes mcporter call \
  'https://mcp.rnk.dev/mcp.get_network_info(network: "lasna")' \
  --output json > verification/reactive-mcp/network-lasna.json
```

Observed result:

- `verdict`: `OK_NETWORK`
- `confidence`: `proven`
- Reactive Lasna chain ID: `5318007`
- System contract: `0x8888888888888888888888888888888888888888`
- Sequencer frontier advanced during the probe
- Listed testnet lanes: Ethereum Sepolia `11155111`, Base Sepolia `84532`, Unichain Sepolia `1301`, Reactive Lasna `5318007`
- Evidence SHA-256: `438f95e075a10a73567c74ad6ddd4f2c6aedd560bc9abc1d7bf3aad20c885b2d`

The server notes that its public RPC is load-balanced and capabilities can differ between requests. This probe establishes the observed network response, not application correctness, callback delivery, deployment success or a service-level guarantee.

## Current calling path

```bash
npx --yes mcporter list \
  --http-url https://mcp.rnk.dev/mcp --name reactive-mcp --schema

npx --yes mcporter call \
  'https://mcp.rnk.dev/mcp.search_docs(query: "callback proxy sender authentication")' \
  --output json
```

Before writing Reactive or callback contracts, agents must use `plan_rc`, then `get_rc_template`, then `check_rc_source`; generated code still requires local TDD and independent specification and quality/security review.
