# TokenTriage — Hybrid Token-Efficient Routing Agent

Проект-шаблон для **Track 1: Hybrid Token-Efficient Routing Agent** в AMD Developer Hackathon: ACT II.
Главная цель: решать задачи автономно, сначала локально и бесплатно, а удалённую Fireworks-модель вызывать только тогда, когда локальный ответ не проходит проверку уверенности.

## Идея

TokenTriage — это local-first каскад:

```text
/input/tasks.json
  -> IO adapter
  -> task classifier
  -> deterministic solvers
  -> local LLM / local heuristics
  -> verifier + confidence gate
  -> Fireworks fallback only when needed
  -> /output/results.json
```

Локальные токены считаются бесплатными для скоринга, поэтому архитектура оптимизирована под три вещи:

1. **Не провалить accuracy threshold.**
2. **Минимизировать remote_call_rate.**
3. **Минимизировать remote input/output tokens при fallback.**

## Что уже есть в ZIP

- Рабочий Python skeleton агента.
- Official Track 1 `/input/tasks.json` -> `/output/results.json` contract с override через env.
- Heuristic task classifier.
- Deterministic solvers для math, sentiment, NER, summarization, formatting.
- Verifier/confidence gate.
- Fireworks OpenAI-compatible provider.
- Cache layer.
- Local eval runner.
- Dockerfile и docker-compose.
- `AGENTS.md` с правилами для Codex.
- Документы для AI-first разработки: architecture, tasks, decisions, eval report, runbook, prompts.

## Быстрый старт локально

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
pytest
python -m tokentriage.main --input examples/tasks.json --output /tmp/results.json --debug
cat /tmp/results.json
```

## Запуск через Docker

```bash
docker build -t tokentriage-agent .
docker run --rm \
  -v "$PWD/examples:/input:ro" \
  -v "$PWD/output:/output" \
  --env-file .env.example \
  tokentriage-agent
```

По умолчанию контейнер читает `/input/tasks.json` и пишет `/output/results.json`.

## Переменные окружения

Скопируй `.env.example` в `.env` и заполни при необходимости.

```bash
cp .env.example .env
```

Ключевые переменные:

| Variable | Purpose |
|---|---|
| `INPUT_PATH` | Путь к входному JSON. По умолчанию `/input/tasks.json`. |
| `OUTPUT_PATH` | Путь к выходному JSON. По умолчанию `/output/results.json`. |
| `FIREWORKS_API_KEY` | Ключ Fireworks. Без него агент работает local-only. |
| `FIREWORKS_BASE_URL` | OpenAI-compatible endpoint Fireworks. |
| `ALLOWED_MODELS` | Список разрешённых моделей через запятую. Router берёт первую, если `FIREWORKS_MODEL` не задан. |
| `FIREWORKS_MODEL` | Явная remote-модель. |
| `ALLOW_REMOTE` | `true/false`: разрешать ли remote fallback. |
| `RUN_MODE` | `router`, `local_only`, или `remote_all`. По умолчанию `router`. |
| `INCLUDE_DEBUG_METADATA` | Добавлять ли route/debug metadata в output. Для финального сабмита обычно `false`. |

## Режимы запуска

По умолчанию агент работает в режиме `router`: сначала локальные deterministic/local
tiers, затем Fireworks fallback только при недостаточной уверенности.

```bash
python -m tokentriage.main --input examples/tasks.json --output /tmp/results.json --mode router
```

`local_only` запрещает Fireworks и удобен для проверки zero-token поведения:

```bash
python -m tokentriage.main --input examples/tasks.json --output /tmp/results.json --mode local_only
```

`remote_all` отправляет каждую задачу напрямую в Fireworks через centralized provider.
Это cost/quality upper-bound baseline для сравнения с маршрутизатором, а не режим
для экономии токенов. Если credentials/model env vars отсутствуют, локальный eval
возвращает controlled `remote_unavailable` dry-run results и не делает network calls.

```bash
python -m tokentriage.eval.run_eval --input examples/tasks.json --mode remote_all
```

Eval can also write structured metrics and per-task route decisions without changing
the official results JSON:

```bash
python -m tokentriage.eval.run_eval \
  --input examples/tasks.json \
  --mode router \
  --metrics-output output/router_metrics.json \
  --decision-log-output output/router_decisions.jsonl
