# Azure hosting (wallet demo)

Live demo: <https://ensemblelp-web.braveocean-fbf99499.centralindia.azurecontainerapps.io>

This image serves the wallet live epoch. A visitor with no hash route lands on `#/live`. The studio at `#/studio` opens the forecast editor. The research replay and baseline comparisons are at `#/research`, and the testnet observatory is at `#/deployments`. Hosted `/api/v1/health` reports `mode: WALLET_DEMO`. The local API, with no static directory, still reports `SYNTHETIC_ONLY`.

## What is hosted, and what is not

Hosted: the React wallet page (connect, commit, reveal, and swap on the three Sepolia lanes) and the deterministic FastAPI calculator
(`/api/v1/health`, `/api/v1/demo`, `/api/v1/forecast/preview`, `/api/v1/calibration/preview`).
The browser calls the public testnet RPCs. The container does not hold a key and does not submit a transaction.

NOT hosted: no keystore, no signing inside the container, no Reactive/Lasna runner, no protocol
contracts, no `demo/` or `verification/` material. The image contains only `backend/ensemblelp`,
the pinned `backend/requirements.lock.txt`, `research/integrator/math-fixture.json` and the built
frontend. There are no secrets, no database and no persistence; nothing a visitor types into the studio is stored. The reveal salt stays in the browser.

## Architecture

```
browser --HTTPS--> Azure Container Apps (Consumption, 0.25 vCPU / 0.5 GiB, min 0 / max 2 replicas)
                     one container: uvicorn -> FastAPI
                        /api/v1/*  -> API
                        /*         -> built frontend (StaticFiles, security headers)
image pulled from Azure Container Registry (Basic) with a user-assigned managed identity (AcrPull)
```

Why a single container: the frontend calls relative `/api/...` URLs, so serving both from one origin
needs no CORS, no proxy layer and no API base URL setting. It is one image, one revision, one URL,
and it is testable locally with `ENSEMBLELP_STATIC_DIR=frontend/dist` plus `uvicorn`.
Static Web Apps plus a separate API would need linked-backend or CORS configuration for no benefit here.

Resources (resource group `rg-ensemblelp-demo`, `centralindia`, tags `project=ensemblelp`,
`hookathon=HK-UHI11-1317`, `scope=wallet-demo`): container registry (Basic), user-assigned
identity `ensemblelp-id`, Container Apps environment `ensemblelp-env` (no Log Analytics workspace),
container app `ensemblelp-web`. Defined in [`infra/azure/main.bicep`](../infra/azure/main.bicep).

## Cost

- Container App on the Consumption plan, scale to zero: inside the monthly free grant
  (180,000 vCPU-seconds, 360,000 GiB-seconds, 2M requests) for demo traffic, so about USD 0.
- Container Registry Basic: about USD 0.17/day, roughly USD 5/month. This is the only fixed cost.
- No Log Analytics, no storage, no public IP, no database.

Expect roughly USD 5/month in total. Check the Azure Cost Management blade for actuals; pricing varies by region and offer.
Trade-off: scale to zero means the first request after idle waits for a cold start (observed up to about 60 s on the very first
start; image pull dominates). To avoid it set `minReplicas: 1` in the Bicep (this leaves the free grant, a few USD/month).

## Deploy / redeploy

Prerequisites: `az login`, a subscription where you can create resources and role assignments.

```bash
az login
az account set --subscription <subscription-id>   # optional; the default subscription is used otherwise
RG=rg-ensemblelp-demo LOCATION=centralindia ./infra/azure/deploy.sh
```

The script registers `Microsoft.App` and `Microsoft.ContainerRegistry`, creates the resource group,
deploys the registry and identity, builds the image remotely with `az acr build` (no local Docker
needed), and deploys the Container App at the new tag. It archives the committed HEAD and tags the image with its first 12 hash characters. The image includes the full SHA at `/release.json`. The deployment finishes when public ingress serves the requested revision, wallet-mode health, built JavaScript and CSS, and the published judge and research guides.

The Dockerfile sets `VITE_HOSTED_DEMO=true` at build time, which switches the UI label to the hosted wording.
No credentials are stored in the repository or in GitHub; there is intentionally no CI deploy workflow
(it would need federated credentials set up in your tenant).

## Smoke test

```bash
URL=https://ensemblelp-web.braveocean-fbf99499.centralindia.azurecontainerapps.io
curl -s $URL/api/v1/health
curl -s -o /dev/null -w '%{http_code}\n' $URL/api/v1/demo
curl -s -X POST $URL/api/v1/forecast/preview -H 'content-type: application/json' \
  -d '{"schema_version":1,"forecasts":[{"curator_id":"alice","q":["0.2","0.2","0.2","0.2","0.2"],"weight":"1"}]}'
curl -s $URL/ | head -5
```

## Tear down

```bash
az group delete --name rg-ensemblelp-demo --yes --no-wait
```

This removes every resource listed above and stops all billing for them.
