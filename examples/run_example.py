#!/usr/bin/env python3
"""End-to-end regression for the science-conversion skill.

    python3 examples/run_example.py        # PASS/FAIL, exit 0/1
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CLI = os.path.join(ROOT, "scripts", "outreach.py")
sys.path.insert(0, HERE)


def run(args: list[str]) -> tuple[int, str]:
    r = subprocess.run([sys.executable, CLI] + args, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout or "") + (r.stderr or "")


def load(p):
    with open(p, encoding="utf-8-sig") as fh:
        return json.load(fh)


def dump(p, o):
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(o, fh, ensure_ascii=False, indent=1)


def main() -> int:
    import make_demo

    fails: list[str] = []

    def check(cond, msg):
        if not cond:
            fails.append(msg)

    tmp = tempfile.mkdtemp(prefix="out-example-")
    out = os.path.join(tmp, "out")
    os.makedirs(out, exist_ok=True)
    dump(os.path.join(out, "outreach.json"), make_demo.good())

    rc, o = run(["check", out])
    print(o.strip().splitlines()[0])
    qa = load(os.path.join(out, "outreach-qa.json"))
    s = qa["summary"]
    check(rc == 0, "check failed on the good file")
    check(s["overall"] == "pass", f"overall {s['overall']}")
    check(s["genre"] == "policy_brief", f"genre {s['genre']}")
    check(s["segments"] == 1 and s["terms"] == 2, "segment/term counts off")
    check(s["numbers_target"] == s["numbers_source"], "a number was lost")
    check(s["citations_target"] == s["citations_source"], "a citation was lost")
    check(s["changes"] == 1, "the change log is empty")

    rc, o = run(["export", out])
    for f in ("TARGET.md", "BILINGUAL.md", "TERMS.md", "CHANGES.md", "trace.tsv", "QA.md"):
        check(os.path.exists(os.path.join(out, f)), f"{f} missing")
    tgt = open(os.path.join(out, "TARGET.md"), encoding="utf-8").read()
    check("3.2 mV" in tgt, "TARGET.md lost a number")
    check("policy_brief" in tgt, "TARGET.md does not state the genre")
    bi = open(os.path.join(out, "BILINGUAL.md"), encoding="utf-8").read()
    check("| seg1 |" in bi and "Prior work" in bi, "the bilingual table is wrong")
    terms = open(os.path.join(out, "TERMS.md"), encoding="utf-8").read()
    check("technology readiness level" in terms, "the glossary lost an expansion")
    ch = open(os.path.join(out, "CHANGES.md"), encoding="utf-8").read()
    check("ch1" in ch and "jargon" in ch, "the change log lost a reason")
    trace = open(os.path.join(out, "trace.tsv"), encoding="utf-8").read()
    check("3.2" in trace, "trace.tsv lost the number")
    check(len([l for l in trace.splitlines() if l]) == 2, "trace should have header + 1 row")

    # ---- damages ------------------------------------------------------- #
    for name, (fn, expect) in make_demo.DAMAGE.items():
        d = os.path.join(tmp, "bad_" + name)
        os.makedirs(d, exist_ok=True)
        dump(os.path.join(d, "outreach.json"), make_demo.damage(fn))
        rc, _ = run(["check", d])
        got = load(os.path.join(d, "outreach-qa.json"))["summary"]["overall"]
        caught = rc != 0 and got == expect
        print(f"damage {name:<28} caught: {'yes' if caught else 'NO'} ({got}, want {expect})")
        check(caught, f"damage {name} gave {got}, wanted {expect}")

    if fails:
        print("\nEXAMPLE FAILED")
        for f in fails:
            print("  - " + f)
        return 1
    print(f"\nEXAMPLE OK  genre={s['genre']} segments={s['segments']} "
          f"numbers={s['numbers_target']}/{s['numbers_source']} "
          f"compression={s['compression']}x verdict={s['overall']}")
    print(f"artifacts: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
