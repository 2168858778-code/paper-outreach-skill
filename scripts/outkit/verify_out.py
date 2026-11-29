"""Verification: readable, preserved, accurate, editable.

  读得懂  readable    every acronym in the target is expanded at first use, every specialist
                      term has a plain gloss, and the length matches the genre
  留得住  preserved   the numbers, units, citations and figure references of a source segment
                      survive into its target unless the change log declares the loss
  说得准  accurate    the target is never stronger than the source on the five-level hedge
                      scale, and a strength change carries a note
  接得住  editable    segments stay one-to-one and sequential, and every change has a reason
"""

from __future__ import annotations

import copy
import re
from collections import Counter
from typing import Any

from . import model as M

MIN_REASON = 10
LONG_SENTENCE = {"outreach": 60, "policy_brief": 70, "press_release": 45, "blog": 70}


def run(doc: dict[str, Any]) -> dict[str, Any]:
    problems: dict[str, list[str]] = {k: [] for k in
                                      ("readable", "preserved", "accurate", "editable")}
    meta = doc["meta"]
    genre = meta["genre"]
    segs = doc.get("segments") or []
    gloss = {t["term"].lower(): t for t in doc.get("terms") or []}

    # ---- 读得懂 ---------------------------------------------------------- #
    if genre not in M.GENRES:
        problems["readable"].append(f"genre {genre!r} is not one of {M.GENRES}")
    for k in ("role", "background", "purpose"):
        if not meta["audience"].get(k):
            problems["readable"].append(f"the audience has no {k} -- for whom is this written?")
    seen: set[str] = set()
    for s in segs:
        tgt = s["target"]
        for ac in sorted(M.acronyms(tgt)):
            if ac in seen:
                continue
            seen.add(ac)
            g = gloss.get(ac.lower())
            if not g or not g.get("expansion"):
                problems["readable"].append(
                    f"{s['id']}: the abbreviation {ac!r} has no expansion in the glossary")
            elif g["expansion"].lower() not in tgt.lower():
                problems["readable"].append(
                    f"{s['id']}: {ac!r} first appears here but its expansion "
                    f"({g['expansion']!r}) is not written out at first use")
        for term, g in gloss.items():
            if g["term"].isupper() and not g.get("expansion"):
                problems["readable"].append(
                    f"the abbreviation {g['term']!r} has no expansion")
            if not g.get("plain"):
                problems["readable"].append(
                    f"term {g['term']!r} has no plain-language gloss")
        tgt_cjk = sum(1 for ch in tgt if 0x4E00 <= ord(ch) <= 0x9FFF)
        sentences = [x for x in re.split(r"[。.!?]+", tgt) if x.strip()]
        if sentences:
            limit = LONG_SENTENCE.get(genre, 90)
            long_ones = [x for x in sentences if len(x) > limit]
            if long_ones:
                problems["readable"].append(
                    f"{s['id']}: {len(long_ones)} sentence(s) longer than {limit} characters "
                    f"for a {genre}")
        cap = {"policy_brief": 500, "press_release": 400}.get(genre)
        if cap and len(tgt) > cap:
            problems["readable"].append(
                f"{s['id']}: {len(tgt)} characters in one segment is long for a {genre} "
                f"(cap {cap})")
    src_len = sum(len(s["source"]) for s in segs)
    tgt_len = sum(len(s["target"]) for s in segs)
    lo, hi = M.required_length(genre, src_len)
    # the compression target applies to converting a whole paper; rewriting one paragraph is
    # not a compression job, and judging it as one flagged every short source
    if src_len >= 1500 and not (lo <= tgt_len <= hi):
        problems["readable"].append(
            f"the target is {tgt_len} characters but a {genre} from this source should be "
            f"{lo}-{hi}")

    # ---- 留得住 ---------------------------------------------------------- #
    declared = {}
    for c in doc.get("changes") or []:
        declared.setdefault(c["segment"], []).append(c)
    for s in segs:
        if not s["source"] or not s["target"]:
            continue
        sn, tn = Counter(M.numbers(s["source"])), Counter(M.numbers(s["target"]))
        sc, tc = Counter(M.citations(s["source"])), Counter(M.citations(s["target"]))
        sf, tf = Counter(M.figrefs(s["source"])), Counter(M.figrefs(s["target"]))
        lost = {"numbers": sorted((sn - tn).elements()),
                "citations": sorted((sc - tc).elements()),
                "figure references": sorted((sf - tf).elements())}
        for kind, items in lost.items():
            if not items:
                continue
            justified = [c for c in (declared.get(s["id"]) or [])
                         if c["kind"] in ("delete", "compress", "merge")]
            ok = s["compressed"] and justified
            if not ok:
                problems["preserved"].append(
                    f"{s['id']}: drops {kind} {items} without a logged, justified change")

    # ---- 说得准 ---------------------------------------------------------- #
    for c in doc.get("claims") or []:
        if c["source_strength"] not in M.HEDGE_RANK:
            problems["accurate"].append(
                f"{c['id']}: source strength {c['source_strength']!r} is not on the scale")
        if c["target_strength"] not in M.HEDGE_RANK:
            problems["accurate"].append(
                f"{c['id']}: target strength {c['target_strength']!r} is not on the scale")
        if c["source_strength"] in M.HEDGE_RANK and c["target_strength"] in M.HEDGE_RANK:
            if M.HEDGE_RANK[c["target_strength"]] < M.HEDGE_RANK[c["source_strength"]]:
                problems["accurate"].append(
                    f"{c['id']}: the rewrite is stronger ({c['source_strength']} → "
                    f"{c['target_strength']}) -- a simplification may not harden a claim")
            if c["source_strength"] != c["target_strength"] and len(c["note"]) < MIN_REASON:
                problems["accurate"].append(
                    f"{c['id']}: the strength changed without a note explaining why")
    for s in segs:
        if not s["source"] or not s["target"]:
            continue
        rs, rt = M.hedge_rank(s["source"]), M.hedge_rank(s["target"])
        if rs == len(M.HEDGES) and rt <= M.HEDGE_RANK["states"]:
            problems["accurate"].append(
                f"{s['id']}: the source is unhedged description but the rewrite asserts "
                f"({list(M.HEDGES)[rt]!r}) -- a simplification may not add a claim")
        if rs < len(M.HEDGES) and rt < len(M.HEDGES) and rt < rs:
            problems["accurate"].append(
                f"{s['id']}: the hedge moved from {list(M.HEDGES)[rs]!r} to "
                f"{list(M.HEDGES)[rt]!r} -- stronger in the rewrite")

    # ---- 接得住 ---------------------------------------------------------- #
    ids = [s["id"] for s in segs]
    if ids != [f"seg{i}" for i in range(1, len(segs) + 1)]:
        problems["editable"].append(f"segment ids are not sequential from seg1: {ids[:6]}…")
    for s in segs:
        if not s["source"]:
            problems["editable"].append(f"{s['id']}: no source text")
        if not s["target"]:
            problems["editable"].append(f"{s['id']}: no target text")
    if not (doc.get("changes") or []):
        problems["editable"].append(
            "no change log: the author cannot see what was removed or why")
    for c in doc.get("changes") or []:
        if c["kind"] not in M.CHANGE_KINDS:
            problems["editable"].append(
                f"{c['id']}: change kind {c['kind']!r} is not one of {M.CHANGE_KINDS}")
        if c["segment"] not in {s["id"] for s in segs}:
            problems["editable"].append(f"{c['id']}: segment {c['segment']!r} does not exist")
        if len(c["reason"]) < MIN_REASON:
            problems["editable"].append(f"{c['id']}: no reason for the change")

    problems = {k: list(dict.fromkeys(v)) for k, v in problems.items()}
    strengths = Counter((c["source_strength"], c["target_strength"])
                        for c in doc.get("claims") or [])
    summary = {
        "genre": genre,
        "audience": meta["audience"].get("role"),
        "segments": len(segs),
        "terms": len(gloss),
        "acronyms_used": len(seen),
        "source_chars": src_len, "target_chars": tgt_len,
        "compression": round(tgt_len / src_len, 2) if src_len else None,
        "numbers_source": sum(len(M.numbers(s["source"])) for s in segs),
        "numbers_target": sum(len(M.numbers(s["target"])) for s in segs),
        "citations_source": sum(len(M.citations(s["source"])) for s in segs),
        "citations_target": sum(len(M.citations(s["target"])) for s in segs),
        "claims": len(doc.get("claims") or []),
        "strength_changed": sum(1 for c in doc.get("claims") or []
                                if c["source_strength"] != c["target_strength"]),
        "changes": len(doc.get("changes") or []),
        "problems": {k: len(v) for k, v in problems.items()},
    }
    summary["overall"] = _overall(summary)
    return {"schema": "outreach-qa/1.0", "summary": summary, "problems": problems,
            "human_review": _checklist(problems)}


