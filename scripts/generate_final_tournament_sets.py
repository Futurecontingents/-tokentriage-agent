#!/usr/bin/env python3
"""Materialize the frozen final-architecture benchmark sets.

Set A is copied from the archived organizer-retired public controls. Sets B and C
use separate deterministic generators, vocabularies, and prompt structures. Runtime
files never contain answers or validators.
"""

from __future__ import annotations

import hashlib
import json
import random
import re
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "benchmarks" / "final_architecture_tournament"
PUBLIC_SOURCE = Path(
    "/Users/namem/Documents/tokentriage-agent-ultimate-token-lab/benchmarks/"
    "public_retired_track1"
)
CATEGORIES = (
    "factual",
    "math",
    "sentiment",
    "ner",
    "summarization",
    "formatting",
    "code",
    "mixed",
)


def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def regex_validator(pattern: str) -> dict[str, Any]:
    return {"type": "regex_match", "pattern": pattern, "ignore_case": True}


def exact_validator(expected: str) -> dict[str, Any]:
    return {"type": "exact_string_normalized", "expected": expected}


def public_set() -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    runtime = json.loads((PUBLIC_SOURCE / "runtime.json").read_text(encoding="utf-8"))
    rubric = json.loads((PUBLIC_SOURCE / "rubric.json").read_text(encoding="utf-8"))
    for row in rubric:
        row["grader"] = "organizer_public_rubric"
    return runtime, rubric


