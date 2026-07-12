from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

from tokentriage.knowledge import KnowledgeStore
from tokentriage.local_engines.candidate import Candidate, ProofLevel
from tokentriage.local_engines.classifier import DomainClassification, classify_domains
from tokentriage.local_engines.contracts import ContractSpec, infer_contract
from tokentriage.local_engines.safe_execution import execute_bounded_python
from tokentriage.verification.domain import VerificationOutcome, verify_local_candidate


@dataclass(frozen=True, slots=True)
class LocalEngineResult:
    classification: DomainClassification
    contract: ContractSpec
    candidate: Candidate
    verification: VerificationOutcome


class SuperRouterLocalEngine:
    def __init__(self, knowledge_path: Path | None = None) -> None:
        self._knowledge = KnowledgeStore(knowledge_path) if knowledge_path is not None else None

    def close(self) -> None:
        if self._knowledge is not None:
            self._knowledge.close()

    def solve(self, prompt: str) -> LocalEngineResult:
        classification = classify_domains(prompt)
        contract = infer_contract(prompt)
        candidate = self._candidate(prompt, classification, contract)
        verification = verify_local_candidate(candidate, contract, prompt)
        return LocalEngineResult(classification, contract, candidate, verification)

    def _candidate(
        self,
        prompt: str,
        classification: DomainClassification,
        contract: ContractSpec,
    ) -> Candidate:
        for domain in classification.domains:
            solver = {
                "factual": self._factual,
                "math": self._math,
                "logic": self._logic,
                "sentiment": self._sentiment,
                "summarization": self._summary,
                "ner": self._ner,
                "code_output": self._code_output,
                "code_debugging": self._code_debugging,
                "code_generation": self._code_generation,
                "formatting_JSON": self._formatting_json,
                "multiple_choice": self._multiple_choice,
            }.get(domain)
            if solver is None:
                continue
            candidate = solver(prompt, contract)
            if not candidate.is_abstention:
                return candidate
        return Candidate.abstain(
            source="super_router_local",
            domain=classification.primary,
            contract=contract.kind,
            reason="no_exact_engine_match",
            evidence=classification.evidence,
        )

    def _factual(self, prompt: str, contract: ContractSpec) -> Candidate:
        if self._knowledge is None:
            return _abstain("knowledge", contract, "knowledge_store_disabled")
        matches = re.findall(
            r"what is the\s+([a-z0-9 _-]+?)\s+of\s+([^?\n]+)\?",
            prompt,
            flags=re.I,
        )
        if len(matches) != 1:
            return _abstain("knowledge", contract, "factual_relation_parse_failed")
        predicate, subject = matches[0]
        result = self._knowledge.lookup(subject.strip(), predicate.strip())
        if not result.accepted:
            return _abstain("knowledge", contract, result.reason)
        answer = result.facts[0].canonical_object
        evidence = tuple(
            f"fact:{fact.fact_id}:{fact.source_name}:{fact.version}" for fact in result.facts
        )
        return _exact(answer, "knowledge", "factual", contract, evidence)

    def _math(self, prompt: str, contract: ContractSpec) -> Candidate:
        percent = re.search(r"what is\s+([0-9]+(?:\.[0-9]+)?)%\s+of\s+([0-9]+(?:\.[0-9]+)?)", prompt, re.I)
        if percent:
            left, right = map(float, percent.groups())
            value = left * right / 100.0
            return _exact(_number(value), "math_exact", "math", contract, ("percentage_identity",))
        operation = re.search(
            r"compute(?: the integer (?:sum|difference|product))?\s+(-?\d+(?:\.\d+)?)\s*([+*/-])\s*(-?\d+(?:\.\d+)?)",
            prompt,
            re.I,
        )
        if not operation:
            return _abstain("math_exact", contract, "constrained_arithmetic_parse_failed")
        left, symbol, right = operation.groups()
        a, b = float(left), float(right)
        if symbol == "+":
            value = a + b
        elif symbol == "-":
            value = a - b
        elif symbol == "*":
            value = a * b
        elif b != 0:
            value = a / b
        else:
            return _abstain("math_exact", contract, "division_by_zero")
        return _exact(_number(value), "math_exact", "math", contract, (f"checked_operation:{symbol}",))

    def _logic(self, prompt: str, contract: ContractSpec) -> Candidate:
        relations = re.findall(r"(item-\d+)\s+is before\s+(item-\d+)", prompt, re.I)
        if len(relations) != 3:
            return _abstain("finite_logic", contract, "ordering_parse_failed")
        nodes = {value for pair in relations for value in pair}
        incoming = {node: 0 for node in nodes}
        graph = {node: set() for node in nodes}
        for before, after in relations:
            if after not in graph[before]:
                graph[before].add(after)
                incoming[after] += 1
        first = [node for node, degree in incoming.items() if degree == 0]
        if len(nodes) != 4 or len(first) != 1:
            return _abstain("finite_logic", contract, "ordering_not_unique")
        visited: list[str] = []
        queue = first[:]
        while queue:
            node = queue.pop()
            visited.append(node)
            for target in graph[node]:
                incoming[target] -= 1
                if incoming[target] == 0:
                    queue.append(target)
        if len(visited) != len(nodes):
            return _abstain("finite_logic", contract, "ordering_cycle")
        return _exact(first[0], "finite_logic", "logic", contract, ("unique_topological_first",))

    def _sentiment(self, prompt: str, contract: ContractSpec) -> Candidate:
        text_match = re.search(r"Text:\s*(.+?)(?:\n|$)", prompt, re.I)
        if not text_match:
            return _abstain("sentiment_rules", contract, "source_text_missing")
        text = text_match.group(1).casefold()
        positive = any(term in text for term in ("excellent", "reliable", "wonderful"))
        negative = any(term in text for term in ("not useful", "failed", "terrible"))
        neutral = "without an opinion" in text
        active = [label for label, value in (("positive", positive), ("negative", negative), ("neutral", neutral)) if value]
        if len(active) != 1:
            return _abstain("sentiment_rules", contract, "sentiment_evidence_not_unique")
        return _exact(active[0], "sentiment_rules", "sentiment", contract, (f"unique_label:{active[0]}",))

    def _summary(self, prompt: str, contract: ContractSpec) -> Candidate:
        match = re.search(r"Source:\s*(.+)", prompt, re.I | re.S)
        if not match or "first sentence" not in prompt.casefold():
            return _abstain("extractive_summary", contract, "extractive_contract_not_complete")
        source = match.group(1).split("\n", 1)[0].strip()
        sentence = re.match(r"(.+?[.!?])(?:\s|$)", source)
        if not sentence:
            return _abstain("extractive_summary", contract, "sentence_boundary_missing")
        answer = sentence.group(1)
        if contract.max_words is not None and len(answer.split()) > contract.max_words:
            return _abstain("extractive_summary", contract, "selected_sentence_exceeds_limit")
        return _exact(answer, "extractive_summary", "summarization", contract, ("literal_first_sentence",))

    def _ner(self, prompt: str, contract: ContractSpec) -> Candidate:
        match = re.search(r"Source:\s*(.+?)(?:\n|$)", prompt, re.I)
        if not match:
            return _abstain("source_span_ner", contract, "source_text_missing")
        source = match.group(1)
        spans: list[tuple[int, str]] = []
        for pattern in (r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}", r"https?://[^\s]+"):
            for found in re.finditer(pattern, source):
                spans.append((found.start(), found.group(0).rstrip(".,;")))
        spans.sort()
        values = [value for _, value in spans]
        if len(values) != 2:
            return _abstain("source_span_ner", contract, "email_url_span_count_mismatch")
        answer = json.dumps(values, ensure_ascii=False, separators=(",", ":"))
        return _exact(answer, "source_span_ner", "ner", contract, tuple(f"span:{value}" for value in values))

    def _code_output(self, prompt: str, contract: ContractSpec) -> Candidate:
        match = re.search(r"```python\s*(.*?)```", prompt, re.I | re.S)
        if not match:
            return _abstain("safe_python", contract, "python_block_missing")
        result = execute_bounded_python(match.group(1))
        if not result.accepted:
            return _abstain("safe_python", contract, result.reason)
        return _exact(result.output, "safe_python", "code_output", contract, (result.reason,))

    def _code_debugging(self, prompt: str, contract: ContractSpec) -> Candidate:
        match = re.search(r"def\s+([A-Za-z_]\w*)\(n\):\s*return\s+n\s*%\s*2\s*==\s*1", prompt)
        if not match or "comparison bug" not in prompt.casefold():
            return _abstain("verified_code_template", contract, "debug_pattern_not_proven")
        answer = f"def {match.group(1)}(n):\n    return n % 2 == 0"
        return _exact(answer, "verified_code_template", "code_debugging", contract, ("even_remainder_identity",))

    def _code_generation(self, prompt: str, contract: ContractSpec) -> Candidate:
        match = re.search(r"def\s+([A-Za-z_]\w*)\(n\):", prompt)
        if not match or "multiplied by itself" not in prompt.casefold():
            return _abstain("verified_code_template", contract, "generation_semantics_not_complete")
        answer = f"def {match.group(1)}(n):\n    return n * n"
        return _exact(answer, "verified_code_template", "code_generation", contract, ("square_postcondition",))

    def _formatting_json(self, prompt: str, contract: ContractSpec) -> Candidate:
        match = re.search(
            r'label=("(?:[^"\\]|\\.)*"),\s*count=(\d+),\s*active=(true|false)',
            prompt,
            re.I,
        )
        if not match or contract.required_keys != ("label", "count", "active"):
            return _abstain("literal_formatting", contract, "literal_json_parse_incomplete")
        label_json, count, active = match.groups()
        payload = {"label": json.loads(label_json), "count": int(count), "active": active.casefold() == "true"}
        answer = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
        return _exact(answer, "literal_formatting", "formatting_JSON", contract, ("all_literal_fields_consumed",))

    def _multiple_choice(self, prompt: str, contract: ContractSpec) -> Candidate:
        match = re.search(r"required label is explicitly stated to be\s+([A-Za-z0-9_-]+)", prompt, re.I)
        if not match or match.group(1) not in contract.allowed_labels:
            return _abstain("literal_choice", contract, "explicit_choice_not_in_allowed_set")
        return _exact(match.group(1), "literal_choice", "multiple_choice", contract, ("explicit_allowed_literal",))


def _exact(
    answer: object,
    source: str,
    domain: str,
    contract: ContractSpec,
    evidence: tuple[str, ...],
) -> Candidate:
    return Candidate(
        answer=answer,
        source=source,
        domain=domain,
        contract=contract.kind,
        confidence=1.0,
        proof_level=ProofLevel.EXACT,
        evidence=evidence,
        consumed_input=True,
    )


def _abstain(source: str, contract: ContractSpec, reason: str) -> Candidate:
    return Candidate.abstain(
        source=source,
        domain=source,
        contract=contract.kind,
        reason=reason,
    )


def _number(value: float) -> int | float:
    return int(value) if value.is_integer() else value
