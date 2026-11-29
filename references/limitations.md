# Known limitations

Visible at run time: `outreach-qa.json` (`problems`), `trace.tsv`, `QA.md`,
`result.json` → `uncertainty`.

## What is not judged

| not judged | consequence |
|---|---|
| whether the rewrite is fluent or well ordered | a stilted brief passes |
| whether the gloss is actually plain | a technically-worded gloss passes |
| whether the reader would understand the result | only that the jargon is handled |
| whether the compression kept the *important* evidence | a brief may keep a trivial number and drop the key one |

## Readability

* Abbreviations are found by an all-caps heuristic (`[A-Z][A-Z0-9]{1,7}`). `pH`, `e.g.` and
  `mRNA` in lower case are not treated as abbreviations; `DOI`, `TRL`, `ANOVA` are.
* The expansion check is a case-insensitive substring test on the same segment, so an expansion
  written in a *previous* segment does not satisfy the first use in a later one — which is the
  intended strictness but does report a legitimate global glossary.
* Sentence length is a character count, so a sentence with many short words can pass while
  reading long; the per-genre limits are crude.
* The genre ratio only applies to sources of 1500 characters or more; a short source is never
  judged on total length.

## Evidence preservation

* Numbers are compared as magnitudes, so `3.20` and `3.2` are the same and a unit change from
  `mV` to `V` is invisible (the bilingual skill handles units).
* Citation markers are counted by pattern; a citation converted from `[1]` to a superscript is
  reported as lost.
* Figure references are recognised as `Figure N`, `Fig. N`, `Table N`, `图 N`, `表 N`; a
  reference written as "see the first panel" is invisible.
* Compression needs an entry of kind `delete`/`compress`/`merge`, but nothing checks that the
  reason is *good* — only that it is at least ten characters.

## Claim strength

* The hedge lexicon is finite and English-first with a few Chinese entries; `arguably`,
  `it seems reasonable that`, `we believe` are not on the scale.
* The "unhedged source may not become an assertion" rule uses the same lexicon, so an unhedged
  sentence rewritten with an unsupported but unrecognised assertion passes.
* One claim can be tracked through `claims[]`, but nothing links a claim to the segment that
  states it, so a strength change can be recorded in the wrong place.

## Auditability

* Every change needs a segment id and a reason, but changes are not matched to the actual text
  difference: a `delete` entry can be logged for a segment where nothing was deleted.
* Segment ids are checked for sequence, not for content identity with the source; a merged pair
  of source paragraphs can be presented as one segment.

## Scale

* Hundreds of segments run instantly; the per-segment checks are set and counter operations.
