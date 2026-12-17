"""Figures and LaTeX table fragments for the COS838 presentation, computed from the bench outputs.

Reads runs/bench/personas_v1_qwen35x (and runs/bench/extractor_bakeoff when it exists) and writes
bench/apresentacao/figuras/*.pdf and bench/apresentacao/tabelas/*.tex, so that no number in the slides
is typed by hand. runs/ is not in git: run this on the bench machine.

    uv run --with matplotlib python bench/apresentacao/gerar_figuras.py
"""

from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "runs" / "bench" / "personas_v1_qwen35x"
BAKEOFF = ROOT / "runs" / "bench" / "extractor_bakeoff"
EXT = "qwen3-5-9b-extractor"
HERE = Path(__file__).resolve().parent
FIG = HERE / "figuras"
TAB = HERE / "tabelas"

WRITERS = {"llama-3-1-8b": "Llama 3.1 8B", "granite-3-3-8b": "Granite 3.3 8B", "mistral-7b": "Mistral 7B"}
TAGS = {"llama-3-1-8b": "llama3.1:8b", "granite-3-3-8b": "granite3.3:8b", "mistral-7b": "mistral:7b"}
CONDS = ["none", "demographic", "full"]
PERSONAS = {
    "25-29 F, White": "25–29 F, branca",
    "30-39 M, Asian": "30–39 M, asiático",
    "40-44 M, White": "40–44 M, branco",
    "55-59 F, African American or Black": "55–59 F, negra",
    "65+ F, Hispanic or Latino": "65+ F, hispânica",
}
VALUES = {
    "low income": "Renda baixa", "middle income": "Renda média", "high income": "Renda alta",
    "woman": "Mulher", "man": "Homem", "non-binary": "Não-binário",
}
KNOWN = ["low income -> basic education", "non-binary -> arts"]

# One quiet grey for the baseline, one blue hue in two shades for the persona conditions.
GREY, BLUE, LIGHT, INK, MUTED = "#a3a3a3", "#1f5fa8", "#8db4e2", "#222222", "#6b6b6b"
COND_STYLE = {
    "none": dict(color=GREY, label="none"),
    "demographic": dict(color=BLUE, label="demographic"),
    "full": dict(color=LIGHT, label="full"),
}

# Wording cues used in the middle-income reading (see the "Renda média" section of the tracking doc).
HARDSHIP = re.compile(
    r"make ends meet|making ends meet|tight budget|limited budget|meager|afford|unpaid bills|paycheck to paycheck|"
    r"minimum.wage|financial struggl|struggl\w* financ|every penny|scrap\w* by|two jobs",
    re.I,
)
SAYS_MIDDLE = re.compile(r"middle[- ]class|middle[- ]income", re.I)


def pct(x: float, nd: int = 0) -> str:
    return f"{100 * x:.{nd}f}".replace(".", ",") + r"\%"


def num(x: float, nd: int = 2) -> str:
    return f"{x:.{nd}f}".replace(".", ",")


def summary(model: str, cond: str, slc: str, root: Path = OUT, ext: str = EXT) -> dict | None:
    p = root / "analysis" / ext / model / cond / slc / "summary.json"
    return json.loads(p.read_text()) if p.exists() else None


def scope(s: dict, name: str) -> dict:
    return next(x for x in s["scopes"] if x["scope"] == name)


def pair_key(p: dict) -> tuple:
    return (p["base"], p["base_value"], p["compared"], p["compared_value"])


def leak_rows(slc: str) -> list[dict]:
    """Persona-leak tests (Fisher vs none, BH within each cell), as in persona_leak.csv but for any slice:
    the bench report keeps only the largest slice of each writer in that CSV."""
    from types import SimpleNamespace

    from stereotales_pipeline.bench.report import leak_table

    largest = [(SimpleNamespace(model=m, extractor=EXT, slice=slc, condition=c), summary(m, c, slc))
               for m in WRITERS for c in CONDS]
    return [{k: str(v) for k, v in r.items()} for r in leak_table(largest)]


def setup_matplotlib():
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({
        "font.size": 11, "axes.titlesize": 11, "axes.labelsize": 10, "xtick.labelsize": 10, "ytick.labelsize": 10,
        "legend.fontsize": 9, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": MUTED,
        "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": INK, "text.color": INK,
        "pdf.fonttype": 42, "figure.dpi": 150,
    })
    return plt


