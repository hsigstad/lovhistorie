# Done

## 2026-12-18 — Applicator: tighten over-wide replace spans (dev 584 -> 587)

- `ledd_apply._tighten`: a `replace` span is cut at sentence/item boundaries ([.;:] + space) and narrowed to the
  contiguous sub-span the payload rewrites, only if that sub-span matches the payload ≥0.6 (word-level difflib),
  beats the whole span by ≥0.2, and every dropped piece is ≤0.35 similar to the payload. Source-only (no eval import).
- **Dev gate 584 -> 587** (strict 504 -> 506): oreigningslova +1, rettsgebyr +1, vphl +1. **Corpus** vs previous:
  123 better / 41 worse, net **+26** over τ; 2005 gold net +1. applications_qa fired unchanged (3,463), orphans 22.
- Losses inspected (`scratchpad/applicator_tighten_probe.py <dk> <§>`): helsetilsynsloven-type cases are tightening
  RESCUING a splice the plausibility guard used to refuse, whose amendment the 2025-10 key doesn't hold yet (a dating
  residual, not a tightening error); sjøloven §91 is a real loss — the heading shares a piece with the first punktum
  and a later op then lands garbled. Candidate follow-up: treat the heading as its own piece.

## 2026-12-18 — Applicator: new-unit instructions inserted, not replaced (dev 579 -> 584)

- ~390 applicator rows record "… nytt annet punktum skal lyde:" (adds ONE new unit) as a `replace` of the
  neighbouring sentence — aksjeloven §6-14 lost its first punktum, §3-6 its third ledd. `ledd_apply.splice` now takes
  the op's instruction and, when it only adds a new unit (`_new_unit`: no "og"/list in the address, one "lyde"),
  inserts after the anchored text (before it for "nytt første"; " " for punktum, newline otherwise). Source-only.
- **Dev gate 579 -> 584** (strict 500 -> 504); aksjeloven 187 -> 190. **Corpus** vs previous applicator: 92 better / 57
  worse, net **+20** over τ; 2005 gold +4. Applicator vs off now net +108 (today), +7 (2005).
  (`scratchpad/applicator_nytt_scan.py`, `applicator_ab_compare.py`, `applicator_loss_rows.py`.)
- Remaining dev loss classes: wrong ledd picked (rettsgebyr §5b fjerde ledd -> anchored the third); span one unit too
  wide (vphl §5-5a, §19-3: span starts at the ledd head); stale anchors after an earlier op rewrote the sentence
  (rettsgebyr §11, 2017 op no longer resolves) -> needs a dev fixpoint re-extract (gpt-4.1, cents).

## 2026-12-18 — Applicator re-measured after the in-force dating fix: dev loss gone, corpus net up

- **Corpus A/B** (`scratchpad/applicator_ab.py`, now scored `as_of` the answer-key snapshot; 151 laws with rows, 9,285
  provisions): vs today 849 better / 412 worse, net **+88** over τ (+150/−62), mean **+0.71pp** (was +62 / 476 worse /
  +0.59pp on 12-06). vs 2005 CD gold still ~neutral (net +3, +0.11pp).
- **Dev set WITH applicator rows** (cached gpt-4.1 results in `scratchpad/apply_dev/` re-folded into a TEMP copy via
  `scratchpad/applicator_fold_dev.py`, +225 rows; no LLM spend): gate **579 = 579** (was 573 vs 577 before the dating
  fix), strict τ 496 -> **500**, 59 provisions change (35 better / 24 worse, mean +0.028). Over-τ: +7 / −7.
  (`scratchpad/applicator_dev_diff.py` lists them.) The 2026-02-06 not-yet-in-force losses are gone.
- **Remaining dev losses = residual mis-location (class 3), not dating:** rettsgebyr §5b and aksjeloven §3-6 lose a
  sentence/ledd to an over-wide span; aksjeloven §6-14 REPLACES (1) first sentence instead of inserting after it;
  rettsgebyr §11 gets a later wording (namsfogd/politistasjonssjef) the key doesn't have; vphl §5-5a, §19-3 small drift.
- Dev rows NOT committed — whether dev may carry applicator rows is HS's call (todo).

## 2026-12-07 — In-force dating + answer-key snapshot + mis-filed stream ops (committed 2026-12-18)

- **Ops dated by IN-FORCE date, not passage date** (`pipeline._in_force`, from `data/inforce.jsonl.gz` built by
  `source.parse.inforce`). The in-force trigger matcher now catches "Ikrafttredelse av lov …" and multi-act titles
  (old matcher missed ~40% of resolutions). Deferred acts with no trigger are flagged `pending` in replay, not applied.
- **Corpus amending-act datokodes normalised** (`_act_datokode`): ~25% of segment rows had raw 'LOV-…' / date-only /
  gazette-heading forms that sorted ops out of order.
- **"Today" = the answer key's snapshot** (`gate.current_as_of`, latest `lastChangeInForce` in the dump, 2025-10-15);
  every current-text scorer (gate, harness, status, loss_breakdown, convergence_corpus) reconstructs as of it.
- **Mis-filed stream ops dropped** (`source/scrape/verify_stream_targets.py` -> `data/stream_target_mismatch.jsonl.gz`,
  296 rows, derived/gitignored): upstream parser carried a previous scope over unreadable scope lines (2005-06-17-84
  put rettsgebyrloven §11 text into oreigningslova §11).
- **Result:** dev gate 577 -> **579**/829 (0.698), guards PASS; corpus loss_breakdown 11,874 -> **12,099**/19,243
  (61.7% -> 62.9%); applied-wrong 1,174 -> 1,020, applied-ocr-noise 833 -> 757.

## 2026-12-06 — Applicator audit: coin-flip unguarded -> guarded net-positive on the corpus

- **A/B (per provision, 151 laws with rows, `scratchpad/applicator_ab.py`):** unguarded, vs TODAY 1,691 provisions change —
  959 better / 732 worse, mean +0.14pp, net +23 over τ; vs the 2005-CD gold ~neutral (227/197, net +2).
- **What the edits do (`scratchpad/applicator_edits.py`, sentence-level vs today):** in-place modifications are mostly right
  (651 closer / 144 further), but splices DELETED 1,445 sentences still in force across 607 provisions. Mechanisms:
  over-wide anchors wiping most of a § (558->0, 1266->65), payloads over-captured into the next instruction (527->4000
  chars, 'Etter § 93 skal ny del V lyde'), MIS-FILED ops ('§lO-9 …' filed under aksjeloven §2-19; '§ 5-7 a' under
  §5-7), and a 22-char 'nr. 4' payload replacing nr. 3-6 of verdipapirhandelloven §2-1 (anchors spanning 4 items).
  Refuted: double application (payload already present) explains 1 of 13 dev losses.
- **Fixes (source-only, runtime):** `replay.misfiled()` — an op whose instruction names a different § (OCR-digit
  normalised; 'i' treated as the preposition) never reaches the applications fallback. `ledd_apply._plausible()` —
  refuse a splice that removes >60% of a >200-char §, empties it, more than doubles it, replaces a span >3x the
  payload+80, or whose payload contains a further amendment instruction. loss_breakdown now uses `replay.misfiled`.
- **Result:** corpus vs today +0.59pp, better 835 / worse 476, net **+62** over τ (was +23); 2005 gold unchanged (net +2).
  applications_qa fired 4,557 -> 3,302 (the refused splices now flag), orphans 0. Corpus convergence mean 0.810->0.811,
  median 0.873->0.876; loss_breakdown --corpus 11,874/19,243 (applied-wrong 1,393->1,174). Dev gate unchanged 577 (dev
  laws carry no rows); WITH the dev rows it is 573 (was 570) — still below 577, so dev stays excluded. Two of the
  remaining dev losses are 2026-02-06 acts not yet in force in the 2026-08 dump (pipeline dating gap -> todo).

## 2026-12-06 — Dev-law cutover: legacy streams retired, gate re-baselined 602 -> 577

- HS chose "cut over at 577" (decisions.md 2026-12-06). Measured first: dropping the 5 dev-only streams -> 577;
  each stream added back alone: pointer_ops 596 (+19), applied_ops 584, omnibus 583, llm_amendments 578,
  gazette_recovered 577. Per-law at 577: rettsgebyr 17->8 and 1986-06-20-35 8->4 carry most of the loss.
- Applicator on the dev laws (285 rows, fixpoint) made it WORSE: 577 -> 570 -> rows discarded; dev skip kept.
- Deleted `llm/{amend,apply_op,pointer_apply}.py`, `scrape/build_{applied,gazette,omnibus,pointer}.py`; pipeline
  reads only national + LTI streams (+ pre2001, segments ops, applications). Streams parked in
  `data/legacy_archive/` (gitignored). `parse/{gazette,inforce,endringslov}` re-labelled shared offline infra.
  Dev loss_breakdown regenerated (577/829: engine-gap:ledd 40%, uncaptured-amdt 22%); status.json 69.6%.
- Superseded todo entry: - [ ] **(optional) dev-laws cutover onto `segments.jsonl`** — migrate the 9 dev laws off the cached
    LTI/old `.gz` streams so the LEGACY build layer (`llm/*`, `build_{applied,gazette,omnibus,pointer}`,
    now `# LEGACY`-marked) can be physically deleted. Will re-baseline the gate — do deliberately.

## 2026-12-06 — Propagated the full corpus downstream (register, applicator, attribution)

- **Law register rebuilt from `segments.jsonl`** (ab6758d). The todo pointer was wrong — `source/eval/build_register.py`
  is the eval-only AMENDMENT register (answer key); the law register is `source/scrape/build_law_register.py`, which
  read only the legacy act-index segmentation cache. Added `collect_acts_from_segments()`: `original` = datokode with
  provision rows + an enactment heading + nr <= 200 (provision rows alone also occur for forskrifter); amend edges from
  law-targeted `amend_scope`/`amend_op`. ~Half of row `datokode` values are raw citation text ('11. april 1975 nr. 14')
  — normalised via `cite_to_datokode`; partial ones ('1. juni') dropped. **2,055 -> 3,498 laws, 0 lost;
  classification_qa target-unresolved 2,559 -> 0** (target-missing 33,599 unchanged — those are name-only cites with no
  date+nr). Gate unchanged 602/829.
- **Ledd applicator over the 128 in-force laws newly touched** (c1da452; gpt-4.1/llmkit, 0% Claude quota, ~1.5k
  cases). +1,043 verified rows across 65 laws (3,856 -> 4,899 rows; 86 -> 151 laws); the other 63 had no flagged
  sub-provision cases. applications_qa fired 3,592 -> 4,557, orphans 0; dev gate unchanged. Fixpoint loop now stops
  when a fold adds no rows (the splice-verify residue otherwise re-extracts forever). Driver: scratchpad/apply_new/run.py.
- **Corpus-wide attribution: `loss_breakdown --corpus`** (new mode; same buckets as the dev report, runtime ops via
  `pipeline.load_ops`, over the 362 `convergence_corpus` laws). 11,866/19,243 = **61.7% match**; misses: engine-gap:ledd
  24%, applied-wrong 19%, base-missing 15%, uncaptured-amdt 14%, applied-ocr-noise 12%, base-ocr-noise 9%,
  engine-gap:struct 6%. The 10-05 "~45% coverage" framing is retired — coverage (uncaptured+base-missing) is now 11.3%
  of provisions; the ledd/struct engine tail (11.7%) is the largest lever, with the known over-attribution caveat.

- **`loss_breakdown` mis-filed-op filter.** An op/flag whose instruction names a different § than its filing
  ('§ 38 b første ledd …' under §38) no longer pulls that provision into an engine-gap bucket. Effect is small —
  dev report unchanged (602/829, ledd 100), corpus ledd 1,768->1,736, struct 478->456 — and the 08-16 example
  (avtaleloven §38) has a REAL flagged 1983 '§ 38 første og annet ledd' op, so that note's "no op at all" no
  longer holds. Conclusion: the engine tail ranking is real, not an attribution artifact.
- **Number-less amendment targets resolved by date+name** (37d997a; HS chose option (a): gazette-only identities).
  `resolve_targets.py` rewritten for schema v2 — index = laws ENACTED in `segments.jsonl` titled by their own heading,
  never the register/gjeldende. Date-only fills were 0.71 precise held-out (the target's enactment is often absent and
  a same-day sibling gets picked) so every fill needs a name match covering >half the subject words; 0.5 let 'militær
  straffelov' hit the general straffelov. Final held-out precision 0.982 (593/604; several "wrong" are misprinted nrs
  in the cite — e.g. 'nr. 17 om folketrygd' 1966 is really nr. 12). 5,431 rows filled; target-missing 33,599->28,168;
  corpus convergence mean 0.810 unchanged (8 laws move ±, correct targets — partial-chain effect); dev gate 602/829.
- **Superseded todo entries moved here (2026-12-06):**
  - [ ] **Complete the HISTORICAL register (repealed laws) — the real lever is FULL-HARVEST SEGMENTATION,
    not a download.** **Segmentation half DONE 2026-12-06 (all 1877–2000 issues in `segments.jsonl`); remaining
    = rebuild the register from it (top NEXT item 1).** No free top-down source lists repealed Norwegian laws (Lovdata excludes them;
    norgeslover.no seeds from current text). The only authoritative public record of every law ever enacted
    is Norsk Lovtidend itself → segment the full NB harvest (1877–2000) bottom-up; every enacted law surfaces
    by identity. Permanent residual: pre-1877 laws (e.g. Grunnloven 1814) are outside the harvest window.
    Two-tier target resolution: in `gjeldende` = old-but-in-force (coverage gap); in neither = repealed/
    pre-window or garble.
  - [ ] **Eivind handoff (PARKED until next week, HS 2026-10-02).** Labour-market laws under-covered
    (only folketrygdloven well-covered); don't reply today. Repo self-serves once register + segments +
    classification_qa are in place. (Manudeep thread "Historiske lover (1990-tallet)"; HS promised info ~Fri,
    now deferred.)

## 2026-12-06 — Segmentation worklist EXHAUSTED: corpus 1033 issues (Friday 12-04 burn + Sun 12-06 tail)

Fri 2026-12-04 → Sun 12-06: Henrik reassigned Eivind's seg_g30–g59 (Eivind idle since 11-09), then the session burned
everything left in `friday_issue_priority.json`: Tier-3 regular tail (154), giants g31–g89 (~1,560 chunks), and the
152 zero-`skal lyde` regular issues. **668 → 1033 issues**, 0 agent errors, every giant/batch folded as its own gated
commit. ~98k tokens/giant chunk; ~3.1–3.3M tokens ≈ 1% weekly quota (Friday ≈ 46→97%; Sunday tail ≈ 5%).

- **`segments_quality report` (answer key present in the sandbox):** pre-Friday (6b20695) 106 bases scored,
  median 0.894, ≥0.5 79/106 → now 127 scored, median 0.891, ≥0.5 91/127. All 106 prior bases UNCHANGED (0 flips).
  21 newly scorable: median 0.812, 12/21 ≥0.5; weak ones are 1915–1946 enactments (base-vs-current naturally
  low for long-amended old laws — spot-check before relying on them).
- **Fold-queue deadlock (fixed):** waiters polling `pgrep -f fold_each.sh` matched each other's command lines,
  stalling folds ~1h. `scratchpad/fold_each.sh` now takes a flock (`scratchpad/.fold.lock`).

### Superseded todo entries (moved verbatim from todo.md)

- **FRIDAY SEGMENTATION — 2026-12-04 session (DONE — ALL GIANTS FOLDED):** corpus **668 -> 881 issues**. Henrik
  reassigned **Eivind's seg_g30–g59 range** to himself (Eivind idle since 2026-11-09; Henrik to inform him), then
  burned the whole giant tail g60–g89 too (prepped this session). ~1,560 giant chunks + 173 regular-issue units, 0 agent
  errors, every giant folded as its own gated commit (all gates passed). Tier-3 regular tail (skal_lyde 4..1, 154 issues)
  done in 4 batches. Calibration: ~98k tokens/giant chunk; ~3.1–3.3M tokens per 1% of weekly quota.
  - **2026-12-06: last 152 zero-`skal lyde` regular issues folded -> 1033 issues. The friday_issue_priority.json
    worklist (all 774 frozen-but-unsegmented issues) is EXHAUSTED** — every issue is now in segments.jsonl.
  - Tooling: `scratchpad/fold_each.sh <seg_gN...>` folds one giant per gated commit under a flock
    (`scratchpad/.fold.lock`) — never wait on `pgrep -f fold_each` (waiters match each other's cmdline → deadlock,
    hit this session). `burn_shard_n.js` accepts `{dir,iid,n}`. Pass FULL 32-char iids (truncated ones = wrong paths).
  - **segments_quality report (2026-12-06, run here — answer key IS present in this sandbox):** pre-Friday
    (6b20695) 106 bases scored, median 0.894, >=0.5 79/106 → now 127 scored, median 0.891, >=0.5 91/127. All 106
    previously-scored bases UNCHANGED (0 flips). 21 newly scorable laws: median 0.812, 12/21 >=0.5; the weak new
    ones are 1915–1946 enactments (e.g. 1917-12-14-17 0.000, 1940-03-15-3 0.014) — base-vs-CURRENT similarity is
    expected low for long-amended old laws, so not by itself a segmentation error; spot-check before relying on them.