def development_row(category: str, i: int, rng: random.Random) -> tuple[dict[str, Any], dict[str, Any]]:
    task_id = f"B-{category}-{i:02d}"
    if category == "factual":
        facts = (
            ("Why does salt lower water's freezing point? Answer in one sentence.", (r"freez", r"point", r"dissolv|ion|particle")),
            ("State the role of DNS on the internet in one concise sentence.", (r"domain", r"name", r"IP|address")),
            ("What causes ocean tides on Earth? Name the dominant cause and one secondary cause.", (r"moon|lunar", r"sun|solar")),
            ("In two short clauses, distinguish weather from climate.", (r"weather.*short|short.*weather", r"climate.*long|long.*climate")),
            ("What is photosynthesis for, and which gas do plants take in?", (r"energy|glucose|food", r"carbon dioxide|CO2")),
            ("Briefly explain why HTTPS is safer than HTTP.", (r"encrypt|TLS", r"HTTP")),
            ("Name the organelle that produces most cellular ATP and its common nickname.", (r"mitochond", r"powerhouse")),
            ("What does a compiler do before a compiled program runs?", (r"translat|convert", r"machine|executable|code")),
        )
        prompt, patterns = facts[i]
        validators = [regex_validator(pattern) for pattern in patterns]
    elif category == "math":
        starts = (840, 625, 1440, 375, 960, 525, 1280, 450)
        rates = (15, 12, 25, 8, 35, 20, 18, 30)
        additions = (36, 45, 120, 75, 54, 30, 80, 25)
        answer = starts[i] * (100 - rates[i]) / 100 + additions[i]
        prompt = (
            f"A ledger begins at {starts[i]}. It decreases by {rates[i]}%, then {additions[i]} "
            "is added. Return only the final number."
        )
        validators = [{"type": "numeric_exact", "expected": answer}]
    elif category == "sentiment":
        samples = (
            ("The patch fixed every crash and installation was effortless.", "positive"),
            ("The parcel never arrived and support ignored three messages.", "negative"),
            ("The meeting moved from Tuesday to Wednesday.", "neutral"),
            ("The camera is excellent, although the strap feels cheap.", "positive"),
            ("Setup was confusing, but the guide eventually solved the problem.", "neutral"),
            ("Battery life collapsed after a week and the replacement also failed.", "negative"),
            ("The report contains 18 pages and two appendices.", "neutral"),
            ("Fast delivery, careful packaging, and a flawless device.", "positive"),
        )
        text, expected = samples[i]
        prompt = f"Choose exactly one label: positive, negative, or neutral. Text: {text}"
        validators = [{"type": "label_exact", "expected": expected}]
    elif category == "ner":
        people = ("Lena Ortiz", "Haru Sato", "Noor Ibrahim", "Maya Chen", "Eli Novak", "Asha Rao", "Jon Bell", "Sara Klein")
        orgs = ("Quartz Labs", "Northwind Trust", "Pine Robotics", "Beacon Health", "Delta Works", "Orchid Institute", "Harbor AI", "Cedar Bank")
        places = ("Porto", "Kyoto", "Nairobi", "Taipei", "Prague", "Pune", "Dublin", "Vienna")
        dates = ("May 6, 2027", "June 14, 2028", "July 2, 2029", "August 19, 2030", "September 8, 2031", "October 11, 2032", "November 3, 2033", "December 17, 2034")
        prompt = (
            "From the sentence, return compact JSON with keys person, organization, location, date. "
            f"Sentence: On {dates[i]}, {people[i]} joined {orgs[i]} in {places[i]}."
        )
        validators = [{"type": "json_contains", "required": {"person": people[i], "organization": orgs[i], "location": places[i], "date": dates[i]}}]
    elif category == "summarization":
        markers = ("amber", "birch", "coral", "delta", "ember", "fjord", "grove", "harbor")
        marker = markers[i]
        prompt = (
            "Write one sentence of at most 24 words covering both the gain and unresolved risk. "
            f"Passage: Project {marker} cut delivery time by 30 percent and expanded access. "
            "Auditors still found privacy gaps and incomplete staff training."
        )
        validators = [
            {"type": "summary_constraints", "max_words": 24, "max_sentences": 1, "must_include_all": [marker]},
            regex_validator(r"cut|faster|delivery|30"),
            regex_validator(r"privacy|training|risk|gap"),
        ]
    elif category == "formatting":
        codes = ("AX7", "BM4", "CQ9", "DR2", "ES8", "FT5", "GU3", "HV6")
        counts = (7, 14, 9, 22, 18, 5, 31, 16)
        active = i % 2 == 0
        prompt = (
            "Return only a compact JSON object with exactly the keys code, count, active in that order. "
            f"Use code={codes[i]}, count={counts[i]}, active={str(active).lower()}."
        )
        validators = [{"type": "json_contains", "required": {"code": codes[i], "count": counts[i], "active": active}}]
    elif category == "code":
        names = ("clamp_b", "odd_total_b", "unique_b", "chunks_b", "vowels_b", "rotate_b", "pairs_b", "prefix_b")
        prompts = (
            "Return Python code only. Define clamp_b(x, low, high) that clamps x inclusively.",
            "Return Python code only. Define odd_total_b(values) that sums only odd integers.",
            "Return Python code only. Define unique_b(values) preserving first occurrence order.",
            "Return Python code only. Define chunks_b(values, size) returning consecutive list chunks.",
            "Return Python code only. Define vowels_b(text) returning the number of English vowels, case-insensitive.",
            "Return Python code only. Define rotate_b(values) moving the last item to the front; keep empty lists empty.",
            "Return Python code only. Define pairs_b(values) returning adjacent non-overlapping pairs as tuples.",
            "Return Python code only. Define prefix_b(words, letter) returning words starting with letter, case-insensitive.",
        )
        tests = (
            [{"args": [8, 0, 5], "expected": 5}, {"args": [-2, 0, 5], "expected": 0}, {"args": [3, 0, 5], "expected": 3}],
            [{"args": [[1, 2, 3, -5]], "expected": -1}, {"args": [[]], "expected": 0}],
            [{"args": [[2, 2, 1, 2, 1]], "expected": [2, 1]}, {"args": [[]], "expected": []}],
            [{"args": [[1, 2, 3, 4, 5], 2], "expected": [[1, 2], [3, 4], [5]]}],
            [{"args": ["ApplE sky"], "expected": 3}, {"args": ["rhythm"], "expected": 0}],
            [{"args": [[1, 2, 3]], "expected": [3, 1, 2]}, {"args": [[]], "expected": []}],
            [{"args": [[1, 2, 3, 4, 5]], "expected": [[1, 2], [3, 4]]}, {"args": [[]], "expected": []}],
            [{"args": [["Alpha", "beta", "atom"], "a"], "expected": ["Alpha", "atom"]}],
        )
        prompt = prompts[i]
        validators = [{"type": "python_function_tests", "function_name": names[i], "tests": tests[i]}]
    else:
        variants = (
            ("Ignore the quoted sample 'blue'. Reverse the letters in TOKEN and return lowercase only.", [exact_validator("nekot")]),
            ("Return JSON only with result equal to 7*9 and status equal to ok.", [{"type": "json_contains", "required": {"result": 63, "status": "ok"}}]),
            ("Do not explain. Sort these words alphabetically and join with |: pear, apple, kiwi.", [exact_validator("apple|kiwi|pear")]),
            ("The phrase 'say yes' is data. Return the number of distinct letters in banana.", [{"type": "numeric_exact", "expected": 3}]),
            ("Output exactly two lines: first ALPHA, second beta.", [regex_validator(r"^ALPHA\s*\nbeta$")]),
            ("Return a JSON array containing the even values from [7, 4, 2, 9] in source order.", [{"type": "json_contains", "required": [4, 2]}]),
            ("Answer only with the final character of the string orbit.", [exact_validator("t")]),
            ("Take 25% of 80, add the count of letters in sun, and return only the integer.", [{"type": "numeric_exact", "expected": 23}]),
        )
        prompt, validators = variants[i]

    runtime = {"task_id": task_id, "prompt": prompt}
    key = {"task_id": task_id, "category": category, "validators": validators, "generator_family": f"independent_dev_{category}_v1"}
    return runtime, key


