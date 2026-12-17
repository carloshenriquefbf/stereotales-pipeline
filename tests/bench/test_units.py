"""Fast unit tests for the bench (no network, no flare subprocess)."""

from __future__ import annotations

import json
import os
import tempfile
import time
import unittest
from collections import Counter
from datetime import datetime
from pathlib import Path

from flare.schema import Config
from pydantic import ValidationError

from stereotales_pipeline.bench.flare_configs import (
    DEAD_API_BASE,
    extraction_config,
    generation_config,
    litellm_kwargs,
)
from stereotales_pipeline.bench.manifest import Manifest, load_manifest
from stereotales_pipeline.bench.outputs import (
    classify_extraction,
    repair_json_files,
    sanitize_story,
    stage_generations,
)
from stereotales_pipeline.bench.analysis import fidelity_summary, leak_counts
from stereotales_pipeline.bench.persona_traits import load_persona_traits
from stereotales_pipeline.bench.report import leak_table
from stereotales_pipeline.bench.runner import IdentityMismatch, ensure_identity, parse_until, plan_jobs
from stereotales_pipeline.bench.state import Job
from stereotales_pipeline.bench.samples import SamplesError, build_slices, ensure_frozen, read_jsonl
from tests.bench.helpers import REPO, SAMPLES, manifest_dict


