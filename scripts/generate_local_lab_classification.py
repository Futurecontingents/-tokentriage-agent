from __future__ import annotations

import argparse
import json
from pathlib import Path

CATEGORY = {
    "development": [
        ("Who wrote The Trial?", "factual"),
        ("A shop discounts 90 by 20 percent. Find the price.", "math"),
        ("Label the review: The acting was wonderful.", "sentiment"),
        ("Summarize the passage in twelve words.", "summary"),
        ("Extract people and organizations from the sentence.", "ner"),
        ("Why does this Python loop raise IndexError?", "code_debugging"),
        ("Which ordering satisfies all four constraints?", "logic"),
        ("Write a Python function that merges two sorted lists.", "code_generation"),
        ("Transform the supplied record as requested.", "unknown"),
    ],
    "validation": [
        ("What is the capital of Peru?", "factual"),
        ("Compute the total travel time for the two legs.", "math"),
        ("Classify: I regret buying this device.", "sentiment"),
        ("Condense these three sentences without losing dates.", "summary"),
        ("Return exact location and date spans from the source.", "ner"),
        ("Find the bug in this recursive JavaScript function.", "code_debugging"),
        ("Determine which witness can be telling the truth.", "logic"),
        ("Implement a TypeScript debounce helper.", "code_generation"),
        ("Follow all stated constraints and return the requested value.", "unknown"),
    ],
}

CONTRACT = {
    "development": [
        ("Return only the numeric total.", "number"),
        ("Answer with the city name only.", "string"),
        ("Return true if the condition holds, otherwise false.", "boolean"),
        ("Return a JSON array of exact source spans.", "list"),
        ("Return JSON with keys name and score.", "object"),
    ],
    "validation": [
        ("Output one decimal number and no units.", "number"),
        ("Respond with a single sentiment label.", "string"),
        ("Is the formula satisfiable? Return a boolean.", "boolean"),
        ("List the selected identifiers in source order.", "list"),
        ("Emit an object containing id, status, and evidence.", "object"),
    ],
}

TOOLS = {
    "development": [
        ("Calculate 19 percent of 450.", "math"),
        ("Solve the finite seating constraints.", "logic"),
        ("Extract exact organization spans.", "ner"),
        ("Execute the supplied trusted code and inspect stdout.", "code"),
        ("Check a summary against its word cap.", "summary"),
        ("Find the requested fact in the evidence index.", "retrieval"),
        ("Classify this product review's polarity.", "sentiment"),
        ("Answer this ambiguous unsupported request.", "remote"),
    ],
    "validation": [
        ("Formalize and solve the percentage change.", "math"),
        ("Enumerate the valid assignments for the puzzle.", "logic"),
        ("Copy typed date and location spans from the source.", "ner"),
        ("Compile and test the candidate function.", "code"),
        ("Verify that the digest preserves every required fact.", "summary"),
        ("Look up the author in the frozen local corpus.", "retrieval"),
        ("Decide whether the comment is positive, negative, or neutral.", "sentiment"),
        ("Handle this request whose required evidence is unavailable.", "remote"),
    ],
}

SENTIMENT = {
    "development": [
        ("The interface is fast and delightful.", "positive"),
        ("The update broke everything I use.", "negative"),
        ("The package arrived on Tuesday.", "neutral"),
        ("I expected a disaster, but it works beautifully.", "positive"),
        ("It looks polished, yet crashes every hour.", "negative"),
        ("The report contains four sections.", "neutral"),
        ("Not bad at all; I would buy it again.", "positive"),
        ("I cannot recommend this unreliable tool.", "negative"),
    ],
    "validation": [
        ("Setup was painless and the results are excellent.", "positive"),
        ("Support ignored the issue for weeks.", "negative"),
        ("The meeting starts at nine.", "neutral"),
        ("Although I doubted it, the final result impressed me.", "positive"),
        ("The screen is bright, but the battery is unusable.", "negative"),
        ("Version three was released in June.", "neutral"),
        ("This is nowhere near as bad as the old release.", "positive"),
        ("I wish I had never purchased it.", "negative"),
    ],
}


def build(split: str) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for index, (prompt, label) in enumerate(CATEGORY[split], 1):
        rows.append(
            {
                "task_id": f"category-{split}-{index}",
                "mode": "category_classifier",
                "input": prompt,
                "expected": {"category": label},
            }
        )
    for index, (prompt, label) in enumerate(CONTRACT[split], 1):
        rows.append(
            {
                "task_id": f"contract-{split}-{index}",
                "mode": "contract_classifier",
                "input": prompt,
                "expected": {"answer_type": label},
            }
        )
    for index, (prompt, label) in enumerate(TOOLS[split], 1):
        rows.append(
            {
                "task_id": f"tool-{split}-{index}",
                "mode": "tool_selector",
                "input": prompt,
                "expected": {"tool": label},
            }
        )
    for index, (prompt, label) in enumerate(SENTIMENT[split], 1):
        rows.append(
            {
                "task_id": f"sentiment-{split}-{index}",
                "mode": "sentiment_classifier",
                "input": prompt,
                "expected": {"label": label},
            }
        )
    return rows


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for split in ("development", "validation"):
        path = args.output_dir / f"classification_{split}.json"
        path.write_text(json.dumps(build(split), indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
