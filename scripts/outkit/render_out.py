"""Exports: the converted text, the source/target table, the glossary and the change log."""

from __future__ import annotations

import csv
import io
import json
import os
from typing import Any

from . import model as M


def target_md(doc: dict[str, Any], qa: dict | None) -> str:
    meta = doc["meta"]
    aud = meta["audience"]
    lines = [f"# {meta.get('source_title') or 'Converted text'}", ""]
    lines += [f"*{meta.get('genre')} · for a {aud.get('role') or 'reader'} with "
              f"{aud.get('background') or 'unknown background'} · purpose: "
              f"{aud.get('purpose') or '--'}*", ""]
    if qa:
        s = qa["summary"]
        lines += [f"<sub>{s['segments']} segment(s) · {s['terms']} glossed term(s) · "
                  f"compression {s['compression']}x · {s['numbers_target']}/"
                  f"{s['numbers_source']} numbers kept · verdict `{s['overall']}`</sub>", ""]
    for s in doc.get("segments") or []:
        if s["target"]:
            lines += [s["target"], ""]
    return "\n".join(lines)


def bilingual_md(doc: dict[str, Any]) -> str:
    lines = ["# Source and target, segment by segment", "",
             "| # | source | target | compressed |", "|---|---|---|---|"]
    for s in doc.get("segments") or []:
        src = (s["source"] or "").replace("|", "\\|")
        tgt = (s["target"] or "").replace("|", "\\|")
        lines.append(f"| {s['id']} | {src} | {tgt} | {'yes' if s['compressed'] else ''} |")
    return "\n".join(lines) + "\n"


def terms_md(doc: dict[str, Any]) -> str:
    segs = doc.get("segments") or []
    lines = ["# Glossary", "",
             "| term | expansion | plain-language gloss | segments using it |",
             "|---|---|---|---|"]
    for t in doc.get("terms") or []:
        used = [s["id"] for s in segs if t["term"].lower() in (s["target"] or "").lower()]
        lines.append(f"| {t['term']} | {t.get('expansion') or '--'} | "
                     f"{t.get('plain') or '**missing**'} | {', '.join(used) or '**unused**'} |")
    return "\n".join(lines) + "\n"


def changes_md(doc: dict[str, Any]) -> str:
    lines = ["# Change log", "",
             "| id | segment | kind | reason |", "|---|---|---|---|"]
    for c in doc.get("changes") or []:
        lines.append(f"| {c['id']} | {c['segment']} | {c['kind']} | "
                     f"{c['reason'] or '**missing**'} |")
    if not doc.get("changes"):
        lines.append("| -- | -- | -- | *(no change logged)* |")
    lines += ["", "Every sentence that was deleted, merged or rewritten appears here with a "
                  "reason, so a co-author can accept or reject it one line at a time."]
    return "\n".join(lines) + "\n"


def trace_tsv(doc: dict[str, Any]) -> str:
    buf = io.StringIO()
    w = csv.writer(buf, delimiter="\t", lineterminator="\n")
    w.writerow(["segment", "numbers_source", "numbers_target", "citations_source",
                "citations_target", "figrefs_source", "figrefs_target", "hedge_source",
                "hedge_target"])
    for s in doc.get("segments") or []:
        w.writerow([s["id"], " ".join(M.numbers(s["source"])),
                    " ".join(M.numbers(s["target"])),
                    " ".join(M.citations(s["source"])), " ".join(M.citations(s["target"])),
                    " ".join(M.figrefs(s["source"])), " ".join(M.figrefs(s["target"])),
                    M.hedge_level(s["source"]) or "", M.hedge_level(s["target"]) or ""])
    return buf.getvalue()


def qa_md(qa: dict) -> str:
    s = qa["summary"]
    lines = ["# Conversion QA", "", f"verdict: **{s['overall']}**", "",
             "| check | value |", "|---|---|"]
    for k in ("genre", "segments", "terms", "acronyms_used", "source_chars",
              "target_chars", "compression", "numbers_source", "numbers_target",
              "citations_source", "citations_target", "claims", "strength_changed",
              "changes"):
        lines.append(f"| {k} | {s.get(k)} |")
    if qa.get("human_review"):
        lines += ["", "## needs a human", "", "| where | reason | action |", "|---|---|---|"]
        seen = set()
        for c in qa["human_review"]:
            if c["reason"] in seen:
                continue
            seen.add(c["reason"])
            lines.append(f"| {c['where']} | {c['reason']} | {c['action']} |")
    return "\n".join(lines) + "\n"


def write_all(outdir: str, doc: dict[str, Any], qa: dict | None) -> dict[str, str]:
    os.makedirs(outdir, exist_ok=True)
    written: dict[str, str] = {}

    def put(name: str, text: str) -> None:
        path = os.path.join(outdir, name)
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        written[name] = path

    put("TARGET.md", target_md(doc, qa))
    put("BILINGUAL.md", bilingual_md(doc))
    put("TERMS.md", terms_md(doc))
    put("CHANGES.md", changes_md(doc))
    put("trace.tsv", trace_tsv(doc))
    if qa:
        put("QA.md", qa_md(qa))
        put("outreach-qa.json", json.dumps(qa, ensure_ascii=False, indent=1))
    return written
