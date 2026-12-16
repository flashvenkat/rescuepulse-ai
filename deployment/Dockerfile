# RescuePulse AI — Clean Multi-Stage Budget Deployment Container
# Built with fail-closed non-root runtime and zero WASM / raw dataset bloat.

FROM node:20-slim AS frontend-builder
WORKDIR /app

COPY frontend/package*.json ./frontend/
RUN cd frontend && npm ci --no-audit --no-fund

COPY ml/artifacts/rescue_risk_browser_lgbm.json ./ml/artifacts/rescue_risk_browser_lgbm.json
COPY ml/artifacts/rescue_risk_lr50_fallback.json ./ml/artifacts/rescue_risk_lr50_fallback.json
COPY scripts/prepare_assets.py ./scripts/prepare_assets.py
COPY frontend/ ./frontend/

# Sync verified Pure-JS ML artifacts into frontend/public/models and compile TypeScript + Vite bundle
RUN mkdir -p /app/frontend/public/models && \
    cp /app/ml/artifacts/rescue_risk_browser_lgbm.json /app/frontend/public/models/ && \
    cp /app/ml/artifacts/rescue_risk_lr50_fallback.json /app/frontend/public/models/ && \
    cd frontend && npm run build

FROM python:3.12-slim AS runtime
WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    APP_ENV=development \
    DEMO_MODE=true \
    ALLOW_PUBLIC_DEMO_SHOWCASE=false \
    ALLOW_REAL_PAYMENTS=false \
    PORT=8000

# Install minimal runtime OS libs + create non-root user
RUN apt-get update && apt-get install -y --no-install-recommends \
    libglib2.0-0 libgomp1 \
    && rm -rf /var/lib/apt/lists/* \
    && useradd -m -u 10001 appuser

COPY backend/requirements.txt ./backend/requirements.txt
RUN pip install --no-cache-dir -r backend/requirements.txt

COPY backend/ ./backend/
COPY ml/__init__.py ml/features.py ./ml/
COPY ml/artifacts/ ./ml/artifacts/
COPY research_audit/independent_audit_results.json ./research_audit/independent_audit_results.json
COPY --from=frontend-builder /app/frontend/dist ./frontend/dist

RUN chown -R appuser:appuser /app
USER appuser

EXPOSE 8000 7860
HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
  CMD python -c "import os, urllib.request; p = os.getenv('PORT', '8000'); urllib.request.urlopen(f'http://127.0.0.1:{p}/api/v1/health')" || exit 1

CMD ["sh", "-c", "uvicorn backend.app.main:app --host 0.0.0.0 --port ${PORT:-8000} --workers 1"]
