#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import random
import sqlite3
from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_ROOT = ROOT / "benchmarks/super_router"
SEED = 20260712
FAMILY_COUNT = 40

DOMAIN_TOTALS = {
    "factual": 3_000,
    "math": 4_000,
    "logic": 2_000,
    "sentiment": 2_000,
    "summarization": 1_500,
    "ner": 2_000,
    "code": 2_000,
    "formatting_JSON": 1_500,
    "mixed_unknown": 1_000,
}

FAMILY_PREFIXES = (
    "Answer only after checking every stated condition.",
    "Return exactly the requested result.",
    "Use the requested output contract and nothing else.",
    "Read the complete task before responding.",
    "Do not add commentary to the final value.",
    "Produce one contract-compliant answer.",
    "Treat punctuation and numeric type requirements literally.",
    "Solve the following independent item.",
    "Give the minimal final response.",
    "Verify the result, then output it alone.",
)
FAMILY_SUFFIXES = (
    "No explanation is permitted.",
    "Preserve the requested capitalization.",
    "Do not infer unstated facts.",
    "The final response must be self-contained.",
)


@dataclass(frozen=True, slots=True)
class Generated:
    prompt: str
    expected: Any
    contract: str
    validator: str
    extra: dict[str, Any]


def styled(family: int, body: str) -> str:
    prefix = FAMILY_PREFIXES[family % len(FAMILY_PREFIXES)]
    suffix = FAMILY_SUFFIXES[(family // len(FAMILY_PREFIXES)) % len(FAMILY_SUFFIXES)]
    return f"{prefix}\n{body}\n{suffix}"


def split_for_family(family: int) -> str:
    if family < 24:
        return "development"
    if family < 32:
        return "validation"
    return "sealed"


def deterministic_id(split: str, ordinal: int, prompt: str) -> str:
    digest = hashlib.sha256(f"{SEED}|{split}|{ordinal}|{prompt}".encode()).hexdigest()[:16]
    return f"sr-{digest}"


def factual_pool(database: Path) -> list[tuple[str, str, str]]:
    connection = sqlite3.connect(f"file:{database.resolve()}?mode=ro", uri=True)
    rows = connection.execute(
        """
        SELECT n.display_name, f.predicate, f.canonical_object
        FROM facts f
        JOIN entity_names n ON n.canonical_subject = f.canonical_subject AND n.is_alias = 0
        WHERE f.predicate IN (
          'capital', 'currency_code', 'currency_name', 'country_name', 'population',
          'timezone', 'english_name', 'chemical_symbol', 'atomic_number', 'unit',
          'taxonomic_rank', 'port_number', 'transport_protocol', 'inception', 'country'
        )
        GROUP BY n.display_name, f.predicate
        HAVING COUNT(DISTINCT f.canonical_object) = 1
        ORDER BY f.domain, n.display_name, f.predicate
        """
    ).fetchall()
    connection.close()
    return [(str(subject), str(predicate), str(obj)) for subject, predicate, obj in rows]


def gen_factual(rng: random.Random, family: int, index: int, pool: list[tuple[str, str, str]]) -> Generated:
    subject, predicate, obj = pool[(family * 997 + index * 37) % len(pool)]
    relation = predicate.replace("_", " ")
    body = f"According to the packaged factual snapshot, what is the {relation} of {subject}?"
    return Generated(styled(family, body), obj, "short string", "exact", {})


def gen_math(rng: random.Random, family: int, index: int, _: object) -> Generated:
    del rng
    a = 1_000 + family * 10_000 + index * 47
    b = 2 + index % 43
    mode = (family + index) % 5
    if mode == 0:
        body, answer = f"Compute the integer sum {a} + {b}.", a + b
    elif mode == 1:
        body, answer = f"Compute the integer difference {a + b} - {b}.", a
    elif mode == 2:
        body, answer = f"Compute the integer product {a} * {b}.", a * b
    elif mode == 3:
        numerator = a * b
        body, answer = f"Compute {numerator} / {b}. Return an integer.", a
    else:
        percent = (index % 9 + 1) * 5
        base = (a // 20 + 1) * 20
        body, answer = f"What is {percent}% of {base}? Return a decimal number.", percent * base / 100
    return Generated(styled(family, body), answer, "integer or decimal", "numeric", {})


def gen_logic(rng: random.Random, family: int, index: int, _: object) -> Generated:
    names = [f"item-{rng.randint(1000, 9999)}" for _ in range(4)]
    ordered = sorted(names, key=lambda _: rng.random())
    body = (
        f"Four items have a unique order. {ordered[0]} is before {ordered[1]}; "
        f"{ordered[1]} is before {ordered[2]}; {ordered[2]} is before {ordered[3]}. "
        "Which item is first?"
    )
    return Generated(styled(family, body), ordered[0], "short string", "exact", {})


def gen_sentiment(rng: random.Random, family: int, index: int, _: object) -> Generated:
    label = ("positive", "negative", "neutral")[(family + index) % 3]
    item = f"product-{rng.randint(100000, 999999)}"
    if label == "positive":
        text = f"{item} was slow to set up, but the final experience was excellent and reliable."
    elif label == "negative":
        text = f"{item} looked promising, but it was not useful and repeatedly failed."
    else:
        text = f"The {item} report lists dimensions and a publication date without an opinion."
    body = f"Classify the overall sentiment as one of [positive, negative, neutral]. Text: {text}"
    return Generated(styled(family, body), label, "single label", "exact", {})


def gen_summary(rng: random.Random, family: int, index: int, _: object) -> Generated:
    place = f"Station {rng.randint(100, 999)}"
    date = f"2026-{(index % 12) + 1:02d}-{(index % 27) + 1:02d}"
    first = f"{place} opened a solar laboratory on {date}."
    source = (
        f"{first} The laboratory contains three test rooms and a public classroom. "
        "Officials said the project will publish monthly measurements."
    )
    body = f"Return the first sentence as an extractive summary of at most 12 words. Source: {source}"
    return Generated(
        styled(family, body),
        first,
        "summary with word limit",
        "word_limited_exact",
        {"max_words": 12},
    )


def gen_ner(rng: random.Random, family: int, index: int, _: object) -> Generated:
    local = f"unit{rng.randint(1000, 9999)}"
    domain = f"example{rng.randint(100, 999)}.org"
    email = f"{local}@{domain}"
    url = f"https://{domain}/status/{index}"
    source = f"Contact {email} and review {url} before the meeting."
    body = f"Extract the email and URL in source order as a JSON array of strings. Source: {source}"
    return Generated(
        styled(family, body),
        [email, url],
        "source-span JSON array",
        "source_spans",
        {"source_text": source},
    )


def gen_code(rng: random.Random, family: int, index: int, _: object) -> Generated:
    del rng
    a, b = family * 1000 + index + 1, family + index + 2
    subtype = (family + index) % 3
    if subtype == 0:
        body = f"What does this Python code print?\n```python\nx = {a}\ny = {b}\nprint(x + y)\n```"
        return Generated(styled(family, body), str(a + b), "short string", "exact", {"subdomain": "code_output"})
    if subtype == 1:
        name = f"is_even_{family}_{index}"
        body = f"Fix the comparison bug and return code only: `def {name}(n): return n % 2 == 1`"
        expected = f"def {name}(n):\n    return n % 2 == 0"
        return Generated(styled(family, body), expected, "code only", "python_code", {"subdomain": "code_debugging"})
    name = f"square_{family}_{index}"
    body = f"Implement `def {name}(n):` that returns n multiplied by itself. Return code only."
    expected = f"def {name}(n):\n    return n * n"
    return Generated(styled(family, body), expected, "code only", "python_code", {"subdomain": "code_generation"})


def gen_formatting(rng: random.Random, family: int, index: int, _: object) -> Generated:
    label = f"record-{rng.randint(1000, 9999)}"
    count = rng.randint(1, 99)
    expected = {"label": label, "count": count, "active": index % 2 == 0}
    body = (
        "Return only a JSON object with keys label, count, active using these literal values: "
        f"label={json.dumps(label)}, count={count}, active={'true' if expected['active'] else 'false'}."
    )
    return Generated(styled(family, body), expected, "JSON object", "json", {})


def gen_unknown(rng: random.Random, family: int, index: int, _: object) -> Generated:
    choices = [f"option-{rng.randint(100, 999)}" for _ in range(4)]
    correct = choices[(family + index) % 4]
    body = (
        f"Choose one exact label from {json.dumps(choices)}. The required label is explicitly "
        f"stated to be {correct}."
    )
    return Generated(styled(family, body), correct, "multiple choice", "exact", {})


GENERATORS: dict[str, Callable[[random.Random, int, int, object], Generated]] = {
    "factual": gen_factual,
    "math": gen_math,
    "logic": gen_logic,
    "sentiment": gen_sentiment,
    "summarization": gen_summary,
    "ner": gen_ner,
    "code": gen_code,
    "formatting_JSON": gen_formatting,
    "mixed_unknown": gen_unknown,
}


def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def generate(output_root: Path, database: Path) -> dict[str, Any]:
    rng = random.Random(SEED)
    pool = factual_pool(database)
    if len(pool) < DOMAIN_TOTALS["factual"]:
        raise ValueError("knowledge database has insufficient unique factual benchmark rows")

    runtimes: dict[str, list[dict[str, str]]] = {name: [] for name in ("development", "validation", "sealed")}
    keys: dict[str, list[dict[str, Any]]] = {name: [] for name in runtimes}
    ordinals = Counter()
    domain_counts = Counter()
    family_counts = Counter()
    for domain, total in DOMAIN_TOTALS.items():
        generator = GENERATORS[domain]
        base, remainder = divmod(total, FAMILY_COUNT)
        for family in range(FAMILY_COUNT):
            count = base + (1 if family < remainder else 0)
            split = split_for_family(family)
            for local_index in range(count):
                generated = generator(rng, family, local_index, pool)
                ordinal = ordinals[split]
                task_id = deterministic_id(split, ordinal, generated.prompt)
                runtimes[split].append({"task_id": task_id, "prompt": generated.prompt})
                key = {
                    "task_id": task_id,
                    "expected_answer": generated.expected,
                    "domain": domain,
                    "family_id": f"{domain}-family-{family:02d}",
                    "contract": generated.contract,
                    "validator": generated.validator,
                    "ambiguous": False,
                    "reachable": True,
                    **generated.extra,
                }
                keys[split].append(key)
                ordinals[split] += 1
                domain_counts[domain] += 1
                family_counts[(domain, split)] += 1

    artifacts: dict[str, dict[str, str]] = {}
    for split in runtimes:
        runtime_path = output_root / "runtime" / f"{split}.json"
        key_path = output_root / split / "key.json"
        write_json(runtime_path, runtimes[split])
        write_json(key_path, keys[split])
        artifacts[split] = {
            "runtime": str(runtime_path.relative_to(ROOT)),
            "runtime_sha256": file_sha256(runtime_path),
            "key": str(key_path.relative_to(ROOT)),
            "key_sha256": file_sha256(key_path),
        }

    manifest = {
        "schema_version": 1,
        "seed": SEED,
        "total_tasks": sum(DOMAIN_TOTALS.values()),
        "domain_counts": dict(domain_counts),
        "split_counts": dict(ordinals),
        "family_count_per_domain": FAMILY_COUNT,
        "family_split_policy": {"development": "0-23", "validation": "24-31", "sealed": "32-39"},
        "family_counts": {
            f"{domain}:{split}": count
            for (domain, split), count in sorted(family_counts.items())
        },
        "runtime_visible_fields": ["task_id", "prompt"],
        "knowledge_database_sha256": file_sha256(database),
        "artifacts": artifacts,
    }
    write_json(output_root / "manifests" / "benchmark_manifest.json", manifest)
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate the family-disjoint super-router suite")
    parser.add_argument("--output-root", type=Path, default=DEFAULT_ROOT)
    parser.add_argument(
        "--knowledge-db",
        type=Path,
        default=ROOT / "knowledge/normalized/super_router.sqlite",
    )
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    manifest = generate(args.output_root, args.knowledge_db)
    print(json.dumps(manifest, indent=2, sort_keys=True))
    if args.verify:
        if manifest["total_tasks"] < 15_000 or manifest["total_tasks"] > 25_000:
            return 1
        if any(count < 150 for count in manifest["domain_counts"].values()):
            return 1
        if manifest["family_count_per_domain"] < 30:
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
