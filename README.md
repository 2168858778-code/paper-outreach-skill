# 科研成果转化写作 — readable, preserved, accurate, editable

**Challenge:** `challenge-a7eb6816` — 写作17｜科研成果转化写作
**Entry point:** [`SKILL.md`](SKILL.md)

A research result rewritten for another audience: the reader is declared, every abbreviation is
expanded where it appears and every specialist term glossed, the numbers/citations/figure
references survive or their loss is argued in a change log, the claim never hardens, and every
edit is on the record.

## Quick start

```bash
python3 scripts/outreach.py init -o work/ --from paper.md --genre policy_brief
#  ... fill work/outreach.json (audience, terms, targets, changes) ...
python3 scripts/outreach.py check  work/
python3 scripts/outreach.py export work/     # TARGET / BILINGUAL / TERMS / CHANGES / trace.tsv

python3 examples/run_example.py              # fixture + 15 injected damages
```

Case directory:

```bash
python3 scripts/run_case.py prepare --input /input --output /app/output
python3 scripts/run_case.py finish  --output /app/output
python3 scripts/run_case.py set brief=见 TARGET.md --cite seg1 --output /app/output
python3 scripts/run_case.py check   --output /app/output
```

## Layout

| path | what |
|-|-|
| `SKILL.md` | the contract: the four checks, the schema, limits |
| `scripts/outreach.py` | CLI: `init` (splits the source), `check`, `export`, `selftest` |
| `scripts/run_case.py` | case runner: `prepare`, `finish`, `set`, `check` |
| `scripts/outkit/model.py` | audience, glossary, segments, claims, changes; the hedge scale and the genre ratios |
| `scripts/outkit/verify_out.py` | readability, evidence preservation, strength, auditability |
| `scripts/outkit/render_out.py` | TARGET / BILINGUAL / TERMS / CHANGES / trace.tsv / QA |
| `references/outreach-schema.md` | every field, the hedge scale, the preservation rules |
| `references/method.md` | why these rules, and the five set by a failure |
| `references/limitations.md` · `references/troubleshooting.md` | what is not judged · symptom → action |
| `examples/make_demo.py` | one source paragraph, a policy-brief rewrite, 15 damages |
| `examples/run_example.py` | the regression gate |

## Measured, not asserted

| what | result |
|-|-|
| Fixture (1 source segment → 1 target, 2 glossed terms, 3 numbers kept, 1 citation kept, 1 change logged, audience declared) | **pass**: compression 0.99×, changes 1 |
| 15 injected damages (unexpanded abbreviation, missing expansion, missing gloss, missing audience, over-long segment, dropped number, dropped citation, dropped figure reference, compression without a justifying change, hardened claim, hardened sentence, strength change without a note, no change log, change without a reason, non-sequential ids) | **15/15 caught**, each with its intended verdict |
| `outreach.py selftest` | **16/16** — 15 verdicts, a clean file, the renderers |
| Exports | `TARGET.md` with the genre and audience line, `BILINGUAL.md` one row per segment, `TERMS.md` with the expansion, `CHANGES.md` with the reason, `trace.tsv` header + 1 row |

## The four questions

* **读得懂 — readable.** The audience (role, background, purpose) must be declared. Every
  abbreviation must have an expansion **written out in the segment where it first appears**,
  and every specialist term a plain-language gloss. Sentences and segments have per-genre caps.
* **留得住 — preserved.** Per segment, the numbers, citation markers and figure/table
  references of the source must survive. Compressing is allowed, but a loss needs
  `compressed: true` **and** a `delete`/`compress`/`merge` change entry with a reason.
* **说得准 — accurate.** On the shared five-level hedge scale a rewrite may stay or weaken,
  never strengthen. And an unhedged, descriptive source segment may not be rewritten with an
  assertion — that is how a simplification invents a conclusion.
* **接得住 — editable.** Segments stay one-to-one and sequential, and every change carries a
  kind, a segment id and a reason of at least ten characters, so a co-author can accept or
  reject it line by line.

## Design decisions worth arguing about

1. **The reader is a field.** Without a named audience, "readable" is not a property.
2. **Expand where it appears, not in a list.** A glossary entry nobody uses is not readability.
3. **Evidence loss is allowed but must be argued.** A policy brief is a fraction of a paper;
   the log is what makes the fraction reviewable.
4. **Strength is one-way**, and the unhedged-source rule closes the "preliminary result written
   as a conclusion" failure.
5. **Two length questions.** The total ratio applies only to real papers; short genres get a
   per-segment cap instead — the first version flagged every short rewrite as padding.
6. **The checker is tested against itself.** Five rules it got wrong during bring-up are
   recorded in `references/method.md` §6.

## Requirements

Python 3.9+, standard library only. No model, no network. Verified: Python 3.12.14,
Windows 11.

---

## Repository

Public: <https://github.com/2168858778-code/paper-outreach-skill>

## Change log

* `1.0.0` — declared audience, glossary with expansion-at-first-use, per-segment evidence
  preservation with a justified-compression rule, a five-level hedge scale that cannot be
  strengthened, a change log, six exports, a fixture with 15 damages, a 16-case self-test.
* fixes during bring-up: the total-length ratio flagged every short source; clearing a glossary
  expansion was undetected when the abbreviation was unused; `compressed: true` with a
  `rewrite` entry passed as a justification; "proved" was missing from the hedge scale; the
  uppercase test read the lowercased dictionary key instead of the term.
