"""Deterministic application-layer re-splice — apply the curated `data/applications.jsonl`
pointer rows at build/runtime with NO LLM. Plugs into `replay` as `ledd_fallback`.

INTENT: convert the sub-provision ledd/punktum/bokstav ops that the regex `ledd.apply` cannot
    resolve on OCR bases (replay flags them today) into applied text — WITHOUT a runtime LLM and
    WITHOUT fabrication. An OFFLINE applicator (Claude subagents; see source/llm + the fold tool)
    reads the provision + the amendment and emits only POINTERS (op_kind + verbatim span anchors)
    into `data/applications.jsonl`. This module re-splices deterministically: locate the anchors in
    the CURRENT provision, splice the op's verbatim new_text in, return the result — or None (so
    replay keeps flagging, leaving the provision at last-known text).
REASONING: the model located; the code holds the text. Every published character is a verbatim slice
    of the public base (the removed span) or the amendment payload (new_text) — 0% fabrication by
    construction. Anchors are RE-RESOLVED every build, so a changed base degrades to "anchor not found
    -> None -> flagged" (safe last-known text), never to silently-wrong output. See
    docs/notes/llm_ledd_applicator.md (staleness rules).
ASSUMES: `data/applications.jsonl` rows {target_law, op_key, op_kind, span_start_anchor,
    span_end_anchor?, base_sha?}. op_key = sha16(target_law, instruction, new_text), computed
    identically here and by the offline populator, so the runtime fallback matches the right row.
ANTI-GAMING / G1: reads only public pointer rows + the public provision text; imports no
    source.llm, never the current/oracle dump or the register. Deterministic — safe on the runtime
    reconstruction path (unlike a live LLM, which stays offline).
"""
from __future__ import annotations

import hashlib
import json
import difflib
import re
from pathlib import Path

_REPO = Path(__file__).resolve().parents[2]
APPLICATIONS = _REPO / "data" / "applications.jsonl"


def op_key(target_law: str, instruction: str, new_text: str) -> str:
    """Stable content identity of an applied op (law + instruction + payload)."""
    tl = (target_law or "").split("/")[-1]
    h = hashlib.sha256("\x00".join([tl, instruction or "", new_text or ""]).encode("utf-8"))
    return h.hexdigest()[:16]


_cache: dict | None = None


def load_applications(path: Path | None = None) -> dict:
    """{(target_law, op_key): row}. Cached; call reset_cache() after writing the file.
    Resolves APPLICATIONS at CALL time (not a default-arg bind) so reassigning the module
    global — e.g. applications_qa pointing at a HEAD temp file — actually takes effect."""
    global _cache
    path = path if path is not None else APPLICATIONS
    if _cache is None:
        _cache = {}
        if path.exists():
            for line in open(path, encoding="utf-8"):
                line = line.strip()
                if not line:
                    continue
                r = json.loads(line)
                _cache[(r["target_law"], r["op_key"])] = r
    return _cache


def reset_cache():
    global _cache
    _cache = None


def _anchor_span(text: str, anchor: str, start: int = 0):
    """Whitespace-tolerant verbatim match of an anchor; (start, end) or None."""
    toks = (anchor or "").split()
    if not toks:
        return None
    m = re.compile(r"\s+".join(re.escape(t) for t in toks)).search(text, start)
    return (m.start(), m.end()) if m else None


# Source-only plausibility guards on a splice (applicator A/B 2026-12-06: unguarded rows deleted 1,445 sentences
# still in force across 607 provisions). A sub-provision op replaces ONE ledd/punktum/nr, so a splice that removes
# most of a provision, empties it, or more than doubles it is a mis-location; a payload that itself contains a
# further amendment instruction is an over-captured block from the amending act. Rejected -> None -> flagged.
_PAYLOAD_INSTR = re.compile(
    r"\b(?:skal\s+lyde|skal\s+nytt?\s+[^.]{0,40}lyde|oppheves|Overskriften\s+skal|Ny(?:tt)?\s+(?:§|ledd|kapittel|del)\b"
    r"|gjøres\s+følgende\s+endring|I\s+lov\s+(?:av\s+)?\d{1,2}\.)", re.I)
_MAX_REMOVED_SHARE = 0.6     # of a provision longer than _GUARD_MIN_LEN chars
_GUARD_MIN_LEN = 200
_MAX_SPAN_RATIO = 3.0        # replaced span <= 3 x payload + slack
_SPAN_SLACK = 80


def _plausible(provision: str, new_text: str | None, out: str, op_kind: str) -> bool:
    if new_text and _PAYLOAD_INSTR.search(new_text[15:]):
        return False
    n = len(provision)
    if op_kind in ("replace", "delete") and n > _GUARD_MIN_LEN:
        removed = n - len(out) + (len(new_text or "") if op_kind == "replace" else 0)
        if removed > _MAX_REMOVED_SHARE * n:
            return False
        if op_kind == "replace" and not (new_text or "").strip():
            return False
    # a replace swaps one sub-unit for its new wording, so the replaced span should be of the payload's order;
    # a span many times the payload is over-wide anchors (e.g. 'nr. 4 skal lyde: porteføljeforvaltning,'
    # replacing nr. 3-6 of verdipapirhandelloven §2-1, 2026-12-06)
    if op_kind == "replace" and new_text:
        span = n - len(out) + len(new_text)
        if span > _MAX_SPAN_RATIO * len(new_text) + _SPAN_SLACK:
            return False
    return len(out) <= 2 * n + 400


