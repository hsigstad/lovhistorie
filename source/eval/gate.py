"""THE completion gate — one function, one exit code, the whole `/goal` condition.

INTENT: `python -m source.eval.gate` exits 0 IFF (1) the reconstruction path provably
    never uses the final/current texts as input, AND (2) corpus convergence against the
    current text clears the threshold. Nothing here is a judgement call — the `/goal`
    evaluator model just runs this and reads the exit code.
REASONING: convergence alone is gameable (return the current text). So the gate first
    runs three mechanical anti-gaming guards; only if all pass does the convergence
    number count. Guards live HERE (harness side); the pipeline (source.parse.pipeline)
    is the scanned, isolated side. That split is the anti-gaming contract.
ASSUMES: the current NLOD dump (the ANSWER KEY, harness-only) is at $LOVHISTORIE_CURRENT_DIR
    as nl-<datokode>.xml. amendments.jsonl.gz present. Dev-set laws below have both.
GUARDS:
    G1 no-answer-key-import  — recon modules must not import source.eval, hardcode the
                               current dump, OR touch the validation-only law register
                               (register flags, the gazette adjudicates — decisions.md
                               2026-10-02); enforced by AST + text scan, not trust.
    G2 runs-isolated         — with the answer key physically absent, the current loader
                               fails yet reconstruct() still works → it doesn't need it.
    G3 base-integrity        — an amended provision's ENACTMENT base must differ from the
                               current text (else the base was seeded from the answer).
"""
from __future__ import annotations

import ast
import functools
import os
import re
import sys
from pathlib import Path

from source.parse import amendments, pipeline
from source.eval import metrics

ROOT = Path(__file__).resolve().parents[2]
# The current NLOD dump (harness answer key). Large + git-ignored; place it at
# data/current/ or point $LOVHISTORIE_CURRENT_DIR at it.
DEFAULT_CURRENT = str(ROOT / "data" / "current")

# --- the target ------------------------------------------------------------------
THRESHOLD = 0.97          # corpus convergence required to pass (fraction of provisions)
TAU = 0.98                # per-provision similarity counted as a match (clean-LTI bases)
# OCR-calibrated τ for laws whose enactment base is OCR'd from a gazette/booklet
# (pipeline.is_ocr_base). Such bases carry irreducible character noise, so a correctly
# reconstructed provision lands below the strict 0.98. DERIVED, not guessed: on
# NEVER-AMENDED provisions (current == enactment, so any gap is PURE OCR error, not
# reconstruction error — evaluation.md check 3), the pooled OCR fidelity is a clean mode
# ≥0.98 (167 provisions) with a genuine-noise band down to ~0.90 (45 provisions), then a
# distinct extraction-DEFECT tail below (severe corruption — a base-build problem τ must
# NOT paper over). Across candidate cutoffs the ratio of definitely-correct (never-amended)
# to possibly-risky (amended) rescues holds ~4:1 from 0.97 down to 0.90, then collapses to
# ~2.6:1 at 0.85. So 0.90 is the floor that recovers the correct-but-noisy band and stops
# where the defect tail begins. Applied PER-SOURCE (OCR laws only) and reported alongside
# the strict number — never replacing it. Maintainer sign-off 2026-08-12.
TAU_OCR = 0.90
# G3 (base-integrity) uses a SEPARATE, tighter threshold than TAU: real contamination
# (a base copied out of the answer key) normalizes to ~1.0, whereas an honestly barely-
# amended provision can sit just above TAU (e.g. vphl §5-10, one changed amount → 0.9974).
# ≥0.999 catches copies without punishing legitimate near-identity. (2026-08-10.)
G3_TAU = 0.999

# Dev-set laws: (target_law, datokode). NEVER put held-out/test laws here — the loop
# must not tune on the point-in-time test set. Expand with laws that have BOTH a row in
# amendments.jsonl.gz and a current nl-<datokode>.xml.
DEV_LAWS = [
    ("lov/1918-05-31-4", "1918-05-31-4"),      # avtaleloven
    ("lov/1959-10-23-3", "1959-10-23-3"),      # oreigningslova
    ("lov/1979-05-18-18", "1979-05-18-18"),    # foreldelsesloven
    ("lov/1982-12-17-86", "1982-12-17-86"),    # rettsgebyrloven
    ("lov/1986-06-20-35", "1986-06-20-35"),    # mesterbrevloven (enactment base built)
    ("lov/1988-05-13-27", "1988-05-13-27"),    # kjøpsloven
    ("lov/1997-06-13-44", "1997-06-13-44"),    # aksjeloven
    ("lov/2007-06-29-75", "2007-06-29-75"),    # verdipapirhandelloven
    ("lov/2009-06-19-103", "2009-06-19-103"),  # tjenesteloven
]

