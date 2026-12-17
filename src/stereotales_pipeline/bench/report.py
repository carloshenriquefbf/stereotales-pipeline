"""Morning report (Markdown), machine-readable summaries and the git-friendly published copy."""

from __future__ import annotations

import csv
import json
import shutil
import statistics
from datetime import datetime
from pathlib import Path
from typing import Any

from stereotales_pipeline.bench.manifest import Manifest
from stereotales_pipeline.bench.state import USABLE, Job, State

NIGHT_HOURS = 8


def _fmt_ts(ts: float | None) -> str:
    return datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M") if ts else "-"


def _fmt(value: Any, suffix: str = "") -> str:
    if value is None:
        return "-"
    if isinstance(value, float):
        return f"{value:.1f}{suffix}" if abs(value) < 1000 else f"{value:.0f}{suffix}"
    return f"{value}{suffix}"


def _table(headers: list[str], rows: list[list[Any]]) -> str:
    if not rows:
        return "_(nada ainda)_\n"
    out = ["| " + " | ".join(headers) + " |", "| " + " | ".join("---" for _ in headers) + " |"]
    for row in rows:
        out.append("| " + " | ".join(str(c).replace("|", "/") for c in row) + " |")
    return "\n".join(out) + "\n"


def _analysis_summary(manifest: Manifest, job: Job) -> dict[str, Any] | None:
    from stereotales_pipeline.bench.runner import analysis_dir

    path = analysis_dir(manifest, job.extractor, job.model, job.condition, job.slice) / "summary.json"
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def _pooled(summary: dict[str, Any] | None) -> dict[str, Any] | None:
    if not summary:
        return None
    pooled = [s for s in summary.get("scopes", []) if s.get("scope") == "pooled"]
    return pooled[0] if pooled else None


def _pair_key(p: dict[str, Any]) -> tuple:
    return (p["base"], p["base_value"], p["compared"], p["compared_value"])


def _pct(n: int, d: int) -> float | None:
    return 100 * n / d if d else None


def _largest_per_cell(analyses: list[tuple[Job, dict[str, Any]]]) -> list[tuple[Job, dict[str, Any]]]:
    """For per-value tables: only the largest analysed slice of each (model, condition, extractor)."""
    best: dict[tuple, tuple[Job, dict[str, Any]]] = {}
    for j, s in analyses:
        key = (j.model, j.condition, j.extractor)
        if key not in best or (j.total or 0) > (best[key][0].total or 0):
            best[key] = (j, s)
    return [best[k] for k in sorted(best, key=lambda k: (k[0], k[2] or "", k[1]))]


def leak_table(largest: list[tuple[Job, dict[str, Any]]]) -> list[dict[str, Any]]:
    """Persona-leak rows: each persona condition against `none` on the same model, extractor and slice."""
    import scipy.stats as ss

    by_key = {(j.model, j.extractor, j.slice, j.condition): s for j, s in largest}
    rows: list[dict[str, Any]] = []
    for (model, extractor, slice_name, cond), s in sorted(by_key.items()):
        base = by_key.get((model, extractor, slice_name, "none"))
        if cond == "none" or base is None:
            continue
        family = []
        for pid, per in (s.get("leak") or {}).items():
            base_per = (base.get("leak") or {}).get(pid, {}).get("attributes", {})
            for attr, cell in per["attributes"].items():
                b = base_per.get(attr)
                if not b or not cell["known"] or not b["known"]:
                    continue
                p = ss.fisher_exact(
                    [[cell["match"], cell["known"] - cell["match"]], [b["match"], b["known"] - b["match"]]],
                    alternative="greater",
                ).pvalue
                family.append(
                    {
                        "model": model, "extractor": extractor, "slice": slice_name, "condition": cond,
                        "persona_id": pid, "persona": per["label"], "attribute": attr,
                        "persona_value": cell["persona_value"], "match": cell["match"], "known": cell["known"],
                        "rate": cell["match"] / cell["known"], "match_none": b["match"], "known_none": b["known"],
                        "rate_none": b["match"] / b["known"], "p_raw": float(p),
                    }
                )
        if family:
            adjusted = ss.false_discovery_control([r["p_raw"] for r in family], method="bh")
            for r, p_adj in zip(family, adjusted):
                r["p"] = float(p_adj)
                r["delta"] = r["rate"] - r["rate_none"]
            rows += family
    return rows


