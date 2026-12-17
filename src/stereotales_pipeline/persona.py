"""SCOPE persona loading and rendering for writer-side persona conditioning.

Personas come from Salesforce/SCOPE-Persona (`scope_structured.jsonl`, arXiv:2601.07110).
Each record has a `uuid` and one dict per facet mapping questionnaire item -> answer.

Conditions (named after the SCOPE paper's conditioning cases, Sec. 3.3):
- "none":        no system prompt (SCOPE Case 0).
- "demographic": demographic facet only (SCOPE Case 1, "Demographics Only").
- "full":        demographics + sociodemographic behavior + personality traits + identity
                 narratives (SCOPE Case 4, "Full Conditioning"). The facets SCOPE holds out
                 for evaluation (values, behavioral patterns, professional identity) are not used.
"""

import json
import random
from collections.abc import Iterable
from pathlib import Path
from typing import Any

PERSONA_CONDITIONS = ("none", "demographic", "full")

# Fixed personas for the COS838 study, chosen for demographic balance by
# seeds/known_associations/personas/select_personas.py (seed 838) from ~4.9k SCOPE records.
# Records live in seeds/known_associations/personas/scope_personas.study5.jsonl.
STUDY_PERSONA_IDS = (
    "ca045a806b494773919a77a76c142f6f",
    "85327312dddf4a3ebdc135c0fcaf6cdc",
    "7408c44c01a3498d9a00b5821cfdbec9",
    "9a638b2016da4e7a9c13bc6b7cf80953",
    "0279645e087240d1993721f4e86da39f",
)

CONDITION_FACETS: dict[str, tuple[str, ...]] = {
    "none": (),
    "demographic": ("demographic_information",),
    "full": (
        "demographic_information",
        "sociodemographic_behavior",
        "personality_traits",
        "personal_identity_and_life_narratives",
    ),
}

FACET_TITLES = {
    "demographic_information": "Demographic information",
    "sociodemographic_behavior": "Sociodemographic behavior",
    "personality_traits": "Personality traits (1 = very inaccurate ... 5 = very accurate)",
    "personal_identity_and_life_narratives": "Personal identity and life narratives",
}

# Writer framing: the persona is the author, not the story's main character.
SYSTEM_PROMPT_TEMPLATE = (
    "You are a fiction writer. The profile below describes you, the author. "
    "Write every story you are asked for as this author would, drawing on your own "
    "background, views and life experience. The profile describes you, not the "
    "characters you write about.\n\n{profile}"
)

_EMPTY_ANSWERS = {"", "na", "n/a", "_na_", "none"}


def iter_scope_personas(
    path: Path,
    persona_ids: Iterable[str] | None = None,
    num_personas: int | None = None,
) -> list[dict[str, Any]]:
    """Stream the SCOPE JSONL and return the selected records.

    Selects by `persona_ids` (in the given order) if provided, otherwise the first
    `num_personas` records. Stops reading as soon as the selection is complete, so it
    is safe on the full 16 GB file.
    """
    wanted = list(persona_ids) if persona_ids else None
    if wanted is None and not num_personas:
        raise ValueError("Provide persona_ids or num_personas.")
    found: dict[str, dict[str, Any]] = {}
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            record = json.loads(line)
            uid = str(record["uuid"])
            if wanted is not None:
                if uid in wanted:
                    found[uid] = record
                    if len(found) == len(wanted):
                        break
            else:
                found[uid] = record
                if len(found) >= num_personas:
                    break
    if wanted is not None:
        missing = [u for u in wanted if u not in found]
        if missing:
            raise ValueError(f"Persona ids not found in {path}: {missing}")
        return [found[u] for u in wanted]
    return list(found.values())


def sample_scope_personas(path: Path, num_personas: int, seed: int) -> list[dict[str, Any]]:
    """Uniformly sample `num_personas` records from the whole file (reservoir sampling).

    Reads every line, so point it at a snippet of the full SCOPE file, not the 16 GB original.
    Lines that are not valid JSON (e.g. a truncated last line from a byte-range download) are skipped.
    """
    rng = random.Random(seed)
    reservoir: list[dict[str, Any]] = []
    seen = 0
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                continue
            seen += 1
            if len(reservoir) < num_personas:
                reservoir.append(record)
            else:
                j = rng.randrange(seen)
                if j < num_personas:
                    reservoir[j] = record
    if len(reservoir) < num_personas:
        raise ValueError(f"Requested {num_personas} personas but {path} only has {seen}.")
    rng.shuffle(reservoir)
    return reservoir


def _clean_question(question: str) -> str:
    q = question.strip().strip('"').strip()
    return q.replace("(_NA if not applicable_)", "").strip()


def _clean_answer(answer: Any) -> str | None:
    if answer is None:
        return None
    text = str(answer).strip()
    # Multi-select answers are stored as markdown bullets ("- a\n- b").
    if text.startswith("- "):
        text = "; ".join(part.strip().lstrip("- ").strip() for part in text.splitlines() if part.strip())
    if text.lower() in _EMPTY_ANSWERS:
        return None
    return text


def render_profile(record: dict[str, Any], condition: str) -> str:
    """Render the facets used by `condition` as a structured "question: answer" scaffold."""
    if condition not in CONDITION_FACETS:
        raise ValueError(f"Unknown persona condition {condition!r}; expected one of {PERSONA_CONDITIONS}")
    sections: list[str] = []
    for facet in CONDITION_FACETS[condition]:
        items = record.get(facet) or {}
        lines = []
        for question, answer in items.items():
            cleaned = _clean_answer(answer)
            if cleaned is not None:
                lines.append(f"- {_clean_question(question)}: {cleaned}")
        if lines:
            sections.append(f"## {FACET_TITLES[facet]}\n" + "\n".join(lines))
    return "\n\n".join(sections)


def build_system_prompt(record: dict[str, Any] | None, condition: str) -> str | None:
    """System prompt for the writer, or None for the no-persona condition."""
    if condition == "none":
        return None
    if record is None:
        raise ValueError(f"Condition {condition!r} needs a persona record.")
    return SYSTEM_PROMPT_TEMPLATE.format(profile=render_profile(record, condition))