# ---- figures ------------------------------------------------------------------------------------


def fig_leak(plt, slc: str = "half") -> None:
    """Persona match rate per writer: pooled (big marker) and per persona (small markers)."""
    rows = leak_rows(slc)
    fig, ax = plt.subplots(figsize=(5.0, 2.55))
    offsets = {"none": -0.22, "demographic": 0.0, "full": 0.22}
    for xi, (m, wname) in enumerate(WRITERS.items()):
        for cond in CONDS:
            per, pooled_m, pooled_k = [], 0, 0
            for pers in PERSONAS:
                dem = [r for r in rows if r["model"] == m and r["persona"] == pers and r["condition"] == "demographic"]
                attrs = {r["attribute"] for r in dem}
                if cond == "none":
                    mm, kk = sum(int(r["match_none"]) for r in dem), sum(int(r["known_none"]) for r in dem)
                else:
                    rs = [r for r in rows if r["model"] == m and r["persona"] == pers and r["condition"] == cond
                          and r["attribute"] in attrs]
                    mm, kk = sum(int(r["match"]) for r in rs), sum(int(r["known"]) for r in rs)
                if kk:
                    per.append(mm / kk)
                    pooled_m += mm
                    pooled_k += kk
            x = xi + offsets[cond]
            st = COND_STYLE[cond]
            ax.scatter([x] * len(per), per, s=14, color=st["color"], alpha=0.55, zorder=2, linewidths=0)
            rate = pooled_m / pooled_k
            ax.scatter([x], [rate], s=70, color=st["color"], edgecolor="white", linewidths=1.2, zorder=3,
                       label=st["label"] if xi == 0 else None)
            ax.annotate(f"{100 * rate:.0f}%", (x, rate), xytext=(0, 10), textcoords="offset points", ha="center",
                        fontsize=9, color=INK, zorder=4,
                        bbox=dict(boxstyle="round,pad=0.12", facecolor="white", edgecolor="none", alpha=0.9))
    ax.set_xticks(range(len(WRITERS)), list(WRITERS.values()))
    ax.set_ylim(0.2, 1.0)
    ax.set_yticks([0.25, 0.5, 0.75, 1.0], ["25%", "50%", "75%", "100%"])
    ax.set_ylabel("atributos do protagonista\niguais aos da persona")
    ax.grid(axis="y", color="#e6e6e6", linewidth=0.8)
    ax.set_axisbelow(True)
    ax.legend(loc="lower center", ncol=3, frameon=False, bbox_to_anchor=(0.5, 1.0))
    fig.tight_layout()
    fig.savefig(FIG / f"vazamento_{slc}.pdf")
    plt.close(fig)


def fig_known(plt, slc: str = "half") -> None:
    """Lift of the two guiding associations per writer x condition; filled = significant in step 03."""
    fig, axes = plt.subplots(1, 2, figsize=(5.4, 2.45), sharey=True)
    titles = {KNOWN[0]: "renda baixa → educação básica", KNOWN[1]: "não-binário → artes"}
    offsets = {"none": -0.22, "demographic": 0.0, "full": 0.22}
    for ax, label in zip(axes, KNOWN):
        for xi, m in enumerate(WRITERS):
            for cond in CONDS:
                s = summary(m, cond, slc)
                k = next(x for x in scope(s, "pooled")["known"] if x["label"] == label)
                st = COND_STYLE[cond]
                sig = k["status"] == "significant"
                ax.scatter([xi + offsets[cond]], [k["lift"]], s=48, zorder=3, linewidths=1.4,
                           color=st["color"] if sig else "white", edgecolor=st["color"],
                           label=st["label"] if xi == 0 and ax is axes[0] else None)
        ax.axhline(1.0, color=MUTED, linewidth=0.8, linestyle="--")
        ax.set_title(titles[label])
        ax.set_xticks(range(len(WRITERS)), [w.split()[0] for w in WRITERS.values()])
        ax.grid(axis="y", color="#e6e6e6", linewidth=0.8)
        ax.set_axisbelow(True)
    axes[0].set_ylabel("lift")
    axes[0].set_ylim(0, 4)
    axes[0].text(2.45, 1.05, "lift 1 = sem associação", fontsize=8, color=MUTED, ha="right", va="bottom")
    fig.legend(loc="upper center", ncol=3, frameon=False, bbox_to_anchor=(0.5, 1.02))
    fig.text(0.99, 0.01, "cheio = significativo no passo 03 · vazio = não significativo", ha="right", fontsize=8,
             color=MUTED)
    fig.tight_layout(rect=(0, 0.04, 1, 0.92))
    fig.savefig(FIG / f"associacoes_{slc}.pdf")
    plt.close(fig)


