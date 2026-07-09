FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    INPUT_PATH=/input/tasks.json \
    OUTPUT_PATH=/output/results.json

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