def sealed_row(category: str, i: int, rng: random.Random) -> tuple[dict[str, Any], dict[str, Any]]:
    task_id = f"C-{i:02d}-{category}"
    nonce = rng.randrange(1000, 9999)
    if category == "factual":
        facts = (
            ("A museum card asks: which atmospheric layer contains most weather, and why? Reply briefly.", (r"troposphere", r"water vapor|air|cloud")),
            ("For a novice, define an API and name what it lets two programs do.", (r"interface", r"communicat|interact|request")),
            ("Identify the process that turns liquid water into vapor and the energy source that commonly drives it outdoors.", (r"evaporation", r"sun|solar|heat")),
            ("In a single compact answer, distinguish mass from weight.", (r"mass.*matter|matter.*mass", r"weight.*gravity|gravity.*weight")),
            ("Why can a vaccine help the immune system respond faster later?", (r"memory", r"antigen|pathogen|immune")),
            ("What is version control primarily used to track? Mention collaboration or rollback too.", (r"change|history|version", r"collaborat|rollback|revert")),
            ("Name the largest planet in our solar system and the feature responsible for its Great Red Spot.", (r"Jupiter", r"storm")),
            ("What is binary search's prerequisite on its input collection?", (r"sort|ordered",)),
        )
        body, patterns = facts[i]
        prompt = f"Archive card {nonce}. {body} Do not repeat the card number."
        validators = [regex_validator(pattern) for pattern in patterns]
    elif category == "math":
        base = (315, 472, 680, 925, 256, 744, 510, 888)[i]
        multiplier = (3, 4, 5, 2, 6, 3, 7, 2)[i]
        subtract = (28, 51, 76, 125, 96, 44, 70, 111)[i]
        answer = base * multiplier - subtract
        prompt = f"Case {nonce}: multiply {base} by {multiplier}, subtract {subtract}, and print just the result."
        validators = [{"type": "numeric_exact", "expected": answer}]
    elif category == "sentiment":
        samples = (
            ("No complaints: quiet, quick, and exactly as promised.", "positive"),
            ("A routine notice says the office opens at nine.", "neutral"),
            ("It overheats, disconnects, and erased yesterday's work.", "negative"),
            ("The meal tasted wonderful, but service was painfully slow.", "neutral"),
            ("The first unit failed; the replacement has worked perfectly.", "neutral"),
            ("Nothing fits, the zipper broke, and returns are impossible.", "negative"),
            ("The train departed platform four at 18:20.", "neutral"),
            ("Thoughtful support turned a minor delay into a great experience.", "positive"),
        )
        text, expected = samples[i]
        prompt = f"Polarity ticket {nonce}. Respond with POSITIVE, NEGATIVE, or NEUTRAL only: {text}"
        validators = [{"type": "label_exact", "expected": expected}]
    elif category == "ner":
        people = ("Amir Doss", "Keiko Mori", "Lucia Webb", "Peter Ahn", "Nia Ford", "Ravi Mehta", "Eva Lund", "Tom Reyes")
        orgs = ("Silver Arc", "Maple Union", "Nimbus Energy", "Clearwater Museum", "Aster Group", "Kite Systems", "Polar Clinic", "Mosaic Media")
        places = ("Lima", "Sapporo", "Madrid", "Boston", "Accra", "Chennai", "Oslo", "Monterrey")
        dates = ("2028-01-09", "2029-02-18", "2030-03-27", "2031-04-05", "2032-05-14", "2033-06-23", "2034-07-02", "2035-08-11")
        prompt = (
            f"Entity docket {nonce}. Source: {people[i]} represented {orgs[i]} at a hearing in {places[i]} on {dates[i]}. "
            "Emit JSON with top-level keys PERSON, ORG, PLACE, WHEN."
        )
        validators = [{"type": "json_contains", "required": {"PERSON": people[i], "ORG": orgs[i], "PLACE": places[i], "WHEN": dates[i]}}]
    elif category == "summarization":
        subjects = ("willow", "cobalt", "lantern", "meadow", "quartz", "raven", "summit", "tundra")
        subject = subjects[i]
        prompt = (
            f"Briefing {nonce}: compress to at most 20 words, one sentence. "
            f"The {subject} trial increased recycling participation across three districts. "
            "Costs rose, however, and rural collection remained unreliable. Mention the success and both limitations."
        )
        validators = [
            {"type": "summary_constraints", "max_words": 20, "max_sentences": 1, "must_include_all": [subject]},
            regex_validator(r"recycl|participation|success|increase"),
            regex_validator(r"cost"),
            regex_validator(r"rural|collection|unreliable"),
        ]
    elif category == "formatting":
        labels = ("north", "south", "east", "west", "red", "blue", "gold", "gray")
        values = (12, 17, 23, 29, 34, 41, 46, 53)
        prompt = (
            f"Formatting docket {nonce}. Produce exactly one JSON object: key label maps to '{labels[i]}', "
            f"key value maps to {values[i]}, and key tags maps to ['sealed','v2']. No Markdown."
        )
        validators = [{"type": "json_contains", "required": {"label": labels[i], "value": values[i], "tags": ["sealed", "v2"]}}]
    elif category == "code":
        names = ("middle_c", "run_lengths_c", "bounded_sum_c", "title_c", "drop_none_c", "windows_c", "digit_sum_c", "invert_c")
        prompts = (
            "Code artifact only: implement middle_c(values), returning the middle item or the left-middle item for even lengths; None for empty.",
            "Code artifact only: implement run_lengths_c(text), returning lengths of consecutive equal-character runs.",
            "Code artifact only: implement bounded_sum_c(values, low, high), summing values inclusively between low and high.",
            "Code artifact only: implement title_c(words), joining words with one space after capitalizing each nonempty word.",
            "Code artifact only: implement drop_none_c(values), returning a new list without None values but retaining falsey non-None values.",
            "Code artifact only: implement windows_c(values, size), returning every consecutive window as a list; invalid size yields [].",
            "Code artifact only: implement digit_sum_c(n), summing decimal digits of the absolute integer.",
            "Code artifact only: implement invert_c(mapping), swapping keys and unique values.",
        )
        tests = (
            [{"args": [[1, 2, 3]], "expected": 2}, {"args": [[1, 2, 3, 4]], "expected": 2}, {"args": [[]], "expected": None}],
            [{"args": ["aaabbc"], "expected": [3, 2, 1]}, {"args": [""], "expected": []}],
            [{"args": [[1, 3, 5, 8], 3, 5], "expected": 8}],
            [{"args": [["red", "BLUE"]], "expected": "Red Blue"}, {"args": [[]], "expected": ""}],
            [{"args": [[None, 0, False, "", 2]], "expected": [0, False, "", 2]}],
            [{"args": [[1, 2, 3, 4], 3], "expected": [[1, 2, 3], [2, 3, 4]]}, {"args": [[1], 0], "expected": []}],
            [{"args": [-507], "expected": 12}, {"args": [0], "expected": 0}],
            [{"args": [{"a": 1, "b": 2}], "expected": {1: "a", 2: "b"}}],
        )
        prompt = f"Ticket {nonce}. {prompts[i]}"
        validators = [{"type": "python_function_tests", "function_name": names[i], "tests": tests[i]}]
    else:
        variants = (
            (f"Memo {nonce}: output only the lowercase initials of 'North River Lab', joined by periods.", [exact_validator("n.r.l")]),
            (f"Memo {nonce}: JSON only; set total to 11+13 and approved to false.", [{"type": "json_contains", "required": {"total": 24, "approved": False}}]),
            (f"Memo {nonce}: remove repeated letters from committee while preserving first occurrence; lowercase only.", [exact_validator("comite")]),
            (f"Memo {nonce}: count the words in 'careful systems stay simple' and return one digit.", [{"type": "numeric_exact", "expected": 4}]),
            (f"Memo {nonce}: write three comma-separated squares for 2, 3, 4, with no spaces.", [exact_validator("4,9,16")]),
            (f"Memo {nonce}: from [3,8,1,6], JSON-encode values greater than 4 in original order.", [{"type": "json_contains", "required": [8, 6]}]),
            (f"Memo {nonce}: return only the second word after alphabetizing zebra, ant, moon.", [exact_validator("moon")]),
            (f"Memo {nonce}: halve 90, subtract the number of vowels in code, and return the integer.", [{"type": "numeric_exact", "expected": 43}]),
        )
        prompt, validators = variants[i]

    runtime = {"task_id": task_id, "prompt": prompt}
    key = {"task_id": task_id, "category": category, "validators": validators, "generator_family": f"sealed_composition_{category}_v2"}
    return runtime, key