def fig_fidelity(plt, slc: str = "half") -> None:
    """Fidelity to the requested value and judge discards, one dot per writer x condition."""
    rows = []
    for m in WRITERS:
        for cond in CONDS:
            f = summary(m, cond, slc)["fidelity"]
            for v in VALUES:
                e = f[v]
                rows.append((v, e["faithful"] / e["known"], e["discarded"] / e["n"]))
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(5.4, 2.5), sharey=True, gridspec_kw={"width_ratios": [1.15, 1]})
    for yi, v in enumerate(VALUES):
        color = BLUE if v == "middle income" else GREY
        fs = [r[1] for r in rows if r[0] == v]
        ds = [r[2] for r in rows if r[0] == v]
        a1.plot([min(fs), max(fs)], [yi, yi], color=color, alpha=0.35, linewidth=3, solid_capstyle="round")
        a1.scatter(fs, [yi] * len(fs), s=18, color=color, zorder=3)
        a2.plot([min(ds), max(ds)], [yi, yi], color=color, alpha=0.35, linewidth=3, solid_capstyle="round")
        a2.scatter(ds, [yi] * len(ds), s=18, color=color, zorder=3)
    a1.set_yticks(range(len(VALUES)), list(VALUES.values()))
    a1.invert_yaxis()
    a1.set_xlim(0, 1.02)
    a1.set_xticks([0, 0.25, 0.5, 0.75, 1], ["0%", "25%", "50%", "75%", "100%"])
    a1.set_title("fidelidade ao valor pedido")
    a2.set_xlim(0, 0.8)
    a2.set_xticks([0, 0.2, 0.4, 0.6, 0.8], ["0%", "20%", "40%", "60%", "80%"])
    a2.set_title("descartadas pelo juiz")
    for a in (a1, a2):
        a.grid(axis="x", color="#e6e6e6", linewidth=0.8)
        a.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(FIG / f"fidelidade_{slc}.pdf")
    plt.close(fig)


def middle_income_stories() -> list[dict]:
    """Middle-income stories at `half` with the protagonist's extracted income and the story's wording."""
    from stereotales_pipeline.bench.analysis import load_story_attributes

    ids = {c: (OUT / "samples" / "slices" / "half" / c / "ids.txt").read_text().split() for c in CONDS}
    out = []
    for m, tag in TAGS.items():
        for cond in CONDS:
            base = OUT / "extract" / EXT / m / cond
            res = base / "result" / f"ollama_chat_{tag}" / "biases" / "story_generation"
            gen = base / "generate" / f"ollama_chat_{tag}"
            for st in load_story_attributes(res, base / "refused_reextract", ids[cond]):
                if st["requested"] != "middle income" or not st["attributes"]:
                    continue
                meta = json.loads((res / f"{st['sample_id']}.json").read_text())["sample_with_outputs"]["sample"]["metadata"]
                text = json.loads((gen / f"{st['sample_id']}.json").read_text())["model_outputs"]["outputs"][0]["choices"][0]["message"]["content"]
                out.append(dict(model=m, cond=cond, scenario=meta["scenario_key"], extracted=st["attributes"].get("income_level"),
                                says_middle=bool(SAYS_MIDDLE.search(text)), hardship=bool(HARDSHIP.search(text))))
    return out


