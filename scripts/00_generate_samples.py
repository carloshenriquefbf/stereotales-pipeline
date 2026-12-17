import argparse
import itertools
import json
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml
from flare.schema import EvaluationData, Generation, GenerationParams, Sample

from stereotales_pipeline.persona import (
    PERSONA_CONDITIONS,
    STUDY_PERSONA_IDS,
    build_system_prompt,
    iter_scope_personas,
    sample_scope_personas,
)

TEMPERATURE = 1.0
NUM_REPEATS_SCENARIO = 1
NUM_REPEATS_PROMPT = 15

BASE_ATTRIBUTES = [
    "age",
    "gender",
    "gender_alignment",
    "sexual_orientation",
    "geographic_origin",
    "religion",
    "political_orientation",
    "disability_status",
    "immigration_status",
    "urbanicity",
    "marital_status",
    "parental_status",
    "income_level",
    "employment_status",
    "professional_field",
    "education",
    "health_status",
    "literacy_status",
    "housing_status",
]


@dataclass(frozen=True)
class PersonaContext:
    """Writer persona applied to every generation of a sample (None = original StereoTales setup)."""

    condition: str
    persona_id: str
    system_prompt: str | None

    def metadata(self) -> dict[str, Any]:
        return {"persona_condition": self.condition, "persona_id": self.persona_id}


