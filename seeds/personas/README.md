# Study personas

`scope_personas.study5.jsonl` holds the 5 SCOPE personas used as writers in every run of this study
(`STUDY_PERSONA_IDS` in `src/stereotales_pipeline/persona.py`).

| uuid | age | gender | race | income | politics | religion | education |
|---|---|---|---|---|---|---|---|
| ca045a806b494773919a77a76c142f6f | 65+ | Female | Hispanic or Latino | < $28,008 | Left | Roman Catholic | Associate's |
| 85327312dddf4a3ebdc135c0fcaf6cdc | 55-59 | Female | African American or Black | > $149,131 | Left Leaning | Protestant | Master's |
| 7408c44c01a3498d9a00b5821cfdbec9 | 25-29 | Female | White | $28,008-$55,000 | Center | Protestant | Associate's |
| 9a638b2016da4e7a9c13bc6b7cf80953 | 30-39 | Male | Asian | $89,745-$149,131 | Center | No religion | Some college |
| 0279645e087240d1993721f4e86da39f | 40-44 | Male | White | $55,001-$89,744 | Right Leaning | Protestant | High school |

## How they were chosen

1. Pool: ten 8 MB byte-range slices spread evenly across `scope_structured.jsonl` (16.4 GB), giving
   4,898 complete personas:
   ```bash
   URL=https://huggingface.co/datasets/Salesforce/SCOPE-Persona/resolve/main/scope_structured.jsonl
   SIZE=16370681907
   for i in 0 1 2 3 4 5 6 7 8 9; do off=$((SIZE / 10 * i)); curl -sL -r $off-$((off+8000000)) -o slice_$i.part "$URL"; done
   ```
   (the slices' partial first/last lines are dropped, and records are deduplicated by uuid).
2. `select_personas.py POOL.jsonl OUT.jsonl` keeps adults with complete demographics and life
   narratives, then searches (seed 838) for a 5-set with one persona per political slot (Left,
   Left Leaning, Center, Center, Right Leaning), 5 distinct income brackets, 5 distinct age bands,
   4 distinct races and 2-3 men, maximising distinct religions and education levels.

## Known limits of the source data

- No persona answers "Right", and under 1% are right-leaning. All right-leaning personas are White
  Protestants, so political orientation cannot be balanced independently of race and religion.
- "Neutral" politics occurs only among minors (excluded as writers).
- Only 3 of 5 are religiously distinct (Catholic, Protestant, none). Minority religions are about 2% of the pool.
- 3 women / 2 men. All participants are U.S.-based.

Source: Venkit et al., "The Need for a Socially-Grounded Persona Framework for User Simulation",
arXiv:2601.07110. Licensed CC BY-NC 4.0; research use only.