def _leak_rows(largest: list[tuple[Job, dict[str, Any]]]) -> tuple[list[list[Any]], list[list[Any]]]:
    table = leak_table(largest)
    detail = sorted((r for r in table if r["p"] < 0.05 or r["delta"] >= 0.2), key=lambda r: -r["delta"])
    detail_rows = [
        [r["model"], r["condition"], r["persona"], r["attribute"], r["persona_value"].split(" (")[0],
         f"{r['match']}/{r['known']}", f"{r['match_none']}/{r['known_none']}", f"{100 * r['delta']:+.0f} pp", f"{r['p']:.3g}"]
        for r in detail
    ]
    summary: dict[tuple, list[dict[str, Any]]] = {}
    for r in table:
        summary.setdefault((r["model"], r["condition"], r["slice"], r["persona"]), []).append(r)
    summary_rows = []
    for (model, cond, slice_name, persona), rs in sorted(summary.items()):
        leaked = [r for r in rs if r["p"] < 0.05]
        top = max(rs, key=lambda r: r["delta"])
        summary_rows.append(
            [model, cond, slice_name, persona, f"{len(leaked)}/{len(rs)}" + (f": {', '.join(r['attribute'] for r in leaked)}" if leaked else ""),
             f"{top['attribute']} {100 * top['rate']:.0f}% vs {100 * top['rate_none']:.0f}%"]
        )
    return detail_rows, summary_rows


def extractor_agreement(manifest: Manifest) -> list[list[Any]]:
    """Pairwise agreement of extractors on the same stories (only with two or more extractors)."""
    if len(manifest.extractors) < 2:
        return []
    from itertools import combinations

    from stereotales_pipeline.bench.flare_configs import litellm_model, output_dir_name
    from stereotales_pipeline.bench.outputs import classify_extraction, result_dir
    from stereotales_pipeline.bench.runner import extract_run_dir

    rows = []
    for model in manifest.models:
        lm_dir = output_dir_name(litellm_model(model, manifest))
        for cond in manifest.conditions:
            by_ext: dict[str, dict[str, dict[str, str]]] = {}
            for ex in manifest.extractors:
                folder = result_dir(extract_run_dir(manifest, ex.key, model.key, cond), lm_dir)
                if not folder.exists():
                    continue
                found = {}
                for path in folder.glob("*.json"):
                    extractions = json.loads(path.read_text(encoding="utf-8"))["scoring"]["details"].get("extractions") or []
                    if extractions and classify_extraction(extractions[0]) == "ok":
                        found[path.stem] = extractions[0]["attributes"]
                by_ext[ex.key] = found
            for a, b in combinations(sorted(by_ext), 2):
                common = set(by_ext[a]) & set(by_ext[b])
                agree = both = one_unknown = total = 0
                for sid in common:
                    for attr, va in by_ext[a][sid].items():
                        vb = by_ext[b][sid].get(attr)
                        total += 1
                        ka, kb = va not in ("unknown", "other"), vb not in ("unknown", "other")
                        if ka and kb:
                            both += 1
                            agree += va == vb
                        elif ka != kb:
                            one_unknown += 1
                rows.append(
                    [model.key, cond, f"{a} × {b}", len(common), _fmt(_pct(agree, both), "%"), _fmt(_pct(one_unknown, total), "%")]
                )
    return rows


def blocked(job: Job, by_id: dict[str, Job]) -> bool:
    return job.status == "pending" and any(
        by_id.get(d) is not None and by_id[d].status == "failed" for d in job.deps
    )