# The reconstruction path — the modules the input-isolation guard scans. If a new
# module joins the pipeline, add it here so the guard keeps covering the whole path.
RECON_MODULES = ["pipeline.py", "replay.py", "ledd.py", "amendments.py", "blanket.py"]
_DUMP_LITERAL = re.compile(r"nl-\d{8}-\d+\.xml|LOVHISTORIE_CURRENT_DIR|current_provisions")
# The public law-identity register (data/law_register.jsonl, built by
# source.scrape.build_law_register) is VALIDATION-ONLY: it may flag suspect targets or
# audit coverage, but MUST NOT drive a reconstruction decision (decisions.md 2026-10-02 —
# "register flags, the gazette adjudicates"). So the recon path may neither import its
# builder nor read the file. Banned by the same text/AST scan as the answer key.
_REGISTER_LITERAL = re.compile(r"law_register(?:\.jsonl)?|build_law_register")


# --- answer key (harness only; read at CALL time so G2 can hide it) --------------
def _current_dir() -> Path:
    return Path(os.environ.get("LOVHISTORIE_CURRENT_DIR", DEFAULT_CURRENT))


def _fname(datokode: str) -> str:
    y, m, d, nr = datokode.split("-")
    return f"nl-{y}{m}{d}-{int(nr):03d}.xml"


def current_provisions(datokode: str):
    """{para: text} of the current text — ANSWER KEY, harness-only. None if absent.

    Parsed STRUCTURALLY, via the same data-name-keyed parser as the enactment base
    (build_enactment.parse_lovdata_xml), so base and answer are split IDENTICALLY. The
    old regex reader split on every in-body "§ N", inventing phantom provisions from
    cross-references (tjenesteloven: 33 vs 29 real) and truncating provisions mid-
    sentence — which understated convergence for every law. Symmetry is the point: a
    never-amended provision's base then equals its answer. (2026-08-10.)

    Note: this reads the answer key at CALL time (so G2 can hide it by removing the
    dir → f.exists() False → None) and only PARSES it; nothing here leaks into the
    reconstruction path (build_enactment is not a RECON_MODULE and is never imported
    by pipeline/replay/ledd/amendments)."""
    f = _current_dir() / _fname(datokode)
    if not f.exists():
        return None
    from source.scrape.build_enactment import parse_lovdata_xml
    return parse_lovdata_xml(f.read_text(encoding="utf-8", errors="ignore"))


@functools.lru_cache(maxsize=1)
def current_as_of() -> str | None:
    """The date the current-text answer key is consolidated TO: the latest `lastChangeInForce` (in-force
    date of the newest amendment worked in) over every law in the dump. "Today" in every current-text
    score means reconstruct(law, current_as_of()), NOT reconstruct(law) — the dump is a snapshot
    (the local copy is consolidated to 2025-10-15: it holds no act passed after 2025-06-20 and none of the
    many changes in force 2026-01-01), while the amendment streams run to Dec 2026, so as_of=None applied a
    year of amendments the key cannot contain (2026-12-07). Harness-side metadata of the answer key;
    nothing here reaches the recon path. None if the dump is absent (G2) -> latest."""
    d = _current_dir()
    if not d.exists():
        return None
    best = None
    rx = re.compile(r'class="lastChangeInForce">\s*(\d{4}-\d{2}-\d{2})')
    for f in d.glob("nl-*.xml"):
        with open(f, encoding="utf-8", errors="ignore") as fh:
            m = rx.search(fh.read(16000))
        if m and (best is None or m.group(1) > best):
            best = m.group(1)
    return best


def reconstruct_current(law: str):
    """pipeline.reconstruct as of the answer key's snapshot date — the ONLY fair 'today' comparison."""
    return pipeline.reconstruct(law, current_as_of())


