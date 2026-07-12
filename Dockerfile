FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    INPUT_PATH=/input/tasks.json \
    OUTPUT_PATH=/output/results.json \
    INCLUDE_DEBUG_METADATA=false \
    RUN_MODE=router \
    ALLOW_REMOTE=true \
    ACCURACY_MODE=true \
    STRICT_ALLOWED_MODELS=true \
    MAX_REMOTE_ATTEMPTS=1 \
    REMOTE_CONNECT_TIMEOUT_S=5 \
    REMOTE_READ_TIMEOUT_S=25 \
    TASK_DEADLINE_S=110 \
    GLOBAL_DEADLINE_S=570 \
    FINALIZATION_RESERVE_S=30 \
    LOCAL_MODEL_ROLE=disabled \
    LOCAL_MODEL_PROVIDER=disabled \
    ENABLE_FORMAT_REPAIR=false \
    ENABLE_ALTERNATE_MODEL_REPAIR=false \
    ENABLE_ADAPTIVE_RESAMPLING=false \
    ENABLE_ADJUDICATION=false \
    PRESERVE_REMOTE_CANDIDATE=true \
    DISABLE_CACHE=true \
    FIREWORKS_PROMPT_STYLE=ultimate_p0 \
    FIREWORKS_REASONING_MODE=none \
    FIREWORKS_RESPONSE_MODE=plain_text \
    FIREWORKS_MAX_TOKENS_SIMPLE=220 \
    FIREWORKS_MAX_TOKENS_DEFAULT=220 \
    FIREWORKS_MAX_TOKENS_REASONING=220 \
    FIREWORKS_MAX_TOKENS_CODE=220 \
    FIREWORKS_MAX_TOKENS_STRUCTURED=220 \
    FIREWORKS_MAX_TOKENS_SUMMARIZATION=220 \
    ENABLE_CATEGORY_PROMPTS=false \
    ENABLE_SEMANTIC_NER=false \
    ENABLE_LOCAL_GGUF=false \
    GEMMA_JUDGE_ENABLED=false \
    SUPER_ROUTER_ENABLED=true \
    SUPER_ROUTER_EXACT_ENABLED=true \
    SUPER_ROUTER_KNOWLEDGE_ENABLED=true \
    SUPER_ROUTER_KNOWLEDGE_PATH=/app/knowledge/normalized/super_router.sqlite

WORKDIR /app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY tokentriage/__init__.py tokentriage/answer_contract.py tokentriage/cache.py \
    tokentriage/code_execution.py tokentriage/config.py tokentriage/diagnostics.py tokentriage/features.py \
    tokentriage/io_contract.py tokentriage/main.py tokentriage/response_parser.py \
    tokentriage/model_registry.py \
    tokentriage/risk.py tokentriage/route_policy.py tokentriage/router.py \
    tokentriage/runtime.py tokentriage/schemas.py tokentriage/semantic.py \
    tokentriage/semantic_ner.py tokentriage/token_accounting.py \
    tokentriage/quantity_solver.py tokentriage/validators.py \
    tokentriage/verifier.py ./tokentriage/
COPY tokentriage/local_solvers ./tokentriage/local_solvers
COPY tokentriage/local_engines ./tokentriage/local_engines
COPY tokentriage/knowledge ./tokentriage/knowledge
COPY tokentriage/calibration ./tokentriage/calibration
COPY tokentriage/verification ./tokentriage/verification
COPY tokentriage/models/__init__.py tokentriage/models/local_llm.py ./tokentriage/models/
COPY tokentriage/prompts ./tokentriage/prompts
COPY tokentriage/providers ./tokentriage/providers
COPY knowledge/normalized/super_router.sqlite ./knowledge/normalized/super_router.sqlite
COPY knowledge/manifests/sources.json knowledge/manifests/build_report.json ./knowledge/manifests/
COPY knowledge/LICENSES.md knowledge/ATTRIBUTION.md ./knowledge/
COPY knowledge/licenses ./knowledge/licenses
RUN mkdir -p /input /output

ENTRYPOINT ["python", "-m", "tokentriage.main"]
