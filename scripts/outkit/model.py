"""The conversion file: source segments, target segments, a glossary and a change log.

The four requirements are properties of the *pair*, not of the prose:

* readable — every abbreviation in the target is expanded at first use, and every
  specialist term has a plain-language gloss;
* preserved — the numbers, units, citations and figure references of a source segment must
  survive into its target segment, unless the change log says they were deliberately
  dropped and why;
* accurate — the target may not be *stronger* than the source on a five-level hedge scale;
* editable — every change is logged with a reason, and the segments stay aligned one-to-one,
  so a co-author can review it line by line.
"""

from __future__ import annotations

import json
import re
from typing import Any

GENRES = ("paper", "report", "policy_brief", "press_release", "outreach", "blog")
HEDGES = {
    "asserts": ["demonstrates", "demonstrated", "proves", "proved", "proven", "prove",
                "establishes", "established", "shows that", "showed that", "confirms",
                "confirmed", "证明", "证实", "表明"],
    "states": ["finds", "found", "reports", "reported", "observes", "observed",
                "we show", "发现", "报告"],
    "suggests": ["suggests", "suggested", "indicates", "indicated", "points to",
                  "consistent with", "提示", "暗示"],
    "may": ["may", "might", "could", "possibly", "appears", "seems", "可能", "或许"],
    "speculates": ["speculate", "hypothesise", "hypothesize", "推测", "假设"],
}
HEDGE_RANK = {k: i for i, k in enumerate(HEDGES)}
CHANGE_KINDS = ("delete", "compress", "rewrite", "merge", "expand", "reorder")

NUM = re.compile(r"(?<![A-Za-z])[-+]?\d+(?:\.\d+)?(?:\s*[%‰])?")
CITE = re.compile(r"\[\d+(?:[,\u2013-]\d+)*\]|\([A-Z][A-Za-z-]+(?: et al\.?)?,?\s*\d{4}\)")
FIGREF = re.compile(r"\b(?:Figure|Fig\.?|Table|图|表)\s*\d+", re.I)
ACRONYM = re.compile(r"\b([A-Z][A-Z0-9]{1,7})\b")


def norm_number(s: str) -> str:
    t = (s or "").strip().replace("\u2212", "-").replace(",", "")
    m = re.match(r"^([-+]?\d+(?:\.\d+)?)\s*(.*)$", t)
    if not m:
        return re.sub(r"\s+", "", t).lower()
    return f"{float(m.group(1)):g}"


def numbers(text: str) -> list[str]:
    return [norm_number(m.group(0)) for m in NUM.finditer(CITE.sub(" ", text or ""))]


def citations(text: str) -> list[str]:
    return [re.sub(r"\s+", "", c) for c in CITE.findall(text or "")]


def figrefs(text: str) -> list[str]:
    return [re.sub(r"\s+", "", f).lower() for f in FIGREF.findall(text or "")]


def hedge_level(text: str) -> str | None:
    low = (text or "").lower()
    for level in reversed(list(HEDGES)):
        for w in HEDGES[level]:
            if w in low:
                return level
    return None


def hedge_rank(text: str) -> int:
    lvl = hedge_level(text)
    return HEDGE_RANK[lvl] if lvl else len(HEDGES)


def acronyms(text: str) -> set[str]:
    return {m.group(1) for m in ACRONYM.finditer(text or "")}


def load(path: str) -> dict[str, Any]:
    with open(path, encoding="utf-8-sig") as fh:
        return normalise(json.load(fh))


def normalise(raw: dict[str, Any]) -> dict[str, Any]:
    out = dict(raw)
    meta = raw.get("meta") or {}
    aud = meta.get("audience") or {}
    out["meta"] = {"source_title": (meta.get("source_title") or "").strip(),
                   "genre": (meta.get("genre") or "report").strip().lower(),
                   "length_target": meta.get("length_target"),
                   "audience": {"role": (aud.get("role") or "").strip(),
                                "background": (aud.get("background") or "").strip(),
                                "purpose": (aud.get("purpose") or "").strip()}}
    out["terms"] = [{"term": (t.get("term") or "").strip(),
                     "expansion": (t.get("expansion") or "").strip(),
                     "plain": (t.get("plain") or "").strip()}
                    for t in (raw.get("terms") or []) if (t.get("term") or "").strip()]
    out["segments"] = [{"id": str(s.get("id") or f"seg{i}"),
                        "source": (s.get("source") or "").strip(),
                        "target": (s.get("target") or "").strip(),
                        "compressed": bool(s.get("compressed"))}
                       for i, s in enumerate(raw.get("segments") or [], 1)]
    out["claims"] = [{"id": str(c.get("id") or f"c{i}"),
                      "text": (c.get("text") or "").strip(),
                      "source_strength": (c.get("source_strength") or "").strip().lower(),
                      "target_strength": (c.get("target_strength") or "").strip().lower(),
                      "note": (c.get("note") or "").strip()}
                     for i, c in enumerate(raw.get("claims") or [], 1)]
    out["changes"] = [{"id": str(c.get("id") or f"ch{i}"),
                       "segment": str(c.get("segment") or ""),
                       "kind": (c.get("kind") or "").strip().lower(),
                       "reason": (c.get("reason") or "").strip()}
                      for i, c in enumerate(raw.get("changes") or [], 1)]
    return out


def scaffold(title: str = "") -> dict[str, Any]:
    return normalise({
        "meta": {"source_title": title, "genre": "policy_brief", "length_target": 800,
                 "audience": {"role": "", "background": "", "purpose": ""}},
        "terms": [{"term": "", "expansion": "", "plain": ""}],
        "segments": [{"id": "seg1", "source": "", "target": "", "compressed": False}],
        "claims": [], "changes": [],
    })


def required_length(genre: str, source_chars: int) -> tuple[int, int]:
    """A rough target band: a policy brief is much shorter than the paper it comes from."""
    factor = {"paper": (0.7, 1.4), "report": (0.5, 1.2), "policy_brief": (0.08, 0.70),
              "press_release": (0.05, 0.40), "outreach": (0.05, 0.50),
              "blog": (0.05, 0.60)}.get(genre, (0.3, 1.2))
    return int(source_chars * factor[0]), int(source_chars * factor[1])