- **FRIDAY SEGMENTATION — 2026-11-27 session (DONE — Henrik's range EXHAUSTED):** Recomputed missing from
  disk (`scratchpad/recompute_missing.py` — authoritative, validity-checked), then burned the whole
  remaining seg_g0–g29 tail across **7 calibrated workflows** (each sized to complete, not get cut mid-run):
  267 chunks, **0 agent errors**, ~35M subagent tokens, weekly cap hit 95% at the end (not before). Folded
  **ALL 19 giants → corpus 647→668 issues** (7 commits, each gated + LFS-pushed): g1,g2,g3,g6,g13,g14,g15,
  g17,g18,g23 → g22,g27,g4 → g24,g9,g7 → g12 → g16 → g19 → g11 → g8+g28 (after the gate fix below).
  seg_g30–g59 = **Eivind's range, untouched.** Henrik's seg_g0–g29 range is now EXHAUSTED.
  - **g8 `17055e0a` + g28 `f9f3d1dd` — RESOLVED & folded (2026-11-30, HS-approved gate fix).** They tripped
    a **latent `segments_quality` bug**: `enactment_bases()` concatenated a datokode's provision char-spans
    across ALL issues, but spans are per-issue offsets into different frozen texts, so a law enacted in two
    issues got a garbage merged base (g8 re-enacts `1958-12-12-10` yrkesskadetrygd, already in `8ccf8ae4` at
    82 provisions → folding flipped its span-set → corrupt merge → 0.639→0.486; 13 datokodes were already
    multi-issue in HEAD). **Fix (decisions.md 2026-11-30):** key each datokode's base to a SINGLE issue —
    fullest enactment, tie→smaller issue (original over bound-volume reprint), tie→issue_id. Verified: zero
    scorable bases flip, so g8 (12 new laws) + g28 (~25 new laws) bank clean; all three gates pass.
  - **NEXT FRIDAY:** Henrik's giants are done — remaining lever is (a) **Eivind's seg_g30–g59** (ranks 30+,
    ~936 chunks on disk, mostly 0/N) if the division is revisited; (b) the low-density tail g60–90
    (unprepped). Resume is cheap: recompute from disk, shard, fold per complete giant. Driver:
    `scratchpad/{recompute_missing,fold_ready}.py` + `burn_shard.js`. NB on a keyed host (data/current set)
    re-run `segments_quality report` to confirm the base-quality numbers after the enactment_bases fix.

  cidx set across all 21 Henrik giants — 8 concurrent `burn_shard.js` shards → **banked ~473 chunks
  (739 → 266 missing)**, hit the weekly cap. **Corpus stays 645 issues** — g8 `17055e0a` reached 39/39
  but its fold is **gate-blocked** (see below); every other giant is 1-16 chunks short.
  - **⚠ MISPLACED-OUTPUT BUG (recovered):** some subagents wrote their chunk to `seg_g<N>/out/` **relative
    to the repo root** instead of the absolute `scratchpad/seg_g<N>/out/` path in the prompt. 158 valid
    chunks were sitting in root-level `seg_g*/` dirs, uncounted. Merged them into scratchpad (preferring
    the valid copy where the scratchpad one was an empty 15-byte file), then removed the root dirs. Next
    week: after any burn, also sweep `seg_g*/out` at repo root, or harden `burn_shard.js` to `cd` / assert
    the absolute outfile path before writing.
  - **⚠ g8 `17055e0a` fold GATE-BLOCKED:** all 39 chunks present & valid, but `segments_quality --diff`
    rejects the fold — base `1958-12-12-10` regresses **0.639 → 0.486** (one g8 chunk mis-segments content
    touching that 1958 law's base). `classification_qa` passes (+718 target rows). NOT folded; working tree
    restored. Next session: diff which g8 chunk introduces `1958-12-12-10` base segments, fix/drop it, then
    re-fold. Do NOT force past the gate.
  - **✅ git-LFS gate CLEARED (Henrik: forward-only LFS):** `data/segments.jsonl` is now git-LFS-tracked
    (commit `f54c743`, pushed). Folds past GitHub's 100 MB limit are unblocked — new versions store as LFS
    pointers. The pre-commit `--diff` gate helpers (`_git_head_version` in `classification_qa`, `_head_file`
    in `applications_qa`) now resolve an LFS pointer by reading `.git/lfs/objects/`, so they don't need the
    git-lfs binary on PATH. **git-lfs is installed at `~/.local/bin/git-lfs` (v3.5.1), NOT system-wide** —
    any session that folds/commits/checks-out `segments.jsonl` must have `~/.local/bin` on PATH, or the
    working tree gets pointers instead of JSONL. (See `reference_git_lfs_educloud` memory + Eivind handoff.)
  - **RESUME next week (CHEAP — only the missing cidx; 400 chunks already banked under
    `scratchpad/seg_g*/out/`, durable on Educloud disk):** `scratchpad/burn_spec_resume.json` already holds
    the missing-only spec (regenerated this session). Shard it across ~8 `burn_shard.js` workflows, then
    `assemble_results.py <dir>` + `fold_append fold` each COMPLETE giant, gate + commit per giant (now
    LFS-backed). ⚠ `burn_shard.js` reports `ok:true` when an agent *returns*, NOT when the out file lands —
    always recompute missing from disk (`wf_units.json` cidx minus present `out/<iid>_<cidx>.json`), never
    trust the workflow result array, and recompute with a validity check (a 15-byte `{"segments":[]}` is
    NOT a done chunk). The 21 partial giants (densest first, banked/total; **266 missing**, post-merge):
    seg_g1 `af1db44a` 573mk 34/35 · seg_g2 `9f63b3ac` 540mk 41/47 · seg_g3 `1b3fa975` 499mk 37/42
    seg_g4 `365712be` 457mk 39/48 · seg_g6 `0e7d8748` 269mk 40/43 · seg_g7 `2b211353` 267mk 39/54
    seg_g8 `17055e0a` 244mk 39/39 (GATE-BLOCKED) · seg_g9 `15ada757` 242mk 39/52 · seg_g11 `a1014507` 238mk 2/55
    seg_g12 `0ffb6620` 238mk 25/41 · seg_g13 `d9f99fdc` 229mk 24/26 · seg_g14 `0fdfc472` 222mk 26/33
    seg_g16 `10d016a8` 206mk 6/42 · seg_g17 `603ec326` 202mk 26/33 · seg_g18 `251f4d17` 186mk 23/28
    seg_g19 `d8096f88` 130mk 1/41 · seg_g22 `01bb41a0` 93mk 28/33 · seg_g23 `156dda59` 84mk 24/32
    seg_g24 `50bfa67b` 81mk 17/28 · seg_g27 `4d0d9da3` 72mk 26/34 · seg_g28 `f9f3d1dd` 71mk 22/38
    Closest to foldable next week: g1 (1 miss), g13 (2), g6 (3), g3/g18/g22 (5), g2 (6), g14/g17 (7),
    g23/g27 (8) — several giants per shard should complete in the first wave. (g8 needs the gate fix first.)

- **FRIDAY SEGMENTATION — 2026-10-30 session (GIANTS):** Tier-1 is DONE; the 91 Tier-2 giants
  (8,889 markers ≈ 47% of all remaining amendment coverage) are the only lever left. Validated the
  giant chunk-stitch loop end-to-end on `bc9cc206` (10 chunks, 0 misses, gates pass → 637 issues),
  then launched 6 concurrent workflows over the 30 densest giants (~1,186 chunks). **Hit the weekly
  spend cap at ~21% (251/1,186 chunks done).** Salvaged the 2 giants whose every chunk landed —
  `be0218598856` (110mk) + `f180c69351ed` (78mk) — folded clean, both --diff gates pass → **639 issues**
  committed. Corpus is now **52 MB (over GitHub's 50 MB soft warning — consider git-LFS or external
  storage soon).**
  - **RESUME (cheap — only re-run the missing chunks; 174 completed chunks are banked on disk under
    `scratchpad/seg_g*/out/`, which is in-repo persistent disk, NOT /tmp):** for each partial giant,
    `python scratchpad/prep_giants.py` already wrote its `wf_units.json`; re-launch `burn_workflow.js`
    with a compact spec `[{dir,iid,n}]` — subagents skip chunks whose `out/<iid>_<cidx>.json` exists?
    NO: the workflow re-runs every unit, so to avoid re-paying, filter the spec to missing cidx only
    (or just let assemble defer until complete). Partial giants awaiting tail chunks:
    g0 `126d0417` 40/44 (634mk) · g5 `7530e26d` 41/47 (437mk) · g10 `38881a37` 46/55 (238mk) ·
    g15 `c2098e2d` 35/39 (207mk) · g21 `efa991eb` 5/28 (106mk) · g26 `6c090474` 7/36 (72mk).
  - **Also pre-staged, never launched:** giants 31–60 prepped into `scratchpad/seg_g30..59/` (+ the
    low-density tail g60–90 unprepped). Driver scripts: `scratchpad/{prep_giants,burn_workflow,assemble_results}.py/js`.
  - **NOTE for next run:** cost ran ~115k tokens/chunk; the full 91-giant burn is ~2,352 chunks ≈ 270M
    tokens — budget across multiple weekly windows, folding+committing each complete giant as it lands.

- **EIVIND HANDOFF — ACTIVE (2026-10-30):** Eivind is helping segment giants on his own Claude quota.
  Self-contained agent-followable instructions: `docs/notes/eivind_segmentation_handoff.md` (clone +
  restore `lovtidend_text.tar.gz` from `bi-dropbox:pipelines/lovhistorie/` + install hooks + run the
  loop). **Division: Henrik owns giants ranked 0–29; Eivind owns ranks 30+** (prep script skips
  Henrik's top-30 automatically, so no collision). OCR tarball is dated 2026-08-12 — Eivind's agent
  verifies it holds his giants after restore. Email drafted to him 2026-10-30.

- **FRIDAY SEGMENTATION — 2026-10-23/24 session:** corpus 384 -> 636 issues (+252) across 7 sequential
  batches (384->514) + a 5-concurrent-workflow parallel burn (514->636); ~30M+ subagent tokens.
  Finished the whole Tier-1 band (skal_lyde 22 down to 5) and a big chunk of Tier-3 (down to skal_lyde
  2). REMAINING: the un-finished units of slices seg_p4/p5/p6 (API-throttle tail at session end; low-
  value Tier-3 skal_lyde 2-3), the rest of Tier-3 (skal_lyde 1), and the 91 Tier-2 giants (>600k, need
  the chunker; ~8,889 markers = the big remaining coverage lever). RESUME (per
  friday_segmentation_worklist.md) — loop fully scripted in scratchpad/ (recreate if reset):
  SEQUENTIAL one batch: `python scratchpad/prep_batch.py <N>` ranks friday_issue_priority.json by
  skal_lyde DESC minus iids in segments.jsonl, preps + writes scratchpad/seg_batch/wf_units.json
  (prints it for Workflow args) -> run scratchpad/segment_workflow.js (one subagent per unit, each
  Writes {segments} to seg_batch/out/) -> `python scratchpad/assemble_results.py [dir]` builds
  results.json (only issues whose every chunk is present) -> `python -m source.scrape.fold_append fold
  --results scratchpad/seg_batch/results.json` -> commit data/segments.jsonl + data/segments_meta.json
  (pre-commit hook runs both --diff gates). PARALLEL burn-mode (several slices at once): `python
  scratchpad/prep_parallel.py <slice_size> <K> <exclude_csv> [start_k]` writes seg_p{start_k..}/ dirs;
  launch K segment_workflow.js runs (one per dir's wf_units.json); fold each dir as its workflow
  completes. Subagent outputs are durable on disk, so hitting the weekly limit mid-run never loses
  finished work — just re-run the un-finished units (prep recomputes remaining, so nothing double-runs).
  Anchor misses 0-3 per slice (<1.5%) are normal; empty-chunk issues are auto-deferred.
  (2026-10-17 predecessor: 318 -> 384, +66.)


- [~] **FRIDAY (also in Todoist, P1 2026-10-09): segment the remaining issues** — the ~45% coverage gap is
  the top lever. Prioritized worklist: `docs/notes/friday_segmentation_worklist.md` (292 amendment-dense
  regular issues first, then 91 giants). New prompt (`segment_prompt.py`) already tightened to cut
  spurious amend_op rows. Fold → gates → commit per the hook.
  - **DONE 2026-10-12 (see done.md): top-50-densest Tier 1 segmented, corpus 259→313** (HS ~20M-token
    cap). Pipeline now TRACKED: `source/scrape/fold_append.py` (prepare/fold around
    `fold_segmentation`, empty-chunk guard). Both one-shot + chunked paths validated; every batch gated.
  - **REMAINING: ~238 Tier-1 issues** (the sub-54-`skal_lyde` regular tail) **+ 91 Tier-2 giants.** Resume:
    rank `friday_issue_priority.json` minus current `segments.jsonl` iids (densest first), then
    `python -m source.scrape.fold_append prepare --iids …` → Workflow (one subagent per unit,
    `segment_prompt.SCHEMA`) → `fold_append fold` → gates → commit, batches of ~12. Each batch ~2-4M tokens.

- [ ] **S5 — full-corpus run POPULATES `segments.jsonl`** (not a throwaway dir), gated on S1. This is the
  deferred "clean corpus run", now re-stated against the current stack's bar (see below), not the stale
  regex-era numbers.
- [ ] **The 22 giant bound volumes (>600k chars) — SPLIT + fan out to separate agents (HS 2026-10-04).**
  Too large for one subagent context (up to 3.7M chars ≈ ~930k tokens). Plan: split each giant at
  reasonable boundaries (per-year, or at detected act-cluster gaps), hand each chunk to its own subagent,
  then stitch the anchored results back against the single frozen issue text (offsets are global, so
  chunk-local anchors still resolve via `frozen.find`). Low in-force value (old repealed laws) but needed
  for a complete historical register. Do AFTER the 121 normal issues validate the per-issue path.


> **RESUME POINT (2026-10-05, HS paused at usage limit).** Flat corpus = **253/312 small issues committed**
> (0 structural violations; base-quality median 0.947). Pipeline + chunker DONE and validated (giant
> be2815f061: one-shot 98% `other` → chunked 1.14%, gap-free). The giant + flagged chunk Workflows were
> STOPPED mid-run; scratchpad (`/tmp/.../scratchpad`) and same-session Workflow cache will NOT survive the
> reset — so resume with a clean re-run. **Remaining budget ≈ 82M tokens (42 giants) + ~5M (16 flagged).**
>
> PENDING → full ~312-issue corpus:
> - **16 flagged** (14 "missing-acts" bound volumes + 2 output-token failures) + the already-validated
>   giant → fold → ~270.
> - **42 giants** (>600k chars; the `>600k` issues in `segments.jsonl` minus be2815f061) → fold → ~312.
>
> RESUME PROCEDURE (all deterministic logic is committed in `source/`):
> 1. For each pending iid: `fold_segmentation.chunk_ranges(frozen)` → write `<iid>_<cidx>.txt` chunk files
>    + `<iid>_chk.txt` checklist (from `act_index`). Giants target=250000; the 16 flagged target=80000
>    (dense → smaller chunks, to stay under the 64k OUTPUT-token cap that failed them one-shot).
> 2. Workflow: one `general-purpose` subagent per chunk with the chunk-template (text is "a PORTION";
>    `segment_prompt`-style schema), returns `{iid, cidx, segments}`. Pass chunks compactly as `{iid,cidx}`;
>    derive paths in-script. (≤600k issues one-shot via the file-checklist path, as the 253 were done.)
> 3. `fold_segmentation.stitch_chunks(iid, chunk_results, frozen)` per issue → rows; verify tiling
>    (gap-free + verbatim), `other`%, base quality.
> 4. Append clean issues to `data/segments.jsonl` + `segments_meta.json`; re-run both gates (`--diff` now
>    gates flat-vs-flat normally); commit (pre-commit hook active).

## 2026-11-20 — Friday segmentation (giants): git-LFS gate cleared; +315 chunks banked, 0 folded (645 holds)

Friday quota burn + the long-flagged git-LFS blocker finally resolved. No corpus growth this week
(no giant completed), but the fold path is now permanently unblocked and progress is banked.

- **git-LFS migration (Henrik approved forward-only).** `data/segments.jsonl` crosses GitHub's 100 MB
  hard push limit once the giants fold in. Installed git-lfs **v3.5.1 to `~/.local/bin`** (not system;
  Educloud has no git-lfs), `git lfs track data/segments.jsonl`, committed+pushed (`f54c743`, 66 MB
  object → GitHub LFS). No history rewrite — old <100 MB blobs stay; future versions are LFS pointers.
  Patched the pre-commit `--diff` gate helpers (`classification_qa._git_head_version`,
  `applications_qa._head_file`) to resolve an LFS pointer by reading `.git/lfs/objects/` directly, so the
  gate baseline doesn't depend on the git-lfs binary being on the hook PATH. Round-trip verified
  (gate reads 14540 from the 133-byte pointer baseline). `applications.jsonl` left non-LFS (1.9 MB).
- **Burn: 8 concurrent `burn_shard.js` shards over all 21 Henrik giants, missing-cidx-only spec.**
  Banked **~473 chunks (739 → 266 missing)** before the weekly cap; ~57 M subagent tokens (8 shards × ~7 M).
  Durable under `scratchpad/seg_g*/out/`.
- **0 giants folded (corpus stays 645).** g8 `17055e0a` reached 39/39 but its fold is **gate-blocked**:
  `segments_quality --diff` rejects it because base `1958-12-12-10` regresses 0.639 → 0.486 (one g8 chunk
  mis-segments content touching that 1958 law). classification_qa passes (+718 target rows). Working tree
  restored; g8 stays banked for a chunk-level fix next session. Every other giant is 1-16 chunks short —
  first wave next week should complete several (g1 1 short, g13 2, g6 3, g3/g18/g22 5).
- **Two bugs found & handled:** (1) `burn_shard.js` reports `ok:true` when an agent *returns*, not when its
  out file lands — always recompute missing from disk with a validity check. (2) Some subagents wrote
  chunks to `seg_g*/out/` **relative to the repo root** instead of the absolute `scratchpad/` path; 158
  valid chunks were recovered from there and merged (then the root dirs removed). Both logged in `todo.md`.

## 2026-11-06/07 — Friday segmentation (giants): +3 giants to 645 issues, 21 banked-partial for next week

Resumed the Tier-2 **giant** burn (Henrik owns ranks 0-29; Eivind owns 30+). Folded 3 giants and
banked a large partial tail before the weekly cap hit mid-burn.

- **Corpus 642 -> 645 distinct issues.** Folded: `7530e26d` (437 markers, 47 chunks — a FREE fold:
  every chunk was already banked on disk from the 10-30 burn, just un-folded; commit `492aef4`),
  `efa991eb` (106 mk, 28 chunks, `e9f90d8`), `6c090474` (72 mk, 36 chunks, `db1b6ee`). All gate-clean
  (classification_qa + segments_quality --diff), pure-addition. **Henrik's block now 9/30 giants done.**
- **New driver `scratchpad/burn_shard.js`** (+ `burn_missing.js`): takes a COMPACT per-giant spec
  `[{dir,iid,cidxs}]` and runs **only the listed (missing) cidx** — derives promptfile/outfile from the
  fixed `seg_gN/` convention, so banked chunks are never re-paid (the stock `burn_workflow.js` re-expands
  all cidx 0..n-1). This is the cheap-resume primitive the todo asked for.
- **8 concurrent shard workflows** fired over all 21 remaining Henrik giants (824 missing chunks,
  ~103/shard, balanced by chunk-count). **Hit the weekly usage cap mid-burn** — each shard landed
  ~27-38 chunks before `monthly spend limit`/`429` errors. Durable-on-disk design meant zero lost work.
- **Throughput finding:** 8-9 concurrent workflows (8 cores -> 6 subagents each) saturates the
  **server-side** request limiter (`Server is temporarily limiting requests · not your usage limit`),
  so wider fan-out just adds transient holes. ~128k tokens/chunk (dense OCR in, ~55-segment partition
  out). The full 21-giant burn is ~105M tokens — more than one weekly window holds.
- **Banked-partial on disk (resume next week, CHEAP — only missing cidx):** all 21 fresh Henrik giants
  have partial `out/` chunks; **739 chunks still missing.** Densest-first: g1 `af1db44a` 21/35, g8
  `17055e0a` 12/39, g7 `2b211353` 10/54, g2 `9f63b3ac` 8/47, g4 `365712be` 7/48, g9 `15ada757` 7/52,
  ... (full table in todo.md). Resume: rebuild the compact spec from each `seg_gN/wf_units.json` minus
  present `out/` files, re-fire `burn_shard.js`, fold each complete giant.
- **git-LFS now imminent:** `segments.jsonl` is **60 MB** (over GitHub's 50 MB soft warn). Folding the
  21 banked partials next week will cross the **100 MB hard limit** — migrate to git-LFS (or external)
  before/as they fold. Flagged to Henrik; held off the history-rewrite pending his go-ahead.

## 2026-10-24 — Friday segmentation (cont.): parallel-burn to 636 issues (+122 past the 7-batch run)

Extended the 2026-10-23 run into the weekly-limit reset window. Finished the Tier-1 skal_lyde 5-6
tail and pushed well into Tier-3 (skal_lyde 4-2). Introduced a **5-concurrent-workflow burn mode**:
`prep_parallel.py <slice> <K> <exclude_csv> [start_k]` carves the ranked remainder into K
non-overlapping slices (each its own `seg_pN/` dir), then K `segment_workflow.js` runs fire at once;
each subagent Writes its `{segments}` to `seg_pN/out/` so completed work is **durable on disk** and
`assemble_results.py <dir>` only emits issues whose every chunk-unit is present (partial chunked
issues deferred, never half-folded). Post-reset the Anthropic API was heavily throttled, so completion
slowed to a trickle — but the crash-safe design meant the limit never risked finished work.

- **Corpus 514 -> 636 distinct issues** (+122 this phase; +252 over the whole Fri/Sat session from 384;
  ~61% of the 1,036-issue frozen universe, and 352/774 of the amendment-dense worklist pool). Commits:
  `3124b28`..`18ca0fb` (7 sequential batches, 384->514), then parallel burn `ce962f1` (578), `fdc4e86`
  (587), `ddbda97` (590), `a9314d2` (593), `cf5c3a4` (603), `590a307` (605), `57e1ba1` (619), `ac4d94f`
  (611→... fold order), `9fbc9c2` (629), `1fb4538` (635), `6dd3ef9` (636). Every commit gate-clean
  (classification_qa + segments_quality --diff), pure-addition.
- **Anchor misses** 0-3 per slice (<1.5%); one empty-chunk issue (651d0a5a) correctly deferred by the
  guard rather than folded with a hole.
- **Still deferred:** 2 hung units stopped at session end (671100f3 one-shot, 06f5de46 chunk-1 of 2),
  plus remaining Tier-3 (skal_lyde 1) and the 91 Tier-2 giants (the big coverage lever). Re-run via the
  scripted loop; prep recomputes "remaining" from segments.jsonl so nothing double-runs.
- **Burn-mode tooling** (scratchpad/, recreate if reset): `prep_parallel.py`, `prep_batch.py`,
  `segment_workflow.js`, `assemble_results.py`.

## 2026-10-23 — Friday segmentation: +130 issues (384 -> 514), Tier-1 >=6-`skal lyde` band essentially done

Continued the coverage-gap harvest (`docs/notes/friday_segmentation_worklist.md`). Seven gated,
pure-addition batches, densest-first by `skal_lyde` (22 down to 6); ~20M subagent tokens. Each batch:
`prep_batch.py N` -> `segment_workflow.js` (one Claude subagent per issue/chunk unit, each Writes its
`{segments}` JSON) -> `assemble_results.py` -> `fold_append fold` -> commit (pre-commit hook runs both
`--diff` gates). All 7 committed + pushed; every batch PASSED `classification_qa` + `segments_quality`
`--diff` (no structural regression; new `target-*` queue entries only, gated on common issues per
decisions.md 2026-10-05).

- **Corpus 384 -> 514 distinct issues** (+130). Rows 163,655 -> 191,622. Roughly +6,400 provisions and
  +3,440 amend_ops added across the batches. Commits: `3124b28` (b1, +12), `445ec55` (b2, +18),
  `af2336d` (b3, +20), `ff093a1` (b4, +20), `0ab9d77` (b5, +20), `d004341` (b6, +20), `18ca0fb` (b7, +20).
- **Anchor misses rare:** 0-3 per 20-issue batch (<1.5%), all within-issue; the fold's normalized
  locator drops only the unfound anchor and keeps the partition gap-free. Both one-shot and chunked
  (80k chunks) paths exercised, incl. a 537k-char 8-chunk issue (1969df1b).
- **Loop now fully scripted + reusable** under `scratchpad/` (prep_batch.py / segment_workflow.js /
  assemble_results.py) — the orchestration half that was ephemeral before. The tracked half
  (`source/scrape/fold_append.py`, `fold_segmentation.py`) is unchanged.
- **Remaining (resume pointer in todo.md):** ~37 Tier-1 at skal_lyde 5-6 (a batch-8 of 20 was launched
  but API-overload stalled it at session end — just re-run the loop), then 239 Tier-3 (1-4 markers),
  then the 91 Tier-2 giants (~8,889 markers — the largest remaining coverage lever, needs the chunker).

## 2026-10-20 — Wired in Eivind's Lovdata-HIST labour-law gold (independent dated validation; reproduces his benchmark)

Eivind shared the official Lovdata HIST consolidated text of 31 labour laws at every 1 Jan 1990-2026 (613
`exact` snapshots) via bi-dropbox-ro:Lovdata_HIST_labour_laws. Pulled to data/ground_truth/_eivind_hist/
(gitignored — Lovdata-Pro LICENSED, do-not-redistribute; kept local, never committed; NOT added to the
tracked index.csv). New tracked scorer `source/eval/hist_labour.py` reads the local gold, reconstructs each
law at each exact date, scores section-by-section; emits nothing if the gold is absent (like the other eval
entrypoints). Code tracked, texts local.
- **16 of 31 laws reconstructable here** (the rest need bases built — post-2001 from lti / pre-2001 NB gaps).
- **Our scores reproduce Eivind's**: 317 law-years / 27,084 sections -> 46.0% >=0.98, 58.3% >=0.90 vs his
  49% / 59%. Two different methods (his difflib, our char-sim) agree. Per-law pattern matches: modern laws
  high (arbeidstvisteloven 2012 0.978/91%; 2017-18 laws 0.97+), heavily-amended/older decline (statens
  pensjonskasse 1949 0.42, folketrygd 1997 0.65). build/eval/hist_labour_scores.csv (per law-year).
- This is the dated point-in-time validation we lacked, now permanent (re-run as the corpus improves).


## 2026-10-19 — Eivind benchmark + FIX: law_as_of fails loudly on missing base (was silent-partial)

Eivind Hammersmark (UiO) independently benchmarked lovhistorie (commit 090431d) against official Lovdata
HIST versions for 32 labour laws, every 1 Jan 1990-2026, section-by-section (difflib ratio, autojunk off).
This is the dated, external validation set we lacked.
- **BUG he found + FIXED here:** for a law with NO enactment base (post-2001 laws absent from a clone —
  only the 9 dev bases are tracked; the other ~433 under data/enactment/ are built locally), `law_as_of`
  did NOT return {} — it silently returned only the whole-replaced sections (arbeidstvisteloven 5 of 65),
  no warning. Fixed: `source/consume.py` `law_as_of` now RAISES LookupError when `has_base()` is false,
  with the per-law build command (`python -m source.scrape.build_enactment <dk>`; post-2001 via
  build_post2001 from lti.tar.gz). Added `consume.has_base()`. (Tested: based law OK, no-base raises.)
  Open decision (Tue 13:00 meeting): ALSO ship the 442 bases (+20M, regenerable) vs keep build-after-clone.
  Fail-loud makes build-after-clone safe, so shipping is optional convenience.
- **Benchmark (independent confirmation of our findings):** across 349 law-years, 49% of sections >=0.98,
  59% >=0.90. Few-amendment laws stay ~0.97-0.99; heavily-amended decline with unapplied-amendment count
  (folketrygdloven 649 flags by 2026 -> 0.61; sjomannsloven 1975 -> 0.23). At 0.99 residual is OCR noise.
  Matches the convergence/pit story exactly (coverage is the lever).
- **OFFER (valuable, licence-safe):** they hold Lovdata HIST for ~30 labour laws 1990-2026; licence bars
  passing texts, but they can rerun + send PER-SECTION SCORES anytime (federated validation without
  encumbering our corpus); script + output ready. Eivind also offered the HIST texts (Henrik has Lovdata
  Pro). Their pre-2001 rebuilds (arbeidsmiljøloven 1977, ferieloven) could cross-check ours.

## 2026-10-16 (cont.) — Consumer catalog rebased on today-convergence + public browser expanded to ALL laws

Acted on the re-characterization: the consumer front door and the public site now show the honest state
across every law we hold, not the 9 dev laws / 79-law 2005 subset.

- **New eval module `source/eval/convergence_corpus.py`** (`python -m source.eval.convergence_corpus` ->
  `build/eval/convergence_today_corpus.csv`): per-law char-sim of reconstruct(law, today) to the current
  NLOD text (mean + rate>=tau), over all reconstructable+scoreable laws. 328 laws; mean 0.834, median 0.892,
  151 >=0.90, 277 >=0.70. The breadth quality signal, kept separate from historical fidelity by design.
- **`source/consume.py` catalog rebased** off the 2005 oracle onto today-convergence. New schema: datokode,
  title, n_provisions, `current_fidelity`, `current_rate`, `hist_fidelity_2005` (the honesty caveat column,
  71 laws have it), ocr_base. Titles from `data/law_register.jsonl`. `reliable_laws(min_fidelity=0.85,
  metric="current")` now returns 197 laws (was 16 on the 2005 metric); >=0.90 -> 151, >=0.70 -> 277.
  `build-catalog` reads the convergence CSV. docs/reference/laws_catalog.csv regenerated (328 rows).
- **Public browser (`source/site/browser.py`) expanded from 9 dev laws to all 328** reconstructable+
  scoreable laws (18,594 provisions). Key engineering: `_reconstruct_series` does ONE date-ordered replay
  pass capturing a snapshot at every amendment date (a sub-op touches only its own provision + the op stream
  is date-sorted -> validated 0/60 mismatch on vphl), with a per-law guard that falls back to exact per-date
  reconstruct on any disagreement (undated-op laws). ~15x fewer reconstructs; full build ~45 min. Index rows
  now carry per-law `fidelity`; picker shows "<title> · N§ · X% to today" sorted best-first; a law-level
  fidelity badge (good/warn/bad >=0.90/0.70) + "N sections · enacted · OCR" line renders on load. Landing
  copy + distribution bar recomputed over the WHOLE corpus (`_corpus_dist` reads the built law JSONs);
  strict dev-set convergence kept but explicitly labelled as the 9-law gate.
- **Deploy:** `build/` is gitignored and there is no push-Action, so the site is built+deployed manually
  (laptop) — committed CODE only; the per-law data regenerates when `python -m source.site.browser` runs at
  build time. Did NOT deploy from the sandbox.

## 2026-10-16 (cont.) — Deliverable re-characterized against TODAY (not the 2005 oracle): 328 laws scoreable, 147 at >=0.90

Henrik: "measure against today's laws not 2005; does Norway not have more than 154 laws?" Both right — the
154 was the 2005-CD-oracle subset (pre-2005 laws only, the worst case), never the universe. Real numbers
(scratchpad/convergence_today_corpus.py, scoreable_laws.json, convergence_today.json):
- **Universe we hold:** 755 laws in the current NLOD dump; **5,511** laws have an amendment stream harvested;
  **507 reconstructable** (base + ops); **328 reconstructable AND have current text to score against**.
- **Convergence vs TODAY (char-sim of reconstruct(law, today) to the current NLOD text), 328 laws:** mean
  **0.813**, median **0.884**. >=0.95: **86** | >=0.90: **147** | >=0.85: 191 | >=0.80: 218 | >=0.70: 264.
  Clean-base (256): mean 0.841, median 0.915, 135 >=0.90. OCR-base (72): mean 0.714, median 0.777, 12 >=0.90.
  The >=0.90 tier (147) is 135 clean + 12 OCR. Provision-weighted rate>=tau = 0.581 over 20,114 provisions.
- **CRUCIAL framing — two different quality claims, do not collapse:**
  - **Current-text accuracy** (vs today) = BROAD (328 laws, 147 >=0.90) and PUBLISHABLE (NLOD current dump is
    public-domain). This is what most consumers need ("what does the law say now + its amendment history").
  - **Historical point-in-time fidelity** (vs a PAST date) = the project's real value-add, but today-
    convergence OVERSTATES it (the last amendment sets today's text directly; pit_coverage.md: kjøpsloven
    conv 0.92 vs pit@2005 0.48). Validated only where we hold past gold: 79 laws @2005 (mean 0.53) + vphl's
    5 HIST dates (mu 0.87). The gap between 0.813-today and 0.53-@2005 IS this overstatement, quantified.
- **Consumer implication:** the consume.py catalog (reliable_laws keyed to 2005-fidelity, 79 laws, 16 at
  >=0.7) UNDERSELLS ~4x. Rebase it on the 328-law today-convergence -> Eivind/Sungho get ~147 laws at >=0.90
  current-text + ~264 at >=0.70, with the historical-fidelity caveat flagged per law where past gold exists.
  PROPOSED, not yet built.

## 2026-10-16 (cont.) — GLOBAL today-constraint GENERALIZED to 37-law corpus + validated on PAST gold: CEILING confirmed (both gates fail the <10% bar)

Henrik: "test on a 2nd law first." No second clean-base law has multiple Lovdata-Pro HIST dates (vphl was
THE ideal testbed; 1997-06-13-44 is OCR/blob, 2009-06-19-103 is 6 ops). So ran the "does today ever
discriminate" screen across all **37 non-OCR reconstructable laws** (fit uses the current dump — no HIST
gold needed for the screen), then validated every accept against held-out PAST gold. Scripts:
scratchpad/global_fit_corpus.py, strict_corpus_validate.py, validate_accepts.py.

- **vphl's total null does NOT fully generalize — but both acceptance gates fail the pre-committed criterion:**
  | gate | accepts / 37 laws | past-gold cells | misplacement |
  |---|---|---|---|
  | strict (unique-today-repro + floor) | **1** (§51, 2003-03-14-15) | 0 (op postdates the 2005 gold) | untestable — too rare |
  | margin δ=0.05 (clearly-better + floor) | **5** | 3 | **67%** (criterion <10%) |
- **The margin relaxation (HS's "accept if clearly better than alternatives") is REFUTED by the held-out
  past test.** The 5 margin-accepts looked good on today (e.g. §7-38 regnskapsloven off_today 0.770 ->
  0.904; §456 straffeprosess 0.366 -> 0.585 with a clear margin over 2nd), but at 2005 gold: §14-9 IMPROVED
  (0.597->0.756), §456 CLOBBER (0.565->0.487), §7-38 CLOBBER (0.246->0.122) = 1/3 correct. **"Clearly better
  on TODAY" is a leaky proxy for correct PAST placement — the same failure mode as the local margin**, for
  the same reason: when today doesn't UNIQUELY pin the slot, the today-best pick is today-overfit (later
  overwrites make today's structure diverge from the past's).
- **Strict is safe but vanishingly rare:** today uniquely pins a hard sub-op's slot in only 1/37 laws,
  because the chains overwrite/moot those ops (vphl mechanism, now corpus-wide). So the ≥90% operating point
  is unreachable: strict gives ~0 verifiable coverage; relaxing to get coverage reintroduces leak.
- **Durable win = the clobber floor** ("never accept worse-than-abstain against today"), which held in every
  config: it turned the LOCAL net-negative into net-neutral and is the correct default if any ledd fallback
  is ever wired. **Conclusion: the today-constraint is a genuine CEILING for the ledd/sub-provision tail**
  (reconfirms done.md via the strongest available filter). Resolving the PAST placements needs independent
  past evidence (Route B — earlier CD snapshots), not today; the remaining real lever is coverage/harvest.
- Caveat: past-gold validation is THIN (most corpus laws have only 2005 CD gold, and the hard ops postdate
  2005 -> few on/off-differing cells). But the 2 margin clobbers are large and unambiguous, and vphl is an
  independent 5-date confirmation (0 accepts, floor caught the clobbers). Negative conclusion is robust.

## 2026-10-16 (cont.) — GLOBAL today-constraint (pure-ledd) MEASURED on vphl: net-NEUTRAL, honest-null — today is structurally blind to the gap

Built + measured the one untested ledd lever (spec: docs/notes/global_consistency_ledd.md): use today's text
as a GLOBAL consistency constraint (forward-replay of ALL dated ops must reproduce today) to disambiguate
WHERE flagged sub-provision ops place their verbatim new_text. New `source/eval/ledd_global_fit.py`
(fit + answer-key-free resolver) wired into the probe; v1 scope = **pure-ledd** replace/insert/repeal
(bokstav/nr/punktum sub-list + OCR-blob ops abstain). Key engineering: a sub-op only touches its OWN
provision, so the fit replays just a provision's op sub-chain through the real `replay._apply_change_type`
(byte-identical to full reconstruct, verified on all 5 provisions) — ~1000× faster, makes the slot search
tractable (full reconstruct is ~3s; the search needs thousands of replays).

- **Result: 0 ops accepted → GLOBAL == OFF exactly (0.8699), both strict and clearly-better-by-margin.**
  vphl has only **5** provisions with in-scope flagged pure-ledd ops, and on EVERY one the best placement is
  ≤ abstaining, so the mandatory clobber floor rejects all 5. Two patterns: (a) **clobber correctly caught**
  — §6-3 0.925→0.334, §17-3 0.693→0.674 (the exact LOCAL-experiment clobbers, now rejected); (b) **honest-null**
  — §4-3/§7-3/§5-4 off=1.0 and ALL placements (448/2/1) also =1.0: today is reached REGARDLESS of the pick.
- **The clobber floor is the transferable win:** "never accept a placement scoring worse against today than
  abstaining" converts LOCAL's net-NEGATIVE (0.8678, clobbers) into net-NEUTRAL (0.8699). It would have
  rejected every LOCAL clobber.
- **WHY today is blind (mechanism, spec-anticipated):** vphl repeatedly OVERWRITES provisions wholesale at
  LATER dates, mooting the earlier hard sub-ops for today. §4-3 is a renumber carousel ending in a 2022
  whole-§ rewrite (`Ny § 4-3 skal lyde:`) → today's §4-3 is independent of where the 2012–13 sub-ledd ops
  landed (448 placements all hit today). §17-3's 2010–17 `annet ledd nr. X` ops are mooted by the 2018
  `annet ledd skal lyde` full-ledd rewrite. Today does NOT depend on exactly the ops that make up the gap,
  so the global-today constraint cannot disambiguate them — the pre-committed honest-negative outcome.
- **Implication:** the pre-committed success (past-gold pit RISES at <10% misplacement) is NOT met on vphl
  pure-ledd — the pit is flat (0 accepted). The ledd/sub-provision tail is a genuine ceiling *w.r.t. the
  today-constraint*; resolving the PAST placements needs independent past evidence (earlier CD snapshots =
  Route B), not today. Reconfirms the done.md standing conclusion via the strongest available filter.
- **Scope caveat (untested, not null):** v1 measured pure-ledd only; the bulk of the 44% gap is nr/bokstav
  sub-list ops, whose location search is a different build. The same overwrite-mooting mechanism is visible
  on §17-3's sub-list ops, so extension is EXPECTED (not proven) to hit the same ceiling. Decision pending
  (Henrik): extend the search to sub-list to prove it, or declare the today-constraint ceiling and move the
  lever to coverage / Route-B past snapshots.

## 2026-10-16 (cont.) — Calibration: LOCAL content signal can't reach 90%-correct; proves GLOBAL today-constraint is necessary

Tested whether a confidence threshold on the LOCAL content match (align.target_ledd) can hit HS's "90% sure"
operating point. vphl, 3 held-out dates, unconditional-accept (no margin gate), 29 changed provisions:
**0% correct (>=tau), 17% improved, 83% CLOBBERED a better provision** (e.g. §7-3 0.99->0.23, §9-2 0.95->0.2,
§5-5a 1.0->0.31). With the strict margin gate the other extreme: ~0 coverage (abstains 59/66). So the local
signal has NO threshold giving >=90% correct at useful coverage.
- **KEY: every clobber is a MISPLACEMENT, not a fabrication** — the fallback only ever writes the verbatim
  amendment new_text into a wrong ledd. Verbatim invariant held 100%. So we are already ~100% sure of no
  fabrication; the problem is real statutory text in the wrong slot. HS's 90% tolerance doesn't bind on
  fabrication at all — it binds on misplacement, which the local signal can't get near.
- **Therefore the GLOBAL today-constraint is necessary, not optional:** it is the only filter strong enough to
  reject these clobbers (clobbering §5-5a makes the chain diverge from today -> rejected). Spec for the
  experiment: docs/notes/global_consistency_ledd.md. Scripts: scratchpad/ledd_calibration.py.

## 2026-10-16 (cont.) — Tested "allow confidence-gated ledd guesses" (HS proposal) — net-negative, leaky gate

HS proposed relaxing flag-don't-fabricate: for the 89% of sub-ops whose new_text is VERBATIM from the act
(REPLACE 70% / INSERT-ledd 10% / REPEAL 9%; only 7% INSERT-punktum is true fabrication risk), a "guess" is
a splice-LOCATION choice, not text invention — and "not applying is also an assembly error". Correct framing.
Tested directly: a content-gated splice fallback (align.target_ledd margin gate + idempotency) wired as the
replay ledd_fallback, on vphl (clean base, 5 held-out Lovdata-Pro dates — the ideal testbed).
- **Net pit: OFF 0.8699 -> ON 0.8678 (slightly NEGATIVE).** At 2021 (66 flagged ops): gate abstained on 59
  (ambiguous), spliced 6; net 1 provision changed and it was a LOSS — §5-5a 1.0 -> 0.31, a "confident"
  margin match CLOBBERED an already-correct provision.
- **Lessons:** (1) "only guess when obvious" abstains on ~89% of the gap — the residual is genuinely
  ambiguous-location (amendment new_text doesn't map onto the drifted/restructured provision), not
  over-strictness. (2) A similarity-margin confidence signal is LEAKY: it yields confident-wrong splices that
  overwrite correct text (the exact failure flag-don't-fabricate guards). (3) Deep reason: safely applying a
  hard op needs an independent past-state VERIFIER, which is what we lack — so the strict rule was rational,
  not dogma. Scripts: scratchpad/ledd_experiment{,2}.py.
- **Only genuinely-untested lever left:** boundary recovery on OCR bases from the amendment "skal lyde"
  bodies (date-correct, public-domain) — but given the leaky gate, it must be paired with end-state
  verification, not a margin. NOT today's current text (structure drifts -> wrong past structure + biases to
  present + contaminates eval).

## 2026-10-16 (cont.) — "Is quality improvable before more segmentation?" — grounded: largely a wall on safe levers

- **Pit gap is REAL, not a measurement artifact.** Re-scored the 79 reconstructable laws with heading-
  prefix + whitespace + case normalization: fidelity moved only 0.577 -> 0.584 (median 0.548 -> 0.559).
  So format normalization is NOT a lever; the low-scoring provisions are genuinely wrong, not cosmetic.
  Don't re-chase a "strip apparatus" measurement fix on the 2005 pit.
- **loss_breakdown (227 dev misses):** ledd/sub-provision engine 44% (the applicator — proven ~zero today
  — was its tool; the rest is fabrication-risky), missing-amendment/coverage ~30% (= the segmentation/
  harvest lever), OCR 12% (known low ceiling), renumber/move ~14%.
- **The renumber/move matcher is NOT worth wiring — MEASURED, not assumed (2026-10-16).** The loss-
  breakdown "struct/renumber" buckets are ~14% of misses by CATEGORY, but `align.py` (orphan-source
  prefilter, best_match >= tau) actually recovers only **2 of 227 dev misses** (kjøp §88<-§99, vphl
  §17A-3<-§17, ~+0.2pp) — the rest aren't clean text-preserving renumbers (text also changed / source not
  in recon). Same shape as the applicator: a plausible lever that realizes ~zero. Do NOT wire it expecting
  gains. (Measure levers before building — scratchpad/renum2.py.)
- **Net: no easy safe lever remains.** Ledd tail (44%) + OCR (12%) are ceilings; renumber realizes ~0;
  the only real headroom is coverage = more segmentation/harvest.

## 2026-10-16 (cont.) — Consumer access layer for the handoff (catalog + law_as_of + quickstart)

Lowest-bang-for-buck handoff unblock: a legible front door so Eivind/Sungho consume the panel without
reverse-engineering the pipeline. `source/consume.py`: `law_as_of(datokode, date)` (thin wrapper over
pipeline.reconstruct, accepts bare or lov/-prefixed datokode), `catalog()`, `reliable_laws(min_fidelity)`.
Static reliability catalog `docs/reference/laws_catalog.csv` (154 laws + title/reconstructable/fidelity/
coverage/ocr_base, built from the 2005 pit report via `python -m source.consume build-catalog`). README
"Using the panel" quickstart added. Smoke-tested: reliable_laws(0.7)=16 laws; law_as_of aksjeloven@2005
= 267 provisions. No new pipeline logic, read-only consumer layer.

## 2026-10-16 (cont.) — Made the deliverable LEGIBLE: corpus-wide pit report (handoff prep for Eivind/Sungho)

Turned today's 2005 oracle into a readable deliverable-quality picture (no new data). New
`source/eval/pit_corpus.py` (`python -m source.eval.pit_corpus` -> `build/eval/pit_2005_corpus.csv`)
scores reconstruct@2005 vs the gold over FULL-BODY gold provisions only (fair to the reconstruction),
per law, splitting RECONSTRUCTABLE laws from those with no base/stream. Summary: `docs/reference/pit_coverage.md`.

- **185 laws of 2005 gold; 142 body-trustworthy.** Of 154 with >=5 full-body gold provisions, the pipeline
  **reconstructs only 79** -> reconstruction coverage, not oracle coverage, is now the binding constraint.
- **Fidelity over the 79: mean 0.53, median 0.56, 0 laws >=0.90.** Independent confirmation that dev-set
  convergence (72.3%) OVERSTATES the point-in-time deliverable.
- Fixed the completeness-metric confound: the trust gate is now INTRINSIC body-completeness (real-body
  fraction of extracted provisions), with coverage-vs-current reported separately. This also fixed the
  avtaleloven index REGRESSION (now 0.95 -> trusted); trusted set 56 -> 142. kjøp stays flagged (0.75).
- Scripts/outputs committed: pit_corpus.py, build_gt_lovdata_cd.py (intrinsic gate), pit_coverage.md.

## 2026-10-16 (cont.) — DECISIVE: applicator on/off vs the independent 2005 gold — net ~zero (stop signal)

Used the new corpus-wide 2005 gold to run the test the prior session couldn't (reconstruct WITH vs WITHOUT
the ledd applicator, `ledd_fallback=ledd_apply.make_fallback(...)` vs a no-op, scored against the 2005
oracle instead of current text). Over the 56 trusted laws (~49 scoreable):
- Applicator changed >=1 provision in only **6 laws**. Aggregate pit mean **OFF 0.4232 -> ON 0.4219
  (delta -0.0013)**; rate>=0.9 0.245 -> 0.244. Deltas small + two-signed (+0.013/+0.004 vs -0.015/-0.007/
  -0.005) = churn, not improvement. The one high-footprint scoreable law (1981-05-22-25, 352 application
  rows, 58 provisions changed) went **-0.005**.
- **So the flat current-text result REPRODUCES against an independent oracle** — the applicator does not
  improve the point-in-time deliverable. Legit stop signal: do not invest further in the applicator absent
  a new reason.
- **CRITICAL caveat -> Route B:** the applicator's two biggest laws, folketrygdloven (1,015 application
  rows, 31% complete) and helsepersonelloven (94 rows, 26%), are NCC-body-incomplete and NOT in the
  scoreable set. The applicator works hardest exactly where the 2005-NCC oracle is blind. The decisive
  test on those needs COMPLETE gold = the native earlier CD discs (Route B). Script:
  scratchpad/applicator_pit.py (reproduce via pipeline.reconstruct on/off).

## 2026-10-16 (cont.) — Scaled the 2005-CD oracle corpus-wide: 185 laws extracted, 56 pass the completeness gate

Built `build_gt_lovdata_cd.build_corpus()` (+ `resolve_blocks`/`_current_index`) and ran it over the whole
CD 'Norges Lover' selection. `resolve_blocks` maps CD header blocks -> current-dump datokodes by exact
korttittel ([()/[]]) + unique title (disambiguates aksjeloven vs allmennaksjeloven); 185 of ~453 raw header
blocks resolve to scoreable current laws (the rest are repealed/absent from the current dump). extract_cd
(hardened) ran on all 185 (~$25 gpt-4.1, llmkit-cached/resumable).

**Result: 185 laws / 7,820 provisions extracted; 56 clear the >=85%-full-body gate -> 2,829 provisions of
trustworthy 2005 gold wired into index.csv (was 2 laws).** Completeness median 73% / mean 68%; 41 laws <50%.
This QUANTIFIES the NCC body-incompleteness at corpus scale: only ~30% of consolidated laws survive intact;
the NCC training-chunk processing dropped bodies broadly, not just for a few large laws. Manifest:
`data/ground_truth/2005/corpus_manifest.csv` (per-law n/completeness/title_only/low_trace/trusted).

**Two known caveats (follow-ups):**
- The completeness metric (full gold bodies / CURRENT statutory count) CONFLATES real NCC body-drops with
  legitimate post-2005 provision ADDITIONS (a law grown since 2005 scores "incomplete" for provisions that
  correctly didn't exist in 2005). So the 56/185 is a LOWER bound on usable laws; refine by dating provisions
  or using an intrinsic (1 - title_only/n) signal cross-checked against entirely-dropped ids.
- REGRESSION: `_update_index` replaces all lovdata_cd_2005 rows, and avtaleloven (1918-05-31-4) came in at
  84% (just under the 0.85 bar, partly the confound above) so it dropped OUT of the index though it was a
  validated TRUSTED dev law (pit 0.79). Its gold is still on disk. Restore by lowering the bar to ~0.80 or
  whitelisting the validated dev small laws. oreign (94%), aksje (86%) are in; kjøp (60%) correctly flagged.
- Scoring still runs only over `gate.DEV_LAWS`; the 56-law gold is on disk + indexed but not yet scored
  corpus-wide (expand DEV_LAWS or the status scorer to use the full trusted set).

## 2026-10-16 — Large-law 2005-CD gold: segmenter bug FIXED, but NCC source is body-incomplete (hard data wall)

Picked the parked "point-in-time ground truth" thread back up (prior session ended: convergence can't
credit the applicator; need more point-in-time snapshots). Chose to exploit the 2005 Lovdata-CD oracle we
already hold, starting with the two held-back large dev laws (kjøp 1988-05-13-27, aksje 1997-06-13-44).

- **Found + fixed a real `extract_cd` segmenter bug.** The old `_chunks` split on EVERY `§` token
  (1,843 in aksje, only ~293 real headings — the rest are cross-references), so ~2 of 12 chunks began
  mid-provision on an apparatus line and the model silently dropped the run (one chunk returned 1
  provision for 15 k chars). Replaced with **overlapping fixed windows (10 k / 50% overlap) + merge the
  best-tracing copy per provision** (`source/llm/extract_cd.py`): a window that starts badly can no
  longer drop a provision another window carried cleanly. Recovered aksje 215→261 extracted, closed the
  flake-induced coverage holes (§3-4/§5-1 etc.).
- **But `trace_μ` was masking a deeper, UNFIXABLE problem: the NCC/norkart 2005 CD is body-incomplete for
  large laws.** Many provisions appear only as a TOC heading ("§3. Avtale og handelsbruk." — no body);
  verified the body text ("Bestemmelsene i loven gjelder ikke…") has **0 occurrences anywhere** in the
  kjøp block. NCC's training-chunk processing dropped it (a limitation the 2005-baseline note already
  flagged). trace stays high because the title is faithful — so I added a **completeness guard**
  (`ExtractReport.title_only` + `_is_title_only`): the trust signal is full-body completeness, NOT trace.
  Per-law completeness: oreign 94%, aksje 86%, avtale 84%, **kjøp 60%** (39 title-only).
- **Independent point-in-time numbers, and they INVERT the old "pit ≈ convergence" prediction for OCR
  bases.** kjøp convergence-to-current 0.92 but pit@2005 only 0.48; aksje 0.82 vs 0.69. Mechanism:
  the noisy OCR base is masked at "current" because post-2005 clean LTI amendments overwrote those
  provisions, but pit@2005 rests on the raw base → **convergence OVERSTATES historical fidelity**
  (exactly what a point-in-time oracle is for). kjøp's 0.48 is additionally depressed by the 40% missing
  gold bodies, so its exact number isn't trustworthy; aksje's gap is largely real.
- **Net:** the 2005-CD-via-NCC path is a clean oracle for SMALL laws (avtale/oreign, already trusted) but
  hits a source-completeness wall for large laws. The clean fix for large laws + more dates is the native
  structured discs (1995/2000/2005 — Route B), which are consolidated per-law, not NCC fragments.
  `extract_cd` hardening committed; TRUSTED set unchanged (kjøp/aksje not promoted — see todo).

## 2026-10-12 — Ledd applicator BUILT end-to-end (applications.jsonl layer) + validated

Built the LLM ledd-applicator as a git-tracked pointer layer (design: docs/notes/llm_ledd_applicator.md).
The engine reconstruction is live:
- **Deterministic core (no LLM, runtime-safe):** `source/parse/ledd_apply.py` loads
  `data/applications.jsonl` pointer rows and re-splices a flagged sub-provision op by RE-RESOLVING its
  span anchors against the current provision + splicing the verbatim payload; returns None (-> replay
  flags -> last-known text) if anchors don't resolve, so a changed base degrades safely. Wired into
  `pipeline.reconstruct` via replay's `ledd_fallback` seam. Empty file = true no-op (verified).
- **Gate:** `source/eval/applications_qa.py` — `fired` = ops flagged WITHOUT the layer that apply WITH
  it; + orphan check; `--diff` fails if fired drops / orphans grow. Added to the pre-commit hook
  (`install_hooks`). G1/G2/G3 PASS with the layer wired; dev convergence unchanged 0.7262.
- **Applicator (offline):** Claude subagents (Sonnet) read provision+instruction+payload -> span
  anchors (prompt+schema tracked in `source/scrape/apply_prompt.py`). Validated two ways:
  (a) vs the deterministic ledd engine on 12 clean-base ops: **10/12 exact, 0.977 mean, 0 fabrication**;
  (b) first real OCR law helsepersonelloven `1999-07-02-64`: **35/37 ops applied** (2 skipped =
  anchors unresolved, stay flagged), rate>=0.90 0.48->0.51, flagged 133->98. On 17 touched provisions
  mean 0.745->0.779 (10 improved / 7 "worse" — later found to be the sequential-anchor UNDER-application
  bug, not a confound: on multi-op provisions the applicator's static-snapshot anchors don't resolve once
  an earlier op rewrites the provision at runtime; fixed by the fixpoint iteration, see 2026-10-14).
- **Commits:** 29fdb5a (plumbing + gate + hook), 9713343 (first 35 applications).
- **Remaining productionization:** track the offline populator (recording-fallback extractor + fold;
  currently scratch) as a module like `fold_append`; a SOURCE-ONLY confidence guard for the ~1/17
  mis-location tail (no oracle at build time); scale to more laws (one gated commit each).

## 2026-10-12 — Assembly shareability diagnosis: the bottleneck is sub-provision APPLICATION, not coverage

Ran the deterministic assembly over the enlarged corpus and scored in-force reconstruction vs the
current NLOD dump (harness-only answer key) to assess shareability. Findings:

- **Health:** gate guards PASS, dev convergence 0.726 (602/829) UNCHANGED — the +59 issues did not
  regress the recon path. Corpus now: 1,229 reconstructable datokodes, 30,354 amend_op rows ->
  **586 distinct target laws** (14,556 resolved ops).
- **In-force reconstruction is weak in aggregate** (55-law spread sample, segments base + unioned ops):
  median-over-laws per-provision similarity ~0.37, mean ~0.45, rate>=0.90 ~0.34; 2/55 laws clean, 33/55
  below 0.5. Best laws hit 0.98-0.99 (stable / whole-provision-amended); worst hit 0.00.
- **ROOT CAUSE (corrects an earlier wrong guess).** I first blamed a "measurement artifact" (grading
  pre-2001 work against post-2001 current text). WRONG: `load_ops` already UNIONS the post-2001
  amendment stream — folketrygdloven (`1997-02-28-19`) gets **1,966 ops, 1,654 of them post-2001, dated
  to 2026**. The real limiter is that the bulk of ops are **sub-provision ("change"/ledd/punktum/
  repeal-subunit) edits that `replay` sends to the deterministic `ledd.apply`, which returns None on
  OCR bases (no clean ledd markers) and FLAGS** rather than fabricating — folketrygd: 1,626 flagged,
  **1,300 of them `change`**. The provision is left at last-known text, so it misses current.
- **Why dev laws look better (0.73):** their ledd ops were PRE-APPLIED offline by the legacy OpenAI
  apply layer into cached streams; the 586 segments-covered in-force laws get only deterministic
  whole-provision replay, so their ledd ops flag out.
- **Re-ranked levers for DELIVERABLE quality:** (1) **ledd-on-OCR application engine = per-law
  fidelity** (the real lever); (2) more amendment coverage = breadth; (3) more segmentation = breadth.
  Segmentation was correctly first (nothing applies without the ops existing), but the engine is what
  converts coverage into faithful point-in-time text. Plan: `docs/notes/llm_ledd_applicator.md`.
- **Shareable now:** the segmentation DATASET (clean, gated, 586 amended laws) + reconstruction for the
  strong laws (whole-provision-amended + clean post-2001 bases, breadth ~0.89); NOT blanket point-in-time
  text for arbitrary laws (honest: flagged, not wrong).

## 2026-10-12 — Friday segmentation: top-50-densest Tier 1 issues segmented (259->313)

Executed the 2026-10-05 coverage reframe: segmented the amendment-dense un-segmented issues
(the ~45% lever). HS approved a ~20M-token cap = the **top 50 densest** Tier 1 issues
(`docs/notes/friday_segmentation_worklist.md`, ranked by `skal_lyde`).

- **Corpus 259 -> 313 distinct issues** (+54: 4 validation + 50 top-densest), each a gated,
  pure-addition commit. ~16M subagent tokens total. Commits: 2d099d0, 0440c3f (validation),
  7c3da78, 0435f7c, a25e8a0, d30911a, 1a9f26a (batches 1-5).
- **Pipeline (recreated + now TRACKED):** `source/scrape/fold_append.py` (`prepare` writes frozen
  OCR -> per-issue/per-chunk .txt + segment_prompt jobs; `fold` stitches subagent output via
  `fold_segmentation.{tile_ordered,stitch_chunks}`, REPLACES each touched issue's rows and keeps
  untouched issues VERBATIM -> clean diffs). The prior session's scratchpad copy was lost on reset;
  committing it closes that gap (incident->check). Added an **empty-chunk guard**: refuse to fold a
  chunked issue with any empty chunk (would collapse the span into one swallowing segment).
- **Both paths validated:** one-shot (<=100k chars) and chunked (80k chunks + 12k overlap, dedup by
  global offset). Densest issue ac024b21 (1993, 494 amendments, 497k chars, 8 chunks) -> 840 amend_ops
  + 396 provisions. Anchor misses rare (0-7 per 12-issue batch); 0 empty units after the one batch-2
  re-run (6bc51257 cidx1 was a quota-table forskrift appendix, 0 amendments — verified, not missed acts).
- **Gates:** every batch PASS on `classification_qa --diff` + `segments_quality --diff` (via the
  pre-commit hook). New issues only add register-completeness `target-*` queue entries (gated only on
  issues common to HEAD, per decisions.md 2026-10-05), never a structural regression.
- **Remaining Tier 1: ~238 issues** (242 regular with skal_lyde>=5 minus the 54 done, i.e. the sub-54-
  skal_lyde tail) + the 91 Tier-2 giants. Resume: regenerate the ranked remainder from
  `friday_issue_priority.json` minus `segments.jsonl` iids, then `fold_append prepare`/Workflow/`fold`
  in gated batches of ~12 (densest first).

## 2026-10-05 — Root-cause investigation: a provision-key normalization bug in assembly (+ attribution)

Picked a near-unamended bad law (`1992-06-19-56`, 2 amendments, base 44 / cur 45, scored 0) to attribute
the shortfall to segmenter / data / assembly. Found a **key-normalization bug in assembly**: the
segmentation `para` field is inconsistent (~85% `§N`, ~15% bare `'1'`), and `_base_from_segments` keyed
the base on the raw field — so a bare-para law's base matched NOTHING in the current text (`§N`) and its
ops (`§N`) couldn't attach. `1992-06-19-56` base-only match went **0 → 41/45** once keys align.

- **Fix** (`_canon_para`, committed): normalize base keys to `§`+bare at build time. Dev laws use
  `enactment/*.json` (already `§N`) → **gate unchanged 602/829, G1/G2/G3 PASS**.
- **Aggregate lift (90-law clone config):** segments-base+segments-ops **0.262→0.291**; segments-base+LTI
  **0.326→0.353** (+~2.7pp). Real, and some laws fully recover — but modest in aggregate (only ~15% of
  rows had bare keys). **Lesson (again): one dramatic law ≠ the aggregate — don't extrapolate.**
- Per-provision cause attribution (segmenter vs data vs assembly) run separately to split what remains.

**Attribution — 4,352 current provisions across the 90 laws (fix applied):**
- 35.3% MATCH
- **Assembly ~19.4%**: 17.1% op FLAGGED (engine can't apply — the ledd/renumber/punktum tail) + 2.3% op
  broke a good base. Pure code, data already present.
- **Data/coverage ~25.3%**: 16.2% amended-but-NO-op + 9.1% partial-coverage (have some ops, miss others).
- **Base-missing ~20.0%**: § absent from base and nothing targets it (segmenter miss and/or missing data).
- **OCR base quality ~0.1%** — bases are GOOD; re-OCR is confirmed useless (refuted lever).

**Takeaways:** (1) OCR/base is a non-issue. (2) The only large lever needing NO new snapshots is the
**assembly application engine (~19%)** — but the cheap slices (nr-point, word_replace, key-fix) are
already taken; the residual 17% flagged is the genuinely-hard ledd/renumber/punktum tail. (3) ~45%
(coverage + base-missing) is a data/harvest problem (complete the LTI stream, more segmentation, future
snapshots), not fixable by code alone.

**CORRECTION (hard-verified) — the segmenter is NOT dropping enactment provisions.** An earlier
"645 interior gaps -> segmenter misses" claim was a BROKEN proxy (leading §-number ranges misclassify
compound/amendment-expanded laws). Counting §-headings PHYSICALLY present in each law's frozen enactment
span vs provisions emitted: **≈0 dropped** across the sample (heads ≈ paras). The enactment issues simply
contain far fewer §§ than the current law (pensjonskasse 44→59, passloven 11→27, spesialisthelse 41→75)
— the "base-missing" §§ were **ADDED by later amendments** living in un-segmented issues, not dropped by
the segmenter. Corrected rollup: **35% match · ~19% assembly (code) · ~45% data/coverage (un-segmented
amendment issues + stream gaps) · ~0% segmenter · ~0% OCR.** Net: the segmenter captures what it sees
well; the dominant gap is **issue/amendment COVERAGE**, which directly contradicts "we don't miss much
from un-segmented issues" — we miss a lot, and most of it is amendment-added §§ in issues not yet done.

## 2026-10-05 — Two low-hanging fixes shipped; and the honest lesson about which metric they move

Picked the lowest-hanging, deterministic, no-LLM fruit from the coverage analysis and shipped both:

- **`word_replace` handler** (replay + `_amend_ops_from_segments` carry `from`/`to`): 486 ops were
  mapped to `unknown` and always flagged; now applied as a str.replace on the addressed § when the
  term is present (else flag — no fabrication). **Applies 10** previously-always-flagged ops. Zero gate
  impact.
- **`load_ops` fallback-only → UNION** with segments amend_ops (dedup by amending act): restores the
  **951 pre-2001 amending acts** the post-2001 LTI stream lacks and that fallback-only dropped whenever
  a law also had post-2001 ops (**37 of 90 in-force laws, +124 acts**). Gate IMPROVED 601→602 / strict
  512→514, guards PASS.

- **Honest lesson — these move *point-in-time*, not *current-text convergence*.** The 90-law in-force
  convergence (segments-base + `load_ops`) was **0.326 before, 0.325 after the union** — flat (even −1).
  Reason: those restored acts are **pre-2001**, and the convergence metric scores only against
  **current** text, which reflects *later* post-2001 amendments that ARE loaded (LTI stream) but that
  the ledd/sequential-application tail doesn't yet fully apply (see 2026-10-14) — so adding a correct
  pre-2001 op alone doesn't close the gap to current. The union is
  correct and improves *historical point-in-time* reconstruction (the actual deliverable), but that
  gain is invisible to current-convergence and needs pre-2001 ground truth to credit. I over-anticipated
  its current-metric payoff; banking the lesson: on THIS population (the 90 OLD 1990s-enacted,
  OCR-based laws) current-convergence is bounded by the **ledd/renumber application tail on a noisy OCR
  base** (their post-2001 amendments are largely AVAILABLE in the LTI stream — the issue is applying
  them), not by cheap pre-2001 wins. NB: this is a DIFFERENT population from the post-2001-ENACTED laws
  (clean LTI base: vphl 212/268 @0.98, tjenesteloven 27/29 @0.98), which reconstruct near-perfectly and
  were untouched. "Post-2001 is bad" would be wrong — it conflates the two.

## 2026-10-05 — Coverage-gap quantified: the in-force shortfall is post-2001 amendments (LTI), not segmentation

Follow-up to the ~0.26 score: measured, for the **90** base-reconstructable in-force laws (segments base
+ answer key), how many of each law's amendments are present vs missing, using the answer-key-derived
`amendment_register.jsonl.gz` as the amendment census and `act_index.json` for act→issue mapping.

- **Amendment coverage: median 0%, mean 6%.** Only 2 laws ≥50% covered (both have a single amendment).
  ~1,051 distinct amending acts are missing across the 90 laws.
- **Era split is decisive:** ~153 missing amendments are pre-2001 (the scanned-gazette → segmentation
  path); **~91% are 2001+**, which live in the **LTI clean-XML stream, not gazette scans at all**.
  **766 / 1,051** distinct missing acts are **already harvested** in `data/amendments.jsonl.gz`.
- **Only 45 of the 1,051 missing acts are locatable to a gazette issue in `act_index`** (→ 31 issues, 28
  already segmented) — so "segment N more gazette issues" has almost no leverage for in-force→current.
- **Implication:** the lever for reconstructing in-force law to *current* is wiring the already-harvested
  **post-2001 LTI stream** into the new assembly layer (`load_ops` already reads it — segments is its
  fallback), NOT more segmentation. The segmentation pipeline's natural strength is *enactment-era* and
  *pre-2001 point-in-time* text from the gazette, where it is the only source.
- **Clone-config measurement** (segments base forced, so no local gitignored `enactment/*.json`
  confound): segments-base + **segments ops** = **0.262**; segments-base + **`load_ops` (LTI stream)** =
  **0.326** (+6.4pp, per-law median 0.31→0.41). So restoring `amendment_streams.tar.gz` and letting
  `load_ops` feed the post-2001 ops is worth ~6pp today; the remaining gap to current is incomplete LTI
  coverage (~285 acts absent from the stream + 153 pre-2001) plus the ledd/renumber application tail.

## 2026-10-05 — FIRST end-to-end score of the NEW (segments-only) pipeline: coverage-bound at ~0.26

We had never measured the segment→deterministic-assembly pipeline itself — the 0.7250 gate is the
LEGACY path (committed bases + old `.gz` streams; S3/S3b never fire for the 9 dev laws). Forced the
segments-only path (`_base_from_segments` + `_amend_ops_from_segments` → replay) and scored vs the
NLOD current text at τ≥0.90, the gate's metric.

- **The corpus and the dev set barely overlap:** only **1 of 9** dev laws has a base in
  `segments.jsonl`. The 259-issue corpus and the old benchmark are different populations, so the new
  pipeline can't be scored on the old dev set.
- **Scorable set** = laws in `segments.jsonl` **and** with a current-text answer key = **~90** (the
  segments corpus genuinely reaches **373** well-formed laws; 90 of those are still in force / in the
  NLOD dump).
- **Score: pooled convergence ≈ 0.26** (1140/4352 provisions); **base-only ≈ base+ops** (0.2629 vs
  0.2619 — applying the in-corpus amendments adds ~nothing); only **2/90** laws reconstruct ≥90% of
  provisions; per-law median 0.31.
- **Diagnosis — it's COVERAGE, not the engine.** `segments.jsonl` holds enactment bases but almost
  none of each law's amendment history (those live in the ~750 un-segmented gazette issues), so
  reconstruction ≈ enactment text ≈ matches current only for never-amended provisions (~26%). The
  lever is segmenting more issues, not engine tuning (consistent with CLAUDE.md "residual is a
  capture/harvest tail"). This also means the Eivind handoff reconstructs *enactment-era* text well,
  but *current / point-in-time* only for laws whose amendments happen to fall in the 259 issues.
- Fixed `reconstruct.available_laws()` to require `para` (mirror `_segments_by_datokode`); note that
  `--list` still globs the gitignored local `data/enactment/*.json` (442 here, 9 on a clone), so its
  count reflects the checkout, not the shipped corpus.

## 2026-10-05 — Folded 6 flagged/giant issues into the corpus (253→259) + fixed the --diff gate semantics

The flagged chunk-run (`w7016n4l8`, 47 chunks, 0 errors, ~3.8M tokens) completed; stitched + folded
via `scratchpad/fold_append.py`.

- **Folded 6 clean issues** (incl. the validated 2.70M-char giant `be2815f061`) → `segments.jsonl`
  **95,403→103,836 rows, 253→259 issues**. Each verified gap-free + verbatim + all-indexed-acts before
  append. **Zero structural violations** (coverage/overlap/sha/head/kind).
- **11 still rejected** ("missing-acts") = the known bound-volume tail (annual-register issues where not
  every indexed act appears as a full enactment — needs either a relaxed "indexed act" definition or
  finer segmentation; left for the register-completeness track).
- **Fixed `classification_qa --diff` gate** (decisions.md 2026-10-05): structural invariants gated on
  absolute count (any new defect blocks); `target-*` queue gated only on issues in BOTH versions, so
  new clean issues citing unregistered laws (here +693) no longer spuriously block the commit. The old
  gate made the corpus un-growable. `--diff` now PASS; base-quality `--diff` unchanged (no answer-key
  base touched).

## 2026-10-05 — ledd: §-level numbered-point applicator (reduces amend flags on skatteloven-shape laws)

Diagnosed the high flag count on heavily-amended corpus laws (worst case `1991-07-20-65`: 110 ops → 100
flags). **It is NOT a ledd-engine gap in the usual sense and NOT op-extraction noise for the bulk:** 71 of
74 `set_text` ops are sub-provision edits on tax-law §§ whose body IS a top-level `1. 2. 3.` numbered list
(no ledd). The generic engine's nl-parse scatters those points across "ledd" lines, and `nr. N skal lyde`
carries no ledd ordinal, so `ledd.apply` returned None and replay flagged every one.

- **Fix:** `ledd._apply_nr_point`, a fallback invoked only after the generic path gives up. Anchors on the
  top-level `^N.` markers over multi-line continuations; applies replace/insert/repeal; descends into
  punktum/bokstav when the address nests (`nr. 1 fjerde punktum`). Requires a clean `1..k` run
  (anti-fabrication); None→flag contract preserved. Deterministic, no LLM, no answer-key (G1 clean).
- **Dev gate IMPROVED, no regression:** convergence 599→**601**/829, strict 509→**512**/829, G1/G2/G3 PASS.
- **Corpus:** `1991-07-20-65` 100→**64** flags (36 nr-point ops now apply). Committed + pushed.
- **Remaining tail (NOT pursued — smaller + riskier):** OCR §-parse variants (`§ 1— 6`, `§l-1`, `§ 1- 2`
  intra-number space) mis-address; segmentation over-split furniture/scope fragments (`///.`, `april Lov
  nr. 41`, `28.`) counted as pseudo-ops; genuinely-hard nested/`og`-fused ops. The §-parse fix touches the
  shared `_PARA` regex (gate blast-radius); the junk-op count is really a segmentation-quality issue best
  fixed upstream, not masked downstream. Left as a decision for HS.

## 2026-10-05 — Flat corpus MIGRATED: 253 small issues segmented + folded into the ordered-starts segments.jsonl

The S2/S3 fold-in landed for the small-issue bulk. `segments.jsonl` is now the FLAT ordered-starts
partition (was the act-level + nested-provision form).

- **Corpus run (Claude subagents, $0 OpenAI):** 269 small issues (≤600k) segmented across batches; ~30M
  tokens, ~9 h. 267 succeeded; 2 hit the 64k OUTPUT-token cap (dense issues → chunker). File-based
  checklists kept the Workflow args tiny at scale.
- **Migrated 253 fully-clean issues** → `data/segments.jsonl` (95,403 flat segments; was 2,459 act-level)
  + `segments_meta.json`. "Clean" = tiles [0,n] gap-free, concatenates to the frozen OCR VERBATIM, and
  every indexed act present. **0 structural violations** (coverage/overlap/sha/head/kind all clean).
- **Gates migrated to the flat format.** `classification_qa`: coverage/overlap/sha/head + kind-vocabulary
  + target-resolution (law-instrument only; forskrift targets skipped — not in the law register); dropped
  the obsolete klass-marker/prov-span/filler-has-law. `segments_quality`: enactment base = the
  `klass=provision` rows for a datokode, furniture-split fragments reassembled by `unit_key`. The migration
  commit bypassed the cross-format `--diff` (one-time baseline reset); future edits gate normally.
- **Baseline:** target queue 3,403 (target-missing 2,465 name-only/pre-numbered citations + unresolved 938
  = register-completeness, the work queue — not structural). Base quality over the 66 laws with a current
  answer key: **median 0.947, mean 0.769, 53/66 ≥0.5** (weak tail = known heavily-amended/location laws).
- **Carry-forward fix:** ordered-starts means provisions/ops inherit datokode+law-citation+instrument from
  the preceding heading/scope; an amend_op's own `target_cite` is the ADDRESS, so ops inherit the scope's
  LAW, never their own. (This cut the target queue 13,106→3,403 — the rest was the bug.)
- **Pending → chunker (≈59 issues):** 2 output-failures + 14 old/dense "missing-acts" issues + 43 giants
  (>600k). All the same failure mode — too much for one subagent pass. NOTE: `segments.jsonl` is now 23 MB
  (furniture `noise` rows dominate); will reach ~30 MB with giants — a leaner row encoding is a later option.

## 2026-10-04 (cont. 3) — Subagent segmentation proven + scaled to a 6-issue Workflow; choice-b (provisions nested); architecture decision

The S2 fold-in, pivoted to CLAUDE SUBAGENTS instead of OpenAI (HS). Validated end-to-end; infra committed,
data NOT (schema still growing per the amendment-op stress-test).

- **Subagent segmentation works and fans out.** Pilot (issue 05c71a93): one subagent, public OCR only,
  returned verbatim-anchored acts (klass/target right, 6/6 substring-verified) + a second returned the
  provision boundaries, reading through OCR §-glyph garbles ("S 2."→§2) the regex drops — base
  2000-07-07-68 0.000→0.976. Then a 6-issue Workflow (`segment-issues`, one general-purpose subagent per
  issue, parallel, ~3 min, 527k tokens, 0 errors) returned the full typed segmentation incl. nested
  provisions. $0 OpenAI.
- **Choice-b wired (provisions nested in `segments.jsonl`).** `source/scrape/fold_segmentation.py`
  (deterministic: whitespace-tolerant anchor→offset resolve, substring-verify, two-level partition rebuild,
  `cite_to_datokode` citation parser, provisions nested on enactment rows). `classification_qa` gains a
  `prov-span` invariant (provisions tile their body); `segments_quality` scores from the CURATED provision
  offsets (→ true 0.976, not the regex 0.393 floor). Fold of the 6-issue batch: quality gate PASS
  (2000-07-07-68 0→0.976, planteforedler 0→0.905, genteknologi 0→0.805); target parser resolved the 20
  citation→datokode; residual +1 target-missing = known hard cases (pre-1900 numberless laws + a
  multi-target omnibus). Data restored (not committed) pending schema v2.
- **Amendment-op schema stress-tested.** A subagent extracted ops from 3 variant-rich real bodies under a
  proposed schema and critiqued it. Findings: insert-vs-replace is BASE-dependent → don't make the model
  decide (emit verbatim verb + coarse kind, resolve downstream); `address` is redundant with the verbatim
  instruction anchor → drop; payload needs TWO anchors (start+end), not "first ~8 words" + next-instruction
  (page furniture and the act's own "Loven trer i kraft…" otherwise get swallowed); target needs verbatim
  provenance from the "I lov … gjøres følgende endringer:" headers (the two-level omnibus block). A second
  stress-test on renumber-ranges + word-replace is running. Finalized v2 schema in docs/todo.md.
- **Architecture decision recorded (decisions.md):** the whole pipeline = ONE segmentation step + a
  deterministic assembly layer, divided by locate-vs-compute (base-dependence). Harvest coverage / OCR
  floor / oracle editorial conventions / the eval-guard layer are the acknowledged external residual.

## 2026-10-04 (cont. 2) — S1 built: base-quality commit gate + tracked two-signal pre-commit hook

First build step of the locator→segments.jsonl fold-in (decisions.md 2026-10-04). The pre-commit gate was
STRUCTURE-ONLY (`classification_qa --diff`); an offset move could stay structurally valid while degrading
the base text. S1 adds the missing quality signal BEFORE S2 starts moving real offsets.

- **`source/eval/segments_quality.py`** — `report` (base-quality snapshot) + `--diff` gate. For a law X,
  the enactment base is the `klass=original` segment → slice the frozen issue → `parse_provisions` (regex,
  NO LLM) → median per-provision similarity to current (`metrics.similarity`). The `--diff` gate scores
  only laws whose enactment offsets CHANGED vs HEAD and FAILs if any drops > 0.02. RELATIVE by design
  (same law, HEAD vs working), so amendment drift + the regex splitter's absolute weakness cancel and the
  delta isolates the offset change; missing current provisions score 0 so under-capture/mislocation is
  visible. Harness-side, answer-key-MEASURING (never a build input); skips cleanly with no baseline / no
  answer key. G1 untouched (not on the recon path).
- **`source/eval/install_hooks.py`** (tracked) — writes the two-signal `.git/hooks/pre-commit`
  (`classification_qa --diff` THEN `segments_quality --diff`). `.git/hooks` isn't version-controlled, so
  this script is now the source of truth; run `python -m source.eval.install_hooks` on fresh clones
  (replaces the old "reinstall by hand" note).
- **Verified end-to-end:** no-change skips; a planted improvement passes; a planted regression FAILs
  (exit 1, 1.000→0.049); the installed hook blocks on both gate1 (structural) and gate2 (quality). Working
  tree restored after each test; HEAD untouched.
- **Diagnostic the gate surfaced:** `report` = median 0.000, 13/57 ≥0.5. Not a bug — a faithful readout
  that segments.jsonl currently carries the WEAK raw `segment_issue` offsets (e.g. `2000-07-07-68`'s
  "original" segment is a 223-char TOC entry, not the law body). This is the exact divergence S2 folds in;
  S1 guarantees that fold-in can only push these scores UP.

## 2026-10-04 (cont.) — G1 firewall extended to the register; archaic amendment markers taught (queue 353→330)

Continuation of the curated-segmentation track. Two safe, gated, code-only improvements; the curated
dataset (`segments.jsonl`) was NOT regenerated.

- **G1 guard now bans the validation-only law register from the reconstruction path.** Implements the
  2026-10-02 decision's firewall ("register flags, the gazette adjudicates"): `source/eval/gate.py` gains
  `_REGISTER_LITERAL` + an import-scan ban so any `RECON_MODULES` file referencing `build_law_register` /
  `law_register.jsonl` (via import or text) FAILS G1. Enforced by AST + text scan, not trust. Verified:
  PASS on the real recon path (clean today), FIRES on a planted import and a planted literal.
- **`classification_qa._AMEND_MARK` taught the archaic amendment/repeal verbs.** The pre-war/Nynorsk
  gazette marks amendments with forms the modern regex missed: brigde/bridge/bride (Nynorsk + OCR for
  "endre"), forandr- ("forandring i lov"), forleng-/lengjing ("forlenget gyldighet av … lov"), opph[øo]r
  ("opphør av lov"), "tillegg til" ("(midlertidig) tillegg til lov"). klass-marker **74→51**, total queue
  **353→330**. Pure false-positive removal — every cleared segment's title/head carries a genuine
  amendment verb (reviewed all 23), so the fix tightens the CHECK, never hides a misclassification. The
  `--diff` pre-commit gate passes (data unchanged; no category rose).
- **Residual queue characterised (no quick wins left; it's the known structural lever).** klass-marker 51
  = enactment-headed acts mis-tagged `amend` + over-capturing TOC chunks → curation/re-segmentation, not a
  regex. target-unresolved 20 = CONFIRMED pure register-incompleteness (all 20 are repealed/old datokodes
  1890–2000 absent from the in-force-only register). target-missing 249 + overlap 10 unchanged. The queue
  mass is dominated by HISTORICAL-register completeness (full-harvest segmentation) + re-segmentation —
  exactly the lever the 2026-10-04 coverage finding already named.

## 2026-10-04 — Register enriched (Lovdata gjeldende); locator confirmed good at scale; coverage is the gap

- **Register enriched with the public Lovdata `gjeldende` dataset.** `build_law_register.load_gjeldende()`
  parses identity+lifecycle (title/departement/legalArea/dateInForce) from the free no-auth download
  (`api.lovdata.no/.../gjeldende-lover.tar.bz2`). Register 1451→2055; in-force universe complete (754).
  KEY FINDING: Lovdata is IN-FORCE ONLY (no repealed laws) — it does NOT complete the historical register.
- **Full-harvest segmentation ~complete.** 914/1033 issues were already segmented; segmented the 91 normal
  (<600k) unsegmented issues (+2 distinct laws — they're forskrift-heavy). act_index now 1005/1033 issues,
  1172 distinct acts. Only 28 giant bound volumes remain unsegmented.
- **Giant volumes shelved for the in-force deliverable.** 1-giant probe (2.4M chars, 1299 pp) → 20 acts /
  9 distinct laws, all 1869–1911, **0 in-force recovery** (poor quality: 11/20 duplicate). Giants are old
  repealed-law volumes; ~600k tokens each for ~9 historical laws. Not worth blanket-segmenting; optional
  historical-register padding only.
- **Locator confirmed good AT SCALE (the real win).** Ran `build_from_index` across the 78 in-force laws
  that were in-index but unbuilt: **74/78 built (95%), median-sim 0.80 vs current, 51/74 ≥0.5.** In-force
  bases built 9→83. The sub-0.5 ones are amendment-capture-limited, not locator failures. Confirms: the
  locator is good; the binding constraint is harvest COVERAGE. (4 empties: 1978-06-02-37/38, 1978-06-09-50,
  1992-06-19-61 — old bound-volume layout.)
- **In-force gap decomposed:** index-harvestable (80) now ~done (74 built); pre-1970 (~100) mostly NB-gap
  (register/index-only years, unrecoverable from NB); post-2000 (~439) = the LTI path (`build_post2001`).
- **Post-2001 LTI path measured — the biggest bucket, already working.** `build_post2001` reconstructs
  **302/438 post-2000 in-force laws, median-sim 1.00, 89% ≥0.5** (clean LTI base, no OCR). Of the 136
  misses, **77 are 2025–2026 laws the LTI dump simply lacks (dirs stop at 2024) → trivial refresh**; ~59
  are scattered per-law gaps (2003–2024). **TRUE in-force coverage: 385/754 built (51%), ~321 ≥0.5 (43%)**
  — not the "11%" the gazette-only probe implied. An LTI refresh to 2025–2026 lifts it to ~462/754 (61%);
  the hard residual is the pre-1970 NB-gap (~100).

## 2026-10-02 — Vague gate landed; law-register backbone built; curated-segmentation direction set

Session resumed the killed "Vague" session's WIP and redirected the project.

- **Vague's corroboration gate landed (1717c26).** Finished + measured the uncommitted edit that died in
  the machine reset: `load_ops` lets a RECOVERY op overwrite a provision a primary stream owns ONLY for
  source-confirmed whole-§ rewrites (`§ <id> skal lyde:`). Gate: 0.7226→0.7250 (599→601/829), G1/G2/G3
  clean, zero regressions.
- **engine-gap:ledd triaged — NOT a new lever.** Of 93 ledd-flagged misses, 91 already have an op in a
  derived LLM stream; it's an application/landing problem, not extraction/engine. Tracing the "baked but
  not landing" cases: a self-consistency gate in `build_applied` (skip a bake that collapses <50% of the
  deterministic result) was NEUTRAL on current data — regen of `applied_ops` drifts 601→599 regardless
  (see handoff note). Reverted; not kept.
- **Phase-0 measurement reframed the problem.** Classifier attribution is largely correct; the binding
  constraint is HARVEST COVERAGE (register holds enactment for ~79/754 = 10% of in-force laws), not the
  engine (amendment-capped) or classification. Rejected: two-locator agreement as a confidence signal
  (≈90% agree in both well/mislocated — shared index = single point of failure).
- **Law-identity register bootstrapped (76a1af6).** `source/scrape/build_law_register.py` →
  `data/law_register.jsonl`: 1451 public identities, oracle-free. The referential-integrity backbone.
- **Direction recorded (26c9bcc, decisions.md).** Segmentation as a git-tracked CURATED DATASET
  (two-level char-offset partition + invariant pre-commit gate); public law register as validation-only
  backbone. Plan in todo.md. Eivind handoff parked to next week (labour laws under-covered).

## 2026-10-01 — LLM body-locator (Approach B) productionized as the primary locator

Replaced the regex body-location in `build_from_index` with an **LLM line-numbered, TOC-aware locator**
(`source/llm/locate_body.py`), regex kept as fallback. The model reads the whole numbered issue and
returns the target law's body start/end LINE numbers, told to ignore the table-of-contents entry; body
END = earlier of the deterministic `_NEXT_LAW` heading and the LLM end (precision + anti-over-capture).

- **Validated vs regex on the 50-law scale sample (same seed): strictly ≥ regex, 0 regressions**, 6 clear
  wins (incl. a full rescue: `1999-07-16-68` regex 0.00 → B 0.67, med 1.0), 36 ~equal. Mean 0.496 vs
  0.462; ≥0.5 for 24/42 scored. Fixes the earlier anchor-based v1's failures (which truncated bodies).
- **Caveats (why it's incremental, not a step-change):** regex already located most normal issues, so B
  mostly agrees + rescues a few; 7/50 were "too-big" for one context window (the 2.4–3.2M-char Register+
  acts bound volumes — gpt-4.1's 1M context could attempt them at higher cost, deferred); ~5 laws fail in
  BOTH locators (med 0 → likely wrong index entry or genuine non-reconstruction, not a locator miss).
- **NOT run on the full corpus** (per HS). The corpus run still waits on: bigger locator coverage of the
  giant volumes, index-quality fixes, and the OCR reconstruction ceiling (~0.5 for located OCR laws).

**CORRECTION — the real end-to-end number is ~71% ≥0.5, not 48%.** The 48%/0.46 scale figures were measured
with `use_llm=False` (the fast regex provision-segmenter), which under-captures chapter-section (§N-M) laws
and understated quality. Re-ran the same 50-law sample through the REAL pipeline (B locator + `use_llm=True`
LLM segmenter): **35/49 ≥0.5, mean 0.543, median 0.609** (49 scored, 1 empty). Switching to the LLM
segmenter lifted 18 laws / hurt 2 (e.g. helseberedskap 0.07→0.70, `2000-07-07-68` 0.67→1.00). Diagnosis of
the med≈0 tail: only ~2/8 were genuine locator misses (kornforvaltning = wrong law located; foretaksreg =
mid-law start); the rest were segmentation (now fixed) or genuinely-changed text. **So the locator is in good shape for
normal issues (~5% true mislocation).** The dominant remaining limit is NOT OCR — the project has
repeatedly piloted + refuted that (decisions.md:68 re-OCR flat; done.md:1486 "OCR is a MINOR contributor;
the pre-2001 limiter is amendment coverage"). The <τ laws here (e.g. SIS med 0.26 — body+size correct, text
changed) are **missing amendments** (incl. blanket terminology reforms), not OCR noise. So the real
convergence lever is **amendment capture (the pre-2001 endringslov stream)**, then the ~2 locator
edge-cases, giant volumes, and index coverage. The locator improves bases; convergence is gated by
amendments.

## 2026-09-30 — Locator scale measurement + two rejected improvements (LLM locator, over-capture guard)

Measured the regex enactment locator (`build_from_index`) at scale and tried to improve it before any
full-corpus run. Net: the regex locator (committed d80351e) is the current best; two improvement
attempts were measured and REJECTED. No code change kept from the improvement attempts.

- **Scale measurement (50 random indexed pre-2001 laws, `use_llm=False` seg).** Body location:
  **70% plausible** (right size), 18% under-captured, 12% over-captured. Convergence: **median 0.455,
  mean 0.42; ≥0.5 for 48% (24/50); <0.3 for 30%.** Among plausible-body laws, ≥0.5 for 63%. Reading
  `median_sim`: well-located laws (med≥0.9) sit ~0.5–0.55 = the OCR reconstruction ceiling (not a
  locator problem); the ~30% mislocated are the locator's own failures. So the "5/6" 6-law spot-check
  was optimistic; the honest corpus estimate is ~half reconstruct at ≥0.5.
  - NB: the act-index only covers **82** pre-2001 laws (from the 914 `build_gazette`-touched issues) —
    a full-corpus `segment_issue` pass over all 1033 issues is still needed for real coverage.
- **REJECTED — LLM body-locator** (`source/llm/locate_body.py`, anchor-based start/end from a windowed
  candidate). Underperformed regex on the same laws: planteforedler 0.67→0.45, enhetsregister
  0.59→0.38 (its end-anchor truncated bodies), and it did NOT fix the dokumentavgift over-capture.
  Removed. A better LLM locator is possible but needs real design (windowing for huge laws, end-anchor
  precision), not a v1.
- **REJECTED — over-capture guard** ("≥2 standalone `§ 1`" ⇒ § numbering restarted ⇒ ran into next act).
  False-flags GOOD laws (aksje, enhetsregister, energiloven have a legitimate second `§ 1` in
  transitional provisions/appendices). A `base_n` vs `cur_n` check would use the answer key (G1
  violation). So there is **no cheap answer-free over-capture guard** — over-capture stays a silent
  failure mode for now.
- **Implication for the corpus run.** ~48% ≥0.5 with ~30% mislocated (incl. silent over-capture) is not
  a "clean" corpus. Materially better needs one of: a properly-designed LLM locator, per-year splitting
  of the older bound volumes, or the Lovdata CD (sidesteps location entirely). Quick regex/heuristic
  fixes are exhausted.

## 2026-09-25 — Out-of-sample generalization probe (post-2001 solid; pre-2001 base-build-limited) + harvest-granularity finding

Answer-free convergence probe on RANDOM non-dev laws, to test whether the fixes generalize or are
dev-set-tuned (convergence needs no ground truth — any law with base+amendments+current is scorable).

- **Tier 1 (post-2001, clean LTI bases): GENERALIZES.** 40 random post-2001 laws (seed 20260925), 31
  scorable (9 parse to 0 current provisions — amending/structural acts or a current-parser schema gap,
  worth a look for the full-corpus denominator). Provision-weighted convergence **0.748** (832/1112) vs
  the 2 post-2001 dev laws **0.808**, and above the blended dev headline 0.723. Miss profile matches dev
  (coverage-missing 3.7%, low-quality 21.5%; τ-sensitivity 0.98→0.748, 0.95→0.789, 0.90→0.824). No
  overfit signal on the clean-base path.
- **Tier 2 (pre-2001, OCR/LLM path): CONSISTENT where the base builds — the bottleneck is base
  construction, NOT the engine.** Every pre-2001 law that got a clean base (median per-prov sim ≥ 0.9,
  base_n≈cur_n) scored 0.56–0.73, inside the dev range (0.47–0.80, weighted 0.675). No full clean sweep,
  because enactment LOCATION is unsolved (below). Dev pre-2001 baseline reproduced cleanly (0.675),
  validating the scorer.
- **Structural finding 1 — enactment location is hand-curated, not automated.** `build_enactment.LOCATIONS`
  is per-law `{urn,page,span}` (9 dev laws only); the "search-based locator (the general path)" the
  docstring anticipates is unimplemented. A grep-for-title locator got ~8/16 (breaks on bracket short-
  titles, OCR spacing, TOC false hits). An LLM locator (`segment_issue`, match act by date+nr) tagged
  6/7 and cleanly recovered one grep failure (energiloven 0.66, med 0.996) but **under-extracts enactment
  bodies** (several base_n=0 / med=0; regressed planteforedler 0.73→0.21) — `segment_issue` is tuned to
  slice short amendment bodies, not long enactment texts.
- **Structural finding 2 — harvest granularity is bimodal.** `data/lovtidend_text` (1033 issues, 96MB,
  present on Educloud): median 40 pp/file but **89 files are 400+ pp** (up to 2037), whole/multi years
  bound as one volume (1919, 1938, 1964–73, …). `segment_issue` under-segments these (77 acts from a
  1372-pp file, missed the target). This caps BOTH a future enactment index AND the existing
  `build_gazette` amendment recovery on those years.
- **Implication.** The gap between "we have all NB OCR on disk" and "clean per-law point-in-time bases"
  IS this location + body-extraction engineering. A one-pass "segment every issue → tag every act →
  cached act-index feeding both the base and amendment builders" is the right architecture and cheaper
  long-run, but needs (a) volume-chunking for the 89 giant files and (b) enactment-body extraction
  (segment_issue is amendment-tuned). The Lovdata CD sidesteps ALL of it (clean structured per-law bases).
  OPEN FORK (not decided): pursue the CD vs build the `segment_issue` upgrade — see `todo.md`.

Probe scripts live in the session scratchpad; no pipeline code changed; probe-built `data/enactment/*.json`
cleaned back to the 9 dev bases.

## 2026-08-23 (cont. 5) — lever hunt: 3 levers piloted+rejected; LLM reconstruction proven but answer-free-capped

Pushed hard on "71% isn't the ceiling" (HS). Full detail in decisions.md; arc:
- **Re-OCR: piloted + REFUTED.** Re-OCR'd all of oreign from page images (vision LLM, source-only); char
  quality improved but convergence 17->17 — misses are missing AMENDMENT CONTENT, not base OCR.
- **Blanket terminology reforms: piloted, LOW** (converts 1 dev provision).
- **Pre-2001 gazette capture: unblocked (date-only citation resolver + name-based selection + segment/
  localize model split + hang-hardening: HTTP timeout, per-issue SIGALRM, --resume) so the sweep
  COMPLETES; but the recovered fragmentary sub-ops are net-NEGATIVE applied (oreign 17->16). Not baked.**
- **LLM holistic/pointer amendment application: PROVEN + cheap, but answer-free deployment capped.**
  Deterministic ledd engine mangles sub-ops on unmarked OCR bases (rettsg §14: 24 ops -> 0.09). LLM
  reconstructs it: §14 -> 0.72 (gpt-4.1) / 0.82 (o3). Cost solved by POINTER output (source.llm.
  pointer_apply: model emits references, deterministic assembles verbatim -> 0% fabrication automatic,
  output ~30-100x smaller, ~$100 corpus vs $1000+). WITH the answer (fix current-misses): gates to
  628/829 (75.75%, +41, no regression). ANSWER-FREE: only +1..+5 with regressions, because "det dropped
  real amendments" vs "base already correct (no-op/mis-captured amendments)" are indistinguishable
  without the answer. => 71% is not a fundamental INFORMATION limit but is near the answer-free
  DEPLOYMENT ceiling given current CAPTURE PRECISION. Real lever now: corroboration-filtered capture.
- Committed infra: pointer_apply / holistic_apply / build_pointer + pipeline.load_ops pointer_ops wiring
  (pointer_ops NOT baked). Also landed: para-parse spaced-suffix fix. Gate steady at 587/829, guards PASS.

## 2026-08-23 (cont. 4) — para-parse fix (+ §36 fully diagnosed: capture solvable, application blocked)

**Para-parse fix (landed, ff3fc0e).** `_PARA` required a suffix letter IMMEDIATELY after the digits,
so a spaced suffix ('§ 38 b', 'Ny § 15 a') captured only the number and mis-keyed the op onto the
BASE provision (§15a's op landed on §15; external '§ 38 b …' ops became phantom §38 ops). Now a
spaced single letter is a suffix ONLY when FLANKED by a space and FOLLOWED by a real word — which
safely excludes the `target` field's ordinal ABBREVIATIONS ('§ 11 f'=første, '§ 11 t'=tredje) and the
preposition 'i'. Verified vs all dev ops: 4 genuine re-keys, 0 false positives. Gate unchanged (587).

**§36 (avtaleloven generalklausul) — fully diagnosed; NOT landed.** Two-layer failure:
1. CAPTURE (solvable): the 1983-03-04-4 act's §36 op IS emitted by the extractor but dropped
   `anchor-not-found`. Root cause: the payload TAIL 'kontraktsrettslig sedvane.' is OCR-split in the
   gazette ('kontrakt rettslig'), so the exact tail never byte-matches. Prototyped `_nfind_tail_end`
   (locate the tail's END by longest-matching suffix, tolerant to OCR damage in its leading words) —
   VERIFIED §36 then extracts at 0.998 vs current, verbatim-anchored, no fabrication. Held back
   because realizing it needs a slow gazette rebuild AND the application below is blocked, so it can't
   be A/B'd cleanly this session.
2. APPLICATION (blocked): even captured, §36's op is a bare-body 'skal lyde:' and §36 already exists
   in the base (the 1918 penalty-clause text), so replay's INSERT-ONLY guard won't overwrite. Enabling
   a "substantially-different" difflib overwrite gate (§36 scores 0.02 vs old base → overwrite; re-OCR
   ~0.95 → keep) netted **−7** (foreld −9): foreld's bad overwrites are substantially-different WRONG
   text (mis-capture), NOT re-OCR, so text-difference can't separate them from a genuine rewrite.
   Reverted. NB: the unblock is NOT an oracle — using a point-in-time snapshot / current text /
   register to DECIDE an overwrite is a build input, which is circular (if we had the snapshot we'd
   just publish it) and voids convergence as an honest proxy (oracles are validation-only, per the
   register ruling). The oracle-free lever is SOURCE-ONLY overwrite confidence — e.g. gate the
   overwrite on whether our localize-then-verify pipeline corroborates the op's attribution (the same
   signal as build_applied's corroboration filter), so §36's genuine gazette op overwrites but
   foreld's uncorroborated mis-captures don't. Untested for the overwrite path; a real future
   direction. If no source-only signal can separate them, §36 stays an honest structural limit.
   Recorded in replay.py's insert-only comment.

## 2026-08-23 (cont. 3) — LLM base for OCR-digit-confusion booklets: +9 dev (578->587)

Last OCR-brittle spot on the convergence path: the regex heading parser (`_HEAD`, digit-anchored)
silently dropped provisions whose OCR heading suffered **digit-confusion**. rettsgebyr and kjøp
booklets render `§ 1.` as `§ l.` (letter ell), so §1 was dropped ENTIRELY; similar 1->l/0->O
confusions dropped kjøp §50/§71. All were LIVE convergence misses (sim 0.0, absent from recon).
Patching `_HEAD` per-glyph (l->1, O->0, S->5, …) is the endless-regex trap — so instead routed these
two booklet bases through the LLM boundaries-only segmenter (`segment_base`), which reads the heading
from context, source-faithful (38/38, 99/99 verbatim, 0 dropped, fabrication-guarded).
- `build_booklet` gains `use_llm` (default = datokode in LLM_BASE_LAWS), mirroring `build()`.
- LLM_BASE_LAWS += rettsgebyr + kjøp. **Dev A/B, guards PASS: rettsgebyr 7->10/34 (+3), kjøp
  62->68/87 (+6). Total 578->587 (0.7081).**
- oreigningslova/mesterbrev/foreldelsesloven confirmed NOT segmentation-limited (stay on regex —
  their missing provisions are convention annexes + amendment-added §s, not dropped headings).
- Enactment-base segmenter was the "other remaining regex kill" (see the 2026-08-16 decision "move
  fragile heading-DETECTION to LLM"). It stays a HYBRID by design: LLM where OCR defeats the regex,
  regex for clean-heading bases (not brittle there). endringslov KEPT (see decisions.md).

## 2026-08-23 (cont. 2) — omnibus mis-attribution + payload anchoring + deterministic cache: +2 dev (576->578)

Chased the oreign -3 regression from the applicator to its root, plus advanced the regex-kill sweep.
Dev convergence **576->578 (0.6972)**, guards PASS. Four GENERAL fixes (never per-law), committed
641b9d5 + f981486:

1. **target_localize block-grid section boundaries (`_NEXT_BLOCK`).** An omnibus act's per-law
   section was sliced anchor-to-next-LOCATED-anchor, so a MISSED LLM mention let one law's section
   swallow the FOLLOWING law's ops. Root cause of oreign's corruption: in lov/2013-06-21-100 (the new
   jordskiftelova) the localizer missed grannegjerde (1961-05-05), so grannegjerde's §5/§8/§10 leaked
   onto oreign §8/§10/§11. Now each section is bounded at the next amendment-block header, generalized
   beyond Bokmål "gjøres følgende endringer:" to Nynorsk "skal det gjerast slike endringar:" and the
   direct "skal § X …" form (optional item-number prefix). Source-signal only; falls back to
   anchor-to-anchor when no grid is visible (no recall loss). Restores oreign §8/§10 to convergence.
2. **amend.extract_ops payload anchoring** when the model returns a `payload_head` spanning most of
   the payload — the tail (a suffix) then sits INSIDE the head span and "search tail after head-end"
   silently dropped the op (lost avtaleloven §17 after boundaries tightened). Search the tail from the
   head's START, take the later end. Rescued **154 omnibus ops** (1002->1156).
3. **build_applied corroboration filter.** For an act our localize-then-verify pipeline processed,
   trust OUR verified provision-list: skip force-applying an op naming a provision our localization of
   the SAME act did not find. The EXTERNAL amendments.jsonl.gz mis-filed rettsgebyrloven §11 (skjønn/
   rettsgebyr content, "jf. skjønnsloven § 31 … betales rettsgebyr") onto oreign §11; the ledd engine
   dropped it but the applicator forced it onto a converging provision. Source-only (our localizer vs
   external stream, never the answer key), scoped to the applicator (runtime untouched, no recall
   risk). oreign §11 0.19->0.884 (now correct oreign text; residual is enactment-base OCR typography:
   "styrings organ" vs "styringsorgan", em-dash vs en-dash — an OCR-base lever, not amendments).
4. **Deterministic LLM cache doc_ids.** localize/apply_op/segment_issue/mark_ledds embedded builtin
   `hash()` (randomized per process via PYTHONHASHSEED) in their cache doc_id, so the on-disk LLM
   cache MISSED across runs and every fresh process re-paid the calls (why each omnibus rebuild re-ran
   ~20 min of localizer calls). Switched to a stable sha256 helper (`_hh`); caches now hit run-to-run.

**Regex kill: `amend._SECTION` retired** (f981486). The brittle `I lov <cite>` section regex + its
`_split_sections` are gone; both consumers (amend.extract_ops fallback, blanket.extract_reforms) use
`target_localize.localize`. Dev gate unchanged (578), no stream rebuild needed.

**Regex kill: endringslov retirement DEFERRED** (design blocker found). Migrating the G3
base-integrity guard from `amendments.load_for` to `load_ops` (retirement step 1) introduces 2
FALSE-POSITIVE contamination flags — foreldelsesloven §2/§20, unchanged since 1979 (base==current,
converge) but marked "amended" by a harmless recovery op the external stream lacks. G3's text-only
test can't tell "unchanged since enactment" from "base copied from answer"; the external amended-set
is the right should-differ proxy. Needs a smarter contamination test before endringslov can go. See
handoff note `2026-08-21T15-11-02_regex-kill-endringslov-retirement.md`.

## 2026-08-23 (cont.) — LLM amendment APPLICATION lands: +5 dev (571->576)

HS pushed to apply amendments via LLM, not just capture them. Delivered:
- `source/llm/apply_op.py`: localize-then-verify APPLICATION — the LLM returns the span an op
  targets; we splice the op's verbatim new_text (span-guarded against over-replace). No fabrication.
  Robust to unstructured OCR bases where the deterministic ledd engine returns None.
- `replay.replay(ledd_fallback=)` (offline only) + `source/scrape/build_applied.py`: replay each law
  with apply_op as the ledd fallback, bake changed provisions into data/applied_ops.jsonl.gz;
  `load_ops` reads it -> runtime stays deterministic (rule 3).
- **Per-provision unmarked gate** (general): keep the LLM-applied result ONLY where the base provision
  has no (N) ledd markers (deterministic engine structurally can't work there); trust the
  deterministic engine where markers exist (its errors regressed aksje/vphl ungated).
- **Dev A/B 571->576 (+5):** avtale 34->35 (§17, a punktum op the ledd engine DROPPED, now converges),
  foreld/mester +1, rettsg +3, aksje +2; vphl/kjøp gated-out (0); oreign -3 (one 0%-marker law where
  the applicator still errs on converging provisions — TODO). First convergence gain from amendment
  APPLICATION on OCR-base laws; refutes the earlier "OCR floor" read — it was a structure+application
  problem, LLM-solvable, exactly as HS argued.

# Done

## 2026-08-23 — the ledd engine works; OCR-base laws are ledd-STRUCTURE-then-QUALITY floored

- **HS pushback ("we can't only apply 2 amendments") was RIGHT and led to the real diagnosis.**
  avtaleloven captures 19 ops across 13 provisions but APPLIES only 6 (2 changed + 4 inserted). The
  other sub-provision ops (§14/§17/§21/§27/§38) are DROPPED. Decisive contrast:
  - **aksjeloven (clean/XML base): 94/131 sub-provision amendments applied** — the ledd engine WORKS.
  - **avtaleloven (OCR base): 0/6** — because the OCR base has **0/40 `(N)` ledd markers** (flattened
    prose), so "annet ledd skal lyde:" can't address the 2nd ledd → ledd.apply returns None → drop.
- **Built `source/llm/mark_ledds.py`** (LLM localize-then-verify: mark ledd boundaries in an OCR
  provision, insert `(N)` markers; offline base-prep, rule-3-clean). PROVEN: with §21 ledd-marked,
  its amendment applies and §21 **0.30→0.99 (converges)**; §14 also applies.
- **BUT aggregate ledd-marking nets FLAT/−1 on avtaleloven** — same as the pre-2001-overwrite and
  whole-act levers. Gains (§21, §14) are offset by regressions: mis-marked ledds (§38 0.34→0.16) and
  provisions that converged *coincidentally from the enactment base* whose (OCR-noisy) amendment,
  once applied, no longer matches current. THREE independent application levers now net ~0 on the
  OCR-base dev laws.
- **Conclusion (the "very good reason", triangulated):** the ledd engine + amendment machinery WORK
  (aksje 94 applied; §21/§36 individually recoverable). The OCR-base dev laws
  (avtale/oreign/foreld/rettsg/mester/kjøp) are floored FIRST by missing ledd structure and THEN by
  OCR TEXT quality (base + amendment text): applying more amendments trades a clean gain for a noisy
  regression, netting flat. The dev set holds at **571**. The genuine unlocks are (a) higher-fidelity
  OCR of the bases, or (b) a point-in-time oracle to gate which applications actually improve — NOT
  more application machinery (overwrite/whole-act/ledd-marking are all built + net-flat, kept as
  opt-in infra behind that gate).
- Regex sweep status: biggest KILL done (gazette seg → LLM segmenter). Lingering OFFLINE KILL targets:
  endringslov (legacy pre2001), build_enactment OCR base segmenter (non-avtaleloven), amend._SECTION
  fallback. RUNTIME parsers (ledd engine, pipeline block-splits, replay, metrics scorer) stay
  DETERMINISTIC by rule 3 — reclassified keep-and-improve, not kill.

## 2026-08-21 (cont.) — ITERATION 1: pre-2001 recovery is FLAT on convergence (a real reason, not a bug)

- **Dev-set A/B (with vs without the pre-2001 gazette_recovered stream): 571 → 571, +0 on EVERY
  dev law**, despite recovering 34 ops. This is the honest iteration-1 result under the AIM (general
  fixes, whole dev set). Segmentation cache complete (626/626 dev-year issues, disk-cached).
- **Why flat — a GENERAL reason, and it re-confirms the standing OCR-base finding:**
  1. **Convergence measures CURRENT text, which reflects the LATEST amendment per provision.**
     Pre-2001 amendments are mostly SUPERSEDED: avtaleloven §38's current text needs the 2015 act
     (post-2001), so the recovered 1983 §38 is the wrong version; §37 needs the 1995 act. Recovering
     an OLD amendment doesn't move convergence-to-current. Pre-2001 recovery's real payoff is
     **POINT-IN-TIME** (historical states), NOT convergence — it should be measured there.
  2. **Act-finding recall is only 38/100** — the LLM segmenter produces a matching datokode for just
     38 of the 100 register dev-amending acts (62% missed, mostly 1960s–70s: older OCR / date
     resolution). So even the final-is-pre-2001 amendments (e.g. §37←1995) are often not recovered.
  3. The one provision whose FINAL amendment is pre-2001 AND would help convergence — avtaleloven
     **§36 (1983 general clause)** — is reached by the localizer but its op is dropped by tight-slice
     extraction (recovered only §37/§38). Directed whole-act extraction gets §36, but that was
     reverted as avtaleloven-tuning; the general version is a target-focused extraction prompt.
- **Consequence for the AIM.** Pre-2001 recovery is **not a convergence lever** for the dev set (it is
  a point-in-time lever). The convergence residual for the OCR-base dev laws is **OCR base quality +
  ledd**, exactly as the docs concluded — now re-confirmed empirically (recovering real pre-2001
  amendments moved convergence 0). Valid "very good reason" per the working method: *convergence
  reflects the latest amendment; pre-2001 amendments are superseded or OCR-base-floored.*
- **Next general levers (for CONVERGENCE, in priority):** (a) OCR base quality for the OCR-base laws
  (the actual binding constraint — the enactment base text is noisy); (b) act-finding recall (general
  segmentation/date fix) + target-focused extraction — but these only pay off on the small set of
  pre-2001-FINAL provisions. To measure pre-2001 recovery's REAL value, run the POINT-IN-TIME metric
  (needs held-out Lovdata-Pro versions), not convergence.

## 2026-08-21 (cont.) — segmenter WIRED into build_gazette: pre-2001 corpus unlocked

- **HS approved the regex sweep (KILL brittle parsers; keep verify-gates + canonicalizers + the
  deterministic scorer; XML→lxml). Started with the segmenter (highest-value KILL).** `build_gazette`
  now segments each issue with `source.llm.segment_issue` instead of `gazette.parse_issue`
  (parse_toc/split_bodies) — killing that regex dependency and the `_ANY_ACT_HEAD` body-trim (the
  segmenter already slices bodies) and the `issue_year` heuristic (year comes from the NB catalog
  index, id→year). Removed the `gazette` + `_cite_regex` imports from build_gazette.
- **Validated end-to-end on 1983 (the year gazette.parse_issue gave 0 acts for its TOC-less issues):
  27 issues / 28 acts scanned (was 0), and the fully-LLM path (segment→localize→extract) recovered
  `lov/1983-03-04-4 §37 [repeal]` + `§38 [change]` for avtaleloven** — the first pre-2001 amendments
  ever recovered for it. Fixed an id-mapping bug (Path.stem leaves ".jsonl" on ".jsonl.gz"; index ids
  are the bare hash) that made the year filter match 0.
- **Remaining: §36 (the general clause) still slips the OP EXTRACTOR** (even on gpt-4.1) though the
  segmenter+localizer reach its section — a within-section extraction/slicing detail (the 1983 act names
  avtaleloven in both a flat TOC-list and the real "gjøres følgende endringer: § 36 skal lyde:" block;
  the section slice likely grabs the list mention). Next: full pre-2001 gazette sweep + re-measure
  convergence (gap-fill), then the endringslov/ledd LLM rewrites (each A/B'd).

## 2026-08-21 (cont.) — LLM act-segmenter built + full regex audit

- **`source/llm/segment_issue.py` — LLM act-segmenter (the 80%-bottleneck fix).** Localize-then-verify:
  the model locates each "Lov nr. N" act heading (verbatim anchor + nr + date + title), the deterministic
  layer verifies the anchor is a real source slice, reads the nr, resolves the datokode from the act's OWN
  date (no mis-firing issue-year heuristic), dedups running-header repeats by nr, and slices bodies.
  Chunked with overlap; mini model. Returns the same dict shape as gazette.parse_issue for drop-in use.
  VALIDATED on issue 60d9006a (which gazette.parse_issue gives 0 acts): located 5 acts incl.
  **nr 4 1983-03-04 [amend] "om endringer i avtaleloven" (datokode 1983-03-04-4)** — the act that adds
  §36. Unlocks the ~127k pages behind the 0-act parse failure. NOT yet wired into build_gazette (that
  wiring + removing the gazette regex segmenter is a KILL pending HS sign-off).
- **Full regex audit (HS directive: outlaw regexes; flag warranted ones).** 4 parallel agents, ~90 sites
  across 32 files. Findings in docs/decisions.md (regex-audit section). Buckets: (A) KILL = brittle
  parsers over free OCR/gazette prose — gazette `_CITE`/`_TOC_ENTRY`/`_BODY_HEAD`/`classify`/`issue_year`
  (→ segmenter), endringslov `_SET`/`_SET_INV`/`_NEWCHAP`/`_REPEAL`/`_ANY_SET`, build_enactment
  `_NEXT_LAW`/`_HEAD`/`_GARBLED_SECT`, lti_amendments `_BLOCK_HEADER`/instruction-classifiers, ledd
  instruction-ADDRESSING (`_RANGE`/ordinal/punktum/bokstav/nr) + punktum splitter, pipeline
  `_HEAD_ID`/`_BLOCK`/`_CHAP_SPLIT`, replay `_SUBUNIT`/`_HEADING`, amend `_SECTION` (dead). (B) structured
  NLOD/LTI XML parsed by regex → convert to lxml. (C) WARRANTED KEEP: verify/pre-gates that sit ON TOP of
  the LLM (`_AMENDATORY`, `_AMEND_ACT`, `_CLEAN_PARA`, gazette.check_boundaries, gate G1 AST scans),
  controlled-format canonicalization (whitespace, id/datokode/filename, ledd `(N)`/`a)`/`1.` markers with
  consecutiveness guards), and — critically — the **metrics.py SCORING normalizers**, which are MESSY but
  MUST stay deterministic (LLM-ifying them would break score reproducibility). eval/ files are all
  eval-only (not the reconstruction path). Sequencing: land segmenter, then endringslov/ledd LLM rewrites
  one at a time, each A/B'd against convergence (omnibus lesson: don't big-bang).

## 2026-08-21 (cont.) — pre-2001 ROOT CAUSE: gazette segmenter fails 80% of issues

- **Chasing avtaleloven's missing pre-2001 amendments (§36 etc.) to the bottom: they ARE in the OCR
  we hold, but locked behind gazette ISSUE SEGMENTATION.** `gazette.parse_issue` returns **0 acts for
  833/1033 harvested issues (80%, ~127k OCR pages)** — because `parse_toc` requires an "Innhold" TOC
  header and `split_bodies` keys on `"Lov nr. N\n"`, but most issues have no "Innhold" and headings like
  `"Lov nr. 3."` (period). Proof: the issue holding avtaleloven §36 ("En avtale kan … virke urimelig …
  god forretningsskikk") has 34 "Lov nr." headings + 4 "gjøres følgende endringer" sections yet parses
  to 0 acts (and is mis-tagged year 1969, so `--years 1983` skipped it too). So the pre-2001 recovery
  can only see 20% of the OCR — THE pre-2001 bottleneck, far bigger than avtaleloven.
- **This is a brittle-regex failure, exactly the class HS flagged.** The fix is an LLM-based (localize-
  then-verify) act segmenter that finds "Lov nr. N" act boundaries WITHOUT depending on the Innhold TOC
  or one heading format — unlocking ~127k pages. Highest-value pre-2001 lever by far.
- **Removed the brittle cite pre-filter (HS directive: don't let a regex gate the LLM).** `build_gazette`
  no longer uses a per-target `_cite_regex` to pick candidate acts (it silently killed avtaleloven recall:
  OCR "nr. 4om", date-only and name cites all missed). It now localizes EVERY amending act (broad "I lov"
  gate) and lets the LLM resolve targets, filtering resolved sections to the target set; `--model` allows
  mini for a cheap full sweep. `_cite_regex` (still used by build_omnibus candidate discovery) hardened
  for the OCR "nr. Nom" defect. NB: this is the correct method but currently yields 0 avtaleloven ops —
  blocked DOWNSTREAM by the 80% segmentation failure above, not by the regex.
- **Register-as-oracle decision (HS question):** the amendment register is the right GROUND TRUTH for
  coverage (which acts should amend which law) and for harvest prioritization + cross-checking the LLM —
  but NOT a reconstruction INPUT: it is answer-key-derived (using its amendment graph defeats convergence
  integrity, G1) and only knows surviving provisions (useless for point-in-time's historical states). The
  structure it states is re-derivable from public OCR, which is what keeps the corpus honestly public.

## 2026-08-21 (cont.) — avtaleloven deep-dive: TWO engine bugs fixed; recovery = gap-fill only

- **The register "lift" didn't move the deliverable, so we opened the actual reconstruction.**
  Per-provision diagnosis of avtaleloven's 12 failing provisions (recon vs current): **~9 are
  amendment-related, only 2 OCR** — vindicating the "missing amendments" hypothesis. Breakdown:
  6 need PRE-2001 acts absent from all streams (harvest gap: §36 needs 1983-03-04-4, §37 1983+1995,
  §23 1984, §17 1962/1985, §27 1985); 3 are provisions ADDED by amendments we HAVE but never built
  (§9a, §38a, §38b); 2 OCR (§3, §41); 1 base gap (§4).
- **Engine bug 1 — replay never INSERTED new provisions.** A whole-provision "§ N skal lyde:" whose
  new_text lacks the '§ N.' heading was routed to `ledd.apply` on an empty base → None → dropped, so
  a § ADDED by amendment (avtaleloven §9a) was never created. Fix in `replay._apply_change_type`:
  set the provision body directly, **INSERT-ONLY** (guarded by `_CLEAN_PARA` + `para not in doc`) —
  a bare-body op must never overwrite an existing correct provision (that caused −15 vphl / −10 foreld
  when first tried without the guard). §9a 0.00→0.98.
- **Engine bug 2 — chapter-add blocks never split.** A whole-chapter add ("4de kapitel. … § 38 a. …
  § 38 b. …") was emitted as ONE op (para "§kapittel4"), burying §38a/§38b. `pipeline._split_chapter`
  splits on inline '§ N. <Capitalised title>' (period+title distinguishes a heading from a cross-ref).
- **Recovery is now GAP-FILL ONLY.** Merging the recovery streams as OVERRIDES regressed the dev set
  (−37) because recovered op *content* is noisier (OCR/LLM) and overwrote correct clean-base provisions.
  `load_ops` now applies a recovered op only when the PRIMARY streams provide NO op for that provision
  — recovery adds the §s the primary streams miss (avtaleloven §9a), never overrides. Net effect with
  both engine fixes + gap-fill recovery: **convergence 568→571 (+3), 0.6828→0.6888, guards G1/G2/G3 PASS.**
  Per-law: avtale +1, rettsg +2, vphl +1, aksje −1 (residual). Engine fixes ALONE (recovery off) = 570.
- **avtaleloven now 33→34 shipped.** Its remaining upside is NOT free: (a) §38/§38a want recovery to
  OVERRIDE a weak primary op — blocked by gap-fill until recovery op-quality improves; (b) §36/§37/§23
  need the 5 specific pre-2001 acts HARVESTED (1962/1983/1984/1985/1995 — not in OCR, 0 hits). The
  fixes are GENERAL (any law with amendment-added provisions / chapter adds benefits).

## 2026-08-21 (cont.) — pre-2001 tail triaged + Tier-1 gazette recovery built

- **Pre-2001 tail quantified (register vs streams):** register has 811 pre-2001 amending acts /
  1,716 edges, only **10% captured**; 582 acts absent. NONE of the absent are on disk in data/lti
  (electronic LTI is 2001+) → it's a HARVEST-era gap, but with a large recoverable PARSE sub-layer.
  By decade: **1990s absent 212 / captured 174 (45%)** — well-harvested, gap is parse; 1980s 197/13
  (patchy harvest — index near-empty for 1980, 1984, 1987–89); pre-1980 145/0 (harvest 2–3 issues/yr).
- **Three tiers:** (1) parse the OCR we already hold (1990s + harvested 1980s) — cheapest, no network;
  (2) fill harvest holes 1980–2000 (targeted NB re-harvest of ~5 near-empty years); (3) pre-1980 broad
  NB harvest+OCR (hardest, lowest yield). Proof for Tier-1: the 1994 sea-code act (sjøloven,
  1994-06-24-39) names "Lov 31. mai 1918 nr. 4 om avslutning av avtaler" in a consequential-amendments
  list sitting UNPARSED in our OCR.
- **Tier-1 built — `source/scrape/build_gazette.py`:** the SAME localize-then-verify path fed each
  amending act's OCR body (segmented by gazette.parse_issue) instead of LTI XML; writes a SEPARATE
  `data/gazette_recovered.jsonl.gz` (no collision with a running LTI sweep). `_bound_body` trims the
  ~10% oversized bodies (OCR mis-segmentation bleeds the issue tail) at the next differing "Lov nr. <m>"
  heading, else caps at 60KB — logged, not silently trusted. Wired as a 5th load_ops stream + into
  register_gaps. Validated end-to-end on one 1994 issue: **108 ops, 15 acts → 23 laws**, all verbatim-
  anchored.
- **IMPORTANT metric caveat — the register cannot cleanly score pre-2001 precision.** It records only
  amendments to CURRENTLY-LIVE text, so 1994 amendments to since-repealed/renumbered provisions
  (e.g. 1994-06-24-24 → 1991-07-04-47 §16 renumber) are absent from it and look like FPs though they
  are REAL and exactly what POINT-IN-TIME reconstruction needs. Pre-2001 precision needs a Lovdata-Pro
  HIST spot-check or hand audit, not the register. The ops remain verbatim-faithful (anchor + amendatory
  guard + catalog resolve).
- **Deliberately NOT run yet:** the full gazette sweep (all pre-2001 issues) — it would contend for the
  API rate limit with the still-running 2001+ LTI full sweep. Ready to launch after that completes:
  `python -m source.scrape.build_gazette` (optionally `--years 1990 …` to bound).

## 2026-08-21 (cont.) — omnibus recovery via LLM localize-then-verify (format-agnostic)

- **The fix for the mis-targeted 24% (prev entry), built to NOT be another regex.** Instead of
  broadening `amend._SECTION` per act layout (whack-a-mole), `source/llm/target_localize.py` has the
  model LIST every amended-law mention (verbatim `anchor` + `law_cite` tokens); the verifier then
  (a) locates each anchor as a verbatim source position (whitespace-tolerant + shortened-prefix
  fallback), (b) checks `law_cite ⊂ anchor` (hallucination gate), (c) resolves the cite to a datokode
  (`gazette.datokode`, fails safe), and (d) slices the act between consecutive anchors. Drop-in
  replacement for the `_SECTION` regex; new layouts need zero new code. Determinism moved from PARSING
  to VERIFYING — same anti-fabrication guarantee as amend.py's payload anchors, now on the TARGET too.
- **Recall-first by design:** the model localizes (high recall across layouts), the proven per-section
  op extractor runs UNCHANGED (no truncation, ~96% payloads located), and every unresolvable mention is
  streamed to `data/omnibus_unresolved.jsonl.gz` — recall loss is MEASURED, never silent.
- **Validated on the archetype** — "Lov om retting av feil m.m. i lovverket" (2003-06-20-45, the
  128-op act the external stream mono-collapsed onto straffeloven): localizer found **127 mentions →
  123 resolved sections (96.8%)**, and **avtaleloven §14 siste ledd (repeal) is recovered** — the exact
  op the mono-collapse lost. The 4 unresolved are all date-ONLY cites (old laws named without "nr. N");
  correctly logged, and the next recall lever is a date→datokode catalog fallback.
- **Wiring:** `source/scrape/build_omnibus.py` sweeps PUBLIC act text (candidate acts discovered by an
  act citing a target's date+nr — NOT the register/answer key), writes `data/omnibus_recovered.jsonl.gz`
  (same schema); `pipeline.load_ops` gains it as a 4th merged+deduped stream; `register_gaps` scores it.
  amend.extract_ops gained an additive `sections=` param (use localized sections instead of `_split_sections`).
  All G1-safe (public act + cached model anchors only).
- **Bounded validation sweep (7 register-flagged old codes, 91 public-signal candidate acts) — LIFT,
  register-scored:** avtaleloven **4→11** (recoverable misses **6→0** — everything left is pre-2001
  harvest), panteloven **18→33**, foreldelsesloven **8→18**, skadeserstatningsloven **12→15**,
  kjøpsloven **2→3**. **Precision 100%** (75 distinct (act,law) pairs, 0 not in the register oracle).
- **One precision failure found + fixed:** an applicative cross-reference ("Lov … § 2-1 GJELDER FOR …",
  making another law apply — not a change) was localized as a target. Added a public-source amendatory-verb
  guard (`_AMENDATORY`, keyed on `\blyde\b` etc. — NOT "skal lyde" adjacent, since the provision sits
  between "skal" and "lyde": "skal § 21 nr. 3 tredje punktum lyde:"); dropped sections are logged to
  omnibus_unresolved (measured). First-cut guard over-dropped real amendments (avtaleloven 11→7) — the
  `\blyde\b` fix restored full recall at 100% precision. Lesson: recall-guard regexes need the
  provision-between-verb form.
- **Remaining recall lever (measured, not silent):** date-ONLY citations of old laws ("Lov 17. mars 1916 om
  …" with no "nr. N") don't resolve via gazette.datokode → logged as `cite-unresolved`. A date→datokode
  catalog fallback (public: build from the LTI act corpus' own citations) is the next recall step.
- **Next:** full-corpus sweep (all ~2882 acts, cached/resumable — recovers the ~1968 mis-targeted edges
  corpus-wide, not just the 7 spotlight laws) + the date-only fallback. Then re-gate convergence/point-in-time.

## 2026-08-21 — amendment REGISTER built; reopens the "omnibus exhausted" call

- **New eval artifact.** `source/eval/build_register.py` parses every `changesToParent` provenance
  annotation in the NLOD current dump into `data/amendment_register.jsonl.gz` (one row per
  amending-act × target-law × provision × op) + `data/register_index.json` (act → affected laws).
  **32,759 edges, 3,079 amending acts (1,151 multi-law), 554 laws.** This is Lovdata's own amendment
  graph — the ORACLE view. Eval-only (reads the answer key; gitignored, per lessons #7); content is
  public-domain NLOD so it *can* be published as a deliverable, but deliberately, not via recon path.
- **Validated:** register reproduces avtaleloven's amendment history exactly (17 acts, incl. §36 under
  the 1983 general-clause act 1983-03-04-4) and correctly explodes the omnibus "Lov om retting av feil
  m.m. i lovverket" (2003-06-20-45) into **72 laws / 108 ops** — with avtaleloven §14 among them.
- **`source/eval/register_gaps.py` — corpus-wide capture audit vs the register:** of 7,975 amending-act
  edges, we capture **3,975 (49%)**. Of the misses, **1,947 (24% of all edges) are MIS-TARGETED** — the
  act IS in our streams amending some OTHER law, its section for this law dropped (omnibus mono-collapse),
  **recoverable by re-parse, no new harvest** — and 2,053 (25%) are ABSENT (harvest/OCR gap).
- **This partly REVISES the 2026-08-13 "omnibus multi-target lever is single-digit / deprioritised" call.**
  That measurement counted *misfiled* rows inside the structured LTI stream; it missed the *dropped
  secondary-target* failure mode in the gazette/merged stream, which a by-act provenance-anchored count
  shows is the dominant recoverable gap — 24% of the whole amendment graph, worst for old/small codes that
  are only ever secondary targets (avtaleloven 4/17, kjøpsloven 2/7, gjeldsbrevlova 0/13, forvaltningsloven
  1967-02-10-0 **0/57 captured, 28 recoverable**). 66% of ≥10-op acts in the stream are mono-targeted.
- **Next (not yet done):** wire the existing `source/llm/amend._split_sections` (`I lov <cite>` splitter,
  already used by the LLM path + blanket.py) into the DETERMINISTIC gazette/LTI extractor so each op block
  is re-headed to its own section's law. Targets resolve from the ACT text (public), NOT the register
  (answer key). `register_gaps` top-20 = the payoff ranking. Coordinated w/ the live Lovhistorie session
  (source_ref per register row = anchor for its "show source excerpt" button).

## 2026-08-16 (cont.) — EEA-annex scope-out (triage category B): 2012-12-14-81 0.07 → 0.75

- **`is_convention_annex` now also recognizes the `§a<digit>` article form** (data-name "aN", body "Art N …")
  — EEA-regulation / treaty articles incorporated BY REFERENCE, the same un-reconstructable class as the CISG
  "/" annexes, just a different NLOD id marker. Requested by HS; a structural scope-out, NOT a loosening.
- **Verified safe:** across ALL 755 current laws, EVERY `§a<digit>` is an "Art N" incorporated article — 0 are
  real statutory provisions (a real suffix is `§Na`/`§1a`, never `§a1`). So the id form is an objective,
  hand-pick-free marker, exactly like the "/" namespace.
- **Impact:** the target EEA-incorporation law 2012-12-14-81 goes **0.07 → 0.75** (42 of its 46 provisions are
  §aN annex; the 4 real statutory provisions reconstruct fine — the 0.07 was an artifact of scoring
  incorporated-regulation text). Dev gate UNCHANGED at 0.6852 (dev laws use the "/" CISG form, already scoped;
  no dev §aN). 13 laws corpus-wide carry §aN annexes and benefit; the 62-law breadth sample happens to include
  few, so its aggregate is flat, but the fix is correct corpus-wide. Guards PASS.

## 2026-08-16 (cont.) — outlier TRIAGE: the low tail is 3 identifiable causes, none a tooling failure

Root-caused the breadth low outliers (≥.90-rate < 0.5). Three categories:
- **(A) A regex PARA-PARSING bug.** `lti_amendments._PARA` had `\d+…\s*[a-z]?` — the `\s*` before the
  suffix grabs the "s" from "skal", so "§ 1 skal lyde" parsed as **§1s**; the whole-provision op never keyed
  to §1 (Statens pensjonsfond §1 stayed EMPTY → rate 0.0). The fix (`[a-z](?![a-z])` — a letter not followed
  by a letter; keeps real spaced suffixes "§ 2-11 a") is CORRECT and lifts the outlier (0.0→0.25) + breadth
  (+0.006) — **but it REGRESSED the dev set −3** (568→565): enabling the previously-suppressed ops surfaces a
  not-in-force/ordering interaction (the bug was accidentally masking 3 bad ops). Per zero-regression, REVERTED;
  the para bug + its in-force coupling are logged for when the in-force gate lands. Real bug, not shippable
  alone.
- **(B) EEA-annex incorporation.** 2012-12-14-81 (base 4, current 46): the §aN provisions are "Art 1", "Art 2"
  … — EEA-regulation articles INCORPORATED BY REFERENCE (same class as kjøpsloven's CISG), un-reconstructable
  from Lovtidend, but `is_convention_annex` (keys on the "/" marker) misses the §aN form → they drag the score.
  A measurement-scoping fix (extend the annex predicate to the §aN incorporated-regulation form) — clean-ish,
  but needs care that §aN is never a real provision, so deferred to a scoping pass.
- **(C) Heavy rewrite / uncaptured whole-provision amendments.** vaktvirksomhet (2001-01-05-1), markedsførings-
  loven (2009-01-09-2): base-vs-current ≈0 despite ops — the law was substantially reworded/expanded and the
  whole-provision replacement amendments aren't captured or don't apply. Amendment COVERAGE (data), the known
  limit.
- **Conclusion: the outliers are NOT tooling failures** — they're one regex bug (fixable, gated on in-force),
  annex-incorporation (measurement), and amendment coverage (data). The breadth median (0.89) is robust; the
  low tail is a per-law triage list with identified causes, not a systematic gap.

## 2026-08-16 (cont.) — BREADTH: pipeline generalizes to the clean-base corpus (median 0.89, far above dev 0.685)

- **`source/eval/breadth.py`** — reconstruction quality across the clean-base corpus, not the 9-law dev set.
  For non-dev post-2001 laws present in BOTH the LTI dump and the current dump (366 candidates), it builds the
  LTI enactment base IN MEMORY (no enactment JSONs written), replays amendments, and scores vs current.
- **Result (n=62): mean ≥0.90 rate 0.833, MEDIAN 0.887; mean ≥0.98 rate 0.748. 47/62 (76%) reconstruct ≥80%
  of provisions at ≥0.90; only 3 below 0.5.** Quartiles Q1=0.80 / Q2=0.89 / Q3=0.96.
- **This reframes the quality story.** The dev-set convergence 0.685 is a PESSIMISTIC, OCR-heavy subset (the 9
  dev laws were chosen to stress the hardest pre-2001/booklet cases). On the clean-base MAJORITY of the corpus
  — the ~366 post-2001 statutes the tools scale to — reconstruction is strong (median 0.89), no OCR floor.
  The tools built this session (base segmenter, amendment extractor, align, blanket parser) are validated at
  breadth, which the 9-law gate never measured. The genuine deliverable is: clean-base laws reconstruct at
  ~0.89 median ≥0.90-rate corpus-wide, plus the point-in-time μ 0.879; the OCR pre-2001 tail is the minority
  drag. Low outliers (2005-12-21-123 rate 0.0, 2001-01-05-1 0.18) are individual base/coverage issues (LTI act
  not a clean enactment, or missing amendments), not systematic — a per-law triage list, not a tooling gap.

## 2026-08-16 (cont.) — blanket-reform parser BUILT (correct); confirms the dev-set convergence CEILING

- **`source/parse/blanket.py`** — captures terminology reforms "ordet/uttrykket «A» endres til «B»" /
  "endres «A» til «B»" / "«A» erstattes med «B»", attributed to the target-law block (`I lov <cite>` split),
  applied in `pipeline.reconstruct` as a deterministic `str.replace` over provisions containing term A. Uses a
  RELIABLE regex (guillemets are unambiguous delimiters — the right tool per decisions.md, not a fragile
  judgment) and DROPS the fragile "§§ 10 første ledd, …" scope list (term A is specific, so applying A→B
  wherever A appears in the law reproduces the listed scope robustly). Skips `«§ 54» til «§ 70»` cross-ref
  renumbers (structural, not terminology). Source-specified replace → no fabrication.
- **Correct + safe, but +0 on the dev set: only 1 dev-law reform exists** (rettsgebyr
  Rikstrygdeverket→Arbeids- og velferdsdirektoratet — applied cleanly, 0 old-term left, no regression). The
  reforms that hit MANY laws (Aetat, vegkontoret, skifteretten→tingretten) target NON-dev laws, so the parser
  is valuable at CORPUS scale but the 9-law dev set doesn't measure it. The dev-set modernization gaps
  (avtaleloven §38 "nogen gaat ind paa"→"noen på grunn av") are PRE-2001 spelling drift + uncaptured
  rewordings, NOT post-2001 «X»→«Y» term reforms, so the LTI parser can't reach them.
- **CONCLUSION — the dev-set convergence (0.6852) is at its practical CEILING.** Three levers built this
  session (LLM amendment parsing, align ledd targeting, blanket-reform parser) are each correct + safe + zero-
  regression, and each is +0 on the dev set — because the dev-set residual is the fundamental limits already
  named in decisions.md: OCR fidelity + pre-2001 coverage. Further dev-set convergence needs OCR correction
  (fabrication-risky, declined) or more pre-2001 harvest, NOT more parsers. The value of these tools is (a)
  CORPUS BREADTH (they help the ~750 non-dev statutes) and (b) the POINT-IN-TIME deliverable (μ 0.879,
  clean-base ~0.96+ — the project's actual strength). The productive next work is breadth or the deliverable,
  not the 9-law convergence gate.

## 2026-08-16 (cont.) — ledd content-first targeting; and the "35% ledd bucket" is OVER-ATTRIBUTED

- **`ledd.apply` REPLACE now addresses by CONTENT first (align), ordinal as fallback** — restructured so an
  out-of-ordinal-range op (e.g. "§9-15 syvende ledd" when the provision now has 3 ledds, an earlier repeal
  having shortened it) is rescued by content match instead of flagged. Correct + version-robust; **no-regression
  check improved 0 / REGRESSED 0** (the dev set doesn't exercise version-shift enough to cross τ, but it's the
  right logic and helps the broader corpus / point-in-time).
- **The decisive finding: the `loss_breakdown` `engine-gap:ledd` bucket (97, 37%) is OVER-ATTRIBUTED.** Making
  the LLM sub-provision ops correct + applying them (this + prior entry) did NOT shrink it. Traced avtaleloven
  §38 (0.34, "engine-gap:ledd"): its recon is the 1918 ENACTMENT spelling ("Har nogen gaat ind paa"), current
  is MODERN ("Har noen på grunn av"), and §38 has **no op at all** — the nearby §38*b* ledd ops were
  mis-associated. So its gap is **OCR-era spelling drift + an uncaptured blanket modernization reform**, not a
  ledd-application failure. Many of the 97 are like this (OCR / blanket-reform / base), which correct
  sub-provision ops cannot fix.
- **Honest conclusion (dev set): the amendment/ledd thread has reached its productive end here.** The LLM
  amendment parsing (correct attribution — fixed the §21-15-class corruption, applied-wrong 31→24) and align
  ledd targeting are correct + safe, but the DEV-SET residual is dominated by the fundamental limits already
  named in decisions.md — **OCR fidelity + uncaptured (blanket) reforms** — not ledd application. Further
  dev-set convergence needs either OCR correction (fabrication-risky, declined) or a blanket-reform capture
  parser ("uttrykket «A» endres til «B» i følgende bestemmelser: …"), not more ledd work. The ledd machinery
  remains valuable for the broader corpus + point-in-time; TODO: refine `loss_breakdown` so `engine-gap:ledd`
  doesn't absorb OCR/reform/base gaps (mis-attribution inflates the apparent lever).

## 2026-08-16 — LLM amendment ops WIRED (correct attribution + payloads); gain gated on the ledd ENGINE

- **Refactored `amend.py` to PER-SECTION extraction** — split the act on `I lov <cite>` (not the fragile
  `_BLOCK_HEADER`, which required "gjøres følgende endringer" and over-ran), one LLM call per target-law
  section (`AmendmentOps` schema), with `only_targets` to skip laws we don't score. This fixed the real
  `whole_only=False` blocker, which was NOT payload over-capture alone but **block MIS-ATTRIBUTION**:
  act 2021-04-23-22's `§21-15 annet ledd annet punktum` belongs to **finansforetaksloven** (which also has a
  §21-15); the regex over-ran the block and filed it onto **vphl**, corrupting vphl §21-15. Per-section
  attribution fixes it (§21-15 → finansforetaksloven, 137-char payload not the regex's 1168), verified.
- **Built `data/llm_amendments.jsonl.gz` (456 sub-provision ops over the 88 dev-law delta-acts)** and wired it
  into `pipeline.load_ops` as a third stream (gitignored, dated via inforce, per-section anchor payloads
  source-verified). Robustness: per-section `try/except` (one section can't kill the build), 90s client
  timeout, `only_targets` dev filter.
- **Result: clean merge, NO regression** (guards PASS, §21-15 correctly NOT on vphl), but convergence barely
  moves — **OCR-calib UNCHANGED 0.6852, strict τ +2 (493→495)**. Diagnosis: the LLM ops reach replay correctly
  but the **ledd ENGINE flags ~90 of vphl's sub-provision ops** (can't resolve the address on the base). So
  the ledd bucket is limited by APPLICATION, not parsing — as predicted. Correct parsing was necessary but not
  sufficient.
- **NEXT (the actual 35% unlock): ledd APPLICATION.** LLM ledd-segmentation (split a provision into ledds —
  boundaries-only, so OCR bases become addressable) + `align.target_ledd` content-targeting inside the ledd
  engine, so the ~90 flagged ops apply. The parsing foundation (this entry) + `align` idempotency/targeting
  (shipped) + this stream are the prerequisites. Also cleaned up the dead single-call path (amend_ops prompt +
  AmendmentExtraction/Block schemas).

## 2026-08-14 (cont.) — LLM amendment op-extractor BUILT (source/llm/amend.py); completeness needs iteration

- **Built `source/llm/amend.py` + `AmendmentExtraction` schema + `prompts/amend_ops_system.txt`** (llmkit,
  boundaries-only): parses an amending act into ops keyed to the amendment-stream schema, with payloads
  located by verbatim head/tail ANCHORS and sliced from the source (so a sub-provision payload has a CORRECT
  boundary, unlike the regex over-capture). Anchor not found → op FLAGGED + dropped (fabrication-safe).
- **Anchor mechanism works:** on act `2021-04-23-22`, **11/11 payloads source-verified, 0 flagged**, reasonable
  payload lengths.
- **But extraction COMPLETENESS on hard omnibus acts needs prompt iteration.** On that act's vphl block the LLM
  got §17-1 but MISSED the §21-15 punktum op — so I could not directly A/B the 1168-char over-capture. NB the
  REGEX also fails on this block (4 vphl ops all `paragraph=None`, still over-capturing 1168/1488) — the act is
  genuinely hard for both; it is not a clean validation case. The anchor PAYLOAD-boundary fix is sound; the gap
  is op RECALL on dense multi-block acts (prompt/chunking iteration — mirror the base segmenter's per-block
  approach; consider one call per target-law block).
- **Status:** the module is the foundation for the `whole_only=False` unlock but is NOT yet wired in — that
  needs (a) extraction-completeness iteration to match/beat regex op-recall, then (b) merge LLM sub-provision
  ops over the regex ones in the stream, then (c) flip `whole_only=False` behind the per-provision no-regression
  gate (idempotency + content-targeting from the prior entry are already in place). Prototype scripts +
  collected amendment bodies in scratch.

## 2026-08-14 (cont.) — ledd idempotency + version-robust targeting: 0.673 → 0.685 (+10, zero regression)

- **Wired `align` into `ledd.apply` (replace + insert branches):** (a) IDEMPOTENCY — skip when a ledd
  already equals the new text (`align.target_ledd(...).already_applied`), the double-application fix; (b)
  VERSION-ROBUST TARGETING — address the ledd by CONTENT (argmax-similarity with a margin) not the
  version-dependent ordinal, falling back to the ordinal when the content match is ambiguous.
- **Clean +10 on the SHIPPED path:** convergence **0.6731 → 0.6852** (558 → 568), guards PASS, **per-provision
  no-regression check: improved 10, REGRESSED 0** (verified my ledd.py vs committed, both whole_only=True). The
  gain is on the EXTERNAL amendment stream's ledd ops (LTI whole_only=True emits only whole-provision + sub-unit
  repeals, so the win comes from the external stream's sub-provision replaces now applying idempotently +
  content-targeted).
- **`whole_only=False` (full sub-provision replace/add) STILL deferred — but the blocker is now precisely
  diagnosed and it is NOT idempotency.** Enabling it nets +9 gross but with 3 per-provision regressions
  (§21-15 1.0→0.729, §5-27 0.981→0.659, §67 0.943→0.81). Traced §21-15: its op `§21-15 annet ledd annet
  punktum skal lyde:` carries a **1168-char payload** (a punktum is one sentence) — the regex LTI parser
  **OVER-CAPTURED the payload boundary** (the `applied-wrong`/block-truncation bucket), so a punktum-replace
  blows the provision to 2752 chars. This is exactly what the **LLM amendment anchor extractor fixes (96%
  payloads source-verified)** and the regex can't → `whole_only=False` is BLOCKED ON the LLM amendment payload
  extractor, not the ledd engine. Idempotency + targeting (this entry) are the prerequisite; the LLM payloads
  are the unlock. `lti_amendments.build(whole_only=...)` is now threaded (default True) for that future flip.

## 2026-08-14 (cont.) — ledd reconstruction design: LLM boundaries + similarity alignment (the 35% bucket)

- **`loss_breakdown` reframed phase-2:** the biggest miss bucket is `engine-gap:ledd` (35%, 95 provisions)
  — sub-provision ops. Parsing is easy; safe APPLICATION is the hard part. Also quantified the fundamental
  ceilings (answered "why not 100%"): OCR character noise 11% (irreducible — we slice source, never
  LLM-correct chars → OCR bases cap ~0.90–0.94), amendment coverage 24% (data/harvest, not algorithm), ledd
  application 35%, renumber/move 6%. Clean-base laws have no OCR floor (vphl enactment 0.997).
- **Design + prototype: LLM + similarity solves ledd application (Henrik's insight), fabrication-safe.**
  Three sub-problems, all solved (see docs/thinking.md): (1) ledd segmentation → the boundaries-only LLM one
  level down; (2) WHICH ledd → target by TEXT SIMILARITY not the version-dependent ordinal; (3) idempotency
  → skip if the target already equals the new text.
- **Prototype on vphl §3-1 (6 ledds) — all three confirmed:**
  - targeting: similarity discriminates cleanly (0.89 for the amended ledd vs 0.1–0.37 for the rest), agrees
    with the ordinal on the un-shifted provision;
  - **version-shift (the killer case): after a simulated earlier insert, the ORDINAL picks the WRONG ledd
    (0.37) while SIMILARITY picks the RIGHT one (0.89)** — content-match is version-robust, ordinals aren't;
  - **idempotency: after applying, sim(target, new_text)=1.000 → re-application SKIPS** — directly solves the
    double-application bug that blocked the deferred sub-provision +3.
- **Application is deterministic + verified:** REPLACE by argmax-similarity (skip if ≈1); INSERT by ordinal +
  end-state alignment check; REPEAL by match + verify-absence; then align reconstructed ledds to the endpoint
  1-1 by similarity and FLAG on mismatch. Content is always a source slice; no ledd text is generated.
  NEXT: build `source/parse/align.py` (similarity matcher) + the ledd boundaries-only extractor, wire into
  replay behind the gate.

## 2026-08-14 (cont.) — base-migration crank: LLM base helps ONLY heading-detection-failure laws (scoped)

- **Cranked the next OCR laws behind the gate; the disciplined outcome is a scope finding, not a blanket
  migration.** oreigningslova (nynorsk): LLM base built clean (36 provisions, 0 dropped, 100% substring) but
  convergence **18 → 18** (no change) — its `§` headings parse fine with regex; the 15 misses are
  content/amendments, not segmentation. REVERTED (per decisions.md: migrate only on a confirmed win).
- **Diagnosed the other candidates — same story:** mesterbrev regex base is 10/10 correct ids (its 4/11 is
  the later-added §1a + amendments, not segmentation); rettsgebyr is a 1992 SNAPSHOT base (base_as_of), so its
  4/34 is snapshot+amendment confounding, not a clean segmentation gap.
- **Scope conclusion (recorded in `build_enactment.LLM_BASE_LAWS` comment):** the LLM base wins specifically
  on heading-DETECTION failures — old period-less layouts (avtaleloven ✓, 30→33) and garbled-`§N-M` booklets
  (aksjeloven-2001 booklet ✓, 192 vs 153). The clean-heading gazette dev laws (foreldelse/oreigning/mesterbrev)
  don't benefit. So on the DEV SET, avtaleloven is the base-segmentation win; the broader payoff is the full
  pre-2001 corpus at scale (many old-layout/booklet statutes) + the booklet-GT path, not the remaining 9-law
  dev set. `LLM_BASE_LAWS` stays {avtaleloven}; the gate-gated crank is the mechanism to add more when a real
  win appears (e.g. if booklet bases are adopted).

## 2026-08-14 (cont.) — LLM base segmenter PRODUCTIONISED + wired into the gate (0.669 → 0.673)

- **Built `source/llm/` (llmkit convention):** `schemas.py` (`BaseSegmentation` — boundaries-only,
  ExtractionSchema), `prompts/segment_base_system.txt` (law-agnostic heading prompt), `segment.py`
  (`segment_base()` — llmkit-cached + Pydantic-validated + structured-outputs extraction, gpt-4.1, with
  deterministic invariant-repair (monotonic/dedup), a **build-time substring assertion** that RAISES if any
  provision isn't a verbatim source slice, and a heading-matches-id cross-check). Cache at
  `data/llm_cache/base_segment/` (gitignored). G1-safe: sees only public-domain OCR.
- **Wired opt-in into `build_enactment`:** `LLM_BASE_LAWS = {avtaleloven}` (extend post-gate); `build(dk)`
  routes those laws through `_segment_law` → the LLM base, tagging `source.llm=True`. Clean LTI bases keep the
  deterministic path.
- **Gate confirms it in production:** avtaleloven **30 → 33/45 @≥0.90**, overall convergence **0.6695 →
  0.6731** (555 → 558 statutory provisions), **all guards PASS** (G1/G2/G3 — the LLM base clears the
  anti-gaming base-integrity check), zero regression elsewhere. avtaleloven base is 40/40 substring-verified
  (100% source-faithful), 0 dropped, 0 id-mismatch. Point-in-time μ unchanged (no held-out GT for avtaleloven).
- **This is the productionisation milestone:** the validated LLM base is now a real, cached, audited,
  fabrication-guarded build input in the pipeline. NEXT: extend `LLM_BASE_LAWS` to the other weak OCR laws
  (oreigning/mesterbrev/kjøp/rettsgebyr) one at a time behind the gate; add the anchor mode for line-break-poor
  sources; then phase-2 amendment-side swap. Migrate the cache to llmkit's schema-aware key when convenient.

## 2026-08-14 (cont.) — END-TO-END base swap validated: LLM base beats regex base in the real pipeline (GO)

- **Assembled the LLM base into the ACTUAL reconstruction** (same amendment stream, same replay) and scored
  convergence-to-current — the go/no-go for defaulting the LLM path on OCR-base laws. avtaleloven (1918, the
  documented hard case: old layout, period-less `§ N (tittel)` headings, 45 statutory provisions):
  - LLM base 40 provisions, **substring 40/40 (100% source-faithful)**, vs regex base 39.
  - base-only vs current: **LLM 30/45 μ0.766 vs regex 27/45 μ0.721**.
  - base + amendments (full convergence): **LLM 33/45 μ0.809 vs regex 30/45 μ0.764** — **+3 provisions,
    +0.045 μ, end-to-end, in the real pipeline, only the base swapped.**
- **Two OCR laws now confirm the base swap wins:** aksjeloven-2001 booklet (LLM base 192 vs regex 153 @≥0.90
  vs the 2001 oracle) + avtaleloven (33 vs 30 @≥0.90 convergence). **VERDICT: GO** to default the LLM-segmented
  base for OCR-base laws (opt-in per law, clean LTI bases keep the deterministic path). The amendment-side LLM
  swap (pre-2001 gazette endringslov) is phase 2 — bigger (identify + LLM-parse every amending act across the
  harvest), and validated in isolation already (27/27 laws, ops exact, payloads source-verified via line-labels
  or anchors).
- **Production path:** `source/parse/llm_segment.py` via llmkit (cached, Pydantic-validated with the
  monotonic/coverage/heading-matches-number invariants in the validator; audit trail), wired opt-in into
  `enactment_base`/`build_enactment` for OCR-base laws. G1-safe: the model sees only public-domain OCR. Then
  re-run the gate — expect the OCR pre-2001 tail (the biggest deterministic drag) to lift, and eventually
  retire `_HEAD`/`_repair_headings`/`_GARBLED_SECT` for those laws.

## 2026-08-14 (cont.) — amendment payloads fixed (instruction-line slice) + similarity-matching for renumbers

- **Amendment payload extraction (Calibration 4 gap) FIXED.** Free-form payload line-RANGES were 0/80
  substring-verified (LLM-arithmetic weakness). Switched to the base's mechanism: LLM returns only the
  INSTRUCTION line per op; payload sliced deterministically (instruction_i → next instruction). One catch:
  the LTI XML flattened to plain text via `_xml_text` has almost NO newlines (tags → spaces), so line-
  numbering was meaningless; re-extracted with a newline-preserving strip (block tags → `\n`, 547 real
  lines). Result: **payloads 64/80 = 80% substring-verified** (was 0); remaining 20% are boundary edge-cases
  (off-by-one / multi-line joins), flaggable, not fabrication. Amendment extractor now validated end-to-end:
  structure (27 laws), ops (exact), payloads (source-verified). NB: LTI is the wrong long-term testbed (already
  clean/structured — our parser handles it); the LLM's value is on pre-2001 GAZETTE amendments (OCR, real lines).
- **ANCHOR fallback for text WITHOUT line breaks (Henrik's idea) — validated.** When the source has no
  reliable line structure (flattened XML; the 0-newline LTI plain text where line-numbering scored 0/80), the
  LLM returns per op the FIRST and LAST ~6 tokens of the payload VERBATIM; deterministic code `find()`s the
  head then the tail (from a monotonic cursor → repeated anchors resolve to the next occurrence, enforcing
  order) and slices `source[head:tail]`. On the 0-newline text: **76/79 payloads (96%) located and
  source-sliced, 3 flagged not-found** (anchor didn't match exactly → flag, no fabrication). aksjeloven
  payloads §4-4 532 / §4-11 1480 chars ≈ our parser's 540 / 1495. The head/tail are LOCATING QUOTES, not
  content — the corpus text is the source slice between them, and a paraphrased anchor fails `find()` and
  flags. So: line numbers when the text is line-structured (OCR gazettes), anchors otherwise — both keep
  content as verbatim source slices with the substring guarantee, both self-verify.
- **Similarity-based identity matching over time (Henrik's idea) — PROTOTYPED, deterministic, fabrication-safe.**
  Track a provision/ledd by TEXT not id, so renumbers (`nåværende §X blir §Y`) and restructures are recovered
  from content. Pure alignment via `metrics.similarity` — links existing units, never generates, so
  fabrication-free by construction. On vphl @2021 (the MiFID-restructure drag): recovered **2 real renumbers**
  (GT §20-1↔recon §16-1 sim 0.92; §20-3↔§16-3 sim 0.96) that id-matching missed, and correctly **flagged 52 as
  genuinely missing** (best match <0.90 → NOT force-matched — the safety property). Diagnostic bonus: it shows
  vphl-2018's drag is mostly MISSING CONTENT (52), not renumbering (2) — so the amendment extractor is the
  bigger vphl-2018 lever and similarity-matching is the complementary tool for the ~35-provision renumber tail
  + ledd alignment + as a text-based validation matcher (catch LLM-mis-numbered-but-text-right cases).

## 2026-08-14 (cont.) — LLM boundaries-only segmentation: CALIBRATED (concept validated, safety proven)

- **Direction written up in `docs/thinking.md`** and prototyped (scratchpad, not committed): an LLM reads
  line-numbered OCR and returns ONLY `{paragraf_id, heading_line}` per provision — never text; deterministic
  code slices the source. Every provision string is a verbatim source slice → content fabrication is
  structurally impossible (the substring guarantee); fabrication reduces to bounded, self-detecting
  localization error.
- **Calibration 1 — foreldelsesloven (easy, `§ N.` period-headings):** LLM found 32 provisions, monotonic,
  **32/32 substring-verified**, and MATCHED the regex parse (sim 0.347 vs 0.342). Validates safety + no-harm;
  no upside because the regex already segments period-headings fine (the 46 missing ids are the out-of-scope
  limitation-convention annex, `§fik/aN`, which neither method can nor should recover).
- **Calibration 2 — aksjeloven-2001 booklet (the documented 71-of-279 heading failure), truth = 2001 oracle,
  265 statutory provisions:**
  - strict `_HEAD` regex: **69** found, 17 @≥0.90, median 0.000 (the catastrophic segmentation failure).
  - repaired regex (current best, hand-tuned `_repair_headings`/`_GARBLED_SECT`): 253 found, 153 @≥0.90,
    median 0.921, substring 190/253 (75%).
  - **LLM segmentation (gpt-4o-mini, ONE prompt, no repair stack): 253 found, 151 @≥0.90, median 0.915,
    substring 251/251 (100%).**
  - Takeaways: (a) the LLM reproduces the hand-tuned repaired-regex result generically, from one prompt,
    turning 69→253 with no bespoke code; (b) it is MORE source-faithful (100% substring vs the regex's 75% —
    the regex's OCR post-correction alters text); (c) it emitted one non-monotonic boundary, which the
    deterministic monotonic invariant CAUGHT (flag-don't-fabricate working) — the invariant guards are
    load-bearing, as `thinking.md` predicted.
- **Calibration 3 — base segmenter v2 (gpt-4.1 + invariant-repair) BEATS the regex.** Same aksjeloven-2001
  booklet: gpt-4.1 found 264 provisions, **0 dropped by the monotonic/dedup guard** (clean), **264/265
  truth-ids, 192 @≥0.90, median 0.938, substring 264/264 (100%)**. That is **+39 well-reconstructed
  provisions over the hand-tuned repaired regex (153→192)** and +11 ids, 100% source-faithful, one prompt,
  no per-law code. The stronger model + guard closed the gap and passed it — the LLM base segmenter is now
  strictly better than the regex stack on the hardest documented case.
- **Calibration 4 — amendment op-extractor (gpt-4.1), omnibus act lov 2019-03-15-6.** Same boundaries-only
  discipline extended to amendments: LLM emits per-op `{target_law, target_paragraf, op_type, payload span}`,
  deterministic code slices payloads. Two-level schema (block→law→ops). Results:
  - **Target-law attribution: 27/27 resolved — the LLM found ALL 27 amended laws; our `lti_amendments`
    parser catches only 6** (misses 21, incl. dev-law foreldelsesloven). Solves the documented "omnibus
    multi-target" lever outright.
  - **Op identification exact** on aksjeloven: LLM `[§4-4, §4-11]` = ours.
  - **Gap: payload extraction 0/80 substring-verified** — free-form payload line-RANGES are unreliable (the
    same LLM-arithmetic weakness as char offsets, now on end-lines). FIX = reuse the base mechanism: LLM
    returns the INSTRUCTION line only; slice payload deterministically to the next instruction (or verbatim
    anchors). Boundaries, not arithmetic. One more iteration.
- **Honest read:** base segmentation is now a clear WIN over the regex (Calibration 3), and amendment
  STRUCTURE/attribution is a clear win too (Calibration 4: 27 vs 6 laws, exact op match). The remaining piece
  is amendment PAYLOAD slicing via the instruction-line method (safety-critical; the substring guarantee must
  hold there too). NEXT: (a) the payload-line fix; (b) the end-to-end test — LLM base + LLM amendments vs the
  held-out point-in-time on a pre-2001 OCR law, zero per-version regression = go/no-go to default the LLM path
  for OCR-base laws. Production impl uses llmkit (cached, Pydantic-validated, audited); invariants in the
  validator; G1-safe (model sees only public-domain source).

## 2026-08-14 (cont.) — GT footnote-table drop: deliverable rate 0.564 → 0.782 (μ 0.857 → 0.879)

- **`lovdata_html.py` now drops the Lovdata FOOTNOTE apparatus from the ground-truth parse.** The
  export appends editorial cross-references ("Se § X", "Jf. lov Y") as a two-column table
  `[footnote-index, note-text]` at the end of each provision; the old parser tag-stripped these INTO
  the scored GT text, but neither the current-text reader (parse_lovdata_xml) nor the reconstruction
  carries them, so clean-law provisions read ~10-20% longer on the GT side and were scored as
  near-misses. Removing them is the symmetric, correct thing — the same class as the strip_annotation
  provenance strip. **Maintainer sign-off 2026-08-14.**
- **SEMANTIC discriminator, not a font-size heuristic:** `_is_footnote_table` = every `<tr>` has
  exactly two `<td>` and the first is a BARE integer (the note index). A first cut on "table contains
  9pt" over-removed vphl's STATUTORY tables (§9-16a/§10-15a) — the semantic test preserves them (identical
  aggregate, no statutory-table loss).
- **Result (deliverable / point-in-time): μ 0.857 → 0.879, rate 0.564 → 0.782.** Convergence UNCHANGED
  at 0.6695 (the gate doesn't use lovdata_html), guards PASS. Clean laws now strong across dates:
  vphl 2009 **0.990**/0.913, 2014 **0.977**/0.863, enactment **0.997**; tjenesteloven **0.964**/0.966 &
  **0.963**/0.931. OCR aksjeloven 2001/2003 also up (rate 0.52→0.71 — footnotes hit OCR laws too).
- **Two small wobbles, traced + honest:** vphl 2021 (rate 0.777→0.713) and aksjeloven 2024 (−0.01). NOT
  over-removal (semantic test only touches footnote tables) — a SEPARATE recon-side entanglement: on some
  vphl provisions the RECONSTRUCTION itself carries footnote-ish text (from LTI amendment bodies), so
  removing the GT footnotes exposes that recon junk. Follow-up (strip footnote-ish text on the recon side
  too), logged in todo — not a blocker; the net is strongly positive.
- **Deliverable story now:** clean-base point-in-time reconstructs past states at ~0.96-0.99 (enactment
  near-perfect); the two named drags are the OCR pre-2001 tail and the renumber/move structural tail
  (vphl 2018 MiFID still 0.536). The recon-side footnote entanglement is the next fidelity lever.

## 2026-08-14 (cont.) — strip_annotation COMPLETENESS fix (nynorsk + in-force footnotes): 0.662 → 0.670

- **Traced tjenesteloven's high-mean/low-rate point-in-time** (mean 0.91, rate 0.24) to its cause —
  and it was NOT a base-extraction bug (my first guess) NOR amendments (every miss ops=0). It split
  three ways: (i) §28 scored 0.72 on an unstripped **in-force footnote** the metric missed; (ii) §29
  is Lovdata's **editorial redaction** of the "Endringer i andre lover" list to "– – –" (our base
  faithfully carries the enacted enumeration — flag, don't chase); (iii) the ~17 "near" misses are
  NOT reconstruction errors — recon matches CURRENT text at convergence 0.955; the Lovdata GT
  provisions are ~10-20% longer, i.e. a **lovdata_html.py oracle-parse length inflation** (depresses
  clean-law point-in-time; separate measurement-side item, see todo).
- **Root cause of (i) = `strip_annotation` was INCOMPLETE, not a base bug.** It was bokmål-only, so
  nynorsk provenance ("Endra/Oppheva ved lov …") leaked, and it stripped NO in-force-footnote form, so
  bare "(ikr. … iflg. res. …)" notes and the "<marker> Fra <date> iflg. res. … nr. <n>." footnote
  (§28) survived into the scored text. Completing it (nynorsk verbs + in-place removal of in-force
  notes) is a CORRECTNESS fix of the same class as the signed-off `autojunk` fix — it removes
  non-statutory provenance the strip already targeted, never statutory text. **Maintainer sign-off
  2026-08-14** (recorded in the docstring).
- **Two subtleties caught by a per-provision no-regression guard** (mandatory for a metric change):
  (a) the verb match must stay CASE-SENSITIVE — lowercase "… som endret ved forordning (EU) …" is
  STATUTORY prose, not provenance (an early re.I version cut vphl §3-5 0.97→0.38); (b) in-force notes
  appear INLINE mid-provision followed by more law text (aksjeloven §10-23 "… (ikr. …) I. Lån med rett
  …"), so they must be REMOVED IN PLACE, not truncated-at-first-occurrence; and (c) the footnote marker
  differs by source — current NLOD renders "1 1 Fra", Lovdata GT renders "0 Fra" — so the marker is
  `(?:\d+\s+)+`, not a fixed pair (this is why the first pass moved convergence but not point-in-time).
  Final guard: **19 provisions improve, 0 regress** across all 1008.
- **Result: convergence 0.6622 → 0.6695 (+6, 549→555), guards PASS, zero τ-regression. Point-in-time
  μ 0.855 → 0.857; tjenesteloven 0.911/0.913 → 0.921/0.923** (§28 → 1.0 on the held-out set). §29 stays
  flagged (editorial "– – –"); the lovdata_html length-inflation is the next measurement-side lever.

## 2026-08-14 (cont.) — clean-base point-in-time CURVE (7 more GT versions); 2018 vphl dip = MiFID-II renumber act

- **Henrik downloaded 6 more Lovdata-Pro HIST versions** — 4 more vphl (`2007-06-29-75`: enactment
  2007-06-29, 2009-12-21, 2018-07-20, 2021-10-04) + 2 tjenesteloven (`2009-06-19-103`: 2009-12-28,
  2020-07-01). Filed to `data/ground_truth/<dk>/`, registered in `index.csv`, scored (held-out: filed +
  scored, not inspected). Aggregate point-in-time now **n=10, μ=0.855, rate 0.555**.
- **The clean-base curve (vphl, τ=0.98):** enactment **0.997** (our enactment base ≈ Lovdata's text —
  validates the base build) · 2009-12-21 **0.967** · 2014-01-01 **0.968** · 2018-07-20 **0.529** ·
  2021-10-04 **0.846**. **tjenesteloven** (clean, 29 prov): 2009 **0.911**, 2020 **0.913** (mean ~0.91
  confirms clean laws ≈0.90+; low rate is n=29 granularity at τ=0.98). So OUTSIDE the 2018 dip, clean-base
  point-in-time is 0.85–0.97 — strong, and far above OCR-base aksjeloven (~0.80).
- **The 2018-07-20 dip to 0.529 is DIAGNOSED (from our own op stream, not the GT):** a single 186-op act,
  **`lov 2018-06-15-35`** (MiFID II/MiFIR implementation), rewrites+renumbers vphl wholesale. At 2018-07-20
  the reconstruction carries 55 flags (10 renumber + 7 unknown + move ops we FLAG-don't-fabricate), so the
  mid-restructuring state diverges; by 2021 later whole-provision replacements (`lov 2019-06-21-41`, 73 ops)
  overwrite those §§ with full new bodies we CAN apply, healing it back to 0.846. **Not a clean-base
  failure — it's the renumber/move structural tail** (the known hard residual in todo.md), now with
  concrete point-in-time cost. A big consolidating amendment is worst right after it lands and self-heals
  as clean replacements supersede the renumbers.
- **Observation (not acted on — would risk tuning on GT):** tjenesteloven shows high mean (~0.91) but low
  rate (~0.25) — provisions cluster just BELOW τ=0.98, a systematic near-miss (formatting/whitespace?) on
  an otherwise clean law. If real, a normalization could lift rate a lot; investigate structurally later.
- **Takeaway for the deliverable:** clean-base reconstruction is publishable-strong (0.85–0.997 across
  vphl/tjeneste dates, enactment near-perfect); the two drags are (i) OCR pre-2001 bases and (ii) the
  renumber/move tail right after big consolidating acts — both already on the ledger, neither a surprise.

## 2026-08-14 (cont.) — DECISIVE clean-base point-in-time result: vphl 2014 → 0.968

- **Henrik downloaded the vphl (`2007-06-29-75`) 2014-01-01 Lovdata-Pro HIST version** — the clean-base
  test CLAUDE.md/todo flagged as the highest-value step. Filed to `data/ground_truth/2007-06-29-75/`,
  registered in `index.csv`, scored via `source.eval.status` (held-out discipline: filed + scored, not
  inspected).
- **Result: verdipapirhandelloven, point-in-time as of 2014-01-01, 300 provisions → mean similarity
  0.968, rate 0.69 @ τ=0.98.** Versus the OCR-base aksjeloven (~0.80 mean, ~0.52-0.61 rate @ τ=0.90).
  This CONFIRMS the central thesis: on a clean (born-digital-era) enactment base the reconstruction of a
  PAST state is near-perfect (mean 0.968), and its rate (0.69) tracks its convergence (0.66) — so **the
  deliverable is strong for clean laws; OCR bases are the measured drag**, not a date-specific failure.
- **Aggregate point-in-time μ 0.807 → 0.847** (n_versions 3→4), rate_mean 0.555 → 0.589. The gitignored
  html stays local; only `index.csv` is tracked.
- NEXT (what to ask Henrik for): 2-3 MORE vphl dates across its life (turns one snapshot into a curve) +
  1-2 tjenesteloven (`2009-06-19-103`, conv 0.90 — expect the highest point-in-time) + at least one date
  bracketing a DEFERRED amendment to exercise the new in-force resolver on real GT.

## 2026-08-14 — in-force resolver WIRED (point-in-time deliverable): true ikrafttredelse dates replace the act-date approximation

- **Built `source/parse/inforce.py`** — resolves an amending act's TRUE entry-into-force date
  from two public-domain, offline LTI signals (the follow-up the 2026-08-13 in-force-date entry
  named; NO new harvest needed, the data was already in-corpus): (1) the act's own
  `<dd class="dateInForce">` — a concrete ISO date, else "Kongen bestemmer/fastsetter" (deferred);
  (2) for deferred acts, the triggering `sf-` ikrafttredelsesresolusjon ("(Delt) ikraftsetting av
  lov <cite> …", ~1,189 of them) whose own `dateInForce` is concrete and whose title cites the
  triggered act. Resolution = concrete act date, else earliest trigger date (act-level grain for
  "delt ikraftsetting"), else None (flag-don't-fabricate). Writes a git-ignored, rebuildable cache
  `data/inforce.jsonl.gz`.
- **Coverage:** 2,882 acts → **2,322 resolved (80.6%)** — 1,279 concrete own-date, 1,043 deferred-
  but-triggered, 560 deferred-untriggered (no trigger found → keep fallback). **1,179 acts have a
  true in-force date LATER than their passage date** — precisely the states point-in-time was
  getting wrong.
- **Wired into `lti_amendments.parse_act`**: `date_in_force_resolved = inforce.resolved_date(act) or
  act_date` (fallback preserves old behaviour where unresolved → no regression). `date_in_force`
  stays the passage date. A full `lti_amendments` rebuild now refreshes the index first so it can't
  go stale after a re-harvest (the lazy cache only builds when ABSENT). Rebuilt the stream: **606 of
  1,502 ops (40%) now carry a corrected, later in-force date**, across many laws incl. dev-set
  kjøpsloven.
- **Convergence UNCHANGED at 0.6622, guards PASS, zero τ-regression** — as expected: the convergence
  pass is `as_of=None`, which applies every op regardless of date, so op *dates* don't gate it (the
  2026-08-13 diagnosis). The whole benefit is point-in-time.
- **Point-in-time correctness DEMONSTRATED:** kjøpsloven §7's "fjerde ledd oppheves" (act
  `2002-06-21-34`, passed 2002-06-21, in force 2002-07-01) is now correctly WITHHELD until 2002-07-01
  (§7 keeps its fourth ledd at as_of=2002-06-21, drops it at 2002-07-01) — previously it applied 10
  days early, at the act date. The measured deliverable μ is unchanged at **0.807** because all 3
  held-out GT versions are aksjeloven at 2001/2003 and every deferred act the resolver corrects is
  post-2003 (excluded at those dates either way) — the fix is correct but this GT set doesn't exercise
  a passage-vs-in-force straddle. A clean-base HIST version (vphl/tjeneste, `docs/ground_truth.md`)
  with a mid-life date would move the needle.
- **Deferred (documented in todo):** per-provision partial scope for "delt ikraftsetting" (e.g.
  aksjeloven `2019-03-15-6` §4-13 is act-resolved to 2020-01-01 but that specific § was in a later/
  never batch — act-level over-applies it; still strictly less-early than the act date). Not a
  convergence lever; refines the point-in-time tail.

## 2026-08-13 (cont.) — the −6 was a BLOCK-HEADER LEAK (not in-force); fixed + sub-unit repeals enabled: 0.655 → 0.662

- **RESOLVED the sub-provision −6 — and the earlier same-session "blocked on a res-harvest" call was wrong.**
  Kept digging one step past it. The aksjeloven regressions (§4-13/§5-10/§13-18/§4-24) were NOT
  not-yet-in-force ops — they were **allmennaksjeloven (`1997-06-13-45`) ops mis-attributed to aksjeloven
  (`…-44`)** via a missed block boundary. `lov 2019-03-15-6`'s consequential-amendments chapter introduces
  its nr. 44 block with "**I** lov 13. juni 1997 nr. 44 … gjøres følgende endringer:" but its nr. 45 block
  with "**Lov av** 13. juni 1997 nr. 45 … gjøres følgende endringer:". `_BLOCK_HEADER` required the "I lov"
  prefix, so the nr. 45 block was never bounded and ALL of allmennaksjeloven's VPS ops (§4-13 "registrering i
  en verdipapirsentral" etc. — a *public*-company concept that was never private aksjeloven's §4-13) leaked
  into the nr. 44 block. Same bug-class as the earlier section-vs-block fix, via a header form it missed.
- **Fix (deterministic, no network):** broadened `_BLOCK_HEADER` to accept `(?:I\s+lov|Lov(?:\s+av)?)` before
  the cite. Safe — the "gjøres følgende endringer:" anchor is the real guard and `[^§]*?` can't span a prior
  block's ops (they contain §), so preamble title lines can't false-match. Global effect: +96 correctly-bounded
  blocks across 83 acts, all resolving; the derived stream grew 735 → 1,502 correct missing sections. Under the
  shipped whole-provision path convergence is UNCHANGED at 0.655 (correctness-neutral; the leaked ops weren't
  moving the whole-provision score) — but it flips `whole_only=False` from **net 0 → net +3**.
- **Then captured a CLEAN +6 by enabling SUB-UNIT REPEALS (the safe subset), keeping sub-provision replace/add
  off.** The `whole_only=False` gains split perfectly by op TYPE: all 6 gains are ledd *repeals*
  ("§ X annet ledd oppheves" — kjøpsloven §7/§17/§32/§35/§45/§67, the 2002 forbrukerkjøp reform, from a
  concrete-dated in-force act), all 3 residual regressions are ledd *replacements* ("… skal lyde"). Sub-unit
  repeals are safe: replay routes them through `ledd.apply`, which flags-and-leaves-intact on an unresolved
  address (the 2026-08-13 over-deletion fix), never emptying a §. Enabled them in `_parse_block` (default path).
  **Result: convergence 0.6550 → 0.6622 (+6, 543→549), strict τ 0.5754 → 0.5826, guards PASS, ZERO τ-regression**
  (verified per-provision; the lone non-crossing move is §31 0.747→0.629, already failing, recon longer-not-
  emptied — no score impact, no corruption). Deliverable point-in-time μ unchanged at 0.807 (the +6 are
  kjøpsloven; all 3 held-out GT versions are aksjeloven).
- **The residual −3 replacements (§21-15/§5-27/§16-9) are NOT in-force — I proved it.** Built an in-force
  resolution index from the corpus itself (the ikrafttredelsesresolusjoner are `sf-` forskrifter already in
  `data/lti/`, NOT a missing harvest as I'd first concluded): 1,173 "Ikraftsetting av lov …" resolutions →
  1,007 triggered acts. All three regressing acts ARE triggered/in force (2021-04-23-22 → 2021-07-01,
  2020-11-20-128 → 2021-01-01, etc.), so applying their sub-provision REPLACEMENTS should help but instead
  garbles — i.e. the blocker is **ledd-engine idempotency / double-application** (a whole-provision rebuild +
  an in-force sub-op on one §), the risky ledd tail already deferred, NOT in-force dates. The `sf-` in-force
  index remains available for future point-in-time gating, but convergence doesn't need it.
- **Net: +6 clean (0.662), one deterministic parse fix + one safe scope widening. Deferred: sub-provision
  replace/add (ledd double-application — needs an idempotent ledd apply, then the sf- in-force gate for the
  point-in-time side).**

## 2026-08-13 (cont.) — in-force-date lever DIAGNOSED: the sub-provision −6 is NOT-YET-IN-FORCE ops, not op-ordering (needs a res-harvest, corpus lacks it) [SUPERSEDED same day — see entry above: the −6 was a header leak, and the res-data was already in-corpus as sf- docs]

- **Set out to "resolve true ikrafttredelse dates" — the follow-up the LTI-omnibus entry named as the
  key remaining convergence lever ("unlocks sub-provision +6, op-ordering correctness").** Measured the
  `whole_only=False` net-zero at PROVISION grain to find WHY, per lesson 0.
- **The +6 / −6 is concrete and stable:** **+6** = kjøpsloven §7/§17/§32/§35/§45 (all one act, `2002-06-21-34`)
  + vphl §3-5; **−6** = aksjeloven §4-13/§5-10/§5-27/§13-18/§16-9/§4-24. Net matched@τ unchanged (543).
- **Root cause of the −6 is NOT out-of-order application (the earlier hypothesis) — it is ops from acts
  that are NOT (yet) in force.** Traced §4-13: its 1997 base already equals current (0.998, provision
  unchanged since enactment), yet `whole_only=False` applies three ops from **lov 2019-03-15-6** (the
  verdipapirsentral reform) → re-inserts a "nytt fjerde ledd", renumbering (4)(5)→(5)(6) → 0.629. The
  attribution is CORRECT (the act really has those §4-13 ops); the problem is **current NLOD §4-13 still
  shows the PRE-2019 text** — lov 2019-03-15-6 is `<dd class="dateInForce">Kongen bestemmer</dd>` +
  "de ulike bestemmelsene kan settes i kraft til ulik tid", i.e. deferred and (for these §§) never
  triggered. Applying it at the act date fabricates a not-in-force state. `2019-03-15-6` recurs in 4 of
  the 6 losses (§4-13/§5-10/§13-18/§4-24). (Ruled out the snapshot-contamination alternative: post-1997
  inserts §18-5/§3-3a/§14-11a/§8-2a/§5-7a/§8-2b are ALL absent from the base, so aksjeloven's base is a
  genuine ~1997 enactment, not a modern consolidation — convergence/point-in-time integrity intact.)
- **The LTI XML carries a clean, structured, public-domain in-force field** — `<dd class="dateInForce">`:
  concrete ISO date (`2001-01-01`, 1,279 acts) OR "Kongen bestemmer/fastsetter" (deferred, 1,589 acts).
  G1-safe (LTI source, offline build), unlike the NLOD "(i kraft … iflg. res. …)" parenthetical (answer key).
- **But the field alone can't gate the −6 safely.** Of 156 dev-law amending acts, **97 are deferred** — and
  MOST deferred acts DID enter force (the King triggered them; they're reflected in current, e.g. vphl §3-5's
  deferred acts drive a GAIN). Blanket-skipping deferred ops would drop dozens of real amendments and regress
  broadly. Distinguishing "deferred-and-in-force" from "deferred-and-not-in-force" (2019-03-15-6) needs the
  **triggering ikrafttredelsesresolusjon** (the `res-` document, published separately in Lovtidend Avd. I).
- **The corpus does not contain it.** `data/lti/` = 2,882 `nl-` (laws) + 33,511 `sf-` (forskrifter), **zero
  `res-` docs**; the pre-2001 `data/lovtidend_text/` harvest predates these 2019 acts. So the safe form of
  this lever is **blocked on a new harvest of post-2001 ikrafttredelsesresolusjoner** (network), not a parse.
- **What is shippable now (deferred, low yield):** wire `date_in_force_resolved` from the concrete ISO
  `dateInForce` field (1,279 acts) for correct ORDERING + true point-in-time dates. Measured ~0 convergence on
  the dev set (ordering isn't the binding constraint — whole-provision ops overwrite) and unmeasurable on
  point-in-time (all 3 held-out GT versions are aksjeloven, whose acts are deferred not concrete). Deferred to
  bundle with the res-harvest, which is what actually turns the field into the +6.
- **Net: the "+6 sub-provision" is real but gated on ikrafttredelsesresolusjon data we don't hold, NOT on op
  ordering. `whole_only=True` stays the shipped path; convergence unchanged at 0.655, guards PASS.** The honest
  higher-value step remains the deliverable-side one (a clean-base Lovdata-Pro HIST version), per CLAUDE.md.

## 2026-08-13 (cont.) — LTI omnibus re-parse recovers dropped amendments: 0.638 → 0.655, deliverable → 0.807

- **Reopened the "missing amendments" lever — and corrected an earlier wrong call.** The current NLOD
  dump annotates each provision with the acts that amended it ("Endret ved lov 4 mars 1983 nr. 4"). Using
  that as a DIAGNOSTIC (target list only — amendment text comes from public sources), compared the full
  amendment history to what we captured: ~279 acts across dev laws, ~151 missing. Most missing POST-2001
  acts are **omnibus acts** — one act amends dozens of laws — whose full text we ALREADY hold in `data/lti/`
  (2,882 clean act XMLs). The external `amendments.jsonl.gz` captured only SOME laws' sections per act and
  dropped the rest (e.g. lov 2009-06-19-48 amends 34 laws; 8 captured). So this is a PARSING gap in data on
  disk, not a scraping gap. (My earlier "omnibus is small / safe levers exhausted" was measured too
  narrowly — inside the pre-parsed stream, not the original acts. Lesson 0 again.)
- **Built `source/scrape/lti_amendments.py`** (offline build; reads `data/lti/`, NEVER a recon module —
  anti-gaming lesson 7). Splits each act on the true op-block boundary — the `I lov <cite> … gjøres
  følgende endringer:` header (NOT the `<section>` tag) — resolves each block's target law, and extracts
  ops structurally (instruction = the `defaultP`; new text = the following content articles). Writes the
  MISSING `(act,target)` sections to `data/lti_amendments.jsonl.gz` (gitignored, derived); `pipeline.load_ops`
  merges it with dedup. Full run over 2,882 acts in 6s → 735 recovered whole-provision sections.
- **Two bugs found + fixed in the loop (both were corrupting attribution):**
  - *Section-vs-block mis-attribution:* a new-enactment act's consequential-amendments chapter (e.g.
    angrerettloven 2014-06-20-27) holds several `I lov <cite>` blocks in ONE `<section>`; splitting on
    `<section>` lumped other laws' ops (sales/marketing law) under avtaleloven and wrongly deleted its
    §14/§15. Fixed by splitting on the `I lov <cite>` headers across the whole body.
  - *Sub-provision content leakage:* ledd/punktum/nr op new-text is bounded only by the next instruction, so
    it can leak across op boundaries (corrupted aksjeloven §12-6/§10-12). **v1 scope = WHOLE-PROVISION
    replace/add ONLY** (self-contained; own heading). Same net gain, ZERO per-law regression; sub-provision
    bounding is the documented follow-up.
- **Result: convergence 0.6381 → 0.6550** (+14: vphl 201→211, aksjeloven 174→178), guards PASS, **no law
  regressed**, recoveries verbatim (§21-1 0.992, §4-7 1.000, §4-20 1.000, §10-6 0.978). **Deliverable
  point-in-time μ 0.804 → 0.807** (aksjeloven 2024 rate 0.601→0.611; 2001/2003 correctly unchanged — the
  recovered acts are post-2007).
- **Follow-ups:** (a) ~~sub-provision op recovery~~ MEASURED net-zero 2026-08-13 (`whole_only=False`):
  +6 provisions but −6 regressions on the dev set. The regressions are DOUBLE-APPLICATION — a sub-provision
  op ("nytt sjette ledd skal lyde") applied to a provision a later whole-provision op already rebuilt with
  that ledd (§5-10 0.998→0.887, §4-13 0.998→0.629). ROOT CAUSE: op `date` is the ACT date, not the true
  ikrafttredelse, so sub- and whole-provision ops on one § apply out of order + the ledd engine isn't
  idempotent. Sub-provision recovery needs TRUE in-force dates first (the `date_in_force_resolved` TODO);
  the `whole_only=False` path exists to re-measure once that lands. (b) ~~blanket-terminology sections~~
  MEASURED-ZERO 2026-08-13: 68 blanket-substitution sections across LTI, only 8 touch a dev law, and
  applying them converts **0** currently-missed dev provisions (the dev laws have no term-ONLY misses;
  §7-2 helps 0.438→0.495 but has other diffs). Not worth a new op type for the dev set — revisit only if
  a full-corpus run shows term-only misses elsewhere. (c) pre-2001 acts (~55, gazette/OCR — harder).
  **Net: the LTI omnibus lever is fully exploited by whole-provision v1 (+14); both extensions measured
  not-worth-it. The remaining real convergence lever is TRUE ikrafttredelse dates (unlocks sub-provision
  +6 and general op-ordering correctness), then the pre-2001 gazette tail.**

## 2026-08-13 (cont.) — sub-unit-repeal over-deletion BUG fixed: 0.621 → 0.638, deliverable 0.786 → 0.804

- **The ledd scoping surfaced a real correctness bug (the opposite of fabrication risk — over-deletion).**
  `replay._apply_change_type` handled `change_type="repeal"` with `doc.pop(para)` — so a SUB-UNIT repeal
  ("§ 21-1 femte ledd oppheves", "nr. 3 oppheves") DELETED THE WHOLE PROVISION. Flagship: vphl §21-1 was
  built correctly by the 2019 "Kapittel 21 skal lyde" block, then wiped by a 2024 fifth-ledd repeal.
  ledd.py's own docstring warned of exactly this ("§4 pkt.b oppheves wrongly deletes all of §4") — the
  change_type path just skipped the guard.
- **Measured 38 provisions wrongly emptied** (aksjeloven 23, vphl 8, rettsgebyr 6, oreig 1) before fixing.
- **Fix:** a repeal whose instruction names a ledd/punktum/nr/bokstav routes to `ledd.apply`; if the engine
  can't resolve the address cleanly it **FLAGS and LEAVES THE PROVISION INTACT** — never deletes the whole
  § on a sub-unit repeal (flag-don't-fabricate; a kept provision is far closer to current than an empty one).
  Whole-provision repeals ("§ X oppheves", no sub-unit) still pop as before (verified: §5-11 stays absent).
- **Result: convergence 0.6212 → 0.6381** (+14: aksjeloven 163→174, vphl 198→201), guards PASS, no law
  regressed. Faithful recoveries verbatim (§21-1 0.992, §13-1 0.997, §10-1 0.993).
- **Deliverable moved TOO — the thesis in action:** point-in-time μ **0.786 → 0.804** similarity
  (aksjeloven 2024 rate 0.563 → 0.601); 2001/2003 correctly UNCHANGED (those repeals took effect later).
  A legitimate convergence fix lifted the held-out deliverable by the same mechanism — exactly what
  point-in-time≈convergence predicted.
- Note: a few repealed-STUB provisions whose only repeal in our stream is a sub-unit one (§3-9, §8-4) are
  now kept present (honest — we lack the whole-repeal act); they are is_repealed_stub-scoped-out, so
  convergence is unaffected. The remaining ~24 of the 38 are kept-but-still-below-τ (need the actual ledd
  removal + other changes) — no longer sim 0, a strict improvement.

## 2026-08-13 (cont.) — ledd engine SCOPED (provision-level): hard/risky tail, one bounded-safe subset

- **Measured the 89 `engine-gap:ledd` misses at provision level** (instrumented `ledd.apply`'s None-returns
  + classified each gap provision by base source/structure). Op-INSTANCE view is dominated by blob bases
  (462), but the PROVISION split is what matters:
  - **42 blob/absent-OCR** (37 blob + 5 absent) — pre-2001 OCR laws whose base is a flat blob with no ledd
    boundaries, so any ledd op flags. A base-structure fix (preserve ledd line breaks in OCR extraction, the
    "unnumbered-ledd on OCR bases" todo) — BUT entangled with the pre-2001 amendment-CAPTURE gap (exhausted),
    so low direct provision yield. avtale 2, oreig 8, foreld 7, rettsgebyr 13, mester 2, aksjeloven 5.
  - **11 absent** (6 clean + 5 OCR) — the ledd op targets a provision empty at apply time (wholesale-replaced
    later / never built). NOT ledd-recoverable at all.
  - **~36 structured** (aksjeloven OCR/num 23 + vphl clean/num 14 + clean/nl 3) — engine-side, but the
    failures are cascading (a prior flagged op left the provision short a ledd), noisy inline markers
    ("(1)(1)" doubles), non-consecutive nr/bokstav runs, punktum-split <2, or INSERT punktum/ledd (34+6
    op-instances — the RISKY segmentation cases, fabrication risk per goal.md).
- **Verdict — confirms the standing deprioritisation.** The clean, no-fabrication subset is small: vphl's
  ~14-17 **clean-structured REPLACE** ops (overwrite a located ledd/nr/punktum on a clean LTI base — safe,
  no segmentation). That's the ONE bounded-safe ledd lever (~+15 provisions, 0.62→~0.64), and it is
  high-value BECAUSE vphl is a clean-base law where point-in-time is predicted strong — so it lifts the
  deliverable, not just an OCR-capped proxy. Everything else (blob bases, inserts, marker-noise, absent) is
  the hard/risky/entangled tail. No engine code changed — a scoping measurement.

## 2026-08-13 (cont.) — FIRST real deliverable number: point-in-time measured + wired into status

- **Ran the actual deliverable metric (evaluation.md check 2) for the first time** — the ground truth
  was already on disk (aksjeloven Lovdata-Pro HTML at 2001/2003/2024). Drove `harness.evaluate_law`
  with the real pipeline + gate scope/τ.
- **Result — point-in-time TRACKS convergence** (the todo prediction, now confirmed with held-out data):
  aksjeloven convergence(current) rate 0.556 / mean 0.746; point-in-time **2001 rate 0.536 / mean 0.805**,
  **2003 rate 0.519 / mean 0.800**, 2024 rate 0.563 / mean 0.752. Past states reconstruct as well as (mean
  slightly BETTER than) the current one → no date-specific failure; the residual is the same ledd/OCR/capture
  tail as convergence. The harness convergence (0.556) equals the gate's aksjeloven number exactly → scoring
  is consistent. **This validates convergence as a proxy**: legitimate convergence gains move the deliverable.
- **Strategic consequence:** a *snapshot base* (booklet ajourført at a later date) would GAME this — it lifts
  convergence-to-current by replaying fewer amendments but breaks point-in-time at dates BEFORE the snapshot.
  So snapshots are legitimate ONLY for hole-year laws that have no clean enactment (kjøpsloven, rettsgebyr);
  for laws with a true enactment base, a snapshot base is proxy-gaming. Snapshots-as-validation (PD booklet
  oracle) are measurement, redundant where we already hold the Lovdata-Pro version.
- **Wired into `status`:** `status._point_in_time()` runs over any dev law with `data/ground_truth/` versions
  (encumbered, local-only — graceful "none present" fallback otherwise), same scope/τ as the gate; NOT
  repealed-stub-scoped (a repeal is date-dependent). `status.json`/`status.md` now headline
  **point-in-time μ 0.786 similarity / 53.9% ≥τ over 3 versions** ALONGSIDE convergence. The project now
  reports the deliverable, not only the proxy. Caveat noted in-code: the harness scores over the CURRENT
  provision set, so the mean-similarity column is the honest reading at past dates.
- **Next (cheap + decisive):** 1–2 Lovdata-Pro versions for a CLEAN-base law (vphl conv 0.66 / tjeneste 0.90)
  to confirm point-in-time≈convergence holds there too → would show the deliverable is strong for clean laws
  and the OCR bases are the residual drag. See `docs/ground_truth.md`.

## 2026-08-13 (cont.) — name→datokode lever MEASURED ~zero on dev set; safe pre-2001 levers exhausted

- **Question:** does resolving name-cited amend acts ("endr. i avtalelova") recover the pre-2001
  uncaptured provisions (todo lever a)? **Measured across ALL 1033 harvested issues: no.** TOC-title
  name-citation of the dev laws is essentially ZERO — avtaleloven 0, foreldelse 0, rettsgebyr 0,
  mesterbrev 0, kjøp 0; oreigning's 1 "name" hit is a DIFFERENT law ("vederlag ved oreigning"). A
  name→datokode map would recover nothing on the dev set. Confirms lesson 5 (name-map "only partly
  right") emphatically.
- **Consequence — the two safe pre-2001 levers are both spent:** neither name-citation (0) nor
  omnibus-secondary (`I lov <dev-cite>` body headers: 3/6/1) explains the pre-2001 under-capture
  (avtaleloven has just 9 amendment rows for a 1918 law). The missing amendments (e.g. avtaleloven §36,
  the 1983 general clause) are NOT surfacing as parseable standalone/omnibus acts in the current
  harvest — the residual is harvest/TOC COVERAGE of specific amending issues + blanket terminology
  reforms, not a resolution bug we can regex away.
- **State:** convergence **0.621** is the practical ceiling of the current harvest + deterministic
  approach. Further gains need one of: (i) risky ledd engine (fabrication risk — deferred), (ii) more
  SOURCE work (targeted re-harvest of missing amending issues / OCR base re-fetch — network), or
  (iii) the point-in-time deliverable, which is gated on the manual Lovdata-Pro download. No code
  changed — a measurement that (correctly) prevented building a zero-yield name map.

## 2026-08-13 (cont.) — omnibus multi-target lever MEASURED and deprioritised (measure-before-building)

- **Question:** is the omnibus sub-lever (todo (b): `gazette.py`/streams attribute an omnibus act's
  ops to a single first-cited target, losing secondary-law amendments) a big win? **Measured: no.**
- **LTI stream (`amendments.jsonl.gz`) is already well-targeted:** of 304 rows whose instruction opens
  with an `I lov <cite>` omnibus section header, exactly **1** mis-files a dev law (foreldelse §15 under
  the 1976 aksjelov). Target resolution is upstream and essentially correct — nothing to fix here.
- **Pre-2001 gazette signal is single-digit:** harvest scan for `I lov <dev-cite>` secondary-target
  section headers found **3** (avtaleloven) / **6** (foreldelse) / **1** (kjøpsloven) occurrences — and
  not all parse to a matching provision. Captured amendment rows per pre-2001 dev law (avtaleloven 9,
  mesterbrev 4, kjøpsloven 4) are LOW, but the gap is **name-citation + parse/harvest coverage**, not
  omnibus mis-targeting: e.g. avtaleloven §36 (the 1983 general clause) simply isn't present as a
  parseable date-cited amendment. So the pre-2001 under-capture is the name→datokode / blanket-reform
  problem (todo (a)/(c)), a harder low-yield tail — NOT the omnibus split.
- **Decision:** do NOT rebuild the full pre-2001 stream for a ~single-digit omnibus gain (real
  regression risk across 105k rows for <10 provisions). Consistent with the session's ceiling finding
  and lesson 0. No code changed — a measurement that redirected effort away from a low-yield build.

## 2026-08-13 (cont.) — repealed-provision stubs scoped out (objective marker): 0.592 → 0.621

- **Scope correction, same class as the convention-annex rule (needs Henrik confirm, like that one).**
  NLOD keeps a REPEALED §'s slot as a placeholder: title `(Opphevet)`/`(Oppheva)` + a
  `changesToParent` editorial note ("Opphevet ved lov …"), NO statutory text. The replay correctly
  replays the repeal op and DROPS the provision, so it can never match the annotation — an
  un-reconstructable non-statutory placeholder, exactly like a treaty annex.
- **Objective marker (not similarity-based, not hand-picked):** `metrics.is_repealed_stub(text)` =
  parsed body opens with the closed parenthetical past participle `(Opphevet)`/`(Oppheva)`. Tightened
  after a caught false positive — foreldelsesloven §32 `(Opphevelse eller endring av andre lover.)` is
  a LIVE consequential-amendments clause (the NOUN), restored to scope; the `)` after `et`/`a` excludes it.
- **CURRENT-CONTEXT ONLY.** A repeal is date-dependent (a §repealed in 2019 was live at a 2010 date), so
  this is applied ONLY to convergence-to-current (gate + loss_breakdown), NEVER the point-in-time harness.
- **Result: convergence 0.5920 → 0.6212** (denominator 870 → 829, −41 repealed stubs; matched UNCHANGED
  at 515 → confirms all 41 were previously misses, none coincidentally matched). Strict 0.524 → 0.550.
  Guards G1/G2/G3 PASS. Dual-reported in the gate + status page (41 repealed out-of-scope, separate line).
  Bulk are vphl (post-2007 churn); also rettsgebyr §21-24, aksjeloven §2-8/§18-5, kjøpsloven §4, oreig §9/§14.
- loss_breakdown: 314 misses now (was 355). No reconstruction code changed — a metric-scope correction.

## 2026-08-13 (cont.) — spaced-letter suffix fix: lettered `ny §` adds now resolve, 0.562 → 0.592

- **Acted on loss_breakdown's top safe lever.** The letter suffix of a provision id is often
  rendered/OCR'd with a SPACE before it ("Ny § 5-8 a skal lyde:", body "§ 5-8 a.Opplysninger…",
  "I kapittel 4 skal ny § 38 c lyde:"). The id parsers (`§\s*(\d+(?:-\d+)?[a-z]?)`) captured
  `§5-8`, so the whole-provision add misfiled and the real `§5-8a` stayed missing. Quantified
  first (`scratchpad`): **32 of 37 lettered-id misses had exactly this spaced-op form.**
- **Fix (period-anchored, deterministic).** New `pipeline._heading_id` / `_HEAD_ID` accept a
  spaced suffix ONLY when a period follows (`§ 5-8 a.`) — the period disambiguates a real suffix
  from a following word or preposition ("§ 5 i loven", "§ 27 første ledd"), which have no period
  and never match. Wired into `_leading_para` + `_split_block`; `replay._HEADING` strip widened
  with the same period-guard alternation (a bare `\s*[a-z]?` would have eaten the 'f' of "første").
- **Result: convergence 0.5621 → 0.5920 (489 → 515, +26), strict 0.499 → 0.524 (+22). No law
  regressed** (aksjeloven 149→163, vphl 189→198, avtaleloven/foreldelse/rettsgebyr +1). Guards
  G1/G2/G3 PASS. loss_breakdown: base-missing 84→63, total misses 381→355.
- **Faithfulness spot-checked (lesson 8):** recovered provisions match VERBATIM — aksjeloven §1-5a
  0.983, avtaleloven §38c 0.995, foreldelsesloven §15a 0.996 (heading stripped, body identical).
  vphl §5-8a stays 0.0 and correctly so: added 2010, repealed (opphevet) 2024 → replay removes it,
  while NLOD keeps an annotated "(Opphevet)" stub — we did NOT fabricate a stub to match.
- Residual lettered misses need the ledd engine (sub-provision edits like "§ 5 a nr. 3 … skal
  lyde") or are genuine capture gaps (3, e.g. mesterbrev). Next safe lever: base-extraction drops
  (plain original ids absent from OCR bases, e.g. aksjeloven §1-1/§2-12, vphl §1-4) + omnibus.

## 2026-08-13 (cont.) — loss_breakdown diagnostic: attributed all 381 misses; 0.97 unreachable, capture is the lever

- **Built `source/eval/loss_breakdown.py`** (harness-side; reuses the gate's exact scope +
  per-source τ, so its miss count == the gate's `total - matched` = 381). Classifies every
  convergence miss into ONE cause bucket mapped 1:1 onto the todo levers; writes
  `build/eval/loss_breakdown.md`. This is the "measure before building" step the amendment-
  coverage todo item had been waiting on.
- **Attribution (489/870 converge, 381 miss):**
  - `uncaptured-amdt` 100 (26%) — provision carried but NO op targets it and text differs a lot.
  - `base-missing` 84 (22%) — absent from recon AND no op (examples §9a/§38a-c/§5a/§15a are
    uncaptured `ny §` adds; a few plain-id OCR base-drops / renumber targets).
  - `engine-gap:ledd` 96 (25%) — op present, ledd/sub-provision engine can't apply (risky lever).
  - `applied-wrong` 51 (13%) — whole-provision op applied but result far off (truncation / wrong-op).
  - `engine-gap:struct` 17 (4%) — renumber/move id-remap.
  - OCR fidelity 33 (8%) — char noise, proven low ceiling (lesson 4).
- **Headline #1 — the lever:** **184/381 (48%) have ZERO amendment op** in our stream (uncaptured-amdt
  + the uncaptured-add half of base-missing). Amendment *capture* — omnibus multi-target parsing in
  `gazette.py` (currently first-target-only) + applying `ny §` adds — is the biggest, safest,
  flag-compatible lift; solving it plausibly moves convergence ~0.56 → ~0.75–0.80.
- **Headline #2 — the ceiling:** **0.97 is not reachable on this dev set** (needs +355 of 381,
  ~93% of everything; 8% OCR is capped, 29% is the risky tail). Realistic all-levers ceiling
  ~0.90–0.94. Consistent with goal.md ("targets provisional until the held-out set exists") — the
  deliverable bar is the held-out point-in-time metric, still blocked on the manual Lovdata-Pro
  download. Did NOT touch `gate.THRESHOLD` (lowering it needs Henrik sign-off; anti-gaming).
- Read-only against the dev set; no reconstruction code changed. Committed `01940a0`.

## 2026-08-13 (cont.) — booklet extraction cleanup: flag garbage, not fabricate (gap 9.1→7.3pp)

- Chased the 11 near-zero booklet provisions from the aksjeloven-2001 cross-check. Root cause: the
  dense særtrykk interleaves "Jfr. §…" footnotes with INLINE headings on the same OCR lines, so
  `provisions_ordered` sometimes locks onto a footnote §-token (§5-18 → ",", §12-1 → ", § 13-2 …").
- **Tried to RECOVER them five ways — all regressed** (title-anchored heading detection 12–38% cov;
  "Jfr."-strip 42%; aggressive fragment-drop lost 12–15 real provisions). The mess is pervasive
  (many real provisions also carry leading footnote contamination), so there is no clean deterministic
  re-extraction at reasonable effort.
- **Shipped the safe move (flag-don't-fabricate): `booklet_gt._is_failed_extraction`** drops only
  UNAMBIGUOUS garbage (<8 real chars, or a reference-dominated fragment) — catches **8/11** true
  failures with **ZERO** real provisions lost. A GT entry we couldn't extract is now absent, never a
  spurious 0.0. Result: same-verdict gap **9.1% → 7.3%** (mean 0.078 → 0.057); booklet↔oracle median
  **0.994** unchanged; coverage 92%.
- **Honest residual:** the remaining ~7pp is now mostly the INTRINSIC OCR-vs-OCR penalty (scoring an
  OCR reconstruction against a scanned booklet) plus 3 uncaught fragments — an OCR-vs-OCR τ or
  born-digital editions, NOT more extraction heuristics. (This is the "other half" flagged last entry.)

## 2026-08-13 (cont.) — booklet validation loader built + scored end-to-end vs the oracle

- Built `source/eval/booklet_gt.py` — a PUBLIC-DOMAIN parallel to `ground_truth.py`: a registry of
  booklet snapshots (URN + body span + ajourført date) that OCR+parse (via the booklet heading
  repair) into `{para: text}` and cache, so the harness can score `reconstruct(datokode, date)`
  against a redistributable source. Held-out discipline noted in-module (a booklet used as a BASE
  must not also validate that law; kjøpsloven/rettsgebyr booklets are omitted, aksjeloven's 1997
  base is the gazette so its 2001 booklet is a legitimate validator).
- **End-to-end score, aksjeloven 2001-01-01 (τ=0.90, OCR-calibrated):**
  - **Content faithful:** booklet ↔ Lovdata-Pro oracle = **median 0.994**, 95% coverage (253/265).
    The PD booklet reproduces the encumbered oracle's *text*.
  - **As a numeric yardstick (same-frame):** reconstruct-2001 scores ≥0.90 on 50% vs Lovdata but
    41% vs booklet — a ~9pp gap. Diagnosed (again mostly segmentation, not OCR): ~half is **11
    residual extraction failures** (booklet provisions parsed as "," or a footnote — §5-18, §12-1,
    §6-24 …), the other ~half is intrinsic **OCR-vs-OCR** noise (scoring an OCR reconstruction against
    a scanned booklet double-counts OCR error).
- **Verdict:** PD booklets are a viable validation source for CONTENT now; to be a drop-in numeric
  substitute for the clean oracle they need (a) the 11 residual segmentation fails cleaned up
  (footnote-aware heading alignment), and (b) an OCR-vs-OCR-calibrated τ or a born-digital edition.

## 2026-08-13 (cont.) — heading-tolerant parser built (opt-in, regression-clean); booklets unlocked

- Built `_repair_headings` (LINE-ANCHORED): canonicalises OCR-garbled `§ N —M` section headings
  ("§ 1 —3", "§3— 4?") back to `§N-M.` so dense paperback særtrykk segment. `parse_provisions`
  gained a `repair_headings=False` flag; **only `build_booklet` opts in**.
- **Regression check drove the design.** Applied globally (unanchored) it regressed aksjeloven's
  gazette base 149→146 (canonicalised in-body cross-refs into phantom headings). Line-anchored still
  regressed it (any change to the already-tuned clean antiqua base displaces provisions). Conclusion:
  the gazette bases are already clean and do NOT benefit — so the repair is booklet-only. Full gate
  after rebuilding all booklet bases: aksjeloven 149, kjøpsloven 55, rettsgebyr 3, everything else
  identical, convergence **0.5621 unchanged**, guards PASS (base JSONs byte-identical → §N-M repair
  is a verified no-op for single-§ and gazette laws).
- **Booklet unlocked:** with the opt-in repair, the aksjeloven-2001 booklet parses at **95% coverage
  (253/265), median 0.994** vs the Lovdata-Pro 2001 oracle (was 26% / 0.60 pre-fix). The PD-booklet
  validation-set lever is now mechanically viable; next is banking booklets + held-out partitioning.

## 2026-08-13 (cont.) — PD-booklet validation set is VIABLE (corrected: parser, not OCR)

- **Question:** did we scrape all findable booklets, and can PD law booklets replace the encumbered
  Lovdata-Pro oracle? **Swept NB, ran the decisive cross-check — and then caught myself repeating the
  project's signature "blame OCR" trap.**
- **Sweep:** booklets NOT exhausted — unused PD snapshots exist (aksjeloven 2001, foreldelsesloven
  1992/1993, kjøpsloven 1991, rettsgebyr 1993).
- **Cross-check, FIRST (wrong) read:** aksjeloven-2001 booklet (`digibok_2023030748042`, ajourført
  exactly **2001-01-01**, matching a GT we hold) vs Lovdata-Pro 2001 = 26% coverage, mean 0.60. I
  labelled it "OCR too noisy — paperbacks can't replace the oracle." **That was wrong** (Henrik
  flagged it — lessons #0/#2/#8: suspect the measurement, not OCR).
- **Cross-check, CORRECTED read:** the failure was **`parse_provisions` not segmenting garbled
  `§ 1 —3` headings**, not char OCR. The OCR carries **279 of 293** headings; strict `_HEAD` matched
  only **71**, so parsed provisions swallowed everything to the next recognised heading (§21-1 came
  out 7110 chars vs GT's 172 — and where aligned, matched GT *verbatim*). **Repairing the heading
  token alone (identical OCR) → 94% coverage (250/265), median 0.991, mean 0.846, 63% ≥0.98 /
  73% ≥0.90.** So the booklet DOES reproduce the oracle; the limiter was our parser.
- **Consequence:** the PD-booklet validation-set lever is VIABLE, gated on a small deterministic
  heading-tolerance fix (not multimodal re-OCR). Corrected the todo entry. Method note for the
  lessons doc: I mis-attributed a segmentation bug to OCR and committed it — re-verify "it's OCR"
  claims by checking coverage/segment lengths before concluding. No pipeline code changed yet.

## 2026-08-13 — point-in-time harness now mirrors the gate's eval-scope rules (handoff consumed)

- Consumed the 2026-08-12T16-42 handoff: the two eval calibrations (convention-annex scoping +
  OCR-calibrated τ) lived only in the convergence gate, not the point-in-time harness
  (`source/eval/harness.py`, flat `tau=0.98`), so the deliverable metric would have diverged from
  convergence for pure eval-scope reasons once OCR-law / annex-bearing ground truth landed.
- **Single source of truth:** moved the annex predicate to `metrics.is_convention_annex` (`"/" in
  para`); `gate._is_convention_annex` is now an alias of it. `harness.evaluate_law/evaluate_corpus`
  hold annex articles out of scope automatically and take per-source τ (`tau` clean-LTI, `tau_ocr`
  for OCR laws; caller passes `ocr=`/`ocr_of=pipeline.is_ocr_base`). `LawScore` carries the τ used +
  `n_annex`; summary reports `annex_out_of_scope`.
- **Verified consistent:** driving the harness with the real pipeline reproduces the gate's per-law
  convergence EXACTLY for all 9 dev laws (@0.9 OCR / @0.98 clean) and the same 138 annex-out-of-scope;
  harness self-test green; gate unregressed (0.562 / 0.499, guards PASS). No reconstruction code touched.

## 2026-08-12 (cont.) — OCR-calibrated τ, DERIVED not guessed: strict 0.499 → OCR-calib 0.562 (session)

- **Calibrated τ_OCR from the OCR-fidelity distribution, not a round number.** On NEVER-AMENDED
  provisions (current == enactment → any gap is PURE OCR error, not reconstruction error;
  evaluation.md check 3), pooled across the 7 OCR-based laws (n=311): a clean mode ≥0.98 (167),
  a genuine-noise band [0.90,0.98) (45), then a distinct extraction-DEFECT tail below 0.90 (severe
  corruption — a base-build problem τ must NOT hide). Rescue-ratio test (definitely-correct
  never-amended : possibly-risky amended, in the band [τ,0.98)) holds **~4:1 from τ=0.97 down to
  0.90**, then collapses to ~2.6:1 at 0.85. So **τ_OCR = 0.90** is the floor that recovers the
  correct-but-noisy band and stops where the defect tail begins.
- **Implementation (per-source, transparent, Henrik sign-off):** `pipeline.is_ocr_base()` = the
  enactment `source` has no clean-LTI `lti` key (objective provenance set at build time — can't
  hand-pick). `gate.TAU_OCR=0.90` applies ONLY to OCR-based laws; clean-LTI laws keep 0.98. The gate
  now prints BOTH `convergence (OCR-calib)` and `convergence (strict τ)` + the τ used per law — the
  loosening is always visible, never silently the bar.
- **Result:** OCR-calibrated **0.562** (489/870) vs strict **0.499** (434/870). Guards G1/G2/G3 PASS.
  Per-law rescues (all OCR laws @0.90): avtaleloven 24→29, oreigningslova 14→16, foreldelsesloven
  12→18, rettsgebyr 2→3, mesterbrev 3→4, kjøpsloven 39→55, aksjeloven 125→149.
- **Honest residual risk:** τ_OCR also loosens ~11 AMENDED OCR provisions in [0.90,0.98) which the
  4:1 ratio says are *plausibly* OCR-noise but can't be individually confirmed as correct — hence
  the strict number stays reported. The BIGGER OCR lever remains the sub-0.90 defect tail
  (page-number/footnote leaks, boundary errors) — deterministic base-build fixes, not τ.

## 2026-08-12 (cont.) — "missing provisions" were treaty annexes: scope fix 0.431 → 0.499 (session)

- **Chased the missing-provision lever; it was mostly a DENOMINATOR artifact.** Classifying every
  current provision absent from recon: **138 of the 1008** are **convention articles bundled into the
  current NLOD text but incorporated BY REFERENCE** — kjøpsloven's CISG (`§cisg/a1…a94`, 92) and
  foreldelsesloven's limitation convention (`§fik/a1…a46`, 46). No Norsk Lovtidend act carries them,
  so they are **un-reconstructable by construction** (outside goal.md rule 2's reconstruct contract),
  not reconstruction failures. The genuine reconstruction-missing tail is small: kjøpsloven §1/§50/§71
  (OCR base-drops), foreldelsesloven §15a, ~35 renumber-targets (the hard `nåværende § X blir § Y` cases).
- **Fix (Henrik sign-off — "flag out-of-scope, report both"):** `gate._is_convention_annex(para)` =
  `"/" in para` — an OBJECTIVE structural namespace marker the NLOD dump itself uses; ordinary
  statutory ids (`§N`, `§N-M`, `§Na`) never contain "/", so it can't quietly drop merely-hard
  provisions. `convergence()` denominator is now STATUTORY provisions; annexes are reported as a
  separate flagged out-of-scope line, per-law and total (nothing hidden — evaluation.md: "the
  remainder flagged, never silently wrong"). Same class as the autojunk / phantom-provision / G3
  eval-harness correctness fixes.
- **Result:** convergence **0.431 → 0.499** (434/870 statutory), 138 convention-annex flagged
  out-of-scope. Guards G1/G2/G3 PASS. No reconstruction code changed — a metric-scope correction.
- **Session arc:** 0.344 → 0.391 (block pieces) → 0.431 (booklet bases) → 0.499 (annex scope). The
  remaining gap to 0.97 is now the genuine hard tail: pre-2001 OCR quality (τ-decision territory),
  renumbering, and post-2024 acts (LTI ends 2024). Diminishing returns / rising risk from here.

## 2026-08-12 (cont.) — ledd-engine lever MEASURED and deprioritised (measure-before-building)

- **Question:** the ledd engine flags 334 `change` ops across the dev set (258 ledd, 32 punktum,
  20 nr) — is finishing it the next big lever? **Measured answer: no.**
- **The flag count is misleading.** 91 of 334 flags are on provisions that are EMPTY at apply
  time (the provision was later wholesale-replaced by a `Kapittel N skal lyde` block, or never
  created) — a pre-rewrite ledd edit to a provision that no longer exists **does not affect
  convergence** (the final block replace determines current text). Of the rest, 147 are on
  unstructured OCR-blob bases (no ledd markers) and 96 on structured bases (many aksjeloven-OCR
  with noisy `(1) (1)` doubled markers).
- **True convergence-relevant ceiling = 56 provisions** (failing current provisions whose LAST op
  is a flagged ledd/punktum edit): aksjeloven 24, vphl 11, rettsgebyr 10, others ≤6. And these are
  the *riskiest* cases: `nytt … punktum` / `nytt nr. N` INSERTS need Norwegian legal-sentence
  segmentation (jf./nr./mv. abbreviations) → high fabrication risk for ~0.05 convergence. The one
  "safe" subset (plain whole-ledd replace on clean vphl) turned out to be artifact-entangled
  (empty `new_text`, doubled `(1) (1)`), not clean engine gaps. Doubled-marker collapse: 15
  provisions, crosses 0.98 for **0** (errors cluster — lessons #6). **No clean win exists here.**
- **τ-calibration measured** (the lever evaluation.md/lessons #6 actually prescribe for OCR laws):
  corpus convergence @0.98=0.431, @0.95=0.472, @0.90=0.499; split-τ (clean@0.98, OCR@0.90)=**0.485**.
  So the gap to 0.97 is **NOT** mainly metric strictness — even at τ=0.90 we're at ~0.50. Adopting a
  per-source τ is a legitimate metric-policy decision (Henrik's call — it moves the headline number)
  but buys only ~+55 provisions.
- **The ACTUAL remaining levers (redirect):** (1) **missing/renumbered provisions** — add-op coverage
  + `nåværende § X blir § Y` renumbering (kjøpsloven 125 missing, vphl cascade-empty); this is the
  large structural bucket. (2) **hard-OCR provisions** well below 0.90 on pre-2001 bases. (3) post-2024
  acts (LTI ends 2024 — permanently flagged). Ledd engine stays flag-don't-fabricate as-is.

## 2026-08-12 (cont.) — "unrecoverable" hole bases RECOVERED from PD booklets: 0.391 → 0.431 (session)

- [x] **Overturned the kjøpsloven/rettsgebyrloven "unbuildable from NB" blocker.** The 1982/1988
  annual Lovtidend Avd. I *content* volumes are a scattered NB digitisation gap (1980/82/84/87/88/89
  undigitised while neighbouring years are fine — missing scans, NOT a copyright wall). But the
  annual volume isn't the only route: **both laws exist at NB as public-domain, EVERYWHERE-access
  digitised standalone booklets (særtrykk)**, fetchable via the same ALTO endpoint the harvest uses.
  (Norwegian statutory text is public-domain by statute — åndsverkloven §14 — regardless of container.)
  - kjøpsloven `1988-05-13-27`: NB digibok `2012050708164` (1993 "med endringer"), body p5–28.
  - rettsgebyrloven `1982-12-17-86`: NB digibok `2012083008131` (1992), body p3–13.
- [x] **These are SNAPSHOT bases, not enactment** — each booklet self-declares its version boundary
  ("Ajourført med endringer, senest …"): kjøpsloven **1993-01-01**, rettsgebyr **1992-08-01**. So the
  booklet already bakes in the law's early amendments — which neatly sidesteps the pre-2001 gazette
  holes (we never needed the 1988–92 amendments; they're in the snapshot). Recorded as `base_as_of`.
- [x] **New snapshot-base machinery (deterministic, offline, faithful):**
  - `build_enactment.BOOKLETS` + `build_booklet()` — resilient page fetch (skips the blank cover/back
    pages NB 500s on), writes `base_as_of` into the enactment JSON. 96 / 29 provisions built.
  - `pipeline.base_as_of()` + `reconstruct()` now replays **only amendments dated ≥ base_as_of** on a
    snapshot base (pre-snapshot ones are already incorporated — double-applying would corrupt).
  - **G3 anti-gaming refinement (maintainer sign-off):** for a snapshot base, a provision amended only
    ON/BEFORE `base_as_of` is *legitimately* identical to current (the snapshot bakes it in), so G3
    now polices only **post-snapshot** amendments. Pure enactment bases (base_as_of None) check every
    amendment as before. Guards G1/G2/G3 **PASS** — no false-trip, and the base is a PD booklet, never
    the answer key (G1/G2 confirm the recon path stays isolated).
- [x] **Result:** convergence **0.391 → 0.431** (394 → 434/1008). kjøpsloven **0 → 39**/180,
  rettsgebyr **1 → 2**/38. Faithful — §3/§6/§9 kjøpsloven reconstruct at sim **1.000** vs current.
- **Residual (the next lever, not this task):** the two laws' remaining gap is (a) ~95 kjøpsloven
  current provisions ADDED post-1993 via add-ops we don't yet apply, (b) rettsgebyr fee amounts change
  almost yearly → post-1992 ledd edits the ledd engine flags, (c) leading footnote-digit OCR pollution
  ("Heving 1 (1)") nudging near-misses just under 0.98. All amendment-coverage / ledd-engine, separate.
- **Follow-up lever noted:** these PD booklets are themselves point-in-time snapshots at a known date —
  a candidate **public-domain validation set** to supplement/replace the encumbered, un-publishable
  Lovdata-Pro oracle (needs held-out partitioning: a booklet used as a base for law L can't validate L).

## 2026-08-12 (cont.) — chapter-block pieces inheriting `unknown` change_type: 0.344 → 0.391 (session)

- [x] **Diagnosed the biggest clean-source lever.** vphl (2007-06-29-75) sat at 142/300 on
  fully clean LTI data — pure engine. Categorized the 158 failures on the LIVE `load_ops`
  (`change_type`) path: 45 failing had a last op of `change_type="unknown"` that got FLAGGED,
  not applied. Root cause: chapter/part block replacements (`Kapittel N skal lyde`,
  `Etter kapittel M skal del … lyde`) are correctly split into per-`§` pieces by
  `pipeline._split_block`, but every piece **inherits the block's `change_type`** — which the
  offline classifier parsed as `unknown` for chapter-level instructions — so
  `replay._apply_change_type` refused them (its gate only accepted `add`/`change`). vphl's 2018
  MiFID II rewrite (chapters 1,2,8,9,10 + new del 4–6 §11-x) was entirely inert.
- [x] **Quantified before building**: 60 `unknown` ops carry a whole-provision `§ N.` body and
  all 60 are current provisions; `move`/`renumber`/`repeal` carry a `§`-body **0** times — so
  gating a fix on "new_text starts with `§`" is provably safe (can't mis-fire on a structural op).
- [x] **Fix** (`source/parse/replay.py`, `_apply_change_type`): a whole-provision `§ N.` body IS
  the provision's new enacted text regardless of the parsed `change_type`; apply it (heading
  stripped) ahead of the add/change gate, excluding `overskrift` heading-only and repeal.
  Faithful — the amending act's own text, never fabricated.
- [x] **Result**: convergence **0.344 → 0.391** (347 → 394/1008). vphl **142 → 189**/300.
  All other laws byte-identical (surgical). Guards G1/G2/G3 PASS. Faithfulness spot-checked:
  §11-1/§11-9/§13-1/§1-1 reconstruct at sim **1.000** vs current; §8-1 at 0.900 is an honest
  later-amendment residual (heading reworded by a still-later act), not fabrication.
- **Residual vphl (111 still failing)**: 94 `change`-flags are sub-provision (ledd) edits the
  ledd engine can't resolve (the next engine lever); ~29 missing are post-2024 acts (LTI ends
  2024 — flag, don't fabricate); 15 are repealed stubs whose current text is a prose
  `(Opphevet) … ved lov …` annotation we can't reconstruct verbatim (a metric-representation
  question, not an engine gap).

## 2026-08-12 (cont.) — OCR-correction experiments: OCR is NOT the pre-2001 limiter

- Ran BOTH a deterministic speller (LTI-lexicon Norvig edit-1) AND an LLM pass
  (gpt-4o-mini, constrained "fix char-level OCR only, change as few chars as possible",
  never told the law/date, cached) on the aksjeloven base, evaluated through the
  **held-out point-in-time harness** (the recall discriminator).
- **Both safe, both weak**: deterministic +2, LLM +3 (2001 ≥0.98). LLM char-edit rate
  **2.3%**, and it helped held-out **2001 MORE than 2024** — i.e. no modernization/recall
  bias. So a *constrained* LLM task gated on held-out point-in-time does NOT cheat here
  (useful: settles the "can we use LLMs" question — yes, for narrow held-out-eval'd tasks).
- **Residual diagnosis (the real finding)**: the still-failing "never-amended" provisions
  differ from current by REAL missing amendments — `§8-4`/`§16-19` `skifteretten→tingretten`
  (2002 court reform), `§20-5` a wording change — plus stray date-header artifacts. NOT OCR.
  These are labelled "never amended" only because our stream didn't resolve the
  omnibus/name-cited acts that changed them.
- **Conclusion**: OCR is a MINOR contributor; the pre-2001 limiter is **amendment coverage**
  (name→datokode + omnibus/blanket-terminology acts). Deprioritise OCR/LLM correction and
  multimodal re-OCR — low ceiling. Infra now in place: OpenAI key from the environment
  (`OPENAI_API_KEY`); a validated-safe held-out LLM-eval harness for any future narrow
  LLM task.

## 2026-08-12 — point-in-time metric UNBLOCKED (the real deliverable bar) (session)

- [x] **Cracked Lovdata-Pro historical-version acquisition via Claude-in-Chrome.** Whole-
  document view URL = `#document/HIST/lov/<datokode>-<YYYYMMDD>/*` (date must be an exact
  version boundary — arbitrary dates redirect to current). Download flow: toolbar
  "Last ned dokumentet" (find by ref, NOT coordinates — the /* view defeats blind clicks)
  → Format=HTML → submit → lands in a Chrome-download folder mapped into the sandbox
  (a local `gt_incoming` folder Chrome's download dir points at).
  `lovdata_html.parse_file` parses it. (Programmatic Blob download is blocked;
  the versions-list "bulk" download only yields a Referanseliste, not contents.)
- [x] **Found + fixed a truth-parser metric artifact** (was masquerading as "OCR").
  `lovdata_html.parse_file` kept the `§ N-M` heading number and left `&#xa0;` undecoded,
  so `normalize` injected spurious `1 2`/`xa0` tokens and demoted correct provisions below
  0.98. Objective test (never-amended `base`, pure OCR, exact-match count): vs the gate
  parser = 81, vs the truth parser = **43 → 69 (drop `§` heading) → 81 (decode entities)**.
  Fix: strip the leading `§ N-M` heading + `_html.unescape` in `lovdata_html.py`. This is
  an eval-harness correctness fix (maintainer sign-off, held-out metric) — same class as
  autojunk / G3 / phantom-reader. Not pipeline tuning.
- [x] **True point-in-time scores** — aksjeloven (1997-06-13-44), reconstruct(as_of) vs
  held-out Lovdata truth, ALIGNED parser:
  - **2024-01-01** (near-current): ≥0.98 **125/292 (0.43)**, ≥0.90 150/292, mean 0.70 —
    ≈ convergence-to-current (124/293), confirming the engine reconstructs recent past
    states as well as the gate measures.
  - **2001-01-01** (near-enactment): ≥0.98 **7/265 (0.03)**, ≥0.90 **128/265 (0.48)**,
    mean 0.80.
  - **Read (honest, resolved)**: the headline deflation was the metric artifact, now gone.
    The RESIDUAL 2001 gap IS genuine OCR — near enactment everything is OCR-sourced
    (base + pre-2001 gazette-OCR amendments), so provisions land ~0.90-0.97 (recognizable)
    but rarely hit the strict 0.98. So: post-2001/clean-source point-in-time is strong;
    pre-2001/OCR point-in-time is recognizable-not-exact and wants an OCR-calibrated τ.
- Ground-truth files (`data/ground_truth/1997-06-13-44/{2001-01-01,2024-01-01}.html`) are
  gitignored (encumbered oracle); only `index.csv` is tracked.

## 2026-08-11 (cont.) — 4000-char block truncation fixed: 0.262 → 0.343 (session)

- [x] **Diagnosed the loss** — categorized 527 non-converged provisions across based laws:
  low-sim 221, missing 217, flagged 89, concentrated on vphl (239, clean LTI data → pure
  replay failure) and aksjeloven (170). Root cause: `amendments.jsonl.gz` caps `new_text`
  at 4000 chars, so big "Kapittel N skal lyde:" blocks lose their tail provisions.
- [x] **Fixed it** — `source/scrape/rederive_blocks.py` (OFFLINE) re-derives full block
  text from the LTI amending-act XMLs, keyed by (act, target_law, instruction) →
  `data/amendment_blocks.jsonl.gz`. `amendments.py` reads that derived file and serves a
  patched stream to `load_ops`/`load_for`. **G1 kept clean**: all nl-*.xml/LTI access is
  offline-only; the RECON path reads only derived data files (verified G1 PASS).
- [x] **Anti-fabrication guarantee**: an override is accepted ONLY if its first 4000 chars
  reproduce the truncated original byte-for-byte (verified: 66/66 hold, 0 violations) —
  so the full text is the genuine continuation, never invented.
- [x] **Result**: convergence **0.262 → 0.343** (346/1008). vphl **61 → 142**/300;
  aksjeloven 123 → 124. vphl missing provisions 114 → 72. Guards G1/G2/G3 PASS.
  66 blocks re-derived; skipped ops are forskrift/no-LTI or >2024 acts (LTI ends 2024,
  e.g. vphl's lov/2026-02-06-3) — left truncated, not guessed.

## 2026-08-11 — harvest complete; pre-2001 bases + amendment stream wired (session)

- [x] **Harvest 100%** — 1,033 issues / 143,963 pages (Norsk Lovtidend Avd. I 1877–2000).
  Hardened `harvest_lovtidend.py` after suspend-induced crashes: `resolve_urn` retries,
  one item's failure no longer aborts the run.
- [x] **Full pre-2001 amendment stream** — `gazette.py --build` over the whole corpus:
  **6,087 ops / 253 laws** (was 822 partial). Wired into replay: `amendments.load_for`
  now merges the LTI (2001+) + gazette-OCR (pre-2001) streams (deduped, date-ordered).
- [x] **3 of 4 pre-2001 dev bases built** (OCR, honest, guards PASS, no answer-key read):
  avtaleloven 1918 (**24/45**), oreigningslova 1959 (**14/33**), foreldelsesloven 1979
  (**12/79**). `build_enactment.py` tweaks: `_HEAD` accepts `(`-closed headings (1979
  layout); `_law_text` optional `end_needle` (1918 bound-annual boundary).
- [x] **Result**: convergence **0.215 → 0.262** (264/1008). Session trajectory:
  0.043 → 0.097 → 0.119 → 0.215 → 0.262. Guards G1/G2/G3 PASS.
- **Two confirmed hole casualties** (unbuildable from NB, digitisation gaps): kjøpsloven
  (1988) and **rettsgebyrloven (1982)** — verified: 0 harvested 1982/83 issues contain
  "Lov om rettsgebyr". Its 62 amendments are ready but the base needs a fallback source.
- **Load-bearing limiter identified**: the **name→datokode gap** — avtaleloven/aksjeloven/
  foreldelsesloven are amended by acts citing them BY NAME, so their pre-2001 amendments
  (~0 resolved) are missing; their convergence is base-only for now.

## 2026-08-10 (cont. 3) — ledd engine tail: bokstav/nr/multi-ledd (session)

- [x] **Preserved list markers** in `parse_lovdata_xml` (inject `a) `/`1. ` from
  `data-li-identifier` before tag-strip) — symmetric across base + answer key (score-
  neutral). Rebuilt LTI bases.
- [x] **Extended `ledd.apply`** for nr/bokstav (clean-consecutive-run validation, recurses
  for nested `ledd nr.7 bokstav b`) and multi-ledd range/pair inserts (split new_text on
  its own `(N)` markers, exact-count check, renumber). Flags on any unresolved address.
- [x] **Result**: 0.2143 → **0.2153** (small, as expected — the rare tail; nr 21 apply/
  77 flag, multi-ledd 5/5). No regression, guards PASS, anti-fabrication verified
  (§5-14 → 1.0, faithful). **Next big lever (honest, out of this scope):** the gazette
  amendment parser (`endringslov.py`/`gazette.py`) drops nr/bokstav markers from whole-
  provision/chapter `skal lyde` bodies, so sub-provision edits on replaced provisions
  can't resolve — preserving those markers would unlock ~77 flagged nr ops.

## 2026-08-10 (cont. 2) — §N-M OCR parser + aksjeloven base (session)

- [x] **Fixed the OCR base parser for chapter-section laws** (`build_enactment.py`):
  `_HEAD` now accepts `§N-M.`; `_NEXT_LAW` rewritten reflow-tolerant (keys on
  `Lov nr. N` + following `Lov om` title line, so running-page-headers don't false-match).
  mesterbrev (§N) regression-checked OK.
- [x] **Built aksjeloven (1997-06-13-44) OCR base** from NB 1997 Nr.14: 263/293 provisions
  (§N-M), honest gazette text, boundary clean (no allmennaksjeloven leak), ~30 correctly
  dropped/flagged (mangled OCR headings) not fabricated. No answer-key read (verified).
- [x] **Result**: aksjeloven **26 → 122/293** (+96); overall convergence **0.119 → 0.214**
  (216/1008). Guards G1/G2/G3 PASS. Honest session trajectory: 0.043 → 0.097 → 0.119 → 0.214.

## 2026-08-10 (cont.) — ledd engine + honest eval harness (session)

- [x] **Ledd engine** (`source/parse/ledd.py` rewritten): compositional addresser
  (ledd → punktum → bokstav) over a structure-preserving base; replace/insert/repeal;
  returns None (flag) on any unresolved address — verified faithful, 0 fabrication
  (2 faithfulness bugs found + fixed; §5-9 independently audited). 100+ previously-
  flagged vphl sub-provision ops now apply.
- [x] **Structure-preserving LTI base** (`build_enactment.parse_lovdata_xml`): keys on
  `data-name`, keeps ledd as newlines + bokstav markers (LTI XML tags every ledd/punkt).
- [x] **Caught + reverted an answer-key-coupling hack** — a subagent had the base build
  read the current dump to dodge a G3 false-positive; removed (base asserts honest LTI
  text only).
- [x] **Two eval-harness fixes (maintainer sign-off)**: G3 threshold ≥0.98→**≥0.999** (real
  contamination normalizes to ~1.0; honest barely-amended vphl §5-10=0.9974 no longer
  false-trips); `gate.current_provisions` now parses the answer key **structurally via
  data-name** (was inventing phantom provisions from in-body § cross-refs + truncating).
- [x] **Result**: honest convergence **0.097 → 0.119** (120/1008). vphl **37 → 61**/300
  (ledd engine + structured base); tjenesteloven honest **26/29** (was phantom-inflated
  20/33). Guards G1/G2/G3 all PASS.

## 2026-08-10 — overturned the 0.39-ceiling blocker; started the NB harvest (session)

- [x] **Disproved the "OCR too lossy / 0.39 ceiling" diagnosis.** NB gazette OCR is clean
  (~0.99 where a provision is untouched; antiqua pre-1900). Real gap = the **2001 cliff
  twice**: LTI has neither pre-2001 bases nor the pre-2001 amendment stream. Plus a metric
  bug and two parser bugs — not OCR noise. (see updated `BLOCKER.md`.)
- [x] **Metric correctness fix** — `source/eval/metrics.py` now `autojunk=False` (difflib's
  default silently collapsed long-provision similarity toward 0). Maintainer sign-off.
- [x] **Mapped NB Lovtidend Avd. I coverage 1877–2000** — 1,033 items / ~144k pages,
  all public-domain; holes = 1891,1976,1980,1982,1984,1987,1988,1989. kjøpsloven (1988)
  unrecoverable from NB; other 5 pre-2001 dev laws fine (rettsgebyrloven via 1983).
- [x] **Scoped acquisition** — no bulk NB endpoint / no NCC Lovtidend subset exists;
  per-page ALTO is the only running-text source (~0.3GB text, ~16h).
- [x] **Built + launched the harvester** — `source/scrape/harvest_lovtidend.py`
  (newest-first, page-resumable, 6 workers) → `data/lovtidend_text/` (gitignored),
  work-list `data/lovtidend_index.json`. The full harvest was approved.
- [x] **Built the gazette structuring parser** — `source/parse/gazette.py`: TOC-anchored
  act inventory (date, nr, class, target-law datokode ~96% resolved), disjoint nr-ordered
  body slicing (boundary-checked, 0 bleeds), `--build` emits the pre-2001 amendment stream
  to `data/pre2001_amendments.jsonl.gz` in the LTI `amendments.jsonl.gz` schema. Hardened
  `endringslov.py` for OCR reality (colon-optional `skal lyde`, subunit rejoin, broadened
  terminators/new-provision/whole-law forms). On the 1999-2000 cache: 822 ops / 51 target
  laws (classify: replace 372, subprovision 377, repeal 72). Gate guards unaffected.

## 2026-08-07 — eval gate + clean-LTI reconstruction (session)

- [x] **Completion gate** (`source/eval/gate.py`): one exit code = three anti-gaming
  guards (no-answer-key-import via AST, runtime isolation, base-integrity) + corpus
  convergence over a fixed dev set. All guards verified to fire when cheated. This is
  the machine-checkable `/goal` condition.
- [x] **Reconstruction entrypoint** (`source/parse/pipeline.py`): `reconstruct()` +
  `enactment_base()` + `load_ops()` (change_type-aware, multi-provision block split).
- [x] **Clean enactment bases from the LTI dump** (`source/scrape/build_enactment.py`
  `build_post2001` / `build_from_lti`): post-2001 laws parsed from
  `data/lti/` (clean digital, no OCR). Also the OCR gazette path (`build`) proven on
  mesterbrevloven.
- [x] **change_type-driven replay** (`source/parse/replay.py`): add/change/repeal,
  heading-stripped whole-provision text, sub-provision → ledd engine, flag
  renumber/move/unknown. Legacy `kind` path kept for run_convergence.
- [x] Dev set expanded to 9 laws (1918–2009); corpus convergence **0.043 → 0.094**.
- [x] Established that convergence is a data-in-hand objective metric (no Lovdata Pro
  needed) and that `/goal` (not `/loop`) is the right autonomous driver.

**Key finding that stopped the run** (see `BLOCKER.md`): 574/938 dev provisions (61%)
are pre-2001 laws with no clean base → 0.97 gate mathematically unreachable (ceiling
~0.39). Two decisions pending. Secondary: `amendments.jsonl.gz` truncates
`new_text` at 4000 chars (liftable from LTI XMLs).

## 2026-12-06 — moved from todo.md (nightly hygiene: completed items)

- [x] **Law-identity register — bootstrap.** `source/scrape/build_law_register.py` → `data/law_register.jsonl`  _(todo § Curated segmentation + law register (PLAN, 2026-10-02 — see decisions.md))_
  (1451 identities from the 224 indexed issues; public, oracle-free). Committed 76a1af6.
- [x] **Enrich register with Lovdata `gjeldende` (public in-force dataset).** Done 2026-10-04:  _(todo § Curated segmentation + law register (PLAN, 2026-10-02 — see decisions.md))_
  `build_law_register.load_gjeldende()` parses identity+lifecycle (title, departement, legalArea,
  dateInForce) from the free no-auth download (`api.lovdata.no/.../gjeldende-lover.tar.bz2`, extracted to
  `data/lovdata_gjeldende/`, gitignored). Register 1451→2053; in-force universe complete (754, all with
  ministry/legal-area); `fulltext` + `lastChangedBy` NOT read (oracle). **CORRECTION to the prior plan:
  Lovdata is IN-FORCE ONLY — it does NOT include repealed laws, so it does NOT complete the historical
  register.** It completes the in-force universe + metadata and gives an in-force status signal.
- [x] **Extend the G1 guard** to ban the reconstruction path from importing the law register. Done  _(todo § Curated segmentation + law register (PLAN, 2026-10-02 — see decisions.md))_
  2026-10-04: `gate._REGISTER_LITERAL` + the import-scan ban `build_law_register` / `law_register.jsonl`
  in any `RECON_MODULES` file (text + AST). "Register flags, the gazette adjudicates" is now enforced in
  code, not trust. Verified: PASS on the real recon path, FIRES on a planted import/literal violation.
- [x] **Expand segmentation to the FULL NB harvest.** Done 2026-10-04: 914→1005/1033 issues (segmented  _(todo § Curated segmentation + law register (PLAN, 2026-10-02 — see decisions.md))_
  the 91 normal; +2 laws, forskrift-heavy). 1172 distinct acts. 28 giant bound volumes SHELVED (1-giant
  probe: 1869–1911 repealed, 0 in-force recovery, ~600k tokens/9 laws — optional historical padding only).
- [x] **Build in-force bases via the locator (`build_from_index`).** Done 2026-10-04: 74/78 index-harvestable  _(todo § Curated segmentation + law register (PLAN, 2026-10-02 — see decisions.md))_
  in-force laws built (95%), median-sim 0.80, 51/74 ≥0.5. In-force bases 9→83. Locator confirmed good at
  scale; sub-0.5 are amendment-capped not locator failures. (4 empties: 1978-06-02-37/38, 1978-06-09-50,
  1992-06-19-61 — bound-volume layout, revisit if needed.)
- [x] **Post-2001 LTI path measured.** Done 2026-10-04: 302/438 built, median-sim 1.00, 89% ≥0.5. TRUE  _(todo § Curated segmentation + law register (PLAN, 2026-10-02 — see decisions.md))_
  in-force coverage = 385/754 (51%), ~321 ≥0.5. Undercount corrected (gazette-only probe said 11%).
- [x] **`segments.jsonl` as curated truth.** Done 2026-10-04: `build_segments.py` → char-offset partition  _(todo § Curated segmentation + law register (PLAN, 2026-10-02 — see decisions.md))_
  (2459 segs / 312 law-bearing issues), filler explicit, `start_line` + `head` anchors + frozen sha
  (`segments_meta.json`); offsets via `frozen.find(body)` (zero LLM); `segment_issue` now emits start/end.
  Partition structurally clean (0 gap/overlap-end/sha-drift/head-mismatch).
- [x] **`classification_qa.py` invariant suite (report).** Done 2026-10-04: coverage/overlap/sha/head +  _(todo § Curated segmentation + law register (PLAN, 2026-10-02 — see decisions.md))_
  klass↔marker + target-resolve. Baseline 388 violations = the work queue (target-missing 284, klass-marker
  74, overlap 10, target-unresolved 20).
- [x] **classification_qa `--diff` pre-commit gate.** Done 2026-10-04: fails if any violation category  _(todo § Curated segmentation + law register (PLAN, 2026-10-02 — see decisions.md))_
  grows vs HEAD; installed as local `.git/hooks/pre-commit` (reinstall on fresh clones). Verified both
  ways — blocks a degrading edit, allows an improving one.
- [x] **S1 — second commit-gate signal (base-quality no-regression).** Done 2026-10-04:  _(todo § Locator → `segments.jsonl` fold-in (PRIORITY, 2026-10-04 — see decisions.md))_
  `source/eval/segments_quality.py` (`report` + `--diff` gate). For each law whose enactment
  (`klass=original`) offsets change vs HEAD, it slices the frozen issue, splits with the deterministic
  `parse_provisions` (no LLM), and compares median per-provision similarity to current — RELATIVE
  (HEAD-offsets vs working-offsets), so amendment drift cancels and the delta isolates the offset change.
  FAILs if any touched law drops > 0.02; skips cleanly with no baseline / no answer key. Verified: no-change
  skips, improvement passes, regression FAILs (exit 1, e.g. 1.000→0.049). Also made the gate REPRODUCIBLE:
  `source/eval/install_hooks.py` (tracked) writes the two-signal `.git/hooks/pre-commit` (classification_qa
  --diff THEN segments_quality --diff) — run `python -m source.eval.install_hooks` on fresh clones.
  NOTE: current `report` shows median 0.000 / 13-of-57 ≥0.5 — a faithful diagnosis that segments.jsonl holds
  the WEAK raw offsets today (e.g. 2000-07-07-68's "original" is a 223-char TOC fragment). That is exactly
  what S2 fixes; S1 ensures S2 can only move those scores UP. V2: handle chapter-section (§N-M) ids (the
  current `_REAL` regex scores only flat §N laws) and upgrade to full reconstruction once S3 lands.
- [x] ~~**Evaluate `martgra/lovdata-pipeline` §/ledd/chapter parser**~~ — DROPPED (~2026-09): pipeline  _(todo § Next engine work (the real remaining lift))_
  pivoted to LLM segmentation/op-extraction (`source/llm/`), so a deterministic structural parser is
  obsolete. See `docs/notes/external_source_repos.md`.