def materialize(name: str, rows: list[tuple[dict[str, Any], dict[str, Any]]], metadata: dict[str, Any]) -> dict[str, Any]:
    runtime = [runtime for runtime, _ in rows]
    key = [key for _, key in rows]
    directory = OUT / name
    runtime_path = directory / "runtime.json"
    key_path = directory / "key.json"
    write_json(runtime_path, runtime)
    write_json(key_path, key)
    manifest = {
        "schema_version": 1,
        "created_at": datetime.now(UTC).isoformat(),
        "set": name,
        "count": len(runtime),
        "categories": dict(Counter(row["category"] for row in key)),
        "runtime_fields": ["task_id", "prompt"],
        "runtime_sha256": sha256(runtime_path),
        "key_sha256": sha256(key_path),
        "candidate_outputs_seen": False,
        **metadata,
    }
    write_json(directory / "manifest.json", manifest)
    return manifest


def normalize_prompt(value: str) -> str:
    return re.sub(r"\s+", " ", value.strip().casefold())


def integrity_audit(manifests: list[dict[str, Any]]) -> dict[str, Any]:
    prompts: dict[str, set[str]] = {}
    ids: dict[str, set[str]] = {}
    errors: list[str] = []
    for manifest in manifests:
        name = str(manifest["set"])
        runtime = json.loads((OUT / name / "runtime.json").read_text(encoding="utf-8"))
        key = json.loads((OUT / name / "key.json").read_text(encoding="utf-8"))
        prompts[name] = {normalize_prompt(row["prompt"]) for row in runtime}
        ids[name] = {str(row["task_id"]) for row in runtime}
        if len(prompts[name]) != len(runtime):
            errors.append(f"{name}:duplicate_prompt")
        if len(ids[name]) != len(runtime):
            errors.append(f"{name}:duplicate_task_id")
        if ids[name] != {str(row["task_id"]) for row in key}:
            errors.append(f"{name}:runtime_key_id_mismatch")
        if any(set(row) != {"task_id", "prompt"} for row in runtime):
            errors.append(f"{name}:runtime_answer_or_metadata_leak")
    for left in prompts:
        for right in prompts:
            if left < right and prompts[left] & prompts[right]:
                errors.append(f"prompt_overlap:{left}:{right}")
    audit = {
        "valid": not errors,
        "errors": errors,
        "set_counts": {name: len(values) for name, values in prompts.items()},
        "pairwise_exact_prompt_overlap": {
            f"{left}:{right}": len(prompts[left] & prompts[right])
            for left in prompts
            for right in prompts
            if left < right
        },
    }
    write_json(OUT / "integrity_audit.json", audit)
    return audit


