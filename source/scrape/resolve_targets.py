"""Resolve `target-missing` amendment rows by DATE + NAME against the gazette's own law identities.

INTENT: `python -m source.scrape.resolve_targets [--check]` fills `target` on law-targeted
    `amend_scope` / `amend_op` rows of `data/segments.jsonl` whose citation lacks a law number
    ("lov av 21. februar 1930 om skifte"), so `cite_to_datokode` could not resolve it.
    A cite's DATE selects candidate laws enacted that day; one candidate -> resolve; several ->
    resolve only on a unique, clear title match ("om skifte" vs the candidate headings) — even a
    single same-day candidate must match by name (date-only fills scored 0.71 held-out); otherwise
    leave it unresolved. Every fill carries `target_by: "date+name"`.
REASONING (HS decision 2026-12-06, option a): the identity index is built ONLY from the gazette —
    laws enacted in `segments.jsonl` (provision rows + enactment heading, nr <= 200), titled by
    their own enactment heading in the frozen OCR — NOT from `data/law_register.jsonl` (which mixes
    in the Lovdata gjeldende list and stays validation-side per the 2026-08-23 ruling). So a fill is
    derived from public gazette text alone. Precision is measured, not assumed: `--check` hides the
    nr on cites that HAVE one and scores the resolver against the parsed truth.
ASSUMES: `data/segments.jsonl` + frozen issues (data/lovtidend_text). Idempotent; zero LLM.
    Replaces the pre-schema-v2 name resolver (klass amend/repeal + `title`), which no longer matched
    any row.
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

from source.scrape import fold_segmentation as F
from source.scrape.build_law_register import collect_acts_from_segments

_REPO = Path(__file__).resolve().parents[2]
SEG = _REPO / "data" / "segments.jsonl"

_DATE = re.compile(r"\b(\d{1,2})\.?\s*([a-zæøå]{3,})\.?\s+(\d{4})", re.I)
_STOP = set("""om av i og til for fra frå med ved på paa en et den det de lov lova loven lovene lover
    endring endringer endringar forandring forandringer forandringar tillegg tillæg tilleggslov
    um nr mai m v mv m.v osv samt eller angaaende angående indeholdende inneholdende""".split())


def _date(cite: str) -> str | None:
    m = _DATE.search(cite or "")
    if not m:
        return None
    mon = F._MONTHS.get(m.group(2).lower()) or F._MONTHS.get(m.group(2).lower()[:3])
    return f"{m.group(3)}-{mon}-{int(m.group(1)):02d}" if mon else None


def _words(s: str) -> set[str]:
    return {w for w in re.findall(r"[a-zæøå]{3,}", (s or "").lower()) if w not in _STOP}


def _subject(cite: str) -> set[str]:
    """Content words of the cite's 'om …' subject (what the law is about)."""
    m = re.search(r"\b(?:om|um|angaaende|angående|indeholdende|inneholdende)\b(.*)$", cite or "", re.I)
    return _words(m.group(1) if m else cite)


def gazette_index() -> dict[str, list[tuple[str, set[str]]]]:
    """date -> [(datokode, title words)] for every law ENACTED in the gazette corpus."""
    idx = defaultdict(list)
    for a in collect_acts_from_segments():
        if a["klass"] == "original" and a.get("datokode"):
            dk = a["datokode"]
            idx["-".join(dk.split("-")[:3])].append((dk, _words(a.get("title") or "")))
    return idx


def resolve(cite: str, idx) -> tuple[str | None, str | None]:
    d = _date(cite)
    if not d or d not in idx:
        return None, None
    cands = idx[d]
    # date alone is NOT enough even with one candidate: the true target's own enactment may be absent
    # from the index (held-out precision of date-only fills was 0.71) — always require the name to agree.
    subj = _subject(cite)
    if not subj:
        return None, None
    scored = sorted(((len(subj & tw) / len(subj), dk) for dk, tw in cands), reverse=True)
    best, runner = scored[0], (scored[1] if len(scored) > 1 else (0.0, None))
    # clear winner: covers MORE than half the subject words (0.5 let 'militær straffelov' match the general
    # straffelov on one shared word) and strictly beats every other candidate
    if best[0] > 0.5 and best[0] > runner[0]:
        return best[1], "date+name"
    return None, None


def _law_rows(rows):
    for r in rows:
        if r.get("klass") in ("amend_scope", "amend_op") and r.get("instrument") != "forskrift":
            yield r


def check(rows, idx) -> None:
    """Held-out precision: on cites that DO carry a nr, strip it and score the resolver."""
    res = Counter()
    seen = set()
    for r in _law_rows(rows):
        tgt, cite = r.get("target"), r.get("target_cite") or ""
        if not tgt or (cite, tgt) in seen:
            continue
        seen.add((cite, tgt))
        hidden = re.sub(r"\bnr\.?\s*\d+", "", cite, flags=re.I)
        got, how = resolve(hidden, idx)
        res[(how, "abstain" if got is None else ("right" if got == tgt else "WRONG"))] += 1
    for how in ("date+name",):
        ok, bad = res[(how, "right")], res[(how, "WRONG")]
        if ok + bad:
            print(f"  {how:<10} right {ok:5d}  wrong {bad:4d}  precision {ok / (ok + bad):.3f}")
    print(f"  abstained {res[(None, 'abstain')]} of {sum(res.values())} distinct (cite, target) pairs")


def run(write: bool = True) -> Counter:
    rows = [json.loads(l) for l in open(SEG, encoding="utf-8")]
    idx = gazette_index()
    if not write:
        check(rows, idx)
    filled = Counter()
    for r in _law_rows(rows):
        if r.get("target"):
            continue
        dk, how = resolve(r.get("target_cite") or "", idx)
        if dk:
            r["target"], r["target_by"] = dk, how
            filled[how] += 1
    if write and filled:
        with open(SEG, "w", encoding="utf-8") as fh:
            for r in rows:
                fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    return filled


if __name__ == "__main__":
    dry = "--check" in sys.argv[1:]
    n = run(write=not dry)
    print(("would resolve " if dry else "resolved ") + f"{sum(n.values())} rows {dict(n)}")
