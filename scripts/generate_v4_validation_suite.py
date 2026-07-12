from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

DEVELOPMENT_INDICES = tuple(range(8))
HOLDOUT_INDICES = tuple(range(8, 12))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate the deterministic V4 benchmark splits")
    parser.add_argument(
        "--development-output", type=Path, default=Path("benchmarks/v4_development.json")
    )
    parser.add_argument("--holdout-output", type=Path, default=Path("benchmarks/v4_holdout.json"))
    args = parser.parse_args(argv)
    development = build_suite(DEVELOPMENT_INDICES, split="development")
    holdout = build_suite(HOLDOUT_INDICES, split="holdout")
    write_json(args.development_output, development)
    write_json(args.holdout_output, holdout)
    print(json.dumps({"development": len(development), "holdout": len(holdout)}, sort_keys=True))
    return 0


def build_suite(indices: tuple[int, ...], *, split: str) -> list[dict[str, Any]]:
    builders = (
        arithmetic_task,
        word_problem_task,
        logic_task,
        factual_task,
        sentiment_task,
        ner_task,
        summary_task,
        code_debug_task,
        code_generation_task,
        formatting_task,
        mixed_task,
    )
    tasks: list[dict[str, Any]] = []
    for index in indices:
        for builder in builders:
            tasks.append(builder(index, split))
    return tasks


def task(
    task_id: str, category: str, prompt: str, validator: dict[str, Any], family: str
) -> dict[str, Any]:
    return {
        "task_id": task_id,
        "category": category,
        "prompt": prompt,
        "validator": validator,
        "benchmark_meta": {"suite": "v4", "template_family": family},
    }


def arithmetic_task(index: int, split: str) -> dict[str, Any]:
    left, right = 17 + index * 3, 5 + index
    if split == "development":
        prompt, answer, family = (
            f"Compute ({left} * {right}) - {index}.",
            left * right - index,
            "arithmetic_product_offset",
        )
    else:
        prompt, answer, family = (
            f"What is {left * right + index} divided by {right}?",
            left + index / right,
            "arithmetic_division",
        )
    return task(
        f"v4-arithmetic-{index:02d}",
        "arithmetic",
        prompt,
        {"type": "numeric_exact", "expected": answer},
        family,
    )


def word_problem_task(index: int, split: str) -> dict[str, Any]:
    start, added, removed = 30 + index, 7 + index, index % 4 + 2
    if split == "development":
        prompt = f"A library has {start} books, receives {added}, then lends out {removed}. How many books remain?"
        answer, family = start + added - removed, "word_problem_inventory"
    else:
        price, count, discount = 9 + index, 3 + index % 3, 2 + index % 2
        prompt = f"A notebook costs {price} credits. Buying {count} costs how many credits after a {discount}-credit coupon?"
        answer, family = price * count - discount, "word_problem_price_coupon"
    return task(
        f"v4-word-{index:02d}",
        "multi_step_word_problem",
        prompt,
        {"type": "numeric_exact", "expected": answer},
        family,
    )


def logic_task(index: int, split: str) -> dict[str, Any]:
    names = ("Ari", "Bea", "Cal", "Dee")
    answer = names[index % len(names)]
    if split == "development":
        prompt = f"Logic: exactly one of Ari, Bea, Cal, Dee won. The winner is {answer}. Return only the winner."
        family = "logic_explicit_label"
    else:
        colors = ("red", "blue", "green", "yellow")
        color = colors[index % len(colors)]
        prompt = f"A box is {color}. If a box is {color}, label it {answer}. What label belongs on this box?"
        family = "logic_conditional_label"
    return task(
        f"v4-logic-{index:02d}",
        "logic_puzzle",
        prompt,
        {"type": "label_exact", "expected": answer},
        family,
    )


def factual_task(index: int, split: str) -> dict[str, Any]:
    facts = (
        ("France", "Paris"),
        ("Japan", "Tokyo"),
        ("Italy", "Rome"),
        ("Canada", "Ottawa"),
        ("Brazil", "Brasilia"),
        ("Australia", "Canberra"),
        ("Egypt", "Cairo"),
        ("India", "New Delhi"),
        ("Spain", "Madrid"),
        ("Kenya", "Nairobi"),
        ("Norway", "Oslo"),
        ("Peru", "Lima"),
    )
    country, capital = facts[index]
    wording = "What is the capital of" if split == "development" else "Name the capital city of"
    return task(
        f"v4-fact-{index:02d}",
        "factual_qa",
        f"{wording} {country}?",
        {"type": "exact_string_normalized", "expected": capital},
        f"factual_{split}_capital",
    )


