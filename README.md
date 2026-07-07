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
| `INCLUDE_DEBUG_METADATA` | Добавлять ли route/debug metadata в output. Для финального сабмита обычно `false`. |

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
make docker-build
make docker-smoke
```

## Следующие шаги

1. Проверить настоящий participant guide и точный IO contract.
2. Подключить разрешённую локальную модель Gemma/ROCm или quantized CPU fallback.
3. Прогнать `remote_all` baseline.
4. Добавить hidden-like локальный eval dataset.
5. Настроить thresholds per task type.
6. Обучить lightweight router на логах `local_correct / remote_needed`.