def _overall(s: dict) -> str:
    p = s["problems"]
    if p["readable"]:
        return "unreadable"
    if p["preserved"]:
        return "evidence_lost"
    if p["accurate"]:
        return "overclaimed"
    if p["editable"]:
        return "trace_missing"
    return "pass"


def _checklist(problems: dict[str, list[str]]) -> list[dict]:
    action = {
        "readable": "expand the abbreviation at first use, gloss the term, and shorten the "
                    "sentence",
        "preserved": "keep the number, the citation or the figure reference, or declare the "
                     "compression with a reason",
        "accurate": "do not harden a claim; if the strength must change, write why",
        "editable": "log every change with a segment id and a reason",
    }
    out = []
    for kind, items in problems.items():
        for it in items[:30]:
            out.append({"where": it.split(":")[0], "reason": it, "action": action[kind]})
    return out


# --------------------------------------------------------------------------- #
# self-test
# --------------------------------------------------------------------------- #

def _good() -> dict:
    return M.normalise({
        "meta": {"source_title": "two-point correction for drifting cantilevers",
                 "genre": "policy_brief", "length_target": 600,
                 "audience": {"role": "laboratory policy adviser",
                              "background": "no metrology training",
                              "purpose": "decide whether to fund a ramp campaign"}},
        "terms": [
            {"term": "TRL", "expansion": "technology readiness level",
             "plain": "a 1-9 scale for how close a technique is to routine use"},
            {"term": "drift", "expansion": "",
             "plain": "the slow change in a reading caused by temperature"},
        ],
        "segments": [
            {"id": "seg1",
             "source": "Prior work assumes a stabilised enclosure. The residual was 3.2 mV "
                       "at 298 K in three devices [1] (Figure 1).",
             "target": "Earlier work assumed a thermally stable box. In three devices the "
                       "error was 3.2 mV at 298 K [1] (Figure 1).",
             "compressed": False},
        ],
        "claims": [{"id": "c1", "text": "two-point correction removes most of the drift",
                    "source_strength": "suggests", "target_strength": "suggests",
                    "note": ""}],
        "changes": [{"id": "ch1", "segment": "seg1", "kind": "rewrite",
                     "reason": "stabilised enclosure is jargon for a policy reader"}],
    })