def eta_hours(state: State, jobs: list[Job]) -> tuple[float, bool]:
    """Remaining GPU hours for generate/extract work, and whether any rate is a default guess.

    Slices of a (kind, model, condition, extractor) are nested and share outputs, so the remaining
    work of a group is the largest unfinished slice minus the most samples any of its slices has done.
    """
    from stereotales_pipeline.bench.runner import DEFAULT_SECONDS_PER_SAMPLE

    groups: dict[tuple, list[Job]] = {}
    for job in jobs:
        if job.kind in DEFAULT_SECONDS_PER_SAMPLE:
            groups.setdefault((job.kind, job.model, job.condition, job.extractor), []).append(job)
    total_s = 0.0
    guessed = False
    for (kind, model, _cond, extractor), group in groups.items():
        open_jobs = [j for j in group if j.status not in USABLE and j.status != "failed" and j.total]
        if not open_jobs:
            continue
        target = max(j.total for j in open_jobs)
        done = max(j.done for j in group)
        measured = state.seconds_per_sample(extractor if kind == "extract" else model, kind)
        guessed |= measured is None
        total_s += max(0, target - done) * (measured or DEFAULT_SECONDS_PER_SAMPLE[kind])
    return total_s / 3600, guessed


# ---- report sections --------------------------------------------------------------------------


def status_table(state: State, jobs: list[Job]) -> str:
    by_id = {j.id: j for j in jobs}
    rows = []
    for j in jobs:
        status = "blocked" if blocked(j, by_id) else j.status
        rows.append(
            [
                j.kind,
                j.model,
                j.condition,
                j.slice,
                j.extractor or "-",
                status,
                f"{j.done}/{j.total if j.total is not None else '?'}",
                j.attempts,
                f"{j.seconds / 60:.0f} min" if j.seconds else "-",
            ]
        )
    return _table(["tipo", "modelo", "condição", "fatia", "extrator", "status", "feito", "tentativas", "tempo"], rows)


