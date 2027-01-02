"""Conservative, evidence-backed extraction from OCR word boxes."""

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
import re
from typing import Literal


FieldName = Literal["invoice_number", "invoice_date", "total"]
CandidateName = Literal["direct", "classical", "restored"]
Box = tuple[int, int, int, int]
FieldFlag = Literal[
    "missing", "ambiguous_date", "multiple_values", "candidate_disagreement",
    "candidate_missing", "low_confidence", "rescued_empty_direct",
]
FIELD_NAMES = ("invoice_number", "invoice_date", "total")
MIN_WORD_CONFIDENCE = 70
LABELS = {
    "invoice_number": r"invoice\s*(?:number\b|no\b\.?|#|id\b)",
    "invoice_date": r"(?:invoice|issue)\s+date\b",
    "total": r"(?:grand\s+total|invoice\s+total|total(?:\s+(?:due|amount))?|amount\s+due)\b",
}
PATTERNS = {
    "invoice_number": r"(?P<value>(?=[A-Z0-9._/-]*\d)[A-Z0-9][A-Z0-9._/-]*[A-Z0-9]|[0-9])(?![\w./-])",
    "invoice_date": r"(?P<value>\d{4}-\d{2}-\d{2}|\d{1,2}[./-]\d{1,2}[./-]\d{4})(?![\w./-])",
    "total": r"(?P<value>(?:(?:INR|USD|EUR|GBP|₹|\$|€|£)\s*)?(?:\d{1,3}(?:,\d{3})+|\d+)\.\d{2}(?![\d.,])(?:\s+(?:INR|USD|EUR|GBP)\b)?)",
}
MATCHERS = {
    name: re.compile(r"^\s*" + LABELS[name] + r"\s*[:.]?\s*" + PATTERNS[name], re.I)
    for name in FIELD_NAMES
}
CURRENCY = {"₹": "INR", "$": "$", "€": "EUR", "£": "GBP"}


@dataclass(frozen=True)
class Evidence:
    candidate: CandidateName
    text: str
    box: Box
    value: str | None
    currency: str | None
    flags: list[FieldFlag]


@dataclass(frozen=True)
class InvoiceField:
    value: str | None
    currency: str | None
    review_required: bool
    review_flags: list[FieldFlag]
    evidence: list[Evidence]


def word_lines(words: list[dict]) -> list[list[dict]]:
    """Group axis-aligned OCR boxes by vertical overlap, then read left to right."""
    lines = []
    line = []
    top = bottom = 0
    ordered = sorted(words, key=lambda word: (word["box"][1] + word["box"][3], word["box"][0]))
    for word in ordered:
        _, word_top, _, word_bottom = word["box"]
        if not word["text"].strip() or word_bottom <= word_top:
            continue
        overlap = min(bottom, word_bottom) - max(top, word_top)
        if not line or overlap < 0.5 * min(bottom - top, word_bottom - word_top):
            if line:
                lines.append(sorted(line, key=lambda item: item["box"][0]))
            line = [word]
            top, bottom = word_top, word_bottom
        else:
            line.append(word)
    if line:
        lines.append(sorted(line, key=lambda item: item["box"][0]))
    return lines


def normalize(name: FieldName, raw: str) -> tuple[str | None, str | None, list[FieldFlag]]:
    if name == "invoice_number":
        return raw, None, []
    if name == "invoice_date":
        try:
            if re.fullmatch(r"\d{4}-\d{2}-\d{2}", raw):
                return date.fromisoformat(raw).isoformat(), None, []
            first, second, year = map(int, re.split(r"[./-]", raw))
            if first <= 12 and second <= 12 and first != second:
                return None, None, ["ambiguous_date"]
            month, day = (second, first) if first > 12 else (first, second)
            return date(year, month, day).isoformat(), None, []
        except ValueError:
            return None, None, ["ambiguous_date"]

    currency_tokens = re.findall(r"INR|USD|EUR|GBP|[₹$€£]", raw.upper())
    currencies = {CURRENCY.get(token, token) for token in currency_tokens}
    amount = re.search(r"\d[\d,]*\.\d{2}", raw)
    if len(currencies) > 1:
        return None, None, ["multiple_values"]
    return str(Decimal(amount[0].replace(",", ""))), next(iter(currencies), None), []


def find_evidence(words: list[dict], candidate: CandidateName) -> dict[FieldName, list[Evidence]]:
    found = {name: [] for name in FIELD_NAMES}
    for line in word_lines(words):
        pieces = []
        positions = []
        cursor = 0
        for word in line:
            piece = word["text"].strip()
            positions.append((cursor, cursor + len(piece), word))
            pieces.append(piece)
            cursor += len(piece) + 1
        transcript = " ".join(pieces)
        for name, pattern in MATCHERS.items():
            match = pattern.match(transcript)
            if not match:
                continue
            start, end = match.span("value")
            support = [word for left, right, word in positions if left < end and right > start]
            boxes = [word["box"] for word in support]
            box = (min(b[0] for b in boxes), min(b[1] for b in boxes),
                   max(b[2] for b in boxes), max(b[3] for b in boxes))
            raw = match["value"]
            value, currency, flags = normalize(name, raw)
            label_and_value = [word for left, _, word in positions if left < end]
            if any(word["confidence"] < MIN_WORD_CONFIDENCE for word in label_and_value):
                flags.append("low_confidence")
            found[name].append(Evidence(candidate, raw, box, value, currency, flags))
    return found


def distinct_values(evidence: list[Evidence]) -> set[tuple[str, str | None]]:
    return {(item.value, item.currency) for item in evidence if item.value is not None}


def extract_invoice_fields(
    candidates: dict[CandidateName, dict], selected: CandidateName, page_flags: list[str],
) -> dict[FieldName, InvoiceField]:
    extracted = {key: find_evidence(item["words"], key) for key, item in candidates.items()}
    fields = {}
    for name in FIELD_NAMES:
        primary = extracted[selected][name]
        other = [item for key, mapping in extracted.items() if key != selected for item in mapping[name]]
        evidence = primary + other
        flags = [flag for item in evidence for flag in item.flags]
        values = distinct_values(primary)
        value, currency = None, None
        if not primary:
            flags.append("missing")
        elif len(values) > 1:
            flags.append("multiple_values")
        elif len(values) == 1 and all(item.value is not None for item in primary):
            value, currency = next(iter(values))
        if other and distinct_values(primary) != distinct_values(other):
            flags.append("candidate_disagreement")
        elif len(candidates) > 1 and primary and not other:
            flags.append("candidate_missing")
        if primary and "rescued_empty_direct" in page_flags:
            flags.append("rescued_empty_direct")
        unique_flags = list(dict.fromkeys(flags))
        fields[name] = InvoiceField(value, currency, bool(unique_flags), unique_flags, evidence)
    return fields
