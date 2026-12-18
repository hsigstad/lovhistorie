"""Flag amendment-stream ops filed under the WRONG target law, from the amending act's own LTI text.

INTENT: `python -m source.scrape.verify_stream_targets [--stats]` writes
    `data/stream_target_mismatch.jsonl.gz`: one row per (act_refid, target_law, instruction) whose
    payload, located verbatim in the amending act (data/lti/<yyyy>/nl-*.xml), sits under a SCOPE line
    ("I lov 23. oktober 1959 nr. 3 om … gjøres følgende endringer:", "I nr. 31 gjøres det følgende
    endringer i endringene i lov 17. desember 1982 nr. 86 om rettsgebyr:") that cites a law with a
    DIFFERENT enactment date than the op's target. `pipeline.load_ops` drops those ops.
REASONING (found 2026-12-07): the upstream stream parser misses some scope lines — notably the
    "endringene i lov X" form that amends an earlier AMENDING act, and name-only cites without "nr" —
    and carries the PREVIOUS scope over. Omnibus act 2005-06-17-84 thereby filed rettsgebyrloven §11 and
    grannegjerdelova §16 ops under oreigningslova, and the applicator spliced rettsgebyr text into
    oreigningslova §11 (0.999 -> 0.68). Comparing DATES only (not nr) also catches name-only scopes
    ("lov 5. mai 1961 om grannegjerde"). Conservative: a scope line with no parseable date, an act with
    no LTI file, or a payload not found verbatim -> no flag (the op is kept, as before); an op is flagged only when EVERY verbatim
    occurrence of its payload sits under a dated scope citing another law.
ASSUMES: public LTI amending-act XMLs (2001+) — the same public-domain source the streams come from;
    no current text, no answer key (G1-safe offline build input, like source.parse.inforce).
"""
from __future__ import annotations

import gzip
import html
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LTI = ROOT / "data" / "lti"
STREAMS = [ROOT / "data" / "amendments.jsonl.gz", ROOT / "data" / "lti_amendments.jsonl.gz"]
OUT = ROOT / "data" / "stream_target_mismatch.jsonl.gz"

_MONTHS = {"januar": 1, "februar": 2, "mars": 3, "april": 4, "mai": 5, "juni": 6, "juli": 7,
           "august": 8, "september": 9, "oktober": 10, "november": 11, "desember": 12}
_DATE = re.compile(r"\b(\d{1,2})\.\s*(" + "|".join(_MONTHS) + r")\s+(\d{4})", re.I)
# a SCOPE line: ends with ':' and names a law the following instructions amend
_SCOPE = re.compile(r"^\s*(?:(?:[IVXL]+|\d+)\.?\s+)?(?=.*(?:endring|lyde))(?:I|Nr\.)\b.*\blov[a-z]*\b.*:\s*$", re.I)


def _act_text(act: str) -> list[str] | None:
    dk = act.split("/")[-1]
    try:
        y, m, d, nr = dk.split("-")
    except ValueError:
        return None
    p = LTI / y / f"nl-{y}{m}{d}-{int(nr):03d}.xml"
    if not p.exists():
        return None
    t = html.unescape(re.sub(r"<[^>]+>", "\n", p.read_text(encoding="utf-8", errors="ignore")))
    return [ln.strip() for ln in t.split("\n") if ln.strip()]


# The standard scope forms whose cited law IS the amended law:
#   "I lov <date> nr. N om <subject> gjøres følgende endring(er):" / "I lov <date> … skal § X lyde:" /
#   "Nr. N om endringer i lov <date> … skal lyde:" — cite = the FIRST date;
#   "… gjøres det følgende endringer i endringene i lov <date> om <subject>:" — cite = the LAST date.
_STD_SCOPE = re.compile(r"^\s*(?:(?:[IVXL]+|\d+)\.?\s+)?(?:I\s+lova?\s+(?:av\s+)?\d|Nr\.\s*\d+\s+om\s+endring\w*\s+i\s+lova?\s+\d)", re.I)


def _scope_law_date(sc: str) -> str | None:
    """ISO date of the AMENDED law a scope line names, or None when the form is non-standard — a scope
    citing an AMENDING act ('I lov 10. juni 2025 nr. 31 om endringer i lov om …'), nested 'ny endring',
    name-only — where the stream's own choice of final target can't be checked from the line."""
    low = sc.lower()
    dates = _DATE.findall(sc)
    if not dates:
        return None
    if "endringene i lov" in low:
        d, mon, y = dates[-1]
    elif _STD_SCOPE.match(sc) and not re.search(r"\bom\s+endring", low.split(dates[0][2], 1)[-1]):
        d, mon, y = dates[0]
    else:
        return None
    return f"{y}-{_MONTHS[mon.lower()]:02d}-{int(d):02d}"


def _scope_dates(lines: list[str], payload: str) -> list[tuple[str | None, str]]:
    """[(ISO date of the law cited by the nearest preceding scope line, that line)] for EVERY verbatim
    occurrence of the payload (identical boilerplate is often amended in several laws by one act, so
    the first hit may sit under another law's scope). Date None = name-only scope ('I straffeloven …')."""
    probe = re.sub(r"\s+", " ", payload).strip()[:60]
    if len(probe) < 25:
        return []
    out = []
    for idx, ln in enumerate(lines):
        if probe not in re.sub(r"\s+", " ", ln):
            continue
        for sc in reversed(lines[:idx]):
            if _SCOPE.match(sc):
                out.append((_scope_law_date(sc), sc))
                break
    return out


def build(stats: bool = False) -> Counter:
    by_act = defaultdict(list)
    for path in STREAMS:
        if not path.exists():
            continue
        for line in gzip.open(path, "rt", encoding="utf-8"):
            d = json.loads(line)
            if (d.get("target_law") or "").startswith("lov/") and (d.get("act_refid") or "").startswith("lov/"):
                by_act[d["act_refid"]].append(d)
    res, out, seen = Counter(), [], set()
    for act, rows in by_act.items():
        lines = _act_text(act)
        if lines is None:
            res["no_lti"] += len(rows)
            continue
        for d in rows:
            key = (act, d["target_law"], d.get("instruction"), (d.get("new_text") or "")[:80])
            if key in seen:
                continue
            seen.add(key)
            hits = _scope_dates(lines, d.get("new_text") or "")
            want = d["target_law"].split("/")[-1][:10]
            if any(sd == want for sd, _ in hits):
                res["match"] += 1
            elif not hits or any(sd is None for sd, _ in hits):
                res["unknown"] += 1                # payload not found / a name-only scope: can't tell
            else:
                sd, scope = hits[0]
                res["MISMATCH"] += 1
                out.append({"act_refid": act, "target_law": d["target_law"], "instruction": d.get("instruction"),
                            "new_text_head": (d.get("new_text") or "")[:80], "scope": scope[:200], "scope_date": sd})
    with gzip.open(OUT, "wt", encoding="utf-8") as fh:
        for r in out:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"wrote {OUT.relative_to(ROOT)}: {len(out)} mis-targeted ops; {dict(res)}")
    if stats:
        import random
        for r in random.Random(0).sample(out, min(15, len(out))):
            print(f"  {r['target_law']} <- {r['act_refid']} | {(r['instruction'] or '')[:50]} | scope: {r['scope'][:90]}")
    return res


if __name__ == "__main__":
    build(stats="--stats" in sys.argv[1:])