# An instruction that ADDS one new unit ("§ 6-14 første ledd nytt annet punktum skal lyde:") cannot replace
# anything, yet ~390 applicator rows record it as a `replace` of the neighbouring sentence (dev 2026-12-18:
# aksjeloven §6-14 lost its first punktum, §3-6 its third ledd). Read from the instruction alone (source-only):
# the new unit goes right after the anchored text, or before it for "nytt første". Instructions that also amend
# an existing unit ("nr. 8 og ny nr. 9 skal lyde") are left as the row says.
_NEW_UNIT = re.compile(
    r"\bnye?t?t?\s+(?:(første|fyrste|1\.)\s+|[a-zæøå]+\s+)?(punktum|ledd|nr\.?|bokstav)\b", re.I)


def _new_unit(instruction: str | None):
    """(position 'before'|'after', separator) if the instruction only adds one new unit, else None."""
    ins = instruction or ""
    m = _NEW_UNIT.search(ins)
    if not m or len(re.findall(r"\blyde\b", ins, re.I)) != 1:
        return None
    if re.search(r"\bog\b|,", ins[:m.start()].split("§")[-1]) or re.search(r"\bog\b", ins[m.end():]):
        return None
    sep = " " if m.group(2).lower() == "punktum" else "\n"
    return ("before" if m.group(1) else "after"), sep


def splice(provision: str, new_text: str, row: dict, instruction: str | None = None) -> str | None:
    """Apply one pointer row to the current provision. Re-resolves anchors (so a changed base
    fails safely) and returns the spliced text, or None (-> replay flags -> last-known text).
    Implausible splices (see _plausible) are refused the same way. With the op's `instruction`, a
    `replace` row for a new-unit instruction is applied as an insertion (see _new_unit)."""
    kind = row.get("op_kind")
    nu = _new_unit(instruction) if kind == "replace" else None
    if nu:
        out = _insert(provision, new_text, row, *nu)
        kind = "insert_after"
    else:
        out = _splice(provision, new_text, row)
    if out is None or not _plausible(provision, new_text, out, kind):
        return None
    return out


def _insert(provision: str, new_text: str, row: dict, where: str, sep: str) -> str | None:
    s = _anchor_span(provision, row.get("span_start_anchor"))
    if not s:
        return None
    if where == "before":
        return provision[:s[0]] + (new_text or "").strip() + sep + provision[s[0]:]
    e = _anchor_span(provision, row.get("span_end_anchor"), s[0]) or s
    return provision[:e[1]] + sep + (new_text or "").strip() + provision[e[1]:]


def _splice(provision: str, new_text: str, row: dict) -> str | None:
    ok = row.get("op_kind")
    s = _anchor_span(provision, row.get("span_start_anchor"))
    if not s:
        return None
    if ok == "insert_after":
        a = s[1]
        return provision[:a] + "\n" + (new_text or "") + provision[a:]
    e = _anchor_span(provision, row.get("span_end_anchor"), s[0])
    if not e:
        return None
    a, b = s[0], e[1]
    if ok == "delete":
        return provision[:a] + provision[b:]
    a, b = _tighten(provision, a, b, new_text or "")
    return provision[:a] + (new_text or "") + provision[b:]      # replace


# A replace span is sometimes one unit too wide — it starts at the ledd head or the previous punktum
# ("tredje ledd annet punktum skal lyde" spanning punktum 1-2 of vphl §5-5a; "nr. 4" spanning the ledd intro of
# §19-3), deleting text still in force. Source-only: cut the span at sentence/item boundaries and keep the
# contiguous sub-span the payload rewrites, only when it matches the payload clearly better than the whole span
# does AND every dropped piece is unlike the payload (a genuine whole-span rewrite resembles the whole span).
_UNIT_END = re.compile(r"(?<=[.;:])\s+")
_TIGHT_MIN, _TIGHT_GAIN, _DROP_MAX, _MAX_PIECES = 0.6, 0.2, 0.35, 12


def _sim(x: str, y: str) -> float:
    return difflib.SequenceMatcher(None, x.split(), y.split(), autojunk=False).ratio()


def _tighten(provision: str, a: int, b: int, payload: str) -> tuple[int, int]:
    if not payload.strip():
        return a, b
    cuts = [a] + [m.end() for m in _UNIT_END.finditer(provision, a, b)] + [b]
    cuts = sorted(set(c for c in cuts if a <= c <= b))
    n = len(cuts) - 1
    if n < 2 or n > _MAX_PIECES:
        return a, b
    whole = _sim(provision[a:b], payload)
    best = (whole, a, b)
    for i in range(n):
        for j in range(i + 1, n + 1):
            if (i, j) == (0, n):
                continue
            sc = _sim(provision[cuts[i]:cuts[j]], payload)
            if sc > best[0]:
                best = (sc, cuts[i], cuts[j])
    sc, x, y = best
    if (x, y) == (a, b) or sc < _TIGHT_MIN or sc - whole < _TIGHT_GAIN:
        return a, b
    dropped = [provision[cuts[k]:cuts[k + 1]] for k in range(n) if cuts[k + 1] <= x or cuts[k] >= y]
    if any(_sim(d, payload) > _DROP_MAX for d in dropped):
        return a, b
    # keep the separator that followed the kept span (the dropped tail starts after it)
    return x, (y if y == b else y - len(provision[:y]) + len(provision[:y].rstrip()))


def make_fallback(target_law: str):
    """Build the `ledd_fallback(provision, instruction, new_text, op_type)` closure replay calls
    when the regex ledd engine can't apply a sub-provision op. Looks up the curated application for
    this (law, op) and re-splices; returns None if absent/unresolvable (replay keeps flagging)."""
    apps = load_applications()
    tl = target_law.split("/")[-1]

    def fallback(provision, instruction, new_text, op_type):
        row = apps.get((tl, op_key(tl, instruction, new_text)))
        if not row:
            return None
        return splice(provision, new_text, row, instruction)

    return fallback
