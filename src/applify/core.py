"""Phase 1 core logic for ingesting a rough app idea."""

from __future__ import annotations

from dataclasses import dataclass
import re


@dataclass(frozen=True)
class AppBrief:
    """Structured representation of a product idea."""

    name: str
    audience: str
    problem: str
    core_features: list[str]


SECTION_PATTERNS = {
    "name": re.compile(r"(?:^|\n)\s*name\s*:\s*(.+)", re.IGNORECASE),
    "audience": re.compile(r"(?:^|\n)\s*(?:audience|users?|for)\s*:\s*(.+)", re.IGNORECASE),
    "problem": re.compile(r"(?:^|\n)\s*(?:problem|pain(?:\s*point)?)\s*:\s*(.+)", re.IGNORECASE),
    "features": re.compile(r"(?:^|\n)\s*(?:features?|must\s*have)\s*:\s*(.+)", re.IGNORECASE),
}


def parse_idea(raw_text: str) -> AppBrief:
    """Convert free-form text into a minimal structured app brief.

    Supports two formats:
    1) Sectioned text with fields like `Name:`, `Audience:`, `Problem:`, `Features:`
    2) Natural language fallback using lightweight heuristics.
    """

    if not raw_text or not raw_text.strip():
        raise ValueError("Idea text cannot be empty.")

    text = _normalize_whitespace(raw_text)

    name = _extract_section_value("name", raw_text) or _extract_name_from_sentence(text)
    audience = _extract_section_value("audience", raw_text) or _extract_after_keywords(
        text,
        [" for ", " targeting ", " aimed at "],
        default="general users",
    )
    problem = _extract_section_value("problem", raw_text) or _extract_after_keywords(
        text,
        [" helps ", " solves ", " fixes ", " reduces "],
        default="an identified user pain point",
    )
    features_raw = _extract_section_value("features", raw_text)
    features = _extract_features(features_raw or text)

    return AppBrief(
        name=_clean_phrase(name, title_case=True),
        audience=_clean_phrase(audience),
        problem=_clean_phrase(problem),
        core_features=features,
    )


def _normalize_whitespace(text: str) -> str:
    return " ".join(text.strip().split())


def _extract_section_value(section: str, raw_text: str) -> str | None:
    pattern = SECTION_PATTERNS[section]
    match = pattern.search(raw_text)
    if not match:
        return None
    return match.group(1).strip().split("\n", 1)[0].strip()


def _extract_name_from_sentence(text: str) -> str:
    first_sentence = text.split(".", 1)[0]

    copula_markers = [" is ", " helps ", " solves "]
    for marker in copula_markers:
        if marker in first_sentence.lower():
            idx = first_sentence.lower().index(marker)
            candidate = first_sentence[:idx].strip(" ,:-")
            if len(candidate.split()) <= 6 and candidate:
                return candidate

    capitalized_words = [w for w in re.findall(r"[A-Za-z][A-Za-z0-9'-]*", first_sentence) if w[0].isupper()]
    if len(capitalized_words) >= 2:
        return " ".join(capitalized_words[:2])

    return "New App"


def _extract_after_keywords(text: str, keywords: list[str], default: str) -> str:
    lowered = text.lower()
    for keyword in keywords:
        if keyword in lowered:
            start = lowered.index(keyword) + len(keyword)
            fragment = text[start:]
            value = re.split(r"[\.;]", fragment, maxsplit=1)[0]
            value = value.split(",", 1)[0].strip()
            if value:
                return value
    return default


def _extract_features(text: str) -> list[str]:
    lowered = text.lower()

    if any(marker in lowered for marker in ["features:", "must have:"]):
        candidate = text
    else:
        candidate = ""
        for marker in [" with ", " including ", " features ", " must have "]:
            if marker in lowered:
                start = lowered.index(marker) + len(marker)
                candidate = text[start:]
                break

        if not candidate and "," in text and len(text.split()) <= 40:
            candidate = text

    if not candidate:
        return ["user authentication", "dashboard", "basic analytics"]

    chunk = re.split(r"[\.;]", candidate, maxsplit=1)[0]
    parts = re.split(r",| and |\n|\|", chunk)

    cleaned: list[str] = []
    seen: set[str] = set()
    for part in parts:
        feature = _clean_phrase(part)
        if not feature:
            continue
        key = feature.lower()
        if key not in seen:
            seen.add(key)
            cleaned.append(feature)
        if len(cleaned) == 7:
            break

    return cleaned or ["user authentication", "dashboard", "basic analytics"]


def _clean_phrase(value: str, title_case: bool = False) -> str:
    cleaned = re.sub(r"\s+", " ", value).strip(" \t\n\r,.;:-")
    return cleaned.title() if title_case else cleaned