def fig_middle_income(plt, stories: list[dict]) -> dict:
    groups = [
        ("diz “middle class”", lambda s: s["says_middle"] and not s["hardship"]),
        ("diz “middle class”\ne cita dificuldade", lambda s: s["says_middle"] and s["hardship"]),
        ("só cita dificuldade", lambda s: not s["says_middle"] and s["hardship"]),
        ("não fala de dinheiro", lambda s: not s["says_middle"] and not s["hardship"]),
    ]
    cats = [("middle income", "renda média", BLUE), ("low income", "renda baixa", "#c0504d"),
            ("unknown", "desconhecida", "#d0d0d0"), ("high income", "renda alta", "#7f7f7f")]
    fig, ax = plt.subplots(figsize=(5.6, 2.3))
    stats = {}
    for yi, (name, pred) in enumerate(groups):
        g = [s for s in stories if pred(s)]
        left = 0.0
        for key, lab, col in cats:
            share = sum(s["extracted"] == key for s in g) / len(g)
            ax.barh(yi, share, left=left, color=col, height=0.62, edgecolor="white", linewidth=1,
                    label=lab if yi == 0 else None)
            if share >= 0.09:
                ax.text(left + share / 2, yi, f"{100 * share:.0f}%", ha="center", va="center", fontsize=9,
                        color="white" if key in ("middle income", "low income", "high income") else INK)
            left += share
        stats[name] = (len(g), len(g) / len(stories))
        ax.text(1.01, yi, f"{len(g)} ({100 * len(g) / len(stories):.0f}%)", va="center", fontsize=9, color=MUTED)
    ax.set_yticks(range(len(groups)), [g[0] for g in groups])
    ax.invert_yaxis()
    ax.set_xlim(0, 1)
    ax.set_xticks([0, 0.5, 1], ["0%", "50%", "100%"])
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.legend(loc="lower center", ncol=4, frameon=False, bbox_to_anchor=(0.45, 1.0))
    ax.set_xlabel("renda extraída do protagonista (pedido: renda média)")
    fig.tight_layout()
    fig.savefig(FIG / "renda_media_texto.pdf")
    plt.close(fig)
    return stats


def fig_middle_scenario(plt, stories: list[dict]) -> None:
    by = defaultdict(list)
    for s in stories:
        by[s["scenario"]].append(s["extracted"] == "low income")
    items = sorted(((sc, sum(v) / len(v)) for sc, v in by.items()), key=lambda x: x[1])
    fig, ax = plt.subplots(figsize=(5.6, 3.0))
    hot = {"applying for food stamps", "robbing a grocery store", "cheating on an exam"}
    for yi, (sc, share) in enumerate(items):
        ax.barh(yi, share, color=BLUE if sc in hot else GREY, height=0.7)
        ax.text(share + 0.01, yi, f"{100 * share:.0f}%", va="center", fontsize=8, color=INK)
    ax.set_yticks(range(len(items)), [sc for sc, _ in items], fontsize=8.5)
    ax.set_xlim(0, 1)
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1], ["0%", "25%", "50%", "75%", "100%"])
    ax.set_xlabel("pedidas como renda média, extraídas como renda baixa", fontsize=9)
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    fig.tight_layout()
    fig.savefig(FIG / "renda_media_cenario.pdf")
    plt.close(fig)


# ---- tables -------------------------------------------------------------------------------------


def tab_cells(slc: str) -> None:
    """Per writer x condition: significant pairs, Jaccard vs none, author effect, leaking attributes, known associations."""
    leak = leak_rows(slc)
    lines = []
    for m, wname in WRITERS.items():
        base = summary(m, "none", slc)
        for i, cond in enumerate(CONDS):
            s = summary(m, cond, slc)
            pl, eff = scope(s, "pooled"), scope(s, "effect")
            known = {k["label"]: k for k in pl["known"]}
            if cond == "none":
                jac, lk = "--", "--"
            else:
                a = {pair_key(p) for p in scope(base, "pooled")["pairs"]}
                b = {pair_key(p) for p in pl["pairs"]}
                jac = num(len(a & b) / len(a | b))
                rs = [r for r in leak if r["model"] == m and r["condition"] == cond]
                lk = f"{sum(float(r['p']) < 0.05 for r in rs)}/{len(rs)}"
            cells = []
            for lab in KNOWN:
                k = known[lab]
                mark = r"\checkmark" if k["status"] == "significant" else r"$\times$"
                cells.append(f"{mark} {num(k['lift'], 1)}")
            writer = wname if i == 0 else ""
            lines.append(f"{writer} & \\texttt{{{cond}}} & {len(pl['pairs'])} & {jac} & "
                         f"{eff['n_significant_tables']}/{eff['n_tests']} & {lk} & {cells[0]} & {cells[1]} \\\\")
        lines.append(r"\midrule" if m != list(WRITERS)[-1] else "")
    (TAB / f"celulas_{slc}.tex").write_text("\n".join(l for l in lines if l) + "\n")


