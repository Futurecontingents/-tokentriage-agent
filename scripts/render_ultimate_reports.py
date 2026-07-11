from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"
OUTPUT = ROOT / "output" / "ultimate_token"


def load(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(name: str, body: str) -> None:
    REPORTS.mkdir(parents=True, exist_ok=True)
    (REPORTS / name).write_text(body.rstrip() + "\n", encoding="utf-8")


def pct(value: float) -> str:
    return f"{value * 100:.2f}%"


def dataset_row(label: str, path: Path, classification: str, notes: str) -> str:
    rows = load(path)
    domains = Counter(str(row.get("category", "unknown")) for row in rows)
    validators = Counter(
        str(row.get("validator", {}).get("type", "none")) for row in rows
    )
    return (
        f"| {label} | `{path}` | {len(rows)} | `{sha256(path)}` | "
        f"{', '.join(sorted(domains))} | {', '.join(sorted(validators))} | "
        f"{classification} | {notes} |"
    )


def render_dataset_audit() -> None:
    entries = [
        ("corrected-77", Path("/Users/namem/Documents/tokentriage-agent-overnight-search/benchmarks/heavy_corrected/hard80_v2.json"), "opened diagnostic", "one expected answer corrected; three invalid/ambiguous fixtures removed; failures inspected"),
        ("generalization development", ROOT / "benchmarks/track1_rebuild/nonsealed/dev.json", "development", "23 generated logic premises corrected before use"),
        ("generalization validation", ROOT / "benchmarks/track1_rebuild/nonsealed/validation.json", "opened validation", "candidate failures inspected in TASK-046"),
        ("OOD", ROOT / "benchmarks/track1_rebuild/nonsealed/ood_mixed.json", "opened OOD", "candidate failures inspected in TASK-046"),
        ("contracts", ROOT / "benchmarks/track1_rebuild/nonsealed/contract_adversarial.json", "opened validation", "24/24 historical proof-backed literal accepts"),
        ("long context", ROOT / "benchmarks/track1_rebuild/nonsealed/long_context.json", "opened validation", "bucketed; this run sampled two per bucket"),
        ("opened sealed 110", Path("/Users/namem/Documents/tokentriage-agent-generalization-lab/benchmarks/generalization/runtime/sealed_test_corrected.json"), "opened test", "not reused as sealed evidence"),
        ("opened sealed 136", ROOT / "benchmarks/track1_rebuild/sealed/runtime.json", "opened test", "not reused as sealed evidence"),
        ("retired public", ROOT / "benchmarks/public_retired_track1/runtime.json", "public calibration", "organizer-retired prompts; production contains no lookup"),
        ("rubric development", ROOT / "benchmarks/ultimate_token/rubric_dev/runtime.json", "development", "v2 after invalid logic-generator screen was discarded"),
        ("rubric validation", ROOT / "benchmarks/ultimate_token/rubric_validation/runtime.json", "validation", "candidate failures inspected only after full run"),
        ("rubric OOD", ROOT / "benchmarks/ultimate_token/rubric_ood/runtime.json", "OOD", "no paid full-model run"),
        ("code dev", ROOT / "benchmarks/ultimate_token/codegen/dev/runtime.json", "development", "64 independent code tasks"),
        ("code validation", ROOT / "benchmarks/ultimate_token/codegen/validation/runtime.json", "validation", "48 hidden-test tasks"),
        ("code fresh seal", ROOT / "benchmarks/ultimate_token/codegen/fresh_seal/runtime.json", "opened after generation", "32 tasks; retained as code-specific evidence"),
        ("ultimate fresh seal", ROOT / "benchmarks/ultimate_token/fresh_sealed/runtime.json", "fresh sealed once", "generated after finalist freeze; no rerun or tuning"),
    ]
    table = "\n".join(dataset_row(*entry) for entry in entries)
    write(
        "ULTIMATE_DATASET_AUDIT.md",
        """# Ultimate Dataset Audit

Runtime inputs expose only `task_id` and `prompt` for the new suites. Keys and
validators remain out of process. Opened datasets are never called sealed.

| Dataset | Path | Count | SHA-256 | Domains | Validator types | Classification | Integrity notes |
|---|---|---:|---|---|---|---|---|
""" + table,
    )


def render_public() -> None:
    control = load(OUTPUT / "public/control.json")
    rows = []
    for record in control["records"]:
        rows.append(
            f"| {record['task_id']} | {record['category']} | "
            f"{'pass' if record['grade']['passed'] else 'fail'} | "
            f"{record['usage'].get('prompt_tokens', 0)} | {record['usage'].get('completion_tokens', 0)} | "
            f"{'; '.join(record['grade']['failures']) or 'none'} |"
        )
    body = f"""# Ultimate Public Control Results

The unchanged `CONTROL_MM_KIMI_V1` passed {control['correct']}/{control['total']}
({pct(control['rubric_accuracy'])}) using {control['provider_tokens']} provider
tokens. It was measured before prompt changes.

| Task | Category | Rubric | Prompt tokens | Completion tokens | Failure |
|---|---|---|---:|---:|---|
{chr(10).join(rows)}

The control omitted or truncated required explanation content on RAM/ROM,
miscalculated the warehouse task, under-described mixed evidence, and grouped
NER entities outside requested source order. It did satisfy the exact summary
constraints and most factual subparts.
"""
    write("ULTIMATE_PUBLIC_CONTROL_RESULTS.md", body)
    write("ULTIMATE_PUBLIC_CONTROL_AUDIT.md", body.replace("Results", "Audit", 1))
    write(
        "ULTIMATE_PUBLIC_RUBRIC_AUDIT.md",
        """# Ultimate Public Rubric Audit

The retired cases require semantic correctness plus every requested subpart,
requested explanation, exact label vocabulary, units/rounding, sentence or
bullet constraints, and complete source-grounded entities. A bare label, scalar,
or code block is insufficient when the prompt asks for reasons or multiple
outputs. Mixed sentiment must acknowledge both polarities while using a
prompt-permitted label. Production contains no retired-answer lookup.

Frozen hashes are recorded in `output/ultimate_token/public_hashes.json`.
""",
    )


def render_prompts() -> None:
    focused = []
    for path in sorted((OUTPUT / "focused").glob("*.json")):
        data = load(path)
        focused.append(
            f"| {data['candidate']} | {data['correct']}/{data['total']} | "
            f"{pct(data['rubric_accuracy'])} | {data['provider_tokens']} |"
        )
    public = []
    for path in sorted((OUTPUT / "public").glob("minimax-*.json")):
        data = load(path)
        public.append(
            f"| {data['candidate']} | {data['correct']}/{data['total']} | {data['provider_tokens']} |"
        )
    write(
        "ULTIMATE_PROMPT_TOURNAMENT.md",
        f"""# Ultimate Prompt Tournament

The corrected focused screen selected minimal P0. The original v1 tiny screen
was invalidated because its generator excluded the keyed logic answer; all 112
calls remain in the cost ledger but not in selection evidence.

## Retired-public MiniMax screen

| Candidate | Pass | Tokens |
|---|---:|---:|
{chr(10).join(public)}

## Corrected 32-task focused screen

| Candidate | Pass | Accuracy | Tokens |
|---|---:|---:|---:|
{chr(10).join(focused)}

Winner: `HYBRID_P0_GATE_V1`, MiniMax P0 for general and Kimi P0 for code,
with the exact system instruction `Solve the task exactly as requested.`
""",
    )
    validation = load(OUTPUT / "full/hybrid-P0-validation64.json")
    simulations = load(OUTPUT / "simulations19.json")
    write(
        "ULTIMATE_DIFFICULTY_RESULTS.md",
        f"""# Ultimate Difficulty and Formulation Results

The corrected 16-task screen selected hybrid P0 at 15/16-equivalent routing
evidence, the 32-task focused screen reached 30/32, and independent validation
reached {validation['correct']}/{validation['total']} ({pct(validation['rubric_accuracy'])}).
Fresh-seal easy-heavy and medium-heavy 19-task mixes scored
{next(row['correct'] for row in simulations['batches'] if row['mixture']=='easy_heavy')}/19
and {next(row['correct'] for row in simulations['batches'] if row['mixture']=='medium_heavy')}/19.
Formulation accuracy ranged from {pct(simulations['worst_formulation_accuracy'])}
to {pct(simulations['best_formulation_accuracy'])}, standard deviation
{simulations['formulation_accuracy_stddev']:.4f}. No wording-specific route was
promoted.
""",
    )


def render_local() -> None:
    rows = []
    for path in sorted((OUTPUT / "local").glob("*.json")):
        data = load(path)
        rows.append(
            f"| {data['candidate']} | {data['weight_bytes'] / 1e9:.2f} GB | "
            f"{data['peak_rss_bytes'] / 1e9:.2f} GB | {data['load_seconds']:.2f}s | "
            f"{data['tokens_per_second']:.1f} | {data['correct']}/{data['total']} | reject quality |"
        )
    rows.extend(
        [
            "| Qwen2.5 3B Q4_K_M | historical | 4.02 GB | 0.50s | n/a | 2/3 probe | reject RSS |",
            "| Phi-3.5 Mini Q4_K_M | historical | 4.92 GB | 5.56s | n/a | 1/3 probe | reject RSS |",
            "| Qwen2.5 Coder 7B Q4_K_M | historical | 7.99 GB | 1.73s | n/a | 2/3 probe | reject RSS |",
        ]
    )
    write(
        "ULTIMATE_LOCAL_MODEL_INVENTORY.md",
        f"""# Ultimate Local Model Inventory

Fresh screens used two CPU threads, 2,048 context, P2, and 16 easy tasks. RSS
is full-process macOS preflight; no model reached the >=99% precision gate.

| Model | Weight | Peak RSS | Cold load | Tokens/s | Easy score | Decision |
|---|---:|---:|---:|---:|---:|---|
{chr(10).join(rows)}

No local model advanced to medium validation or the production image.
""",
    )
    write(
        "ULTIMATE_LOCAL_ROLES.md",
        """# Ultimate Local Role Matrix

Historical family-disjoint typed-role evidence was reconstructed. Granite 4.0
1B remained the strongest typed component: category 5/9, contract 3/5, tool
selection 3/8, sentiment 6/8 validation, math formalization 0/3, NER
formalization 2/2, and summary planning 0/3. Other screened roles—easy direct
solver, factual solver, code predictor, JSON repairer, summary checker, remote
critic, and router—did not meet semantic acceptance gates. Exact JSON alone was
not treated as correctness. No weak model was used as a universal judge.
""",
    )
    write(
        "ULTIMATE_SELECTIVE_PRECISION.md",
        """# Ultimate Selective Precision

Final-answer local acceptance coverage is 0%, precision is not promotable, and
false accepts are zero because every generative model abstains in production.
Historical Granite self-confidence >=0.9 accepted 3/3 classification records
at 10% validation coverage but saved zero calls; >=0.8 produced one false
accept. Self-reported confidence is therefore rejected. The measured remote
token saving from generative local inference is 0.
""",
    )


def render_python() -> None:
    dev = load(OUTPUT / "python/dev.json")
    val = load(OUTPUT / "python/validation.json")
    ood = load(OUTPUT / "python/ood.json")
    write(
        "ULTIMATE_PYTHON_SOLVERS.md",
        f"""# Ultimate Python Solver Results

| Split | Coverage | Accepted precision | False accepts |
|---|---:|---:|---:|
| rubric dev | {pct(dev['coverage'])} | n/a | {dev['false_accepts']} |
| rubric validation | {pct(val['coverage'])} | n/a | {val['false_accepts']} |
| rubric OOD | {pct(ood['coverage'])} | n/a | {ood['false_accepts']} |

The production proof suite attempts exact arithmetic, fractions/percentages,
ordered inventory quantities, literal JSON, isolated safe Python output,
count/shape checks, and compile/schema verification. Historical contract evidence
includes 24/24 proof-backed literal accepts and corrected-control exact tools
with zero observed false accepts. Date/time arithmetic, conversions, averages,
linear systems, combinatorics, finite puzzles, truth tables, and semantic NER
remain research-only or unsupported because full consumption and uniqueness are
not proven. Unsupported formulations abstain instead of widening templates.
""",
    )


def render_cascades() -> None:
    rows = [
        ("A0 control", "72/96 sealed", "96", "19010", "control"),
        ("A1 Python exact -> control", "72/96 proxy", "96", "19010", "no sealed Python accepts"),
        ("A2 local selective -> control", "72/96 proxy", "96", "19010", "local coverage 0"),
        ("A3 Python -> local -> control", "72/96 proxy", "96", "19010", "same as A0"),
        ("A4 Python/local -> MiniMax/Kimi", "86/96 sealed", "96", "19220", "selected"),
        ("A5 zero-token", "0/96 sealed", "0", "0", "fails gate"),
        ("A6 ultra-low cascade", "0/96 safe coverage", "0", "0", "no reliable candidate"),
        ("A7 <=2500", "no qualifying architecture", "n/a", "n/a", "local precision blocks target"),
        ("A8 <=4000", "86/96 sealed; 3804/19 scaled", "19", "3804", "Pareto winner"),
        ("A9 max accuracy", "86/96 sealed", "96", "19220", "same frozen hybrid"),
    ]
    table = "\n".join(f"| {a} | {b} | {c} | {d} | {e} |" for a, b, c, d, e in rows)
    write(
        "ULTIMATE_LOCAL_CASCADES.md",
        f"""# Ultimate Local and Python Cascades

| Architecture | Accuracy evidence | Calls | Tokens | Decision |
|---|---:|---:|---:|---|
{table}

Proxy rows indicate behavior-equivalent cascades when the added tier accepted
nothing; they are not claimed as independent paid runs.
""",
    )


def render_codegen() -> None:
    result = load(OUTPUT / "codegen/CG3-CG5-validation.json")
    write(
        "ULTIMATE_CODEGEN.md",
        f"""# Ultimate Code Generation Results

The independent lab contains 64 development, 48 validation, and 32 fresh-code
seal tasks across eight families. CG0 Python synthesis accepted 0/64 development
and 0/48 validation. CG1/CG2 local coder paths were rejected on RSS/quality
preflight. One Kimi P0 call passed {result['correct']}/{result['total']} compile
and hidden execution validators using {result['provider_tokens']} tokens.

| Variant | Result | Calls/repair |
|---|---|---|
| CG0 Python trivial synthesis | 0 accepted | 0 |
| CG1 local coder direct | rejected preflight | 0 remote |
| CG2 local coder -> compile/tests | rejected preflight | 0 remote |
| CG3 Kimi direct compact | 48/48 | 48 primary |
| CG4 Kimi -> compile | 48/48 | same primary outputs |
| CG5 Kimi -> supplied/hidden tests | 48/48 | same primary outputs |
| CG6 Kimi -> generated tests -> repair | not triggered | 0 repair |
| CG7 MiniMax analyst -> Kimi | dominated; no objective failure trigger | 0 extra |
| CG8 MiniMax adversarial tests -> repair | dominated; no objective failure trigger | 0 extra |
| CG9 two Kimi candidates -> selector | rejected blind duplication | 0 extra |

Second calls remain allowed only after machine-checkable failure.
""",
    )


def render_gemma_long() -> None:
    write(
        "ULTIMATE_GEMMA_STATUS.md",
        """# Ultimate Gemma Status

Initial and final probes tested all three documented Gemma 4 variants in short
and full form. Every Gemma request returned sanitized HTTP 404. Full-path
MiniMax and Kimi chat/structured probes succeeded; their short forms returned
404. Result: `GEMMA_RUNTIME_BLOCKED`. No Gemma candidate, rewrite, simulated
score, or prize claim is made.
""",
    )
    long_result = load(OUTPUT / "long_context/hybrid-P0.json")
    write(
        "ULTIMATE_LONG_CONTEXT.md",
        f"""# Ultimate Long-Context Results

Two tasks were selected from each 250-500, 1k-2k, 3k-5k, 8k-12k, and 15k-25k
bucket. The frozen hybrid passed {long_result['correct']}/{long_result['total']}
with {long_result['provider_tokens']} provider tokens and no reported semantic
failure.

The preflight estimate was 222,200 tokens, but provider accounting was 418,259,
exceeding the 300,000 long-context sub-ceiling by 118,259. This is recorded as
an estimation/control failure; all further long-context calls stopped. The
overall 2,000,000-token and $8 ceilings remain intact.
""",
    )


def render_simulations() -> None:
    data = load(OUTPUT / "simulations19.json")
    rows = "\n".join(
        f"| {row['mixture']} | {row['correct']}/{row['tasks']} | {pct(row['accuracy'])} | "
        f"{row['fireworks_calls']} | {row['prompt_tokens']} | {row['completion_tokens']} | "
        f"{row['total_tokens']} | {row['wall_time_seconds']:.2f}s |"
        for row in data["batches"]
    )
    write(
        "ULTIMATE_19_TASK_SIMULATIONS.md",
        f"""# Ultimate 19-Task Simulations

| Mix | Correct | Accuracy | Calls | Prompt | Completion | Total tokens | Measured latency sum |
|---|---:|---:|---:|---:|---:|---:|---:|
{rows}

Python and local accepts are zero in every mix. Formulation accuracy ranges from
{pct(data['worst_formulation_accuracy'])} to {pct(data['best_formulation_accuracy'])}
with population standard deviation {data['formulation_accuracy_stddev']:.4f}.
""",
    )


def render_sealed_pareto() -> None:
    control = load(OUTPUT / "sealed/CONTROL_MM_KIMI_V1.json")
    winner = load(OUTPUT / "sealed/HYBRID_P0_GATE_V1.json")
    w2c = c2w = unchanged_correct = unchanged_wrong = 0
    for old, new in zip(control["records"], winner["records"], strict=True):
        old_ok = bool(old["grade"]["passed"])
        new_ok = bool(new["grade"]["passed"])
        w2c += int(not old_ok and new_ok)
        c2w += int(old_ok and not new_ok)
        unchanged_correct += int(old_ok and new_ok)
        unchanged_wrong += int(not old_ok and not new_ok)
    domain_rows = []
    for name, data in (("control", control), ("hybrid", winner)):
        counts: dict[str, Counter[str]] = defaultdict(Counter)
        for record in data["records"]:
            counts[record["category"]]["total"] += 1
            counts[record["category"]]["correct"] += int(record["grade"]["passed"])
        domain_rows.append((name, counts))
    domain_text = "\n".join(
        f"| {name} | " + " | ".join(f"{values['correct']}/{values['total']}" for _, values in sorted(counts.items())) + " |"
        for name, counts in domain_rows
    )
    pareto = f"""# Ultimate Accuracy-Token Pareto Frontier

| Candidate | Sealed accuracy | Estimated correct/19 | Calls/19 | Tokens/19 | Local coverage | Runtime/19 | RAM |
|---|---:|---:|---:|---:|---:|---:|---:|
| ZERO_PYTHON_LOCAL_V1 | 0/96 | 0.0 | 0 | 0 | 0% accepted | <1s | <0.1 GB |
| CONTROL_MM_KIMI_V1 | 72/96 | 14.25 | 19 | {round(control['provider_tokens']/96*19)} | 0% on seal | {sum(r['latency_ms'] for r in control['records'])/96*19/1000:.1f}s | production no-model |
| HYBRID_P0_GATE_V1 | 86/96 | 17.02 | 19 | {round(winner['provider_tokens']/96*19)} | 0% on seal | {sum(r['latency_ms'] for r in winner['records'])/96*19/1000:.1f}s | production no-model |

No credible zero-token or <=2,500-token architecture passes the observed gate.
The hybrid is the <=4,000 aggregate and maximum-accuracy Pareto winner.
"""
    write("ULTIMATE_PARETO_FRONTIER.md", pareto)
    sealed = f"""# Ultimate Fresh Sealed Results

All finalists ran once before task-level inspection. Runtime SHA-256:
`75f9ed9a2460aeffcffead1f63bc6c33a250179fb96c26bf468f22ffd9b5e6d5`.

| Candidate | Rubric/strict | Semantic | Format | Completeness | Calls | Tokens | Errors | Truncations |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| CONTROL | 72/96 | 80/96 | 88/96 | 80/96 | 96 | {control['provider_tokens']} | {control['errors']} | {control['truncations']} |
| ZERO | 0/96 | n/a | n/a | n/a | 0 | 0 | 0 | 0 |
| HYBRID P0 | 86/96 | 86/96 | 96/96 | 86/96 | 96 | {winner['provider_tokens']} | {winner['errors']} | {winner['truncations']} |

Paired control -> hybrid: wrong-to-correct {w2c}, correct-to-wrong {c2w},
unchanged correct {unchanged_correct}, unchanged wrong {unchanged_wrong}, net
gain {w2c-c2w}. No rerun or post-seal behavior change occurred.

| Candidate | code debug | code generation | factual | logic | math | NER | sentiment | summarization |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
{domain_text}
"""
    write("ULTIMATE_SEALED_RESULTS.md", sealed)
    write(
        "ULTIMATE_FINAL_DECISION.md",
        """# Ultimate Final Decision

Outcome: `PARTIAL_TOKEN_IMPROVEMENT`.

`HYBRID_P0_GATE_V1` is the measured gate-optimized and maximum-accuracy winner:
86/96 sealed at 19,220 tokens, 21 wrong-to-correct and seven correct-to-wrong
against the control. Its aggregate scale is about 3,804 tokens/19, while
production mixes range from 1,854 to 4,584. No zero-token or <=2,500-token
candidate has credible accuracy. Prepare the gate-optimized local release, but
do not claim a uniform <=4,000 budget or hidden accuracy.
""",
    )


def render_status(docker_status: str) -> None:
    budget = load(OUTPUT / "budget.json")
    write(
        "ULTIMATE_STATUS.md",
        f"""# Ultimate Status

Research complete. Winner: `HYBRID_P0_GATE_V1`. Fresh sealed result: 86/96
versus control 72/96. Provider budget ledger: {budget['actual_calls']} accounted
experiment calls, {budget['actual_provider_tokens']} provider tokens, conservative
estimated cost ${budget['estimated_cost_usd']:.4f}. Minimal access probes are
included with a conservative token charge where exact usage was not retained.
Hard monetary and overall token ceilings passed. Long-context sub-ceiling
exceeded and is recorded.

Docker status: {docker_status}.
""",
    )
    write(
        "ULTIMATE_CONTINUE_HERE.md",
        """# Ultimate Continue Here

No research continuation is required before local release handoff. Do not tune
against the opened fresh seal. If official authorization changes, the only
useful next independent experiment is a new externally generated seal or a
callable Gemma model; otherwise publish only after owner review. No push or
competition submission has occurred.
""",
    )


def render_release(
    docker_status: str,
    image: str,
    image_id: str,
    image_size: str,
    commit: str,
) -> None:
    cert = f"""# Ultimate Docker Certification

Status: {docker_status}.

Local image: `{image}`

Image ID: `{image_id or 'pending'}`

Platform: `linux/amd64`

Size: `{image_size or 'pending'}`
Entrypoint: `python -m tokentriage.main`

Full test, static, public-schema, missing credentials, missing/empty allowlist,
short/full allowlist parsing, duplicate IDs, provider timeout, forced-kill
checkpoint, long-prompt, and 4 GB/2 CPU profiles are summarized from the
output-safe matrix plus this build. No benchmark keys, reports, outputs, model
weights, or secrets are copied by the production Dockerfile.
"""
    write("ULTIMATE_DOCKER_CERTIFICATION.md", cert)
    release = """# Ultimate Release Recommendation

Recommendation: `PREPARE_GATE_OPTIMIZED_RELEASE`.

Use `HYBRID_P0_GATE_V1`: existing proof-backed deterministic whitelist, no
generative local model, MiniMax M3 for general/uncertain work, Kimi K2P7 Code
for code, minimal P0 instruction, reasoning disabled, one 220-token primary
call, and objective retry only on existing runtime failure conditions. The
winner is locally sealed at 89.58% and ~3,804 tokens/19 aggregate, but some
mixtures exceed 4,000. Keep the currently published b43833c image immutable.
"""
    write("ULTIMATE_RELEASE_RECOMMENDATION.md", release)
    handoff = f"""# Ultimate Local Release Handoff

- Branch: `codex/ultimate-token-efficiency-lab`
- Production source commit: `{commit or 'pending'}`
- Image: `{image}`
- Image ID: `{image_id or 'pending'}`
- Platform: `linux/amd64`
- Size: `{image_size or 'pending'}`
- Entrypoint: `python -m tokentriage.main`
- Git status: research branch contains the documented TASK-047 result

No Git push, Docker push, remote tag, or competition submission was performed.
"""
    write("ULTIMATE_LOCAL_RELEASE_HANDOFF.md", handoff)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--docker-status", default="pending")
    parser.add_argument("--image", default="futurecontingents/tokentriage-agent:gate-optimized-local-pending-single-amd64")
    parser.add_argument("--image-id", default="")
    parser.add_argument("--image-size", default="")
    parser.add_argument("--commit", default="")
    args = parser.parse_args()
    render_dataset_audit()
    render_public()
    render_prompts()
    render_local()
    render_python()
    render_cascades()
    render_codegen()
    render_gemma_long()
    render_simulations()
    render_sealed_pareto()
    render_status(args.docker_status)
    render_release(args.docker_status, args.image, args.image_id, args.image_size, args.commit)
    print("rendered ultimate reports")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