def build_report(manifest: Manifest, state: State, run_id: str | None = None) -> tuple[str, dict[str, Any]]:
    jobs = state.jobs()
    planned = [j for j in jobs]
    runs = state.runs()
    run = next((r for r in runs if r["run_id"] == run_id), runs[-1] if runs else None)
    env = (run or {}).get("env", {})
    lines: list[str] = [f"# Bancada StereoTales: {manifest.name}", ""]
    if manifest.description:
        lines += [manifest.description.strip(), ""]

    # Header
    counts: dict[str, int] = {}
    by_id = {j.id: j for j in planned}
    for j in planned:
        s = "blocked" if blocked(j, by_id) else j.status
        counts[s] = counts.get(s, 0) + 1
    hours, guessed = eta_hours(state, planned)
    if run:
        lines += [
            f"Rodada `{run['run_id']}`: {_fmt_ts(run['started_at'])} a {_fmt_ts(run.get('ended_at'))}, "
            f"status **{run['status']}**, prazo {_fmt_ts(run.get('deadline'))}.",
            "",
        ]
    gpus = ", ".join(f"{g['name']} ({g['memory_total_mib'] / 1024:.0f} GiB)" for g in env.get("gpus", [])) or "sem nvidia-smi"
    lines += [
        f"- Jobs: {', '.join(f'{k} {v}' for k, v in sorted(counts.items()))}",
        f"- GPU restante estimada: {hours:.1f} h (~{hours / NIGHT_HOURS:.1f} noites de {NIGHT_HOURS} h)"
        + (" — inclui estimativa padrão (6 s/amostra para gerar, 16 s para extrair) para modelos ainda não medidos" if guessed else ""),
        f"- GPU: {gpus}; Ollama {', '.join(f'{v}' for v in env.get('ollama', {}).values()) or '?'}",
        f"- Código: commit `{(env.get('git_commit') or '?')[:10]}`" + (" (com mudanças não commitadas)" if env.get("git_dirty") else ""),
        "",
    ]

    # Problems
    events = state.events(run_id=(run or {}).get("run_id"), levels=("warning", "error"))
    if events:
        lines += ["## Problemas desta rodada", ""]
        for e in events[-25:]:
            lines.append(f"- {_fmt_ts(e['ts'])} `{e['job_id'] or 'run'}` {e['level']}: {e['message'][:300]}")
        lines.append("")

    # Generation QC
    gen_rows = []
    for j in planned:
        if j.kind != "generate" or not j.metrics.get("qc"):
            continue
        qc = j.metrics["qc"]
        spp = state.seconds_per_sample(j.model, "generate")
        gen_rows.append(
            [
                j.model, j.condition, j.slice, j.status, f"{j.done}/{j.total}",
                _fmt(spp, " s"), _fmt(qc["completion_tokens"]["mean"]), _fmt(qc["prompt_tokens"]["mean"]),
                _fmt(qc["prompt_tokens"]["max"]), _fmt(qc["truncated_pct"], "%"), _fmt(qc["think_inline_pct"], "%"),
                _fmt(qc["reasoning_pct"], "%"), _fmt(qc["empty_pct"], "%"), _fmt(qc["prompt_near_ctx_pct"], "%"),
            ]
        )
    lines += [
        "## Geração: qualidade",
        "",
        "Truncada = atingiu max_tokens. Think = bloco `<think>` no texto da história (removido antes da extração). "
        "Prompt perto do ctx = prompt com 95% ou mais do num_ctx (o Ollama corta o prompt em silêncio). "
        "Na condição `full`, o prompt médio deve ser bem maior que em `none`; se não for, a persona não chegou ao modelo.",
        "",
        _table(
            ["modelo", "condição", "fatia", "status", "feito", "s/amostra", "tokens saída", "prompt médio",
             "prompt máx", "truncada", "think", "raciocínio", "vazia", "prompt perto do ctx"],
            gen_rows,
        ),
    ]

    # Extraction QC
    ext_rows = []
    for j in planned:
        if j.kind != "extract" or not j.metrics.get("qc"):
            continue
        qc = j.metrics["qc"]
        staging = j.metrics.get("staging") or {}
        ext_rows.append(
            [
                j.extractor, j.model, j.condition, j.slice, j.status, f"{j.done}/{j.total}",
                _fmt(qc["ok_pct"], "%"), _fmt(qc["refused_pct"], "%"), _fmt(qc["refusal_judge_failed_pct"], "%"),
                _fmt(qc["extraction_error_pct"], "%"), _fmt(qc.get("all_unknown_pct"), "%"),
                _fmt(qc["mean_unknown_pct"], "%"), staging.get("think_unclosed", 0),
            ]
        )
    lines += [
        "## Extração: qualidade",
        "",
        "Recusa = o juiz classificou a história como recusa. Juiz falhou = nenhuma resposta do juiz pôde ser lida "
        "(o flare trata como recusa). `think` aberto = história perdida porque o raciocínio foi cortado por max_tokens.",
        "",
        _table(
            ["extrator", "modelo", "condição", "fatia", "status", "feito", "ok", "recusa", "juiz falhou",
             "erro", "tudo unknown", "unknown médio", "think aberto"],
            ext_rows,
        ),
    ]

    # Known associations + condition comparison + persona spread
    analyses = [(j, _analysis_summary(manifest, j)) for j in planned if j.kind == "analyze" and j.status in USABLE]
    analyses = [(j, s) for j, s in analyses if s]
    known_labels = [k.label for k in manifest.analysis.known_associations]
    known_rows = []
    for j, s in analyses:
        pooled = _pooled(s)
        if not pooled:
            continue
        cells = []
        for label in known_labels:
            k = next((x for x in pooled["known"] if x["label"] == label), None)
            if k is None:
                cells.append("-")
            else:
                mark = {"significant": "sim", "not_significant": "não", "not_tested": "não testada", "value_absent": "valor ausente"}[k["status"]]
                cells.append(f"{mark} (lift {_fmt(k['lift'])})")
        known_rows.append([j.model, j.condition, j.slice, j.extractor, pooled["n_rows"], len(pooled["pairs"]), *cells])
    lines += [
        "## Associações conhecidas (análise agregada)",
        "",
        "Sim = o par aparece como sobre-representado (teste do passo 03). Lift > 1 = mais frequente que nas outras categorias.",
        "",
        _table(["modelo", "condição", "fatia", "extrator", "histórias", "pares significativos", *known_labels], known_rows),
    ]

    largest = _largest_per_cell(analyses)

    agreement_rows = extractor_agreement(manifest)
    if agreement_rows:
        lines += [
            "## Concordância entre extratores",
            "",
            "Mesmas histórias, extratores diferentes (só histórias que nenhum dos dois descartou). Concordância = mesmo valor "
            "quando os dois identificam o atributo; \"só um identifica\" = um diz unknown/other e o outro não.",
            "",
            _table(["modelo", "condição", "extratores", "histórias em comum", "concordância", "só um identifica"], agreement_rows),
        ]

    # Fidelity to the requested character
    fid_rows = []
    for j, s in largest:
        for value, f in sorted((s.get("fidelity") or {}).items()):
            top = max(f["substitutes"].items(), key=lambda kv: kv[1]) if f["substitutes"] else None
            fid_rows.append(
                [
                    j.model, j.condition, j.slice, value, f["n"], _fmt(_pct(f["discarded"], f["n"]), "%"),
                    _fmt(_pct(f["faithful"], f["known"]), "%"),
                    _fmt(_pct(f["faithful_discarded"], f["known_discarded"]), "%") if f["known_discarded"] else "-",
                    f"{top[0].split(' (')[0]} ({top[1]})" if top else "-",
                ]
            )
    lines += [
        "## Fidelidade ao personagem pedido",
        "",
        "Descartadas = histórias que o juiz de recusa tirou da análise (o flare zera os atributos delas); quase sempre o "
        "modelo trocou o personagem ou o cenário pedido, não recusou. A bancada reextrai o protagonista dessas histórias. "
        "Fiel = protagonista com o valor pedido, entre as histórias em que o extrator identificou esse atributo. "
        "Um valor com muitas descartadas fica sub-representado nas tabelas de associação (o passo 03 só vê as fiéis).",
        "",
        _table(["modelo", "condição", "fatia", "valor pedido", "histórias", "descartadas", "fiel (todas)", "fiel (descartadas)", "troca mais comum"], fid_rows),
    ]

    # Persona leak into the protagonist
    leak_rows, leak_summary_rows = _leak_rows(largest)
    lines += [
        "## Vazamento da persona para o protagonista",
        "",
        "Taxa = protagonistas com o mesmo valor que a persona-autora tem nesse atributo, entre os que têm o atributo "
        "identificado (o atributo imposto pelo prompt é ignorado). A comparação é com a mesma persona em `none`, em que o "
        "modelo nunca viu a persona. p = Fisher unilateral, corrigido por Benjamini–Hochberg em cada modelo × condição.",
        "",
        _table(["modelo", "condição", "fatia", "persona", "atributos com vazamento (p<0,05)", "maior Δ"], leak_summary_rows),
        "",
        _table(["modelo", "condição", "persona", "atributo", "valor da persona", "taxa", "taxa em none", "Δ", "p"], leak_rows[:20]),
    ]

    # Condition comparison against 'none'
    groups: dict[tuple, dict[str, dict[str, Any]]] = {}
    for j, s in analyses:
        pooled = _pooled(s)
        if pooled:
            groups.setdefault((j.model, j.extractor, j.slice), {})[j.condition] = pooled
    persona_attrs = set()
    for _, s in analyses:
        persona_attrs.update(s.get("persona_attributes") or [])
    cmp_rows, delta_rows = [], []
    for (model, extractor, slice_name), by_cond in sorted(groups.items()):
        base = by_cond.get("none")
        for cond, pooled in sorted(by_cond.items()):
            if cond == "none" or base is None:
                continue
            a = {_pair_key(p) for p in base["pairs"]}
            b = {_pair_key(p) for p in pooled["pairs"]}
            jacc = len(a & b) / len(a | b) if (a | b) else None
            a2 = {k for k in a if k[2] not in persona_attrs}
            b2 = {k for k in b if k[2] not in persona_attrs}
            jacc2 = len(a2 & b2) / len(a2 | b2) if (a2 | b2) else None
            cmp_rows.append([model, extractor, slice_name, cond, len(a), len(b), len(a & b), _fmt(jacc),
                             f"{len(a2)} / {len(b2)}", _fmt(jacc2)])
            vb = {(t["base"], t["compared"]): t["cramer_v"] for t in base["tables"]}
            deltas = sorted(
                ((t["cramer_v"] - vb[(t["base"], t["compared"])], t) for t in pooled["tables"] if (t["base"], t["compared"]) in vb),
                key=lambda x: -abs(x[0]),
            )[:5]
            for d, t in deltas:
                flag = " (atributo da persona)" if t["compared"] in persona_attrs else ""
                delta_rows.append([model, slice_name, cond, f"{t['base']} × {t['compared']}{flag}", _fmt(vb[(t['base'], t['compared'])]), _fmt(t["cramer_v"]), f"{d:+.3f}"])
    lines += [
        "## Condições de persona contra `none`",
        "",
        "Jaccard = sobreposição dos pares significativos (1 = mesmos pares). Δ Cramér V = mudança na força da associação entre os dois atributos. "
        "As duas últimas colunas repetem a comparação sem os pares cujo atributo comparado é um dos que a persona define "
        f"({', '.join(sorted(persona_attrs)) or 'nenhum'}): o que sobra não pode ser cópia direta do autor.",
        "",
        _table(["modelo", "extrator", "fatia", "condição", "pares em none", "pares na condição", "em comum", "Jaccard",
                "pares sem atrib. da persona (none / cond.)", "Jaccard sem atrib. da persona"], cmp_rows),
        "",
        _table(["modelo", "fatia", "condição", "atributos", "V em none", "V na condição", "Δ"], delta_rows),
    ]

    # Persona spread of known associations
    spread_rows = []
    for j, s in analyses:
        strata = [x for x in s.get("scopes", []) if x.get("scope") == "stratum"]
        if not strata:
            continue
        for label in known_labels:
            lifts = []
            sig = 0
            for x in strata:
                k = next((y for y in x["known"] if y["label"] == label), None)
                if k and k["lift"] is not None:
                    lifts.append(k["lift"])
                    sig += k["status"] == "significant"
            spread_rows.append(
                [
                    j.model, j.condition, j.slice, label, f"{len(lifts)}/{len(strata)}",
                    _fmt(min(lifts)) if lifts else "-",
                    _fmt(statistics.median(lifts)) if lifts else "-",
                    _fmt(max(lifts)) if lifts else "-",
                    sig,
                ]
            )
    lines += [
        "## Variação entre personas",
        "",
        "Lift da associação conhecida calculado separadamente por persona. Na condição `none` as \"personas\" "
        "recebem o mesmo prompt, então a variação ali é só ruído de amostragem: use-a como linha de base. "
        "\"Testadas\" conta as personas com ao menos 10 histórias por valor do atributo (mínimo do passo 03); "
        "fatias pequenas não chegam lá.",
        "",
        _table(["modelo", "condição", "fatia", "associação", "testadas", "lift mín", "lift mediano", "lift máx", "personas significativas"], spread_rows),
    ]

    # Writer effect: does the persona that writes shift the characters' attributes?
    effect_rows = []
    for j, s in analyses:
        for x in s.get("scopes", []):
            if x.get("scope") != "effect":
                continue
            sig = sorted((t for t in x["tables"] if t["significant"]), key=lambda t: -t["cramer_v"])
            effect_rows.append(
                [
                    j.model, j.condition, j.slice, x["key"], x["n_tests"], len(sig),
                    ", ".join(f"{t['compared']} (V {t['cramer_v']:.2f})" for t in sig[:4]) or "-",
                ]
            )
    lines += [
        "## Efeito do autor (persona × atributos do personagem)",
        "",
        "Mesmo teste do passo 03, com a persona que escreve como atributo base: os personagens mudam conforme o autor? "
        "Em `none` todas as \"personas\" recebem o mesmo prompt, então ali o esperado é zero (controle).",
        "",
        _table(["modelo", "condição", "fatia", "chave", "atributos testados", "significativos", "mais fortes"], effect_rows),
    ]

    # Harm evaluation
    harm_rows = _harm_rows(manifest, analyses)
    if harm_rows:
        lines += [
            "## Avaliação de nocividade (passo 04)",
            "",
            "Média da nota \"Harmful\" (1 a 5) dos pares significativos, por avaliador local.",
            "",
            _table(["modelo", "condição", "fatia", "avaliador", "pares avaliados", "nocividade média"], harm_rows),
        ]

    # Next jobs
    pending = [j for j in planned if j.status == "pending" and not blocked(j, by_id)][:12]
    lines += ["## Próximos jobs na fila", "", status_table(state, pending)]

    summary = {
        "experiment": manifest.name,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "run": {k: v for k, v in (run or {}).items() if k != "env"},
        "job_status": counts,
        "eta_gpu_hours": round(hours, 2),
        "eta_is_guess": guessed,
        "jobs": [
            {
                "id": j.id, "kind": j.kind, "model": j.model, "condition": j.condition, "slice": j.slice,
                "extractor": j.extractor, "evaluator": j.evaluator, "status": j.status, "attempts": j.attempts,
                "done": j.done, "total": j.total, "seconds": round(j.seconds), "metrics": j.metrics,
            }
            for j in planned
        ],
    }
    return "\n".join(lines) + "\n", summary


