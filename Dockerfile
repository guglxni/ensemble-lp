# Hosted wallet demo: built frontend + FastAPI API. The browser may call public testnet RPCs.
# The image contains no keystore, private key, or secret. See docs/DEPLOY-AZURE.md.
# Azure is not updated by a pull request. After merge: RG=rg-ensemblelp-demo LOCATION=centralindia ./infra/azure/deploy.sh

FROM node:22-slim AS frontend
WORKDIR /app/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --ignore-scripts
COPY frontend/ ./
ENV VITE_HOSTED_DEMO=true
ARG SOURCE_REVISION=development
RUN npx vite build --config vite.config.ts && node -e "require('node:fs').writeFileSync('dist/release.json', JSON.stringify({revision: process.env.SOURCE_REVISION}))"

FROM python:3.13-slim AS runtime
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    ENSEMBLELP_STATIC_DIR=/app/static
WORKDIR /app
COPY backend/requirements.lock.txt backend/requirements.lock.txt
RUN pip install -r backend/requirements.lock.txt
COPY backend/ensemblelp backend/ensemblelp
COPY research/integrator/math-fixture.json research/integrator/math-fixture.json
COPY README.md MATH.md SECURITY.md ARCHITECTURE.md LICENSE UI-UX.md ./
COPY docs/RESEARCH-STUDIO.md docs/JUDGE_GUIDE.md docs/LIVE_SYSTEM.md docs/TESTNET.md docs/EVIDENCE.md docs/REPRODUCE.md docs/RESEARCH-FOUNDATIONS.md docs/RESEARCH-LINK-CHECK.md docs/FRONTEND-BACKEND-MAPPING.md docs/README.md docs/
COPY docs/agents/RESEARCH-STACK-IMPLEMENTATION-PLAN.md docs/agents/
COPY docs/development/API-CONTRACT.md docs/development/
COPY --from=frontend /app/frontend/dist /app/static
RUN useradd --system --uid 10001 --no-create-home appuser
USER 10001
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
  CMD ["python", "-c", "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8000/api/v1/health', timeout=2).status == 200 else 1)"]
CMD ["uvicorn", "backend.ensemblelp.api:app", "--host", "0.0.0.0", "--port", "8000", "--no-server-header"]
