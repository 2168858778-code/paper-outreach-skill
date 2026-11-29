#!/usr/bin/env python3
"""The fixture: one source paragraph rewritten as a policy brief, with a change log.

The good file lives in `outkit.verify_out._good()` so the self-test and the example cannot
drift apart.

    python3 examples/make_demo.py --out DIR
"""

from __future__ import annotations

import argparse
import copy
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "scripts"))

from outkit import model as M        # noqa: E402
from outkit import verify_out as V   # noqa: E402


def good() -> dict:
    return M.normalise(V._good())


def damage(fn) -> dict:
    d = copy.deepcopy(V._good())
    fn(d)
    return M.normalise(d)


DAMAGE = {
    "acronym_unexpanded": (
        lambda d: d["segments"][0].update(
            {"target": "The TRL is 4. The error was 3.2 mV at 298 K [1] (Figure 1)."}),
        "unreadable"),
    "acronym_without_expansion": (
        lambda d: d["terms"][0].update({"expansion": ""}), "unreadable"),
    "term_without_gloss": (lambda d: d["terms"][1].update({"plain": ""}), "unreadable"),
    "no_audience": (lambda d: d["meta"]["audience"].update({"role": ""}), "unreadable"),
    "too_long_for_genre": (
        lambda d: d["segments"][0].update(
            {"target": ("Earlier work assumed a thermally stable box. " * 40)
                       + "In three devices the error was 3.2 mV at 298 K [1] (Figure 1)."}),
        "unreadable"),
    "number_dropped": (
        lambda d: d["segments"][0].update(
            {"target": "Earlier work assumed a thermally stable box [1] (Figure 1)."}),
        "evidence_lost"),
    "citation_dropped": (
        lambda d: d["segments"][0].update(
            {"target": "Earlier work assumed a thermally stable box. The error was 3.2 mV "
                       "at 298 K (Figure 1)."}), "evidence_lost"),
    "figure_ref_dropped": (
        lambda d: d["segments"][0].update(
            {"target": "Earlier work assumed a thermally stable box. The error was 3.2 mV "
                       "at 298 K [1]."}), "evidence_lost"),
    "compressed_without_change": (
        lambda d: d["segments"][0].update(
            {"compressed": True, "target": "Earlier work assumed a thermally stable box."}),
        "evidence_lost"),
    "claim_hardened": (
        lambda d: d["claims"][0].update({"target_strength": "asserts"}), "overclaimed"),
    "sentence_hardened": (
        lambda d: d["segments"][0].update(
            {"target": "Earlier work proved a thermally stable box is unnecessary. In three "
                       "devices the error was 3.2 mV at 298 K [1] (Figure 1)."}),
        "overclaimed"),
    "strength_change_without_note": (
        lambda d: d["claims"][0].update({"target_strength": "states"}), "overclaimed"),
    "no_change_log": (lambda d: d.update({"changes": []}), "trace_missing"),
    "change_without_reason": (
        lambda d: d["changes"][0].update({"reason": ""}), "trace_missing"),
    "ids_not_sequential": (
        lambda d: d["segments"][0].update({"id": "seg7"}), "trace_missing"),
}


def build(outdir: str) -> str:
    os.makedirs(outdir, exist_ok=True)
    p = os.path.join(outdir, "outreach.json")
    with open(p, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(good(), fh, ensure_ascii=False, indent=1)
    return p


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.dirname(os.path.abspath(__file__)))
    a = ap.parse_args()
    print(f"wrote {build(a.out)}")
    print(f"{len(DAMAGE)} damages available to run_example")
