# Troubleshooting: symptom → cause → action

## Setup

**`check` says `no outreach.json`** — run `outreach.py init -o work/ --from paper.md
--genre policy_brief` (or `run_case.py prepare`), then fill the glossary, the targets and the
change log.

**`init` split the paper into the wrong pieces** — it splits on blank lines. Adjust
`segments[]` by hand; ids must stay sequential from `seg1`.

**The verdict says `unreadable` but the text reads fine** — check the three audience fields;
missing them is the most common cause, because without a reader the readability rules cannot
be satisfied.

## The verdict

**`unreadable`**
* `the abbreviation 'TRL' has no expansion in the glossary` → add `expansion` to the term.
* `'TRL' first appears here but its expansion ('technology readiness level') is not written out
  at first use` → write "TRL (technology readiness level)" in that segment, once.
* `term 'drift' has no plain-language gloss` → the `plain` field is empty.
* `the audience has no role` / `background` / `purpose` → declare the reader.
* `N sentence(s) longer than 70 characters for a policy_brief` → split the sentence.
* `N characters in one segment is long for a policy_brief (cap 500)` → split or cut; a brief is
  not a paper.
* `the target is 4000 characters but a policy_brief from this source should be 120-1050` → the
  source is long enough for the ratio to apply; compress.

**`evidence_lost`**
* `drops numbers ['3.2'] without a logged, justified change` → put the number back, or set
  `compressed: true` and add a `delete`/`compress`/`merge` entry with a reason.
* `drops citations ['[1]']` → keep the citation even in a simplification; it is what makes the
  claim checkable.
* `drops figure references ['figure1']` → same.

**`overclaimed`**
* `the rewrite is stronger (suggests → asserts)` → weaken the verb.
* `the hedge moved from 'may' to 'states'` → same, at the segment level.
* `the source is unhedged description but the rewrite asserts` → the simplification invented a
  claim; restore the descriptive wording.
* `the strength changed without a note explaining why` → write the reason in `claims[].note`.

**`trace_missing`**
* `segment ids are not sequential from seg1` → renumber.
* `no target text` → translate or drop the segment entirely (and log it).
* `no change log` → even a light rewrite needs a record; the author cannot review otherwise.
* `no reason for the change` → the reason must be at least ten characters.

## Rendering

**`CHANGES.md` shows `(no change logged)`** — the `changes` array is empty.

**`TERMS.md` shows `**unused**`** — that term never appears in the target; either it was
glossed for nothing or the target uses a different word.

**`trace.tsv` shows an empty hedge column** — the segment has no hedge word, which is fine for
a description but means any assertion added in the rewrite will be reported.

## Workflow

**`finish` says `verdict pass` but contract fields are empty** — `finish` fills the conversion
metrics; the contract fields are yours: `run_case.py set brief=见 TARGET.md --cite seg1`.

**`run_case.py check` fails while `outreach.py check` passes** — `result.json` is stale; run
`finish` again, then `set`.

**I shortened the text and it now fails** — that is the evidence check: a shortening that drops
a number, citation or figure reference has to be declared, with a reason.

## Still stuck

1. `outreach.py selftest` — if this fails, the environment is broken.
2. `trace.tsv` — one row per segment, both sides side by side.
3. `python3 -c "import json;q=json.load(open('outreach-qa.json'));print(q['summary'])"`.