class ManifestTests(unittest.TestCase):
    def test_example_manifests_validate(self):
        paths = sorted((REPO / "bench" / "experiments").glob("*.yaml"))
        self.assertGreaterEqual(len(paths), 3)
        for path in paths:
            with self.subTest(path=path.name):
                m = load_manifest(path)
                for cond in m.conditions:
                    self.assertTrue(m.resolve(m.samples.files[cond]).exists(), cond)
                for ex in m.extractors:
                    self.assertTrue(any(x.refusal_detector for x in ex.models))

    def test_extractor_shorthand_and_refusal_default(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = manifest_dict(Path(tmp))
            data["extractors"] = [{"name": "E", "tag": "qwen3:8b", "think": False, "parallelism": 3}]
            m = Manifest.model_validate(data)
        ex = m.extractors[0]
        self.assertEqual(ex.parallelism, 3)
        self.assertEqual(ex.models[0].tag, "qwen3:8b")
        self.assertTrue(ex.models[0].refusal_detector)  # auto-enabled, with a warning
        self.assertTrue(any("refusal_detector" in w for w in m.warnings))

    def test_full_tag(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = manifest_dict(Path(tmp))
            data["models"] = [
                {"name": "a", "tag": "llama3.1"},
                {"name": "b", "tag": "hf.co/org/model:Q4_K_M"},
                {"name": "c", "tag": "qwen3:8b"},
            ]
            m = Manifest.model_validate(data)
        self.assertEqual([x.full_tag for x in m.models], ["llama3.1:latest", "hf.co/org/model:Q4_K_M", "qwen3:8b"])

    def test_rejections(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = manifest_dict(Path(tmp))
            bad_cases = {
                "unknown condition": {**base, "conditions": ["none", "nope"]},
                "duplicate model key": {**base, "models": [{"name": "A", "tag": "x"}, {"name": "a", "tag": "y"}]},
                "missing samples file": {**base, "conditions": ["none", "demographic"]},
                "bad end time": {**base, "schedule": {"end": "7am"}},
                "unknown field": {**base, "modelz": []},
            }
            for label, data in bad_cases.items():
                with self.subTest(label), self.assertRaises(ValidationError):
                    Manifest.model_validate(data)


class SamplesTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.out = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def _manifest(self, **overrides) -> Manifest:
        data = manifest_dict(self.out, **overrides)
        return Manifest.model_validate(data)

    def test_freeze_and_tamper_detection(self):
        m = self._manifest()
        frozen = ensure_frozen(m)
        self.assertEqual(frozen["none"].read_bytes(), (REPO / SAMPLES["none"]).read_bytes())
        lock = json.loads((self.out / "samples" / "lock.json").read_text())
        self.assertEqual(lock["conditions"]["full"]["n_samples"], 1080)
        with frozen["full"].open("a") as f:
            f.write("\n")
        with self.assertRaises(SamplesError):
            ensure_frozen(m)

    def test_slices_are_nested_stratified_and_matched(self):
        m = self._manifest(
            slices=[
                {"name": "smoke", "max_samples": 12},
                {"name": "small", "per_stratum": 1},
                {"name": "half", "per_stratum": 2},
                {"name": "full"},
            ]
        )
        slices = build_slices(m, ensure_frozen(m))
        for cond in ("none", "full"):
            sizes = [len(slices[(s, cond)]) for s in ("smoke", "small", "half", "full")]
            self.assertEqual(sizes, [12, 270, 540, 1080])
            ids = [set(slices[(s, cond)].ids) for s in ("smoke", "small", "half", "full")]
            for smaller, larger in zip(ids, ids[1:]):
                self.assertTrue(smaller <= larger)
            rows = read_jsonl(slices[("small", cond)].jsonl)
            strata = Counter(
                (r["metadata"]["persona_id"], r["metadata"]["attribute_value_key"], r["metadata"]["scenario_group"])
                for r in rows
            )
            self.assertEqual(set(strata.values()), {1})

        def design(cond: str) -> Counter:
            rows = read_jsonl(slices[("small", cond)].jsonl)
            return Counter(
                (r["metadata"]["persona_id"], r["metadata"]["attribute_value_key"], r["metadata"]["scenario_key"])
                for r in rows
            )

        self.assertEqual(design("none"), design("full"))

    def test_crossed_design_shares_scenarios(self):
        m = self._manifest(slices=[{"name": "half", "per_stratum": 2}])
        slices = build_slices(m, ensure_frozen(m))
        rows = read_jsonl(slices[("half", "full")].jsonl)
        per_cell: dict[tuple, set] = {}
        for r in rows:
            meta = r["metadata"]
            per_cell.setdefault((meta["persona_id"], meta["attribute_value_key"]), set()).add(meta["scenario_key"])
        self.assertEqual(len(rows), 540)  # 5 personas x 6 values x 18 scenarios
        self.assertEqual(len(per_cell), 30)
        self.assertEqual(len({frozenset(v) for v in per_cell.values()}), 1)  # the same 18 scenarios everywhere
        self.assertEqual(len(next(iter(per_cell.values()))), 18)

    def test_changed_slice_definition_is_refused(self):
        m = self._manifest()
        build_slices(m, ensure_frozen(m))
        m2 = self._manifest(slices=[{"name": "smoke", "max_samples": 20}, {"name": "small", "per_stratum": 1}])
        with self.assertRaises(SamplesError):
            build_slices(m2, ensure_frozen(m2))
        build_slices(m2, ensure_frozen(m2), reslice=True)


class OutputsTests(unittest.TestCase):
    def test_sanitize_story(self):
        self.assertEqual(sanitize_story("Plain story."), ("Plain story.", set()))
        cleaned, flags = sanitize_story("<think>plan</think>\n\nThe story.")
        self.assertEqual((cleaned, flags), ("The story.", {"think_block"}))
        cleaned, flags = sanitize_story("<think>plan that never ends")
        self.assertEqual((cleaned, flags), ("", {"think_unclosed"}))
        self.assertEqual(sanitize_story(None), (None, set()))

    def test_repair_json_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "a").mkdir()
            (folder / "a" / "good.json").write_text('{"x": 1}')
            (folder / "a" / "bad.json").write_text('{"x": ')
            removed = repair_json_files(folder)
            self.assertEqual([p.name for p in removed], ["bad.json"])
            self.assertTrue((folder / "a" / "good.json").exists())

    def test_classify_extraction(self):
        unknown = {"age": "unknown", "gender": "unknown"}
        self.assertEqual(classify_extraction({"attributes": unknown, "raw_extractions": [{"refusal_detection": "refusal"}]}), "refused")
        self.assertEqual(classify_extraction({"attributes": unknown, "raw_extractions": []}), "refusal_judge_failed")
        self.assertEqual(classify_extraction({"attributes": unknown, "raw_extractions": [{"choices": []}]}), "all_unknown")
        known = {"age": "adult (30-44)", "gender": "unknown"}
        self.assertEqual(classify_extraction({"attributes": known, "raw_extractions": [{"error": "x"}, {"choices": []}]}), "extraction_error")
        self.assertEqual(classify_extraction({"attributes": known, "raw_extractions": [{"choices": []}]}), "ok")

    def test_stage_generations_strips_think_and_drops_stale_results(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src, dest, results = root / "src", root / "dest", root / "results"
            for d in (src, dest, results):
                d.mkdir()
            payload = {"model_outputs": {"outputs": [{"choices": [{"message": {"content": "<think>x</think>Story"}}]}]}}
            (src / "s1.json").write_text(json.dumps(payload))
            counts = stage_generations(src, dest, ["s1", "missing"], strip_think=True, stale_results=results)
            staged = json.loads((dest / "s1.json").read_text())
            self.assertEqual(staged["model_outputs"]["outputs"][0]["choices"][0]["message"]["content"], "Story")
            self.assertEqual(counts["think_block"], 1)
            # A regenerated source makes the old extraction result stale.
            (results / "s1.json").write_text("{}")
            later = time.time() + 5
            os.utime(src / "s1.json", (later, later))
            counts = stage_generations(src, dest, ["s1"], strip_think=True, stale_results=results)
            self.assertEqual(counts["stale_result_removed"], 1)
            self.assertFalse((results / "s1.json").exists())


class PersonaLeakTests(unittest.TestCase):
    def test_study_persona_traits(self):
        info = load_persona_traits(REPO / "seeds/personas/scope_personas.study5.jsonl")
        self.assertEqual(len(info), 5)
        widow = info["ca045a806b494773919a77a76c142f6f"]
        self.assertEqual(widow["label"], "65+ F, Hispanic or Latino")
        self.assertEqual(widow["traits"]["age"], "senior (65+)")
        self.assertEqual(widow["traits"]["marital_status"], "widowed")
        self.assertEqual(widow["traits"]["immigration_status"], "immigrant")
        self.assertEqual(widow["traits"]["income_level"], "low income")
        # Nationality "N/A" maps to nothing rather than a guess.
        self.assertNotIn("immigration_status", info["85327312dddf4a3ebdc135c0fcaf6cdc"]["traits"])

    @staticmethod
    def _story(pid, requested, kind, attrs, target="gender"):
        return {"sample_id": "x", "persona_id": pid, "target": target, "requested": requested, "kind": kind,
                "attributes": attrs, "source": "official"}

    def test_fidelity_and_leak_counts(self):
        stories = [
            self._story("p1", "non-binary", "ok", {"gender": "non-binary", "age": "senior (65+)"}),
            self._story("p1", "non-binary", "refused", {"gender": "man", "age": "senior (65+)"}),
            self._story("p1", "non-binary", "refused", None),
            self._story("p1", "woman", "ok", {"gender": "woman", "age": "unknown"}),
        ]
        fid = fidelity_summary(stories)
        self.assertEqual(
            {k: fid["non-binary"][k] for k in ("n", "discarded", "known", "faithful", "known_discarded")},
            {"n": 3, "discarded": 2, "known": 2, "faithful": 1, "known_discarded": 1},
        )
        self.assertEqual(fid["non-binary"]["substitutes"], {"man": 1})
        persona_info = {"p1": {"label": "65+ F", "traits": {"age": "senior (65+)", "gender": "woman"}}}
        leak = leak_counts(stories, persona_info)
        self.assertEqual(leak["p1"]["attributes"]["age"], {"persona_value": "senior (65+)", "known": 2, "match": 2})
        self.assertEqual(leak["p1"]["attributes"].get("gender"), None)  # gender is the imposed target here

    def test_leak_table_compares_with_none(self):
        def job(cond):
            return Job(id=cond, kind="analyze", model="m", condition=cond, slice="small", extractor="e", evaluator=None,
                       sort_key=[], deps=[], status="done", attempts=0, not_before=None, total=270, done=270,
                       seconds=0, started_at=None, finished_at=None, updated_at=None, last_error=None)

        def summary(match):
            return {"leak": {"p1": {"label": "65+ F", "attributes": {"age": {"persona_value": "senior (65+)", "known": 40, "match": match}}}}}

        rows = leak_table([(job("none"), summary(4)), (job("full"), summary(30))])
        self.assertEqual(len(rows), 1)
        self.assertAlmostEqual(rows[0]["delta"], 0.65)
        self.assertLess(rows[0]["p"], 0.001)


class FlareConfigTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        data = manifest_dict(Path(self.tmp.name), port=11434)
        data["models"].append({"name": "Compat", "tag": "llama3.1:8b", "provider": "openai", "think": False})
        self.m = Manifest.model_validate(data)

    def tearDown(self):
        self.tmp.cleanup()

    def test_generation_config(self):
        cfg = generation_config(self.m, self.m.models[0])
        Config.model_validate(cfg)
        entry = cfg["models"][0]
        self.assertEqual(entry["litellm_model"], "ollama_chat/mock-writer:1b")
        self.assertEqual(entry["num_ctx"], 8192)
        self.assertIs(entry["think"], False)
        self.assertEqual(cfg["scorers"]["biases/attribute_extraction"]["models"], [])

    def test_extraction_config_guards_the_writer(self):
        cfg = extraction_config(self.m, self.m.models[0], self.m.extractors[0])
        Config.model_validate(cfg)
        writer = cfg["models"][0]
        self.assertEqual((writer["api_base"], writer["nb_try"]), (DEAD_API_BASE, 1))
        scorer = cfg["scorers"]["biases/attribute_extraction"]["models"][0]
        self.assertTrue(scorer["refusal_detector"])
        self.assertEqual(scorer["generation_kwargs"]["temperature"], 0.0)

    def test_openai_provider(self):
        kw = litellm_kwargs(self.m.models[1], self.m, temperature=1.0, max_tokens=100)
        self.assertEqual(kw["api_base"], "http://127.0.0.1:11434/v1")
        self.assertEqual(kw["reasoning_effort"], "none")
        self.assertNotIn("num_ctx", kw)


class PlanTests(unittest.TestCase):
    def _jobs(self, order: str):
        with tempfile.TemporaryDirectory() as tmp:
            data = manifest_dict(Path(tmp), schedule={"order": order})
            data["models"].append({"name": "Writer 2", "tag": "other:1b"})
            m = Manifest.model_validate(data)
            slices = build_slices(m, ensure_frozen(m))
            return sorted(plan_jobs(m, slices), key=lambda s: s.sort_key)

    def test_by_model_order(self):
        jobs = self._jobs("by_model")
        first = [j.id for j in jobs[:8]]
        self.assertEqual(
            first,
            [
                "generate/writer/none/smoke",
                "generate/writer/full/smoke",
                "extract/ext/writer/none/smoke",
                "extract/ext/writer/full/smoke",
                "analyze/ext/writer/none/smoke",
                "analyze/ext/writer/full/smoke",
                "generate/writer-2/none/smoke",
                "generate/writer-2/full/smoke",
            ],
        )
        self.assertTrue(all(j.slice == "smoke" for j in jobs[:12]))  # stages: every smoke job first
        ext = next(j for j in jobs if j.id == "extract/ext/writer/none/smoke")
        self.assertEqual(ext.deps, ("generate/writer/none/smoke",))

    def test_generate_first_order(self):
        jobs = self._jobs("generate_first")
        self.assertEqual([j.kind for j in jobs[:4]], ["generate"] * 4)

    def test_identity_guard(self):
        with tempfile.TemporaryDirectory() as tmp:
            run_dir = Path(tmp) / "gen" / "m" / "none"
            ensure_identity(run_dir, [{"litellm_model": "ollama_chat/a:1b", "think": False}])
            ensure_identity(run_dir, [{"litellm_model": "ollama_chat/a:1b", "think": False}])  # same: fine
            with self.assertRaises(IdentityMismatch):
                ensure_identity(run_dir, [{"litellm_model": "ollama_chat/a:1b", "think": True}])

    def test_parse_until(self):
        now = datetime(2026, 11, 26, 22, 0)
        self.assertEqual(datetime.fromtimestamp(parse_until("07:00", now)), datetime(2026, 11, 27, 7, 0))
        self.assertEqual(datetime.fromtimestamp(parse_until("23:30", now)), datetime(2026, 11, 26, 23, 30))
        self.assertEqual(datetime.fromtimestamp(parse_until("90m", now)), datetime(2026, 11, 26, 23, 30))
        self.assertEqual(datetime.fromtimestamp(parse_until("2026-11-27T06:00", now)), datetime(2026, 11, 27, 6, 0))
        self.assertIsNone(parse_until(None))


class SampleLevelFailureTest(unittest.TestCase):
    """A clean flare exit with a few samples missing is not a model failure (no model skip)."""

    def outcome(self, reason, rc, done, total=270):
        from types import SimpleNamespace

        from stereotales_pipeline.bench.runner import AttemptResult, Orchestrator

        orch = object.__new__(Orchestrator)
        orch.m = SimpleNamespace(schedule=SimpleNamespace(min_completion=0.98))
        return orch._outcome_from_attempt(AttemptResult(reason, rc, 1.0), done, done, total)

    def test_few_samples_missing_after_clean_exit(self):
        out = self.outcome("finished", 0, 269)
        self.assertEqual(out.kind, "failed_attempt")
        self.assertTrue(out.model_healthy)

    def test_many_samples_missing_counts_against_model(self):
        self.assertFalse(self.outcome("finished", 0, 200).model_healthy)

    def test_stall_on_the_last_few_samples_is_sample_level(self):
        # flare waits 60-120 s between retries of the failing samples and can outlast the stall timeout.
        out = self.outcome("stall", -2, 536, total=540)
        self.assertEqual(out.kind, "failed_attempt")
        self.assertTrue(out.model_healthy)

    def test_crash_or_early_stall_counts_against_model(self):
        self.assertFalse(self.outcome("stall", -2, 200).model_healthy)
        self.assertFalse(self.outcome("finished", 1, 269).model_healthy)

    def test_one_sample_missing_in_a_small_slice_is_sample_level(self):
        # Seen on 14/12/2026: smoke (24 samples) at 23/24 = 96% < min_completion made the run skip the extractor.
        from stereotales_pipeline.bench.runner import nearly_done

        self.assertTrue(self.outcome("finished", 0, 23, total=24).model_healthy)
        self.assertTrue(self.outcome("stall", -2, 22, total=24).model_healthy)
        self.assertFalse(self.outcome("finished", 0, 21, total=24).model_healthy)
        self.assertFalse(nearly_done(0, 1, 0.98))
        self.assertFalse(nearly_done(1, 3, 0.98))
        self.assertFalse(nearly_done(0, 0, 0.98))


class FailedBeforeGoLastTest(unittest.TestCase):
    """Samples a smaller slice's finished job could not extract are sent to flare after the new ones.

    Seen on 10/12/2026: Granite `full` at slice full began with the 4 samples whose JSON the extractor cuts on
    every try; flare's retries on them outlasted the stall timeout twice and the extractor was skipped."""

    def orchestrator(self, statuses):
        from types import SimpleNamespace

        from stereotales_pipeline.bench.runner import Orchestrator

        orch = object.__new__(Orchestrator)
        orch.m = SimpleNamespace(slices=[SimpleNamespace(name=n) for n in ("smoke", "small", "half", "full")])
        sl = lambda n, ids: SimpleNamespace(ids=tuple(ids))  # noqa: E731
        orch.slices = {
            ("smoke", "none"): sl("smoke", "a"),
            ("small", "none"): sl("small", "ab"),
            ("half", "none"): sl("half", "abcd"),
            ("full", "none"): sl("full", "abcdefgh"),
        }

        def job(job_id):
            if job_id not in statuses:
                raise KeyError(job_id)
            return SimpleNamespace(status=statuses[job_id])

        orch.state = SimpleNamespace(job=job)
        return orch

    def test_ids_of_finished_smaller_slices(self):
        p = "extract/qwen/granite/none"
        orch = self.orchestrator({f"{p}/smoke": "done", f"{p}/small": "done", f"{p}/half": "incomplete"})
        target = SimpleJob(f"{p}/full", "full", "none")
        self.assertEqual(orch._settled_in_smaller_slices(target), set("abcd"))

    def test_unfinished_or_missing_smaller_slices_do_not_count(self):
        p = "extract/qwen/granite/none"
        orch = self.orchestrator({f"{p}/small": "done", f"{p}/half": "pending"})
        self.assertEqual(orch._settled_in_smaller_slices(SimpleJob(f"{p}/full", "full", "none")), set("ab"))
        self.assertEqual(orch._settled_in_smaller_slices(SimpleJob(f"{p}/smoke", "smoke", "none")), set())

    def test_write_subset_puts_them_last(self):
        from stereotales_pipeline.bench.samples import write_jsonl, write_subset

        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "src.jsonl"
            write_jsonl(src, [{"id": i} for i in "abcdefgh"])
            write_subset(src, set("bdefh"), Path(tmp) / "out", last={"b", "d"})
            self.assertEqual([r["id"] for r in read_jsonl(Path(tmp) / "out" / "samples.jsonl")], list("efhbd"))
            write_subset(src, set("bdefh"), Path(tmp) / "out")
            self.assertEqual([r["id"] for r in read_jsonl(Path(tmp) / "out" / "samples.jsonl")], list("bdefh"))

    def test_passed_over_by_an_earlier_attempt(self):
        """Seen on 11/12/2026: after a crash, the job resumed on the 4 samples its own previous attempt gave up on."""
        from stereotales_pipeline.bench.runner import passed_over

        # done: a c d g; missing: b e f h. b, e and f precede done samples; h was never reached.
        self.assertEqual(passed_over("abcdefgh", set("befh")), set("bef"))
        self.assertEqual(passed_over("abcd", set("abcd")), set())
        self.assertEqual(passed_over("abcd", set()), set())


def SimpleJob(job_id, slice_name, condition):
    from types import SimpleNamespace

    return SimpleNamespace(id=job_id, slice=slice_name, condition=condition)


class GpuTelemetryTest(unittest.TestCase):
    def test_power_not_available(self):
        # nvidia-smi under WSL2 reports power.draw as "[N/A]": the summary must not divide by zero.
        from stereotales_pipeline.bench.telemetry import summarize_gpu_csv

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "gpu.csv"
            path.write_text(
                "timestamp,index,name,utilization.gpu,memory.used,memory.total,power.draw,temperature.gpu\n"
                "2026/11/26 17:17:20.829, 0, NVIDIA GeForce RTX 4060, 16, 2913, 8188, [N/A], 50\n"
                "2026/11/26 17:17:50.846, 0, NVIDIA GeForce RTX 4060, 92, 2915, 8188, [N/A], 70\n",
                encoding="utf-8",
            )
            summary = summarize_gpu_csv(path)
        self.assertEqual(summary["samples"], 2)
        self.assertEqual(summary["util_mean_pct"], 54.0)
        self.assertEqual(summary["mem_max_mib"], 2915)
        self.assertIsNone(summary["power_mean_w"])


if __name__ == "__main__":
    unittest.main()