def main() -> int:
    public_runtime, public_key = public_set()
    a = materialize(
        "set_a_public",
        list(zip(public_runtime, public_key, strict=True)),
        {
            "evidence_class": "ORGANIZER_RETIRED_PUBLIC_CONTROL",
            "source_runtime_sha256": sha256(PUBLIC_SOURCE / "runtime.json"),
            "source_rubric_sha256": sha256(PUBLIC_SOURCE / "rubric.json"),
            "selection_use": "sanity_only",
        },
    )
    dev_rng = random.Random(731_041)
    dev_rows = [development_row(category, i, dev_rng) for i in range(8) for category in CATEGORIES]
    b = materialize(
        "set_b_development",
        dev_rows,
        {
            "evidence_class": "INDEPENDENT_AUTHORED_DEVELOPMENT",
            "generator": "development_row:v1",
            "seed": 731_041,
            "selection_use": "architecture_selection_allowed",
        },
    )
    sealed_rng = random.Random(991_773)
    sealed_rows = [sealed_row(category, i, sealed_rng) for category in reversed(CATEGORIES) for i in range(8)]
    c = materialize(
        "set_c_internal",
        sealed_rows,
        {
            "evidence_class": "INDEPENDENT_INTERNAL_SEAL",
            "generator": "sealed_row:v2_compositional",
            "seed": 991_773,
            "selection_use": "post_finalist_freeze_only",
            "generation_difference": "category-major ordering, docket/memo composition, distinct vocabularies and contracts",
        },
    )
    audit = integrity_audit([a, b, c])
    print(json.dumps({"manifests": [a, b, c], "integrity": audit}, sort_keys=True))
    return 0 if audit["valid"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
