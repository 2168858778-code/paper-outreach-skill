# outreach.json — fields, rules and exports

## `meta{}`

| field | type | req | meaning |
|-|-|-|-|
| `source_title` | string | | the origin |
| `genre` | string | ✔ | `paper` · `report` · `policy_brief` · `press_release` · `outreach` · `blog` |
| `length_target` | int | | the intended length in characters |
| `audience.role` | string | ✔ | who reads it |
| `audience.background` | string | ✔ | what they do not know |
| `audience.purpose` | string | ✔ | what they will do with it |

## `terms[]` — the glossary

| field | type | req | meaning |
|-|-|-|-|
| `term` | string | ✔ | the abbreviation or specialist term |
| `expansion` | string | for an all-caps term | the full form; it must appear in the target text where the term first appears |
| `plain` | string | ✔ | the plain-language gloss |

An all-caps term (`TRL`, `DOI`) without an `expansion` is reported even if it is never used.
A term whose first use in the target does not write out its expansion is reported at that
segment.

## `segments[]` — the aligned pairs

| field | type | req | meaning |
|-|-|-|-|
| `id` | string | ✔ | `seg1`, … in order |
| `source` | string | ✔ | the source passage |
| `target` | string | ✔ | the rewritten passage |
| `compressed` | bool | | true when evidence was deliberately dropped |

## `claims[]` — the strength bookkeeping

| field | type | req | meaning |
|-|-|-|-|
| `id` | string | ✔ | `c1`, … |
| `text` | string | ✔ | the claim |
| `source_strength` | string | ✔ | `asserts` · `states` · `suggests` · `may` · `speculates` |
| `target_strength` | string | ✔ | the strength in the rewrite |
| `note` | string | when the strength changes | why |

## `changes[]` — the audit trail

| field | type | req | meaning |
|-|-|-|-|
| `id` | string | ✔ | `ch1`, … |
| `segment` | string | ✔ | the segment changed |
| `kind` | string | ✔ | `delete` · `compress` · `rewrite` · `merge` · `expand` · `reorder` |
| `reason` | string | ✔ (≥10 chars) | why |

## The hedge scale

Strongest to weakest:

1. `asserts` — proves, demonstrates, establishes, confirms
2. `states` — finds, reports, observes
3. `suggests` — suggests, indicates, points to, consistent with
4. `may` — may, might, could, possibly, appears
5. `speculates` — speculate, hypothesise

A rewrite may stay level or weaken. It may not move up. And a source segment with **no**
hedge may not be rewritten with `asserts` or `states` — that is a claim invented by the
simplification.

## What is preserved

Per segment, and in this order of severity:

* **numbers** — the multiset must survive;
* **citation markers** — `[1]`, `(Li et al., 2020)`;
* **figure and table references** — `Figure 1`, `表 1`.

Dropping any of them is `evidence_lost` unless the segment is `compressed` **and** the change
log has a `delete`, `compress` or `merge` entry for it with a reason.

## Lengths by genre

A source of 1500 characters or more is judged on the total: `paper` 0.7–1.4×, `report`
0.5–1.2×, `policy_brief` 0.08–0.7×, `press_release` 0.05–0.4×, `outreach` 0.05–0.5×. Shorter
sources are rewrites, not compressions, so the total is not judged — but a single segment of a
`policy_brief` over 500 characters (400 for a `press_release`) is still reported.

## Checks and verdicts

| verdict | triggered by |
|-|-|-|
| `unreadable` | an unknown genre; missing audience role/background/purpose; an all-caps term without an expansion; a term without a gloss; an abbreviation whose expansion is not written out at first use; a sentence over the genre limit; a segment over the genre cap; a total length outside the band for a long source |
| `evidence_lost` | a dropped number, citation or figure reference without a justified compression |
| `overclaimed` | a claim or a segment stronger than its source; a change of strength without a note |
| `trace_missing` | non-sequential ids; a segment without source or target; no change log at all; a change whose kind is unknown, whose segment does not exist, or whose reason is under ten characters |
| `pass` | none of the above |

## Exports

| file | content |
|-|-|
| `TARGET.md` | the rewritten text, with the genre and audience in a header line |
| `BILINGUAL.md` | source and target side by side, segment by segment, with the compression flag |
| `TERMS.md` | term, expansion, gloss and the segments using it |
| `CHANGES.md` | every change with its kind and reason |
| `trace.tsv` | per segment: numbers, citations, figure refs and hedge level on both sides |
| `QA.md` / `outreach-qa.json` | verdict, counts, the fix list |