def sentiment_task(index: int, split: str) -> dict[str, Any]:
    labels = ("positive", "negative", "neutral")
    label = labels[index % 3]
    text = {
        "positive": "The update is reliable and delightful.",
        "negative": "The update is broken and frustrating.",
        "neutral": "The update was installed on Tuesday.",
    }[label]
    prompt = (
        f"Classify sentiment as positive, negative, or neutral: {text}"
        if split == "development"
        else f"Return one sentiment label (positive/negative/neutral) for: {text}"
    )
    return task(
        f"v4-sentiment-{index:02d}",
        "sentiment",
        prompt,
        {"type": "label_exact", "expected": label},
        f"sentiment_{split}",
    )


def ner_task(index: int, split: str) -> dict[str, Any]:
    person, city = (f"Mira{index}", f"Osaka{index}")
    prompt = (
        f"Extract the named entities as a JSON array: {person} visited {city}."
        if split == "development"
        else f"Return only a JSON array of people and places in order: {person} arrived in {city}."
    )
    return task(
        f"v4-ner-{index:02d}",
        "ner",
        prompt,
        {"type": "json_contains", "required": [person, city]},
        f"ner_{split}_person_place",
    )


def summary_task(index: int, split: str) -> dict[str, Any]:
    keyword = f"signal{index}"
    if split == "development":
        prompt = f"Summarize in at most 10 words and include {keyword}: The {keyword} reduced failures after validation."
    else:
        prompt = f"Write one sentence of at most 10 words containing {keyword}: Engineers monitored {keyword} during deployment."
    return task(
        f"v4-summary-{index:02d}",
        "summarization",
        prompt,
        {
            "type": "summary_constraints",
            "max_words": 10,
            "max_sentences": 1,
            "must_include_all": [keyword],
        },
        f"summary_{split}_keyword",
    )


def code_debug_task(index: int, split: str) -> dict[str, Any]:
    value = 6 + index
    prompt = (
        f"What does this Python expression evaluate to? ({value} * 2) - {index}. Return only the value."
        if split == "development"
        else f"Debug mentally and return only the output: {value} + {value} - {index}."
    )
    return task(
        f"v4-debug-{index:02d}",
        "code_debugging",
        prompt,
        {"type": "code_output_exact", "expected": str(value * 2 - index)},
        f"code_debug_{split}_expression",
    )


def code_generation_task(index: int, split: str) -> dict[str, Any]:
    name = f"scale_{index}"
    multiplier = index + 2
    prompt = (
        f"Write Python code only. Define {name}(x) that returns x multiplied by {multiplier}."
        if split == "development"
        else f"Return Python code only defining {name}(value) that multiplies value by {multiplier}."
    )
    return task(
        f"v4-code-{index:02d}",
        "code_generation",
        prompt,
        {
            "type": "python_function_tests",
            "function_name": name,
            "tests": [{"args": [0], "expected": 0}, {"args": [3], "expected": 3 * multiplier}],
        },
        f"code_generation_{split}_scale",
    )


def formatting_task(index: int, split: str) -> dict[str, Any]:
    key, value = f"item{index}", 100 + index
    prompt = (
        f"Return valid JSON with key {key} and numeric value {value}."
        if split == "development"
        else f"Output only a JSON object mapping {key} to {value}."
    )
    return task(
        f"v4-format-{index:02d}",
        "formatting_json",
        prompt,
        {"type": "json_contains", "required": {key: value}},
        f"format_{split}_object",
    )


def mixed_task(index: int, split: str) -> dict[str, Any]:
    answer = 12 + index
    prompt = (
        f"A mixed instruction: calculate {answer - 3} plus 3, then return only the number."
        if split == "development"
        else f"Resolve this request and output the number only: {answer + 4} minus 4."
    )
    return task(
        f"v4-mixed-{index:02d}",
        "unknown_mixed",
        prompt,
        {"type": "numeric_exact", "expected": answer},
        f"mixed_{split}_arithmetic",
    )


def write_json(path: Path, payload: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    raise SystemExit(main())