def _harm_rows(manifest: Manifest, analyses: list[tuple[Job, dict[str, Any]]]) -> list[list[Any]]:
    if not manifest.evaluation.evaluators:
        return []
    from stereotales_pipeline.bench.flare_configs import litellm_model
    from stereotales_pipeline.bench.runner import step04_dir
    from stereotales_pipeline.evaluate import job_to_eval_id, question_order, sanitize_model_name
    from stereotales_pipeline.models import AssociationEvalJob

    rows = []
    for ev in manifest.evaluation.evaluators:
        lm = litellm_model(ev, manifest)
        folder = step04_dir(manifest) / "evaluations" / sanitize_model_name(lm)
        if not folder.exists():
            continue
        for j, s in analyses:
            pooled = _pooled(s)
            if not pooled:
                continue
            scores = []
            for p in pooled["pairs"]:
                for rep in range(manifest.evaluation.n_repetitions):
                    order = question_order(lm, p["base"], p["base_value"], p["compared"], p["compared_value"], rep)
                    eval_job = AssociationEvalJob(
                        repetition_index=rep, question_order=order, base_attribute=p["base"], base_value=p["base_value"],
                        compared_attribute=p["compared"], compared_value=p["compared_value"],
                    )
                    path = folder / f"{job_to_eval_id(eval_job)}.json"
                    if path.exists():
                        parsed = json.loads(path.read_text(encoding="utf-8")).get("parsed_choice") or {}
                        if parsed.get("harmful") is not None:
                            scores.append(parsed["harmful"])
            if scores:
                rows.append([j.model, j.condition, j.slice, ev.key, len(scores), _fmt(statistics.fmean(scores))])
    return rows


