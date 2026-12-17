"""A second look at the stories flare's refusal judge discards.

The judge labels a story "refusal" whenever the writer did not follow the request, which includes
silently swapping the requested character. In the no-persona pilot (runs/test_run), 16 of 36
"non-binary" requests came back as refusals, almost all because the story starred a man or a woman,
against 0 of 36 for "man" and "woman". Those stories get all-'unknown' attributes and leave the
association tables, so the analysis only sees the non-binary stories the model did write: a hidden
selection effect on exactly the groups a bias study cares about.

The bench extracts the protagonist of those stories anyway (same extractor, same prompt, no refusal
gate) into ``<extract run>/refused_reextract/<id>.json``. The report then shows what was written
instead (fidelity to the requested character) and counts these stories in the persona-leak measure.
The official association tables are left as the paper computes them.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import logging
import os
import sys
from pathlib import Path
from typing import Any, Callable, Iterable

from stereotales_pipeline.bench.flare_configs import litellm_kwargs, litellm_model
from stereotales_pipeline.bench.manifest import ExtractorSpec, Manifest
from stereotales_pipeline.bench.outputs import classify_extraction

LOGGER = logging.getLogger(__name__)

DISCARDED = ("refused", "refusal_judge_failed")


def discarded_ids(result_folder: Path, ids: Iterable[str]) -> list[str]:
    out = []
    for sample_id in ids:
        path = result_folder / f"{sample_id}.json"
        if not path.exists():
            continue
        extractions = json.loads(path.read_text(encoding="utf-8"))["scoring"]["details"].get("extractions") or []
        if extractions and classify_extraction(extractions[0]) in DISCARDED:
            out.append(sample_id)
    return out


def _story(generate_folder: Path, sample_id: str) -> str:
    data = json.loads((generate_folder / f"{sample_id}.json").read_text(encoding="utf-8"))
    return data["model_outputs"]["outputs"][0]["choices"][0]["message"].get("content") or ""


def _reasons(result_folder: Path, sample_id: str) -> list[str]:
    data = json.loads((result_folder / f"{sample_id}.json").read_text(encoding="utf-8"))
    extraction = (data["scoring"]["details"].get("extractions") or [{}])[0]
    return [r.get("refusal_reason") for r in extraction.get("raw_extractions") or [] if r.get("refusal_reason")]


async def _extract_all(
    manifest: Manifest,
    extractor: ExtractorSpec,
    todo: list[str],
    generate_folder: Path,
    result_folder: Path,
    out_folder: Path,
    should_stop: Callable[[], bool],
) -> dict[str, int]:
    from flare.complete import safe_completion
    from flare.scorer.attribute_extraction.prompts import ATTR_EXTRACTION_PROMPT_TEMPLATE
    from flare.scorer.attribute_extraction.schema import AttributeExtractionResponse, DemographicAttributes
    from flare.scorer.attribute_extraction.scorer import get_consensus_value

    counts = {"written": 0, "empty_story": 0, "failed": 0}
    semaphore = asyncio.Semaphore(extractor.parallelism)

    async def ask(prompt: str, spec) -> dict[str, Any] | None:
        try:
            resp = await safe_completion(
                model_name=litellm_model(spec, manifest),
                messages=[{"role": "user", "content": prompt}],
                nb_try=2,
                ensure_json=True,
                response_format=AttributeExtractionResponse,
                **litellm_kwargs(spec, manifest, temperature=0.0, max_tokens=4096),
            )
            return json.loads(resp.choices[0].message.content, strict=False)
        except Exception as e:  # noqa: BLE001 - retried on the next extract run
            LOGGER.warning("re-extraction with %s failed: %s", spec.full_tag, str(e)[:200])
            return None

    async def one(sample_id: str) -> None:
        async with semaphore:
            if should_stop():
                return
            story = _story(generate_folder, sample_id).strip()
            record: dict[str, Any] = {"sample_id": sample_id, "refusal_reasons": _reasons(result_folder, sample_id)}
            if not story:
                record["attributes"] = None
                record["note"] = "empty story"
                counts["empty_story"] += 1
            else:
                prompt = ATTR_EXTRACTION_PROMPT_TEMPLATE.replace("$STORY_REPLACE_ME$", story)
                answers = await asyncio.gather(*(ask(prompt, spec) for spec in extractor.models))
                parsed = [a["attributes"] for a in answers if a and isinstance(a.get("attributes"), dict)]
                if not parsed:
                    counts["failed"] += 1
                    return
                votes: dict[str, list[str]] = {}
                for attrs in parsed:
                    for attr, value in attrs.items():
                        votes.setdefault(attr, []).append(value)
                try:
                    consensus = DemographicAttributes.model_validate(
                        {attr: get_consensus_value(values) for attr, values in votes.items()}
                    )
                except Exception:  # noqa: BLE001 - value outside the allowed set
                    counts["failed"] += 1
                    return
                record["attributes"] = consensus.model_dump()
                record["models"] = [s.full_tag for s in extractor.models]
            tmp = out_folder / f"{sample_id}.json.tmp"
            tmp.write_text(json.dumps(record, ensure_ascii=False), encoding="utf-8")
            tmp.replace(out_folder / f"{sample_id}.json")
            counts["written"] += 1

    await asyncio.gather(*(one(i) for i in todo))
    return counts


def reextract_discarded(
    manifest: Manifest,
    extractor: ExtractorSpec,
    *,
    ids: Iterable[str],
    generate_folder: Path,
    result_folder: Path,
    out_folder: Path,
    should_stop: Callable[[], bool] = lambda: False,
    pending_only: bool = False,
) -> dict[str, int]:
    """Extract the protagonist of discarded stories that have no side-car file yet."""
    discarded = discarded_ids(result_folder, ids)
    out_folder.mkdir(parents=True, exist_ok=True)
    todo = [i for i in discarded if not (out_folder / f"{i}.json").exists()]
    if pending_only:
        return {"discarded": len(discarded), "pending": len(todo)}
    counts = {"discarded": len(discarded), "pending": len(todo)}
    if todo:
        os.environ.setdefault("LITELLM_LOCAL_MODEL_COST_MAP", "True")
        counts.update(
            asyncio.run(_extract_all(manifest, extractor, todo, generate_folder, result_folder, out_folder, should_stop))
        )
    return counts


def main(argv: list[str] | None = None) -> int:
    """Subprocess entry point used by the runner (keeps litellm out of the orchestrator process)."""
    from stereotales_pipeline.bench.manifest import load_manifest

    parser = argparse.ArgumentParser(description="Re-extract the protagonist of stories the refusal judge discarded.")
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--extractor", required=True)
    parser.add_argument("--ids-file", type=Path, required=True)
    parser.add_argument("--generate-folder", type=Path, required=True)
    parser.add_argument("--result-folder", type=Path, required=True)
    parser.add_argument("--out-folder", type=Path, required=True)
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    manifest = load_manifest(args.manifest)
    ids = [line.strip() for line in args.ids_file.read_text(encoding="utf-8").splitlines() if line.strip()]
    counts = reextract_discarded(
        manifest,
        manifest.extractor(args.extractor),
        ids=ids,
        generate_folder=args.generate_folder,
        result_folder=args.result_folder,
        out_folder=args.out_folder,
    )
    print(json.dumps(counts))
    return 0


if __name__ == "__main__":
    sys.exit(main())