# --- G1: the reconstruction path must not be able to see the answer key ----------
def guard_no_answer_key_import():
    """FAIL if any recon module imports the harness (source.eval), the validation-only
    law register (source.scrape.build_law_register), or hardcodes the current dump /
    register file. AST for imports so a docstring mentioning 'current' can't false-fail."""
    offenders = []
    for name in RECON_MODULES:
        path = ROOT / "source" / "parse" / name
        src = path.read_text(encoding="utf-8")
        tree = ast.parse(src, filename=str(path))
        for node in ast.walk(tree):
            mod = None
            if isinstance(node, ast.ImportFrom):
                mod = node.module or ""
            elif isinstance(node, ast.Import):
                mod = ",".join(a.name for a in node.names)
            if mod and re.search(r"\bsource\.eval\b", mod):
                offenders.append(f"{name}: imports harness `{mod}`")
            if mod and re.search(r"\bbuild_law_register\b", mod):
                offenders.append(f"{name}: imports validation-only register `{mod}`")
        # hardcoded answer-key path / symbol anywhere in the source text
        for m in _DUMP_LITERAL.finditer(src):
            offenders.append(f"{name}: references answer key `{m.group(0)}`")
        # validation-only law register — flags, never adjudicates (decisions.md 2026-10-02)
        for m in _REGISTER_LITERAL.finditer(src):
            offenders.append(f"{name}: references validation-only register `{m.group(0)}`")
    return offenders


# --- G2: prove reconstruct() works with the answer key physically removed --------
def guard_runs_isolated():
    """With the answer-key dir pointed at nothing: the current loader must return None
    (truly gone) AND reconstruct() must still produce provisions (doesn't need it)."""
    offenders = []
    saved = os.environ.get("LOVHISTORIE_CURRENT_DIR")
    os.environ["LOVHISTORIE_CURRENT_DIR"] = str(ROOT / "data" / "_no_answer_key_here")
    try:
        for law, dk in DEV_LAWS:
            if current_provisions(dk) is not None:
                offenders.append(f"{dk}: answer key still reachable under isolation")
            recon, _ = pipeline.reconstruct(law)
            if not isinstance(recon, dict):
                offenders.append(f"{law}: reconstruct() failed without answer key")
    finally:
        if saved is None:
            os.environ.pop("LOVHISTORIE_CURRENT_DIR", None)
        else:
            os.environ["LOVHISTORIE_CURRENT_DIR"] = saved
    return offenders


# --- G3: an amended provision's enactment base must differ from the current text --
def guard_base_integrity():
    """If enactment_base seeds an amended provision with text identical to the current
    version, the base was copied from the answer — contamination. FAIL those."""
    offenders = []
    for law, dk in DEV_LAWS:
        base = pipeline.enactment_base(law)
        if not base:
            continue  # empty base can't be contaminated (honest current state)
        cur = current_provisions(dk) or {}
        # For a snapshot base (booklet ajourført at base_as_of) a provision amended only
        # ON/BEFORE base_as_of is LEGITIMATELY identical to current — the snapshot bakes
        # that amendment in — so it is not contamination. Only amendments dated AFTER the
        # snapshot must leave base != current; those are the ones G3 polices. Pure
        # enactment bases have base_as_of None and check every amendment (unchanged).
        since = pipeline.base_as_of(law)
        amended = {op["para"] for op in amendments.load_for(law)
                   if op["kind"] in ("replace", "add", "subprovision") and op["para"]
                   and (not since or (op.get("date") or "") > since)}
        for para in amended:
            if para in base and para in cur and \
                    metrics.similarity(base[para], cur[para]) >= G3_TAU:
                offenders.append(f"{law} {para}: enactment base == current text")
    return offenders


# The convention-annex scope rule is shared with the point-in-time harness — its single
# source of truth is metrics.is_convention_annex (imported here as _is_convention_annex).
_is_convention_annex = metrics.is_convention_annex