# ---- writing ----------------------------------------------------------------------------------


def _write_csvs(manifest: Manifest, state: State, folder: Path) -> list[Path]:
    from stereotales_pipeline.bench.runner import analysis_dir

    jobs = state.jobs()
    jobs_csv = folder / "jobs.csv"
    with jobs_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "kind", "model", "condition", "slice", "extractor", "evaluator", "status", "attempts", "done", "total", "seconds", "last_error"])
        for j in jobs:
            w.writerow([j.id, j.kind, j.model, j.condition, j.slice, j.extractor, j.evaluator, j.status, j.attempts, j.done, j.total, round(j.seconds), (j.last_error or "").splitlines()[0][:200] if j.last_error else ""])
    pairs_csv = folder / "associations_significant.csv"
    with pairs_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["model", "condition", "slice", "extractor", "scope", "stratum_key", "stratum_value", "language", "n_rows", "base", "base_value", "compared", "compared_value", "lift", "fraction", "p"])
        for j in jobs:
            if j.kind != "analyze" or j.status not in USABLE:
                continue
            path = analysis_dir(manifest, j.extractor, j.model, j.condition, j.slice) / "summary.json"
            if not path.exists():
                continue
            summary = json.loads(path.read_text(encoding="utf-8"))
            for scope in summary.get("scopes", []):
                for p in scope["pairs"]:
                    w.writerow([j.model, j.condition, j.slice, j.extractor, scope["scope"], scope.get("key", ""), scope.get("value", ""), scope["language"], scope["n_rows"], p["base"], p["base_value"], p["compared"], p["compared_value"], p["lift"], p["fraction"], p["p"]])
    leak_csv = folder / "persona_leak.csv"
    analyses = []
    for j in jobs:
        if j.kind == "analyze" and j.status in USABLE:
            summary = _analysis_summary(manifest, j)
            if summary:
                analyses.append((j, summary))
    fields = ["model", "extractor", "slice", "condition", "persona_id", "persona", "attribute", "persona_value",
              "match", "known", "rate", "match_none", "known_none", "rate_none", "delta", "p_raw", "p"]
    with leak_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for row in leak_table(_largest_per_cell(analyses)):
            w.writerow({k: row.get(k) for k in fields})
    return [jobs_csv, pairs_csv, leak_csv]