```

`--metrics-output` writes aggregate accuracy, route, availability, and token counters
as JSON. `--decision-log-output` writes one JSONL record per task with the selected
route, reason, solver, token estimates, remote usage when available, and latency.

Failure and calibration reports are also opt-in:

```bash
python -m tokentriage.eval.run_eval \
  --input examples/tasks.json \
  --mode router \
  --metrics-output output/router_metrics.json \
  --decision-log-output output/router_decisions.jsonl \
  --failure-report-output output/router_failures.json \
  --calibration-output output/router_calibration.json
```

`--failure-report-output` writes incorrect/unavailable task IDs and breakdowns by
task type, route, and solver. `--calibration-output` writes per-type/per-route
accuracy, estimated tokens per correct answer, unavailable rate, and suggested next
actions. `--route-policy path/to/route_policy.json` can override the default route
policy thresholds for eval or runtime.

The larger synthetic local benchmark is `examples/tasks_extended.json`. It uses
`expected_answer` for eval scoring and covers math, formatting, sentiment, NER,
factual QA, summarization, code debugging, logic, and unknown/mixed tasks:

```bash
python -m tokentriage.eval.run_eval \
  --input examples/tasks_extended.json \
  --mode router \
  --metrics-output output/router_extended_metrics.json \
  --decision-log-output output/router_extended_decisions.jsonl \
  --failure-report-output output/router_extended_failures.json \
  --calibration-output output/router_extended_calibration.json
```

## Формат входа

Official Track 1 harness shape:

```json
[
  {"task_id": "t1", "prompt": "What is 2 + 2?"}
]
```

Для локальной разработки адаптер также принимает wrapper-объекты:

```json
{
  "tasks": [
    {"task_id": "t1", "question": "What is 2 + 2?", "task_type": "math"}
  ]
}
```

IO adapter нормализует поля `prompt`, `query`, `question`, `input`, `instruction`, `text`.
Для идентификаторов официальный `task_id` имеет приоритет; legacy `id`, `uid`, `name`
остаются поддержанными только для локальных fixtures.

## Формат выхода

По умолчанию минимальный:

```json
[
  {"task_id": "t1", "answer": "4"}
]
```

С `--debug` или `INCLUDE_DEBUG_METADATA=true`:

```json
[
  {
    "task_id": "t1",
    "answer": "4",
    "route": "deterministic_math",
    "confidence": 0.98,
    "metadata": {"task_type": "math", "verification_reasons": ["numeric_answer"]}
  }
]
```

## AI-first workflow для Codex

Перед работой Codex должен прочитать:

1. `AGENTS.md`
2. `docs/PROJECT_BRIEF.md`
3. `docs/ARCHITECTURE.md`
4. `docs/TASKS.md`
5. `docs/DECISIONS.md`
6. `docs/EVAL_REPORT.md`

Правило проекта: **любой meaningful code change должен обновлять минимум один документ**:

- меняется поведение router/verifier -> `docs/ARCHITECTURE.md` + `docs/DECISIONS.md`;
- меняется eval/метрика -> `docs/EVAL_REPORT.md`;
- закрыта задача -> `docs/TASKS.md`;
- меняется CLI/env/run command -> `README.md` + `docs/RUNBOOK.md`;
- меняется публичное поведение -> `CHANGELOG.md`.

## Основные команды

```bash
make test
make lint
make eval
python -m tokentriage.eval.run_eval --input examples/tasks.json --mode router
python -m tokentriage.eval.run_eval --input examples/tasks.json --mode local_only
python -m tokentriage.eval.run_eval --input examples/tasks.json --mode remote_all
python -m tokentriage.eval.run_eval --input examples/tasks.json --mode router --metrics-output output/router_metrics.json --decision-log-output output/router_decisions.jsonl
python -m tokentriage.eval.run_eval --input examples/tasks.json --mode router --metrics-output output/router_metrics.json --decision-log-output output/router_decisions.jsonl --failure-report-output output/router_failures.json --calibration-output output/router_calibration.json
python -m tokentriage.eval.run_eval --input examples/tasks_extended.json --mode router --metrics-output output/router_extended_metrics.json --decision-log-output output/router_extended_decisions.jsonl --failure-report-output output/router_extended_failures.json --calibration-output output/router_extended_calibration.json
make docker-build
make docker-smoke
```

## Следующие шаги

1. Проверить настоящий participant guide и точный IO contract.
2. Подключить разрешённую локальную модель Gemma/ROCm или quantized CPU fallback.
3. Прогнать credentialed `remote_all` baseline.
4. Настроить thresholds per task type по реальному remote baseline.
5. Обучить lightweight router на логах `local_correct / remote_needed`.