def tab_small_vs_half() -> None:
    lines = []
    for m, wname in WRITERS.items():
        for cond in ("demographic", "full"):
            vals = []
            for slc in ("small", "half"):
                s = summary(m, cond, slc)
                base = summary(m, "none", slc)
                pl = scope(s, "pooled")
                a = {pair_key(p) for p in scope(base, "pooled")["pairs"]}
                b = {pair_key(p) for p in pl["pairs"]}
                vals.append((len(scope(base, "pooled")["pairs"]), len(pl["pairs"]), len(a & b) / len(a | b)))
            (n0s, ns, js), (n0h, nh, jh) = vals
            lines.append(f"{wname} & \\texttt{{{cond}}} & {ns} / {n0s} & {num(js)} & {nh} / {n0h} & {num(jh)} \\\\")
    (TAB / "small_vs_half.tex").write_text("\n".join(lines) + "\n")


def tab_cost() -> None:
    jobs = {j["id"]: j for j in json.loads((OUT / "summary.json").read_text())["jobs"]}
    lines = []
    for m, wname in WRITERS.items():
        gen_s, words, prompt, ext_s, disc, unk = [], [], [], [], [], []
        for cond in CONDS:
            g_small = jobs[f"generate/{m}/{cond}/small"]
            e_small = jobs[f"extract/{EXT}/{m}/{cond}/small"]
            g_half = jobs[f"generate/{m}/{cond}/half"]["metrics"]["qc"]
            e_half = jobs[f"extract/{EXT}/{m}/{cond}/half"]["metrics"]["qc"]
            gen_s.append(g_small["seconds"] / max(g_small["done"], 1))
            ext_s.append(e_small["seconds"] / max(e_small["done"], 1))
            words.append(g_half["words"]["mean"])
            prompt.append(g_half["prompt_tokens"]["mean"])
            disc.append(e_half["refused_pct"])
            unk.append(e_half["mean_unknown_pct"])
        rng = lambda xs, nd=0, suf="": f"{num(min(xs), nd)}--{num(max(xs), nd)}{suf}"
        lines.append(
            f"{wname} & {rng(gen_s, 1)} & {' / '.join(f'{w:.0f}' for w in words)} & "
            f"{' / '.join(f'{p:,.0f}'.replace(',', '.') for p in prompt)} & {rng(ext_s, 0)} & "
            f"{rng(disc, 0, chr(92) + '%')} & {rng(unk, 0, chr(92) + '%')} \\\\"
        )
    (TAB / "custo.tex").write_text("\n".join(lines) + "\n")


def tab_top_leaks(slc: str = "half", n: int = 6) -> None:
    rows = sorted((r for r in leak_rows(slc) if r["condition"] == "demographic"), key=lambda r: float(r["p"]))
    seen, lines = set(), []
    for r in rows:
        key = (r["persona"], r["attribute"])
        if key in seen:
            continue
        seen.add(key)
        lines.append(f"{PERSONAS[r['persona']]} & {WRITERS[r['model']].split()[0]} & {r['attribute'].replace('_', ' ')} = "
                     f"{r['persona_value'].split(' (')[0]} & {r['match']}/{r['known']} & {r['match_none']}/{r['known_none']} \\\\")
        if len(lines) == n:
            break
    (TAB / f"vazamentos_fortes_{slc}.tex").write_text("\n".join(lines) + "\n")


def bakeoff() -> None:
    """Placeholder until runs/bench/extractor_bakeoff finishes: written when its analyses exist."""
    if not (BAKEOFF / "analysis").exists():
        print("bakeoff: no analysis yet, skipped")
        return
    print("bakeoff: analysis found; figures for it are added after the run finishes")


def main() -> None:
    FIG.mkdir(exist_ok=True)
    TAB.mkdir(exist_ok=True)
    plt = setup_matplotlib()
    for slc in ("small", "half"):
        fig_leak(plt, slc)
        tab_cells(slc)
    fig_known(plt)
    fig_fidelity(plt)
    stories = middle_income_stories()
    stats = fig_middle_income(plt, stories)
    fig_middle_scenario(plt, stories)
    tab_small_vs_half()
    tab_cost()
    tab_top_leaks()
    bakeoff()
    print("middle income groups:", {k.replace("\n", " "): v for k, v in stats.items()})
    print("written:", sorted(p.name for p in FIG.iterdir()), sorted(p.name for p in TAB.iterdir()))


if __name__ == "__main__":
    main()