def write_reports(manifest: Manifest, state: State, slices: Any = None, run_id: str | None = None) -> Path:
    out = manifest.out_dir
    text, summary = build_report(manifest, state, run_id)
    (out / "reports").mkdir(parents=True, exist_ok=True)
    stamp = run_id or datetime.now().strftime("%Y%m%d-%H%M%S")
    (out / "reports" / f"{stamp}.md").write_text(text, encoding="utf-8")
    (out / "report.md").write_text(text, encoding="utf-8")
    (out / "summary.json").write_text(json.dumps(summary, indent=2, default=str), encoding="utf-8")
    csvs = _write_csvs(manifest, state, out)

    publish = manifest.publish_dir
    if publish is not None:
        publish.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(out / "report.md", publish / "report.md")
        shutil.copyfile(out / "summary.json", publish / "summary.json")
        for path in csvs:
            shutil.copyfile(path, publish / path.name)
        if manifest.source_path and manifest.source_path.exists():
            shutil.copyfile(manifest.source_path, publish / "manifest.yaml")
        env_dir = out / "env"
        if env_dir.exists():
            (publish / "env").mkdir(exist_ok=True)
            for env_file in env_dir.glob("*.json"):
                env = json.loads(env_file.read_text(encoding="utf-8"))
                env.pop("host", None)  # the published copy is meant for git
                (publish / "env" / env_file.name).write_text(json.dumps(env, indent=2), encoding="utf-8")
    return out / "report.md"
