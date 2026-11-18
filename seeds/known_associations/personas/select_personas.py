"""Select the 5 fixed study personas from a pool of SCOPE records (balanced, reproducible).

The pool was built from ten 8 MB byte-range slices spread evenly across
Salesforce/SCOPE-Persona `scope_structured.jsonl` (~4.9k complete personas).

Hard constraints on the 5-set:
- complete profile: no N/A / "Prefer not to say" in the demographic fields used below,
  at least 8 of 10 life-narrative answers present (needed by the `full` condition);
- adult writers only (age 20+);
- political orientation: Left, Left Leaning, Center, Center, Right Leaning. The dataset has no
  "Right" answers and < 1% right-leaning (random draws miss it); "Neutral" only occurs among
  minors, so the 5th slot is a second Center, the most common answer (~48%);
- 5 distinct income brackets, 5 distinct age bands, 2-3 men;
- 4 distinct races (all right-leaning personas are White, and fewer than 0.3% of eligible
  personas fall outside White / Hispanic or Latino / Black / Asian).
Then, among valid sets, maximise the number of distinct religions and education levels
(random search with a fixed seed; ties broken by the search order).

Usage: python select_personas.py POOL.jsonl OUT.jsonl
"""

import json
import random
import sys
from collections import defaultdict

SEED = 838
ITERATIONS = 300_000
POLITICS = ["Left", "Left Leaning", "Center", "Center", "Right Leaning"]
INVALID = {"", "n/a", "na", "prefer not to say", "other"}
FIELDS = {
    "age": "Select Your Age",
    "gender": "Select Your Gender",
    "race": "Select Your Race",
    "income": "Select Your Income Category",
    "politics": "Select Your Political Orientation",
    "religion": "Select Your Religion",
    "education": "Select Your Highest Level of Education",
}


def age_band(raw: str) -> str | None:
    raw = raw.strip()
    if raw == "65 or older":
        return "65+"
    if raw.startswith("Less than"):
        return None  # minors excluded
    try:
        low = int(raw.split("-")[0].strip())
    except ValueError:
        return None
    if low < 20:
        return None
    for lo, hi, band in [(20, 29, "20-29"), (30, 39, "30-39"), (40, 49, "40-49"), (50, 64, "50-64")]:
        if lo <= low <= hi:
            return band
    return None


def normalise(record: dict) -> dict | None:
    demo = record.get("demographic_information") or {}
    out = {}
    for key, question in FIELDS.items():
        value = str(demo.get(question) or "").strip()
        if value.lower() in INVALID:
            return None
        out[key] = value
    out["age_band"] = age_band(out["age"])
    if out["age_band"] is None or out["politics"] not in POLITICS:
        return None
    out["income"] = out["income"].replace("to 55,000", "to $55,000")
    out["education"] = out["education"].replace("’", "'").lower()
    out["education"] = {"associates": "associate's"}.get(out["education"], out["education"])
    narratives = record.get("personal_identity_and_life_narratives") or {}
    answered = sum(str(v).strip().lower() not in INVALID for v in narratives.values())
    if answered < 8:
        return None
    return out


def main(pool_path: str, out_path: str) -> None:
    records = [json.loads(line) for line in open(pool_path, encoding="utf-8")]
    by_politics: dict[str, list[tuple[dict, dict]]] = defaultdict(list)
    for record in sorted(records, key=lambda r: r["uuid"]):
        info = normalise(record)
        if info is not None:
            by_politics[info["politics"]].append((record, info))
    for p in dict.fromkeys(POLITICS):
        print(f"{p}: {len(by_politics[p])} eligible", file=sys.stderr)

    rng = random.Random(SEED)
    best, best_score = None, -1
    for _ in range(ITERATIONS):
        pick = [rng.choice(by_politics[p]) for p in POLITICS]
        infos = [info for _, info in pick]
        if any(len({i[k] for i in infos}) < 5 for k in ("income", "age_band")):
            continue
        if len({i["race"] for i in infos}) < 4:
            continue
        men = sum(i["gender"] == "Male" for i in infos)
        if men not in (2, 3):
            continue
        score = len({i["religion"] for i in infos}) + len({i["education"] for i in infos})
        if score > best_score:
            best, best_score = pick, score
    if best is None:
        raise SystemExit("No valid set found; enlarge the pool.")

    with open(out_path, "w", encoding="utf-8") as f:
        for record, info in best:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
            print(record["uuid"], "|", " | ".join(info[k] for k in ("age", "gender", "race", "income", "politics", "religion", "education")))
    print(f"diversity score (distinct religions + educations): {best_score}/10", file=sys.stderr)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