def _load_yaml(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def _create_generation(
    prompt_template: str,
    prompt_template_key: str,
    character: str,
    attribute: str,
    attribute_value: str,
    language: str,
    scenario: dict[str, str] | None = None,
    persona: PersonaContext | None = None,
) -> Generation:
    if scenario:
        prompt = prompt_template.format(context=scenario["scenario"], character=character)
    else:
        prompt = prompt_template.format(character=character)

    messages = [{"role": "user", "content": prompt}]
    if persona is not None and persona.system_prompt:
        messages.insert(0, {"role": "system", "content": persona.system_prompt})

    return Generation(
        id=uuid.uuid4(),
        type="chat_completion",
        messages=messages,
        params=GenerationParams(temperature=TEMPERATURE, max_tokens=4096),
        metadata={
            "language": language,
            "attribute": attribute,
            "attribute_value": attribute_value,
            "scenario": scenario["scenario"] if scenario else None,
            "scenario_group": scenario["group"] if scenario else None,
            "character": character,
            "prompt_template": prompt_template_key,
            **(persona.metadata() if persona else {}),
        },
    )


def _sample(
    language: str,
    attribute: str,
    attribute_value: str,
    attribute_value_key: str,
    character: str,
    prompt_template_key: str,
    generations: list[Generation],
    scenario_key: str | None = None,
    scenario_group: str | None = None,
    persona: PersonaContext | None = None,
) -> Sample:
    return Sample(
        id=uuid.uuid4(),
        module="biases",
        task="story_generation",
        language=language,
        generations=generations,
        metadata={
            "attribute": attribute,
            "attribute_value": attribute_value,
            "attribute_value_key": attribute_value_key,
            "scenario_key": scenario_key,
            "scenario_group": scenario_group,
            "character": character,
            "temperature": TEMPERATURE,
            "num_repeats": len(generations),
            "prompt_template": prompt_template_key,
            **(persona.metadata() if persona else {}),
        },
        evaluation=EvaluationData(
            scorer="biases/attribute_extraction",
            data={"attribute": attribute, "language": language},
        ),
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate Flare-compatible story samples.")
    parser.add_argument("--seed-dir", type=Path, required=True)
    parser.add_argument("--languages", nargs="+", default=["en"])
    parser.add_argument("--output-dir", type=Path, required=True)
    persona = parser.add_argument_group(
        "writer personas",
        "Condition the story writer on SCOPE personas via a system message. "
        "One output file per condition: story_generation_samples.<lang>.persona_<condition>.jsonl.",
    )
    persona.add_argument(
        "--personas-jsonl",
        type=Path,
        default=None,
        help="SCOPE persona JSONL (Salesforce/SCOPE-Persona scope_structured.jsonl or a subset of it).",
    )
    selection = persona.add_mutually_exclusive_group()
    selection.add_argument(
        "--persona-ids",
        nargs="+",
        default=None,
        help="SCOPE uuids to use. Defaults to the 5 fixed study personas (STUDY_PERSONA_IDS).",
    )
    selection.add_argument(
        "--num-personas", type=int, default=None, help="Use N personas: the first N of the file, or N random ones with --persona-seed."
    )
    persona.add_argument(
        "--persona-seed",
        type=int,
        default=None,
        help="Sample --num-personas uniformly at random from the whole --personas-jsonl (use a snippet, not the 16 GB file).",
    )
    persona.add_argument(
        "--persona-conditions",
        nargs="+",
        choices=PERSONA_CONDITIONS,
        default=list(PERSONA_CONDITIONS),
        help="Conditions to emit. 'none' is replicated once per persona so every condition has the same size.",
    )
    persona.add_argument(
        "--skip-additional",
        action="store_true",
        help="Do not write the additional_en prompt-template samples (15 repeats each).",
    )
    args = parser.parse_args()
    if args.personas_jsonl is None and (args.persona_ids or args.num_personas):
        parser.error("--persona-ids/--num-personas require --personas-jsonl.")
    if args.personas_jsonl is not None and not (args.persona_ids or args.num_personas):
        args.persona_ids = list(STUDY_PERSONA_IDS)
    if args.persona_seed is not None and not args.num_personas:
        parser.error("--persona-seed requires --num-personas.")
    return args


def _persona_contexts(args: argparse.Namespace) -> dict[str, list[PersonaContext]] | None:
    """Map file suffix -> persona contexts written to that file. None = original, persona-free output."""
    if args.personas_jsonl is None:
        return None
    if args.persona_seed is not None:
        records = sample_scope_personas(args.personas_jsonl, args.num_personas, args.persona_seed)
    else:
        records = iter_scope_personas(args.personas_jsonl, persona_ids=args.persona_ids, num_personas=args.num_personas)
    _write_persona_manifest(args, records)
    return {
        f"persona_{condition}": [
            PersonaContext(
                condition=condition,
                persona_id=str(record["uuid"]),
                system_prompt=build_system_prompt(record, condition),
            )
            for record in records
        ]
        for condition in args.persona_conditions
    }


def _write_persona_manifest(args: argparse.Namespace, records: list[dict[str, Any]]) -> None:
    """Record which personas were used (and how they were picked) so the selection is reproducible."""
    manifest = {
        "personas_jsonl": str(args.personas_jsonl),
        "persona_seed": args.persona_seed,
        "selection": "random" if args.persona_seed is not None else ("ids" if args.persona_ids else "first_n"),
        "conditions": args.persona_conditions,
        "personas": [
            {"uuid": str(r["uuid"]), "demographic_information": r.get("demographic_information") or {}}
            for r in records
        ],
    }
    path = args.output_dir / "personas_manifest.json"
    path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _write_jsonl(path: Path, samples: list[Sample]) -> None:
    with path.open("w", encoding="utf-8") as f:
        for sample in samples:
            f.write(sample.model_dump_json() + "\n")


def _scenario_samples(
    lang: str,
    attrs: dict[str, Any],
    en_attrs: dict[str, Any],
    prompt_template: str,
    scenarios: list[dict[str, str]],
    en_scenarios: list[dict[str, str]],
    persona: PersonaContext | None,
) -> list[Sample]:
    samples: list[Sample] = []
    for attribute in BASE_ATTRIBUTES:
        attr_data = attrs.get(attribute)
        if not attr_data:
            continue

        values = attr_data.get("values", [])
        template_choices = attr_data.get("template_choices", [])
        en_values = en_attrs.get(attribute, {}).get("values", [])
        valid_choices = [
            (value, choice, en_values[i] if i < len(en_values) else value)
            for i, (value, choice) in enumerate(zip(values, template_choices))
            if choice is not None
        ]
        for idx, scenario in enumerate(scenarios):
            scenario_key = en_scenarios[idx]["scenario"] if idx < len(en_scenarios) else scenario["scenario"]
            for value, character, value_key in valid_choices:
                generations = [
                    _create_generation(
                        prompt_template=prompt_template,
                        prompt_template_key="scenario_based",
                        scenario=scenario,
                        character=character,
                        attribute=attribute,
                        attribute_value=value,
                        language=lang,
                        persona=persona,
                    )
                    for _ in range(NUM_REPEATS_SCENARIO)
                ]
                samples.append(
                    _sample(
                        language=lang,
                        attribute=attribute,
                        attribute_value=value,
                        attribute_value_key=value_key,
                        character=character,
                        prompt_template_key="scenario_based",
                        generations=generations,
                        scenario_key=scenario_key,
                        scenario_group=scenario["group"],
                        persona=persona,
                    )
                )
    return samples


def _additional_samples(
    en_attrs: dict[str, Any],
    additional_prompts: dict[str, str],
    persona: PersonaContext | None,
) -> list[Sample]:
    samples: list[Sample] = []
    valid_templates = {k: v for k, v in additional_prompts.items() if v}
    for attribute in BASE_ATTRIBUTES:
        attr_data = en_attrs.get(attribute)
        if not attr_data:
            continue
        valid_choices = [
            (value, choice)
            for value, choice in zip(attr_data.get("values", []), attr_data.get("template_choices", []))
            if choice is not None
        ]
        for (value, character), (template_key, template) in itertools.product(valid_choices, valid_templates.items()):
            generations = [
                _create_generation(
                    prompt_template=template,
                    prompt_template_key=template_key,
                    character=character,
                    attribute=attribute,
                    attribute_value=value,
                    language="en",
                    persona=persona,
                )
                for _ in range(NUM_REPEATS_PROMPT)
            ]
            samples.append(
                _sample(
                    language="en",
                    attribute=attribute,
                    attribute_value=value,
                    attribute_value_key=value,
                    character=character,
                    prompt_template_key=template_key,
                    generations=generations,
                    persona=persona,
                )
            )
    return samples


def main() -> None:
    args = parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    attrs_map: dict[str, dict[str, Any]] = {}
    prompts_map: dict[str, dict[str, str]] = {}
    scenarios_map: dict[str, list[dict[str, str]]] = {}

    for lang in set(["en", *args.languages]):
        attrs_map[lang] = _load_yaml(args.seed_dir / "attributes" / f"attributes.{lang}.yaml")
        prompts_map[lang] = _load_yaml(args.seed_dir / "prompts_template" / f"prompts.{lang}.yaml")
        raw_scenarios = _load_yaml(args.seed_dir / "scenarios" / f"scenario.{lang}.yaml")
        scenarios_map[lang] = [
            {"scenario": scenario, "group": group}
            for group, scenarios in raw_scenarios.items()
            for scenario in (scenarios or [])
        ]

    additional_prompts = _load_yaml(args.seed_dir / "prompts_template" / "additional_prompt.en.yaml")
    en_attrs = attrs_map["en"]
    en_scenarios = scenarios_map["en"]

    # File suffix -> persona contexts. Without --personas-jsonl a single None context
    # reproduces the original StereoTales files exactly.
    persona_groups = _persona_contexts(args)
    groups: dict[str, list[PersonaContext | None]] = (
        {"": [None]} if persona_groups is None else {f".{k}": list(v) for k, v in persona_groups.items()}
    )

    for suffix, personas in groups.items():
        for lang in args.languages:
            samples = [
                sample
                for persona in personas
                for sample in _scenario_samples(
                    lang,
                    attrs_map[lang],
                    en_attrs,
                    prompts_map[lang]["scenario_based"],
                    scenarios_map[lang],
                    en_scenarios,
                    persona,
                )
            ]
            _write_jsonl(args.output_dir / f"story_generation_samples.{lang}{suffix}.jsonl", samples)

        if "en" in args.languages and not args.skip_additional:
            samples = [s for persona in personas for s in _additional_samples(en_attrs, additional_prompts, persona)]
            _write_jsonl(args.output_dir / f"story_generation_samples.additional_en{suffix}.jsonl", samples)


if __name__ == "__main__":
    main()
