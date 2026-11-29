#!/usr/bin/env python3
"""outreach -- rewrite a research result for another audience without losing the evidence.

    init [--from PAPER.md] -o OUT   -> outreach.json (one segment per paragraph)
    check OUT                       -> outreach-qa.json (readable, preserved, accurate, editable)
    export OUT                      -> TARGET.md / BILINGUAL.md / TERMS.md / CHANGES.md / trace.tsv
    selftest                        prove the checker catches a dropped number
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


def die(msg: str, code: int = 2) -> None:
    print(f"ERROR {msg}", file=sys.stderr)
    raise SystemExit(code)


def P(out: str) -> dict[str, str]:
    return {"doc": os.path.join(out, "outreach.json"),
            "qa": os.path.join(out, "outreach-qa.json")}


def load(p: str):
    if not os.path.exists(p):
        die(f"no outreach.json at {p}")
    with open(p, encoding="utf-8-sig") as fh:
        return json.load(fh)


def save(p: str, obj) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(p)) or ".", exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(obj, fh, ensure_ascii=False, indent=1)


def split_segments(text: str) -> list[dict]:
    blocks = [b.strip() for b in re.split(r"\n\s*\n", text) if b.strip()]
    return [{"id": f"seg{i}", "source": b, "target": "", "compressed": False}
            for i, b in enumerate(blocks, 1)]


def cmd_init(a) -> int:
    from outkit import model as M
    os.makedirs(a.out, exist_ok=True)
    p = P(a.out)
    doc = M.scaffold(a.title or "")
    if a.from_source:
        if not os.path.exists(a.from_source):
            die(f"no source at {a.from_source}")
        doc["segments"] = split_segments(open(a.from_source, encoding="utf-8-sig").read())
        doc["_source"] = os.path.abspath(a.from_source)
    if a.genre:
        doc["meta"]["genre"] = a.genre
    save(p["doc"], doc)
    print(f"OK wrote {p['doc']}  ({len(doc['segments'])} segment(s))")
    print("   fill: terms (expansion + plain gloss), each segment's target, claims, changes")
    return 0


def cmd_check(a) -> int:
    from outkit import model as M, verify_out as V
    p = P(a.out)
    doc = M.normalise(load(p["doc"]))
    qa = V.run(doc)
    save(p["qa"], qa)
    s = qa["summary"]
    print(f"OK overall={s['overall']} genre={s['genre']} segments={s['segments']} "
          f"compression={s['compression']}x numbers={s['numbers_target']}/"
          f"{s['numbers_source']} citations={s['citations_target']}/{s['citations_source']} "
          f"changes={s['changes']}")
    for kind, items in qa["problems"].items():
        for it in items[:6]:
            print(f"   {kind}: {it}")
    return 0 if s["overall"] == "pass" else 1


def cmd_export(a) -> int:
    from outkit import model as M, render_out as R, verify_out as V
    p = P(a.out)
    doc = M.normalise(load(p["doc"]))
    qa = V.run(doc)
    save(p["qa"], qa)
    for k, v in R.write_all(a.out, doc, qa).items():
        print(f"WROTE {k}: {v}")
    print(f"VERDICT {qa['summary']['overall']}")
    return 0 if qa["summary"]["overall"] == "pass" else 1


def cmd_selftest(a) -> int:
    from outkit import model as M, render_out as R, verify_out as V
    results = V.selftest()
    bad = [r for r in results if not r["ok"]]
    print(f"{'fault':<30}{'expected':<16}{'got'}")
    for r in results:
        print(f"{r['fault']:<30}{str(r['expected']):<16}{r.get('got')}"
              f"{'' if r['ok'] else '   <-- NO'}")
    try:
        doc = M.normalise(V._good())
        qa = V.run(doc)
        tgt = R.target_md(doc, qa)
        bi = R.bilingual_md(doc)
        terms = R.terms_md(doc)
        ch = R.changes_md(doc)
        trace = R.trace_tsv(doc)
        ok = ("3.2 mV" in tgt and "| seg1 |" in bi and "technology readiness level" in terms
              and "ch1" in ch and "3.2" in trace)
        print(f"{'render:target+change log':<30}{'all present':<16}"
              f"{'ok' if ok else 'missing'}{'' if ok else '   <-- NO'}")
        if not ok:
            bad.append({"fault": "render"})
    except Exception as exc:                              # noqa: BLE001
        print(f"render failed: {exc}")
        bad.append({"fault": "render"})
    if bad:
        print(f"\nSELFTEST FAILED ({len(bad)})")
        return 1
    print("\nSELFTEST OK (readable, evidence preserved, strength not hardened, changes "
          "logged)")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="outreach", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("init")
    p.add_argument("-o", "--out", required=True)
    p.add_argument("--title", default=None)
    p.add_argument("--from", dest="from_source", default=None)
    p.add_argument("--genre", default=None)
    p.set_defaults(func=cmd_init)
    for name, fn in (("check", cmd_check), ("export", cmd_export)):
        p = sub.add_parser(name)
        p.add_argument("out")
        p.set_defaults(func=fn)
    sub.add_parser("selftest").set_defaults(func=cmd_selftest)
    a = ap.parse_args(argv)
    return a.func(a)


if __name__ == "__main__":
    raise SystemExit(main())