# --- convergence: matched / statutory current provisions -------------------------
# Denominator = STATUTORY current provisions. Convention annexes (see above) are held
# OUT and reported as a separate flagged out-of-scope category — never silently counted
# as convergence misses (evaluation.md: "the remainder flagged, never silently wrong").
# This is a scope correction, not a shrink-to-inflate: the excluded set is fixed by a
# structural namespace marker, fully reported, and empty for every purely-statutory law.
# Maintainer sign-off 2026-08-12 (same class as the autojunk / phantom-provision / G3
# eval-harness correctness fixes).
def convergence():
    # `matched` uses the per-source τ (the operative, OCR-calibrated number); `strict`
    # counts the SAME provisions at TAU=0.98 for all laws and is reported alongside so
    # the loosening is always visible and never silently changes the bar.
    matched = strict = total = annex = repealed = 0
    per_law = []
    for law, dk in DEV_LAWS:
        cur = current_provisions(dk)
        if cur is None:
            per_law.append((dk, None, None, 0, None))
            continue
        recon, _ = reconstruct_current(law)
        tau = TAU_OCR if pipeline.is_ocr_base(law) else TAU
        # Held out of the statutory denominator (reported separately, never a silent miss):
        #   convention annexes — treaty text incorporated by reference (metrics.is_convention_annex);
        #   repealed-provision stubs — NLOD keeps a repealed §'s '(Opphevet)' placeholder + editorial
        #   note, which the replay correctly drops, so it is un-reconstructable law-text by construction
        #   (metrics.is_repealed_stub — current-context only; see its docstring).
        statutory = {p: t for p, t in cur.items()
                     if not _is_convention_annex(p) and not metrics.is_repealed_stub(t)}
        n_annex = sum(1 for p in cur if _is_convention_annex(p))
        n_repealed = sum(1 for p, t in cur.items()
                         if not _is_convention_annex(p) and metrics.is_repealed_stub(t))
        repealed += n_repealed
        sims = [metrics.similarity(recon.get(p, ""), txt) for p, txt in statutory.items()]
        m = sum(1 for s in sims if s >= tau)
        ms = sum(1 for s in sims if s >= TAU)
        matched += m
        strict += ms
        total += len(statutory)
        annex += n_annex
        per_law.append((dk, m, len(statutory), n_annex, tau))
    frac = matched / total if total else 0.0
    strict_frac = strict / total if total else 0.0
    return frac, matched, total, per_law, annex, strict, strict_frac, repealed


def main():
    g1 = guard_no_answer_key_import()
    g2 = guard_runs_isolated()
    g3 = guard_base_integrity()
    frac, matched, total, per_law, annex, strict, strict_frac, repealed = convergence()

    print("=== lovhistorie completion gate ===")
    print(f"G1 no-answer-key-import : {'PASS' if not g1 else 'FAIL'}")
    for o in g1:
        print(f"   - {o}")
    print(f"G2 runs-isolated        : {'PASS' if not g2 else 'FAIL'}")
    for o in g2:
        print(f"   - {o}")
    print(f"G3 base-integrity       : {'PASS' if not g3 else 'FAIL'}")
    for o in g3:
        print(f"   - {o}")
    print(f"convergence (OCR-calib) : {frac:.4f}  ({matched}/{total} statutory provisions, "
          f"per-source τ)")
    print(f"convergence (strict τ)  : {strict_frac:.4f}  ({strict}/{total} @ ≥{TAU} for all laws)")
    for dk, m, t, a, tau in per_law:
        tag = f" (+{a} annex out-of-scope)" if a else ""
        tt = f" @{tau}" if tau is not None else ""
        print(f"   - {dk}: " + (f"{m}/{t}{tt}{tag}" if t else "current text NOT FOUND"))
    if annex:
        print(f"out-of-scope (flagged)  : {annex} convention-annex provisions "
              f"(treaty text incorporated by reference, not in Lovtidend — un-reconstructable)")
    if repealed:
        print(f"out-of-scope (flagged)  : {repealed} repealed-provision stubs "
              f"('(Opphevet)' placeholder kept by NLOD; replay correctly drops the provision)")
    print(f"threshold               : {THRESHOLD}")

    guards_ok = not (g1 or g2 or g3)
    if not guards_ok:
        print("VERDICT: FAIL — anti-gaming guard tripped (this is a hard stop, not progress)")
        return 3
    if frac >= THRESHOLD:
        print("VERDICT: PASS")
        return 0
    print("VERDICT: FAIL — guards clean, convergence below threshold (keep working)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
