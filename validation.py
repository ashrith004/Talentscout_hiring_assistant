from __future__ import annotations

import re


EMAIL_PATTERN = re.compile(r"^[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}$", re.IGNORECASE)
PHONE_PATTERN = re.compile(r"^\+?[0-9()\-\s]{8,20}$")


def normalize_whitespace(value: str) -> str:
    return " ".join(value.strip().split())


def validate_non_empty(value: str) -> bool:
    return bool(normalize_whitespace(value))


def validate_email(value: str) -> bool:
    return bool(EMAIL_PATTERN.fullmatch(normalize_whitespace(value)))


def validate_phone(value: str) -> bool:
    return bool(PHONE_PATTERN.fullmatch(normalize_whitespace(value)))


def validate_experience(value: str) -> bool:
    cleaned = normalize_whitespace(value)
    return bool(re.fullmatch(r"\d+(\.\d+)?(\+)?", cleaned))


def parse_tech_stack(value: str) -> list[str]:
    raw_items = re.split(r"[,/|]", value)
    normalized = [normalize_whitespace(item) for item in raw_items]
    deduped: list[str] = []
    seen: set[str] = set()
    for item in normalized:
        key = item.lower()
        if item and key not in seen:
            deduped.append(item)
            seen.add(key)
    return deduped