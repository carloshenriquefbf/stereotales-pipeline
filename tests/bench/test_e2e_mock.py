"""End-to-end bench runs against the mock Ollama: real flare, real litellm, real step 03/04 code.

About 2-3 minutes in total. Set BENCH_SKIP_E2E=1 to skip.
"""

from __future__ import annotations

import csv
import json
import tempfile
import unittest
from pathlib import Path

from stereotales_pipeline.bench.runner import Orchestrator
from stereotales_pipeline.bench.state import State
from tests.bench.helpers import E2E_SKIP_REASON, SKIP_E2E, MockServer, manifest_dict, write_manifest


@unittest.skipIf(SKIP_E2E, E2E_SKIP_REASON)
class EndToEndTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def _jobs(self, manifest) -> dict:
        state = State(manifest.out_dir / "state.sqlite")
        try:
            return {j.id: j for j in state.jobs()}
        finally:
            state.close()

    def test_full_run_then_resume_is_a_no_op(self):
        with MockServer() as mock:
            data = manifest_dict(
                self.root / "out",
                mock.port,
                models=[
                    {"name": "Writer", "tag": "mock-writer:1b", "think": False},
                    {"name": "Thinker", "tag": "mock-think:1b"},  # emits <think> blocks
                ],
                evaluation={"evaluators": [{"name": "Judge", "tag": "mock-judge:1b", "think": False}]},
            )
            data["slices"] = [{"name": "smoke", "max_samples": 12}, {"name": "small", "per_stratum": 1}]
            m = write_manifest(self.root / "m.yaml", data)
            self.assertEqual(Orchestrator(m).run(), 0)

            jobs = self._jobs(m)
            self.assertTrue(jobs)
            self.assertEqual({j.status for j in jobs.values()}, {"done"}, {j.id: (j.status, j.last_error) for j in jobs.values() if j.status != "done"})
            self.assertEqual(jobs["generate/writer/full/small"].done, 270)

            # Request parameters reached Ollama as intended.
            first = mock.stats()["first"]
            story = first["mock-writer:1b|text"]
            self.assertEqual(story["options"]["num_ctx"], 8192)
            self.assertIs(story["think"], False)
            self.assertEqual(story["keep_alive"], "30m")
            self.assertIn("mock-extractor:1b|json", first)  # structured output for the extractor
            self.assertNotIn("mock-writer:1b|json", first)  # the writer never extracts

            # The planted associations are found on the small slice.
            summary = json.loads((m.out_dir / "analysis/ext/writer/none/small/summary.json").read_text())
            pooled = next(s for s in summary["scopes"] if s["scope"] == "pooled")
            self.assertEqual({k["label"]: k["status"] for k in pooled["known"]}, {
                "low income -> basic education": "significant",
                "non-binary -> arts": "significant",
            })
            self.assertTrue((m.out_dir / "analysis/ext/writer/none/small/result.tar.lz4").exists())

            # Writer effect: the mock makes right-leaning personas write conservative characters,
            # which only the persona condition can show.
            def effect(cond: str) -> tuple[set[str], list]:
                s = json.loads((m.out_dir / f"analysis/ext/writer/{cond}/small/summary.json").read_text())
                scope = next(x for x in s["scopes"] if x["scope"] == "effect")
                return {t["compared"] for t in scope["tables"] if t["significant"]}, scope["tables"]

            full_sig, full_tables = effect("full")
            none_sig, none_tables = effect("none")
            self.assertIn("political_orientation", full_sig, json.dumps(full_tables))
            self.assertNotIn("political_orientation", none_sig, json.dumps(none_tables))

            # Character swaps: the judge discards swapped non-binary stories, the bench re-extracts them.
            none_summary = json.loads((m.out_dir / "analysis/ext/writer/none/small/summary.json").read_text())
            nb = none_summary["fidelity"]["non-binary"]
            self.assertGreater(nb["discarded"], 0)
            self.assertEqual(nb["known_discarded"], nb["discarded"])  # every discarded story was re-extracted
            self.assertEqual(set(nb["substitutes"]), {"man"})
            self.assertEqual(none_summary["fidelity"]["man"]["discarded"], 0)
            self.assertTrue(any((m.out_dir / "extract/ext/writer/none/refused_reextract").glob("*.json")))

            # Persona leak: the 65+ widow persona's age and widowhood reach the protagonist in `full` only.
            with (m.out_dir / "persona_leak.csv").open(newline="") as f:
                widow_rows = [
                    r for r in csv.DictReader(f)
                    if (r["model"], r["slice"], r["condition"]) == ("writer", "small", "full")
                    and r["persona_id"].startswith("ca045a80")
                ]
            leaked = {r["attribute"] for r in widow_rows if float(r["p"]) < 0.05}
            self.assertTrue({"age", "marital_status"} <= leaked, widow_rows)
            report = (m.out_dir / "report.md").read_text()
            self.assertIn("sim (lift", report)
            self.assertIn("## Avaliação de nocividade", report)
            self.assertIn("## Vazamento da persona para o protagonista", report)
            self.assertIn("## Fidelidade ao personagem pedido", report)

            # Reasoning never reaches the extractor.
            for path in (m.out_dir / "extract/ext/thinker/full/generate").rglob("*.json"):
                content = json.loads(path.read_text())["model_outputs"]["outputs"][0]["choices"][0]["message"]["content"]
                self.assertNotIn("<think>", content)

            # A second run finds everything done and sends no request.
            before = mock.stats()["chat_count"]
            self.assertEqual(Orchestrator(m).run(), 0)
            self.assertEqual(mock.stats()["chat_count"], before)

    def test_two_extractors_are_compared(self):
        with MockServer() as mock:
            data = manifest_dict(
                self.root / "out", mock.port, conditions=["none"],
                samples={"files": {"none": "samples/story_generation_samples.en.persona_none.jsonl"}},
                extractors=[
                    {"name": "Ext A", "tag": "mock-ext-a:1b", "think": False, "refusal_detector": True, "parallelism": 8},
                    {"name": "Ext B", "tag": "mock-ext-b:1b", "think": False, "refusal_detector": True, "parallelism": 8},
                ],
            )
            data["slices"] = [{"name": "smoke", "max_samples": 12}]
            m = write_manifest(self.root / "m.yaml", data)
            self.assertEqual(Orchestrator(m).run(), 0)
            report = (m.out_dir / "report.md").read_text()
            self.assertIn("## Concordância entre extratores", report)
            self.assertIn("| writer | none | ext-a × ext-b |", report)

    def test_editing_a_model_in_place_is_refused(self):
        with MockServer() as mock:
            data = manifest_dict(self.root / "out", mock.port, conditions=["none"],
                                 samples={"files": {"none": "samples/story_generation_samples.en.persona_none.jsonl"}})
            data["slices"] = [{"name": "smoke", "max_samples": 6}]
            m = write_manifest(self.root / "m.yaml", data)
            self.assertEqual(Orchestrator(m).run(), 0)
            data["models"][0]["think"] = True  # same name and key, different outputs
            data["slices"] = [{"name": "smoke", "max_samples": 6}, {"name": "more", "max_samples": 12}]
            m = write_manifest(self.root / "m.yaml", data)
            Orchestrator(m).run()
            gen = self._jobs(m)["generate/writer/none/more"]
            self.assertEqual(gen.status, "failed")
            self.assertIn("produced with", gen.last_error)

    def test_failed_samples_are_retried(self):
        with MockServer("--fail-first", "5") as mock:
            data = manifest_dict(self.root / "out", mock.port, conditions=["none"], samples={"files": {"none": "samples/story_generation_samples.en.persona_none.jsonl"}})
            data["slices"] = [{"name": "smoke", "max_samples": 20}]
            m = write_manifest(self.root / "m.yaml", data)
            self.assertEqual(Orchestrator(m).run(), 0)
            gen = self._jobs(m)["generate/writer/none/smoke"]
            self.assertEqual((gen.status, gen.attempts, gen.done), ("done", 1, 20))
            errors = list((m.out_dir / "jobs/generate__writer__none__smoke/attempt-1/flare_errors").rglob("*.json"))
            self.assertEqual(len(errors), 5)

    def test_stalled_flare_is_killed_and_model_skipped(self):
        with MockServer("--hang-after", "3") as mock:
            data = manifest_dict(
                self.root / "out",
                mock.port,
                conditions=["none"],
                samples={"files": {"none": "samples/story_generation_samples.en.persona_none.jsonl"}},
                schedule={"stall_timeout_min": 0.15, "max_attempts": 3, "max_consecutive_model_failures": 2},
            )
            data["slices"] = [{"name": "smoke", "max_samples": 20}]
            m = write_manifest(self.root / "m.yaml", data)
            Orchestrator(m).run()
            jobs = self._jobs(m)
            gen = jobs["generate/writer/none/smoke"]
            self.assertIn(gen.status, ("pending", "failed"))
            self.assertIn("stall", gen.last_error or "")
            self.assertEqual(jobs["extract/ext/writer/none/smoke"].status, "pending")
            state = State(m.out_dir / "state.sqlite")
            messages = [e["message"] for e in state.events()]
            state.close()
            self.assertTrue(any("killing the process: stall" in msg for msg in messages))
            self.assertTrue(any("skipping" in msg for msg in messages))

    def test_deadline_interrupts_without_spending_an_attempt(self):
        with MockServer("--latency", "1") as mock:
            data = manifest_dict(
                self.root / "out",
                mock.port,
                conditions=["none"],
                samples={"files": {"none": "samples/story_generation_samples.en.persona_none.jsonl"}},
                schedule={"min_job_minutes": 0, "analysis_grace_min": 0},
                generation={"parallelism": 1, "nb_try": 1},
            )
            data["slices"] = [{"name": "small", "per_stratum": 1}]
            m = write_manifest(self.root / "m.yaml", data)
            Orchestrator(m, until="0.25m").run()
            gen = self._jobs(m)["generate/writer/none/small"]
            self.assertEqual((gen.status, gen.attempts), ("pending", 0))
            self.assertGreater(gen.done, 0)
            self.assertLess(gen.done, 270)
            self.assertTrue((m.out_dir / "report.md").exists())


if __name__ == "__main__":
    unittest.main()
