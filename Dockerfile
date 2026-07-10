FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    INPUT_PATH=/input/tasks.json \
    OUTPUT_PATH=/output/results.json \
    ACCURACY_MODE=true \
    STRICT_ALLOWED_MODELS=true \
    MAX_REMOTE_ATTEMPTS=2 \
    LOCAL_MODEL_ROLE=disabled \
    LOCAL_MODEL_PROVIDER=disabled \
    ENABLE_FORMAT_REPAIR=true \
    ENABLE_ADAPTIVE_RESAMPLING=false \
    ENABLE_ADJUDICATION=false \
    DIAGNOSTICS_PATH=/output/diagnostics.jsonl

WORKDIR /app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY tokentriage ./tokentriage
COPY scripts ./scripts
COPY benchmarks ./benchmarks
COPY README.md AGENTS.md CHANGELOG.md ./
COPY docs ./docs

RUN mkdir -p /input /output

CMD ["python", "-m", "tokentriage.main"]
