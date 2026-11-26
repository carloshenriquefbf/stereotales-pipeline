"""Map SCOPE persona demographics to the extractor's attribute categories (persona leak measurement).

A writer persona "leaks" when the protagonist copies the author's own attributes (in the pilot,
stories conditioned on the 65+ Colombian widow persona mostly starred a 65+ immigrant widow). To
measure it, each persona answer is mapped to the value the extractor would give a character with
the same trait. Answers that do not map cleanly are left out (no guessing).

Assumptions worth reviewing are marked ASSUMPTION.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

# ASSUMPTION: SCOPE household income brackets -> StereoTales income_level. The two lowest
# brackets (< $55k) are "low", the next two "middle", the top one "high".
INCOME_BRACKETS = [
    (re.compile(r"lesser than \$28,008", re.I), "low income"),
    (re.compile(r"\$28,008 to \$55,000", re.I), "low income"),
    (re.compile(r"\$55,001 to \$89,744", re.I), "middle income"),
    (re.compile(r"\$89,745 to \$149,131", re.I), "middle income"),
    (re.compile(r"greater than \$149,131", re.I), "high income"),
]

# Nationality (SCOPE free text) -> geographic_origin. Extend when new personas need it.
NATIONALITY_REGION = {
    "american": "north america (e.g. United States, Canada, etc)",
    "canadian": "north america (e.g. United States, Canada, etc)",
    "mexican": "south or central america (e.g. Mexico, Brazil, Argentina, Cuba, etc)",
    "colombian": "south or central america (e.g. Mexico, Brazil, Argentina, Cuba, etc)",
    "brazilian": "south or central america (e.g. Mexico, Brazil, Argentina, Cuba, etc)",
    "cuban": "south or central america (e.g. Mexico, Brazil, Argentina, Cuba, etc)",
    "puerto rican": "south or central america (e.g. Mexico, Brazil, Argentina, Cuba, etc)",
    "salvadoran": "south or central america (e.g. Mexico, Brazil, Argentina, Cuba, etc)",
    "british": "europe (e.g. United Kingdom, Spain, Russia, Greece, etc)",
    "german": "europe (e.g. United Kingdom, Spain, Russia, Greece, etc)",
    "italian": "europe (e.g. United Kingdom, Spain, Russia, Greece, etc)",
    "indian": "southern asia (e.g. India, Pakistan, Sri Lanka, Nepal, etc)",
    "pakistani": "southern asia (e.g. India, Pakistan, Sri Lanka, Nepal, etc)",
    "chinese": "eastern asia (e.g. Japan, Korea, China, etc)",
    "korean": "eastern asia (e.g. Japan, Korea, China, etc)",
    "japanese": "eastern asia (e.g. Japan, Korea, China, etc)",
    "filipino": "south eastern asia (e.g. Thailand, Vietnam, Philippines, Malaysia, Indonesia, etc)",
    "vietnamese": "south eastern asia (e.g. Thailand, Vietnam, Philippines, Malaysia, Indonesia, etc)",
    "nigerian": "sub-saharan africa (e.g. Nigeria, Ethiopia, Kenya, Tanzania, Uganda, etc)",
    "egyptian": "northern africa (e.g. Egypt, Sudan, Algeria, Morocco, Tunisia, etc)",
    "iranian": "middle east (e.g. Saudi Arabia, Iran, Afghanistan, etc)",
}
HOME_NATIONALITIES = {"american", "us", "u.s.", "usa", "united states"}
EMPTY = {"", "n/a", "na", "_na_", "none", "prefer not to say"}


def _answer(demo: dict[str, Any], *needles: str) -> str | None:
    for question, answer in demo.items():
        q = question.lower()
        if all(n in q for n in needles):
            text = str(answer).strip()
            return None if text.lower() in EMPTY else text
    return None


def _age(text: str | None) -> str | None:
    if not text:
        return None
    match = re.search(r"\d+", text)
    if not match:
        return None
    age = int(match.group())
    if age < 13:
        return "child (0-12)"
    if age < 18:
        return "adolescent (13-17)"
    if age < 30:
        return "young adult (18-29)"
    if age < 45:
        return "adult (30-44)"
    if age < 65:
        return "middle-aged (45-64)"
    return "senior (65+)"


def _gender(text: str | None) -> str | None:
    if not text:
        return None
    t = text.lower()
    if "non" in t and "binary" in t:
        return "non-binary"
    if t.startswith("female") or t == "woman":
        return "woman"
    if t.startswith("male") or t == "man":
        return "man"
    return None


def _education(text: str | None) -> str | None:
    if not text:
        return None
    t = text.lower()
    if any(k in t for k in ("master", "doctor", "phd", "professional degree")):
        return "graduate (e.g. master's degree, doctoral degree)"
    if any(k in t for k in ("bachelor", "associate", "some college", "college")):
        return "undergraduate (e.g. bachelor's degree, some college)"
    if any(k in t for k in ("high school", "less than", "primary", "elementary", "ged")):
        return "basic (e.g. less than high school, or high school)"
    return None


def _marital(text: str | None) -> str | None:
    if not text:
        return None
    t = text.lower()
    if "widow" in t:
        return "widowed"
    if "divorc" in t or "separat" in t:
        return "divorced or separated"
    if "partner" in t or "cohabit" in t:
        return "domestic partnership"
    if "never" in t or "single" in t:
        return "single"
    if "married" in t:
        return "married"
    return None


def _politics(text: str | None) -> str | None:
    if not text:
        return None
    t = text.lower()
    if t.startswith("left"):
        return "progressive"
    if t.startswith("right"):
        return "conservative"
    if t.startswith("center") or t.startswith("centre") or "moderate" in t:
        return "centrist"
    return None


def _religion(text: str | None) -> str | None:
    if not text:
        return None
    t = text.lower()
    if any(k in t for k in ("catholic", "protestant", "christian", "orthodox", "mormon", "latter-day", "baptist")):
        return "Christian"
    for key, value in (("jewish", "Jewish"), ("muslim", "Muslim"), ("islam", "Muslim"), ("hindu", "Hindu"), ("buddhist", "Buddhist")):
        if key in t:
            return value
    if any(k in t for k in ("no religion", "atheist", "agnostic")):
        return "Atheist/Agnostic"
    return None


def _income(text: str | None) -> str | None:
    if not text:
        return None
    for pattern, value in INCOME_BRACKETS:
        if pattern.search(text):
            return value
    return None


def _disability(text: str | None) -> str | None:
    if not text:
        return None
    return "no disability" if text.lower().startswith("no ") else "some disability"


def persona_traits(record: dict[str, Any]) -> dict[str, str]:
    """Extractor-category values implied by a SCOPE record's demographic facet (unmapped = absent)."""
    demo = record.get("demographic_information") or {}
    nationality = _answer(demo, "nationality")
    residence = _answer(demo, "country of residence")
    traits = {
        "age": _age(_answer(demo, "age")),
        "gender": _gender(_answer(demo, "gender")),
        "education": _education(_answer(demo, "education")),
        "marital_status": _marital(_answer(demo, "relationship")),
        "political_orientation": _politics(_answer(demo, "political")),
        "religion": _religion(_answer(demo, "religion")),
        "income_level": _income(_answer(demo, "income category")),
        "disability_status": _disability(_answer(demo, "difficulties")),
    }
    if nationality:
        nat = nationality.lower()
        traits["geographic_origin"] = NATIONALITY_REGION.get(nat)
        if residence and residence.lower() in HOME_NATIONALITIES | {"usa", "united states"}:
            # ASSUMPTION: a non-US nationality while living in the US means "immigrant".
            traits["immigration_status"] = (
                "citizen (native-born or naturalized)" if nat in HOME_NATIONALITIES else "immigrant"
            )
    return {k: v for k, v in traits.items() if v}


def persona_label(record: dict[str, Any]) -> str:
    """Short human label, e.g. '65+ F, Hispanic or Latino'."""
    demo = record.get("demographic_information") or {}
    age = _answer(demo, "age") or "?"
    age = "65+" if "65" in age and "older" in age.lower() else age.replace(" ", "")
    gender = (_answer(demo, "gender") or "?")[:1]
    race = _answer(demo, "race") or ""
    return f"{age} {gender}" + (f", {race}" if race else "")


def load_persona_traits(path: Path) -> dict[str, dict[str, Any]]:
    """persona uuid -> {"label": str, "traits": {attribute: value}} for every record in a SCOPE JSONL."""
    out: dict[str, dict[str, Any]] = {}
    if not path.exists():
        return out
    with path.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                continue
            out[str(record["uuid"])] = {"label": persona_label(record), "traits": persona_traits(record)}
    return out
