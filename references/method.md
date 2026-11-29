# How it works, and why each rule is what it is

## 1. The audience is a field, because "readable" needs a reader

`audience.role`, `.background` and `.purpose` are required. Without them "读得懂" cannot be
judged at all, and with them the reviewer can check the simplification against a real person
rather than an imagined one.

## 2. An abbreviation must be expanded where it appears

Registering `TRL → technology readiness level` in a glossary is not enough: the reader meets
the abbreviation in the sentence. So the check is on the **target text**: the expansion string
must appear in the segment where the abbreviation first shows up. The glossary is the place
the expansion is *stored*; the sentence is where it must be *used*.

## 3. Evidence has to survive, and its loss has to be argued

Per segment, the multiset of numbers, of citation markers and of figure/table references on
the source side must be a subset of the target side. Compressing is allowed — a policy brief
is a fraction of a paper — but the drop must be declared: `compressed: true` plus a change
entry whose kind is `delete`, `compress` or `merge`, with a reason. A `rewrite` entry is not
enough, because rewriting is what happens to everything; the log has to name the removal.

## 4. Strength is one-way

The five-level hedge scale is shared with the polishing and bilingual skills, so a claim's
strength means the same thing across all three. A rewrite may stay or weaken, never strengthen.
The subtler rule: **a source segment with no hedge at all** (plain description) may not be
rewritten with `asserts` or `states`. "The residual was 3.2 mV" becoming "the method proves the
residual is negligible" is how a simplification invents a conclusion.

## 5. Length: two different questions

The first version judged the total ratio for every genre and reported the clean fixture as
padding, because a one-paragraph rewrite is not a compression job. The rule is now split:

* **total** — only for a source of 1500 characters or more, where the genre ratio is
  meaningful;
* **per segment** — a cap for the short genres (500 characters for a brief, 400 for a press
  release), which catches a brief that is really a paper.

## 6. Rules set by a failure

1. **The total-length band flagged every short source** — see §5.
2. **Clearing a glossary expansion was undetected** when the abbreviation did not appear in
   the target, so an all-caps term now needs an expansion unconditionally.
3. **`compressed: true` plus any change entry passed** even when the entry was a `rewrite`,
   which does not describe a loss. The kind is now checked.
4. **"proved" was not on the hedge scale** — only "proves" was — so a hardened sentence passed.
   The lists now carry inflections.
5. **The uppercase test read the lowercased dictionary key**, so no abbreviation was ever
   checked. It reads the entry's own `term` now.

## 7. What is not measured, on purpose

Whether the rewritten text is *good*: fluent, well-ordered, honest in tone. The tool proves the
reader is named, the jargon is glossed, the evidence survived or its loss was argued, the claim
did not harden, and every change is on the record. Judgement about the prose stays with the
authors — and `CHANGES.md` exists so they can exercise it one line at a time.