def selftest() -> list[dict]:
    base = run(_good())
    out = [{"fault": "none", "expected": "pass", "got": base["summary"]["overall"],
            "ok": base["summary"]["overall"] == "pass"}]

    def mutate(fn):
        d = copy.deepcopy(_good())
        fn(d)
        return run(M.normalise(d))

    cases = [
        ("acronym_unexpanded", lambda d: d["segments"][0].update(
            {"target": "The TRL is 4. The error was 3.2 mV at 298 K [1] (Figure 1)."}),
         "unreadable"),
        ("acronym_without_expansion", lambda d: d["terms"][0].update({"expansion": ""}),
         "unreadable"),
        ("term_without_gloss", lambda d: d["terms"][1].update({"plain": ""}), "unreadable"),
        ("no_audience", lambda d: d["meta"]["audience"].update({"role": ""}), "unreadable"),
        ("too_long_for_genre", lambda d: d["segments"][0].update(
            {"target": ("Earlier work assumed a thermally stable box. " * 40)
                       + "In three devices the error was 3.2 mV at 298 K [1] (Figure 1)."}),
         "unreadable"),
        ("number_dropped", lambda d: d["segments"][0].update(
            {"target": "Earlier work assumed a thermally stable box [1] (Figure 1)."}),
         "evidence_lost"),
        ("citation_dropped", lambda d: d["segments"][0].update(
            {"target": "Earlier work assumed a thermally stable box. The error was 3.2 mV at "
                       "298 K (Figure 1)."}), "evidence_lost"),
        ("figure_ref_dropped", lambda d: d["segments"][0].update(
            {"target": "Earlier work assumed a thermally stable box. The error was 3.2 mV at "
                       "298 K [1]."}), "evidence_lost"),
        ("compressed_without_change", lambda d: d["segments"][0].update(
            {"compressed": True,
             "target": "Earlier work assumed a thermally stable box."}), "evidence_lost"),
        ("claim_hardened", lambda d: d["claims"][0].update(
            {"target_strength": "asserts"}), "overclaimed"),
        ("sentence_hardened", lambda d: d["segments"][0].update(
            {"target": "Earlier work proved a thermally stable box is unnecessary. In three "
                       "devices the error was 3.2 mV at 298 K [1] (Figure 1)."}),
         "overclaimed"),
        ("strength_change_without_note", lambda d: d["claims"][0].update(
            {"target_strength": "states"}), "overclaimed"),
        ("no_change_log", lambda d: d.update({"changes": []}), "trace_missing"),
        ("change_without_reason", lambda d: d["changes"][0].update({"reason": ""}),
         "trace_missing"),
        ("ids_not_sequential", lambda d: d["segments"][0].update({"id": "seg7"}),
         "trace_missing"),
    ]
    for name, fn, expect in cases:
        try:
            got = mutate(fn)["summary"]["overall"]
        except Exception as exc:                          # noqa: BLE001
            got = f"crash:{type(exc).__name__}"
        out.append({"fault": name, "expected": expect, "got": got, "ok": got == expect})
    return out
