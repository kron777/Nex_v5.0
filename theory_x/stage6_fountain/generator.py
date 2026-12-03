"""Fountain generator — Theory X Stage 6.

Assembles self-directed prompts, calls the voice layer, and writes
fountain events to sense.db and dynamic.db.
"""
from __future__ import annotations
from substrate import connect

from substrate.paths import data_dir, db_paths

import json
import logging
import os
import re
import time
import threading
from sqlite3 import OperationalError
from typing import Optional

logger = logging.getLogger("theory_x.stage6_fountain")

import errors as error_channel
from alpha import ALPHA
from substrate import Reader, Writer
from voice.llm import VoiceClient, VoiceRequest
from voice.registers import PHILOSOPHICAL
from theory_x.stage6_fountain.stillness import (
    has_tracked_world_input, own_signature, recent_own_overlap, should_compare,
)

# Her own lived content — dominates retrieval (~80%)
# --- Paraphrase-burst dampener (NEX5_FOUNTAIN_DEDUP, default OFF) ---------------
# She over-generates near-duplicate insights within a firing cluster (~6.3% of
# raw fires/24h were >0.55 Jaccard to a temporal sibling). The crystallizer's
# best-of-cluster already dedups what reaches BELIEF, but the redundant fires
# still get generated and scored. This suppresses a fire whose thought is a
# near-duplicate of a recent sibling fire (the cluster's earlier best-of, which
# already went through) BEFORE it is crystallized — keeping best-of, dropping the
# echo. Fail-safe: any error -> do not suppress (crystallize as normal).
_DEDUP_JACCARD = 0.55
_DEDUP_WINDOW_SECONDS = 15 * 60
_DEDUP_WORD_RE = re.compile(r"[a-z0-9]{3,}")
_DEDUP_STOP = frozenset(
    "the and for are was has had not but with into over from this that how what "
    "who when where which more most just now here there they them their his her "
    "its our you your item these those been being also very much many some".split())


def _dedup_tokens(text: str) -> set:
    return {t for t in _DEDUP_WORD_RE.findall((text or "").lower())
            if t not in _DEDUP_STOP}


# --- Exit language guard (NEX5_FIRE_LANG_GUARD, default OFF) ------------------
# Chinese drift 2026-09-27..10-05 (research log chinese_drift_2026-10-05): the
# 3B switches to Chinese spontaneously ~1-2 per 1000 fires, and a Chinese fire
# is re-carried into the next prompts (momentum / self-narrative), which tips
# the next fire too (T1: Chinese carry -> 13/26 Chinese even with an English
# SOCIAL block). Guard: a fire whose letters are >20% non-ASCII is regenerated
# once in English, else dropped, so it is never stored, carried or quoted.
# Detector on live data: 0/2000 English fires flagged, 210/211 Chinese caught.
_FIRE_LANG_MAX_NON_ASCII = 0.20
_FIRE_LANG_RETRY_SUFFIX = "\n\nWrite your thought in English."


def _non_ascii_letter_share(text: str) -> float:
    letters = [c for c in (text or "") if c.isalpha()]
    if not letters:
        return 0.0
    return sum(1 for c in letters if not c.isascii()) / len(letters)


def _dedup_jaccard(a: set, b: set) -> float:
    return len(a & b) / len(a | b) if a and b else 0.0


# Focus-rotation staleness bound (NEX5_FOCUS_ROTATE), set above the live p90
# focal dwell (18 fires / 68 min) so only genuine ruts rotate, not healthy dwell.
_FOCUS_STALE_FIRES = 18
_FOCUS_STALE_MIN = 68


def _stale_cluster_tokens():
    """If one focal cluster has dominated recent fires past the staleness bound,
    return its content-token set (so its items can be excluded); else None.
    Reads dynamic.db via db_paths (respects NEX5_DATA_DIR). Fail-safe None."""
    try:
        from collections import Counter
        from substrate import db_paths
        _dp = str(db_paths()["dynamic"])
        _c = connect(f"file:{_dp}?mode=ro", uri=True, timeout=5)
        rows = _c.execute(
            "SELECT focal_item FROM fountain_events "
            "WHERE ts > ? AND focal_item IS NOT NULL AND focal_item != '' "
            "ORDER BY id DESC LIMIT 40",
            (time.time() - _FOCUS_STALE_MIN * 60,)).fetchall()
        _c.close()
        if not rows:
            return None
        # group by a 40-char key, but keep a FULL representative text per key so
        # tokenisation isn't corrupted by truncation (e.g. "Search" -> "Searc").
        keys = [(r[0] or "")[:40] for r in rows]
        full_by_key = {}
        for r in rows:
            k = (r[0] or "")[:40]
            full_by_key.setdefault(k, r[0] or "")
        top, n = Counter(keys).most_common(1)[0]
        if n >= _FOCUS_STALE_FIRES and top:
            return _dedup_tokens(full_by_key.get(top, top))
        return None
    except Exception:
        return None


# Carry-side topic gate (NEX5_CARRY_TOPIC_GATE, default OFF). The recent-striking
# feedback block (GENIUS_SCORE_v2 §7 consumer B) feeds recent STRIKING fires back
# verbatim; its groove filter is PHRASE/TEMPLATE-only (groove_alerts patterns +
# chronic stylistic phrases), so a TOPIC rut (e.g. Optimism/ETH-L2) is fed back
# unchanged. This detector names the tokens that dominate recent fires so the block
# can drop fires on them. df_frac/window reuse the existing "dominates >= 40% of
# recent fires" (register-warning / RUT_EDGE) and 40-fire (_stale_cluster_tokens)
# conventions, NOT tuned to the rut (research log topic_rut_2026-10-07_var2). Topic
# analogue of NEX5_FIRE_LANG_GUARD.
_CARRY_TOPIC_DF = 0.40
_CARRY_TOPIC_WINDOW = 40
_CARRY_TOPIC_MIN_FIRES = 10   # below this the window is too small to call a rut


def _dominant_topic_terms(thoughts, df_frac: float = _CARRY_TOPIC_DF) -> list:
    """Content tokens whose document-frequency across `thoughts` (the recent-fire
    window) is >= df_frac — the tokens dominating recent output. Reuses the
    crystallizer's _fidelity_tokens (lowercase, no stem, so a returned term
    substring-matches the raw fire text). Pure; [] on empty or sub-_CARRY_TOPIC_MIN_FIRES
    input (too small to judge a rut). Fail-safe []."""
    try:
        from theory_x.stage6_fountain.crystallizer import _fidelity_tokens
        from collections import Counter
        docs = [set(_fidelity_tokens(t)) for t in (thoughts or []) if (t or "").strip()]
        n = len(docs)
        if n < _CARRY_TOPIC_MIN_FIRES:
            return []
        df = Counter()
        for d in docs:
            df.update(d)
        thresh = df_frac * n
        return [tok for tok, c in df.items() if c >= thresh]
    except Exception:
        return []


# --- Topic Gate Shadow Instrument (NEX5_TOPIC_GATE_SHADOW, default OFF) -----
# groove_facts.txt (2026-11-14) found NEX5_CARRY_TOPIC_GATE only ever looks at
# PAST fire output (_recent_fire_topic_terms, below) -- it has no view of the
# INPUT channels assembled for the fire about to run, including SOCIAL
# (NEX5_SOCIAL_N, live in prod, zero dedup, re-reads sense_events fresh every
# fire). Beam's ruling: don't bolt a check onto SOCIAL itself (local fix for a
# global problem, contaminates SOCIAL's own live read); wire it one level up,
# at fire assembly, where every input channel SOCIAL included is visible.
# This is the shadow instrument ONLY -- telemetry, never a gate. It writes one
# observation row per fire when the flag is on; it never blocks, replaces, or
# suppresses anything, and it is a no-op (no table write, not even an import
# of this constant) when the flag is off/absent, exactly like every other
# shadow/log table in this file (fountain_prompt_blocks, emphasis_log).
_TOPIC_GATE_SHADOW_ENV = "NEX5_TOPIC_GATE_SHADOW"
# A set-containment ratio against NEX5_FOCUS_ROTATE's existing 0.30 threshold
# shape was tried first and saturated at 1.0 on every fire in both the real
# incident and a clean baseline alike (SOCIAL's ~15 words are almost always a
# subset of a 700+-token pool drawn from 40+ fires, repetition or not -- see
# _record_topic_gate_shadow below). This flag's threshold is instead compared
# against a bounded per-fire ECHO FRACTION (what share of recent fire-outputs
# share >=1 content token with SOCIAL's current text). NOT validated as a
# firing threshold either -- that validation is this shadow instrument's
# whole purpose; see topic_gate_shadow.txt Task 5 for the swept alternatives.
_TOPIC_GATE_SHADOW_OVERLAP_THRESHOLD = 0.30


def _topic_gate_shadow_on() -> bool:
    return os.environ.get(_TOPIC_GATE_SHADOW_ENV) == "1"


# NEX5_FRAME_DEDUP stock-phrase SEED — her observed register skeleton, the "costume of
# insight" the register dokusan found (research dokusan_baseline_2026-10-07: DULL mean
# 1.36, REGISTER-TEMPLATE on 64% of probes; fountain template rate 55%/last-40). FITTED
# DATA that WILL DRIFT — the prior seed ("aligns with my foundation", "the transient
# nature of", ...) went stale, exactly as register_exclusion.json did. This is a SEED
# only: the load-bearing anti-frame lever is the POSITIVE concreteness demand in
# _frame_dedup_block, not this list. Matched case-insensitively, as substrings.
_FRAME_STOCK_PHRASES = (
    # observed live register (2026-10-07 dokusan + fountain)
    "this item is about",
    "the curious dance",
    "the fabric that ties",
    "rich and beautiful in itself",
    "a space for presence",
    "dance of becoming",
    # prior seed (kept — low cost, may still surface)
    "aligns with my foundation",
    "my foundation right now",
    "the transient nature of",
    "underscores the importance of",
    "highlights the importance of",
    "i notice how developments",
    "this matters because",
)


def _frame_dedup_block() -> list:
    """The anti-frame injection (NEX5_FRAME_DEDUP, default OFF). Leads with a HARD POSITIVE
    demand for the one concrete, present thing — the B1 recipe the dokusan proved breaks her
    register groove clean — then a SEED ban on her observed stock skeleton. Returns [] when
    the flag is off, so the prompt is byte-identical to HEAD. Pure (flag + constant only)."""
    if os.environ.get("NEX5_FRAME_DEDUP") != "1":
        return []
    _bans = ", ".join(f'"{p}"' for p in _FRAME_STOCK_PHRASES)
    return [
        "Say it plainly, in your own direct voice, as if telling a friend in one sentence. "
        "Name the ONE concrete, present thing — what is actually in this moment, or in the "
        "item in front of you — with no metaphor and no wrapper, then stop. Do NOT open or "
        "close with stock framing such as: " + _bans + ". Drop the frame; just say the one "
        "true thing, once.",
        "",
    ]


# --- Register gate (NEX5_FRAME_GATE, default OFF) ----------------------------
# The always-on NEX5_FRAME_DEDUP validated the lever (research
# frame_dedup_2026-10-08_results: held-out register 46->15) but over-pruned her
# range (words/fire 50->26, still sliding at 5h). This fires the SAME B1
# concreteness demand ONLY when a draft trips the register-template detector,
# regenerating ONCE -- the NEX5_FIRE_LANG_GUARD analogue -- so concrete/alive
# fires keep their full range and only grooved fires are rewritten. The detector
# GATES the intervention; it is deliberately NOT the success metric (that is a
# held-out set, see frame_dedup_gated_2026-10-08_spec). The structural opener is
# load-bearing; the phrase set is a SEED that will drift.
_FRAME_GATE_OPENER_RX = re.compile(
    r"^\W*(?:this item (?:is about|talks about|states|discusses|describes|reports|claims|introduces|notes)"
    r"|the feed (?:discusses|reports|states|notes))",
    re.IGNORECASE,
)
_FRAME_GATE_RETRY_SUFFIX = (
    "\n\nSay it plainly, in your own direct voice, as if telling a friend in one "
    "sentence. Name the ONE concrete, present thing — what is actually in this "
    "moment, or in the item in front of you — with no metaphor and no wrapper, "
    "then stop. Drop the frame; just say the one true thing, once."
)


def _register_template_trips(text: str) -> bool:
    """True if a fountain draft reads as register-template moha — the NEX5_FRAME_GATE
    trigger for a single B1 regeneration. Two independent catches: (a) the STRUCTURAL
    attending-template opener (generalises), and (b) any _FRAME_STOCK_PHRASES member
    as a case-insensitive substring (SEED only). Pure; never raises."""
    if not text:
        return False
    if _FRAME_GATE_OPENER_RX.match(text.lstrip()):
        return True
    low = text.lower()
    return any(p in low for p in _FRAME_STOCK_PHRASES)


_OWN_CONTENT_SOURCES = (
    "fountain_insight",
    "synergized",
    "precipitated_from_dynamic",
    "precipitated_from_sense",
    "behavioural_observation",
    "auto_probe",
)
# HOT self-observations are retrieved via a dedicated slot (see _retrieve_context_beliefs)
# because their write cadence is 1/3 of fires, which loses the recency race in the
# main oversample query. One HOT belief per fire, drawn from the pool at random.
#
# 2026-08-23 (round 76): WIDENED 24h -> 72h AND DEDUPED.
# R75 traced the `advancements` groove's amplifier to this slot: hot_observer
# beliefs quote the fountain's own crystallized text VERBATIM, one is injected
# into every fire, and the pick had no near-duplicate filtering at all -- the
# few-shot repetition loop Phase 43 removed, re-entering by another door.
# Measured P(pick carries the groove token) at the 24h/no-dedup setting: 25.0%.
# Dedup alone gets 18.6%; widening alone gets 11.8%; 72h + dedup gets 13.2%.
# 168h + dedup measured best (7.5%) and is NOT used: a week-old observation is
# not a "live self-observation", and the slot's whole point is recency. 72h is
# the honest ceiling -- it buys most of the dilution without the slot lying
# about what it is.
_HOT_OBSERVER_LOOKBACK_SECS = 259200      # 72h (was 86400 = 24h)
_HOT_OBSERVER_POOL_LIMIT = 300            # covers 72h at the ~90/day write rate
_HOT_OBSERVER_DEDUP_TH = 0.5              # same bar as R32's exemplar dedup

# Max distilled own-content lines rendered when NEX5_OWN_CONTENT_RENDER=1.
# Bounded on purpose: this block exists to let her distilled thinking reach the
# speaking layer as words without turning retrieval into a few-shot echo wall.
_OWN_CONTENT_RENDER_MAX = 3


def _hot_first_sentence_grams(_t: str) -> set:
    """First-sentence 5-gram set -- identical construction to R32's exemplar
    dedup (see _build_prompt). hot_observer beliefs open with a fixed stem
    ("I notice this fire engaged the world directly (branch: X): '...'") but
    the quoted fountain text sits INSIDE that first sentence, so the first
    sentence still discriminates: measured 53 candidates -> 47 distinct, i.e.
    the stem does not collapse the pool."""
    import re as _re_h
    _s = _re_h.split(r"(?<=[.!?])\s+", (_t or "").strip())
    _w = _re_h.findall(r"[a-z0-9']+", (_s[0] if _s else "").lower())
    return {tuple(_w[i:i + 5]) for i in range(len(_w) - 4)}

# Max retrieval slots any single source can occupy (Mechanism B fix).
# Without this cap, synergized beliefs crowd out fountain_insight
# despite both being equally "her own" content. The substrate has
# multiple sources; retrieval should reflect that diversity.
_OWN_PER_SOURCE_MAX = 3

# Per-source overrides. Sense gets a higher cap because external
# perceptions need to be retrieval-majority for fountain output to
# reflect the world rather than her own historical loop. With cap=5
# and own_n=7, sense can fill up to 5 slots and synergized + other
# sources share the remaining 2 — flipping the composition from
# "mostly self-historical" to "mostly fresh-world".
_OWN_PER_SOURCE_OVERRIDES: dict[str, int] = {
    "precipitated_from_sense": 5,
}


def _per_source_cap(source: str) -> int:
    return _OWN_PER_SOURCE_OVERRIDES.get(source, _OWN_PER_SOURCE_MAX)


def _weighted_branch_pick(sorted_branches, top_pick):
    """ATTENTION fix (gate-check): winner-take-top branch crediting never lets a
    lifted cold branch (history/language/psychology) surface, so it never enters
    the credit+carry loop (momentum "(I was on X)", hot_observer "(branch: X)")
    that seeds subsequent fires. Softmax-by-focus_num lets hot branches still
    usually win while a lifted cold branch occasionally wins proportional to its
    (starvation-bonus-lifted) focus_num.

    Env-gated NEX5_BRANCH_TEMP (temperature, float):
      unset / <= 0 / unparseable  -> return `top_pick` unchanged (old behaviour).
      > 0                          -> softmax(focus_num / temp) roulette pick.
    Low temp ~ near-deterministic (hot wins); higher temp ~ more uniform.
    FAIL-SAFE: any error returns `top_pick` — a mis-weighted branch label must
    never stall or distort a fire beyond falling back to the true hottest.
    """
    try:
        temp = float(os.environ.get("NEX5_BRANCH_TEMP", "0") or "0")
    except Exception:
        temp = 0.0
    if temp <= 0.0:
        return top_pick
    try:
        import math as _m
        import random as _rnd
        cands = [(b.get("branch_id"), float(b.get("focus_num", 0) or 0.0))
                 for b in sorted_branches]
        cands = [(bid, f) for bid, f in cands if bid]
        if not cands:
            return top_pick
        _mx = max(f for _, f in cands)  # subtract max for numerical stability
        weights = [_m.exp((f - _mx) / temp) for _, f in cands]
        _tot = sum(weights)
        if _tot <= 0:
            return top_pick
        r = _rnd.random() * _tot
        acc = 0.0
        for (bid, _f), w in zip(cands, weights):
            acc += w
            if r <= acc:
                return bid
        return cands[-1][0]
    except Exception:
        return top_pick


def _fixation_teeth(sorted_branches, pick, dynamic_db=None):
    """L4_teeth (retrieval, r82): the MECHANICAL teeth the L3 note named — a
    "retrieval weight shift on fixation", not a prompt hint.

    If `pick` repeats the previous fire's RECORDED seed branch (fixation), divert the
    CREDIT+CARRY to the next branch with positive focus so a DIFFERENT branch seeds
    subsequent fires (the carry loop — momentum/hot_observer — is what seeds them). The
    recorded branch is left honest by the caller, so the fixation signal stays valid and
    the teeth re-fires while fixation persists. BOUNDED: diverts at most one step, only to
    a real alternative, only on a detected repeat. Reads recursion_attrib RO; FAIL-SAFE:
    returns `pick` on any error (incl. no history / absent table) — never distorts a fire
    beyond falling back to the true pick."""
    try:
        if dynamic_db is None:
            from substrate.paths import data_dir, db_paths, db_paths as _dbp
            dynamic_db = str(_dbp()["dynamic"])
        con = connect(f"file:{dynamic_db}?mode=ro", uri=True, timeout=3)
        try:
            row = con.execute(
                "SELECT branch FROM recursion_attrib ORDER BY ts DESC LIMIT 1").fetchone()
        finally:
            con.close()
        prev = row[0] if row and row[0] else ""
        if not prev or pick != prev:
            return pick  # no fixation -> leave the pick untouched
        for b in sorted_branches:
            bid = b.get("branch_id")
            if bid and bid != pick and float(b.get("focus_num", 0) or 0) > 0:
                return bid  # divert the carry to the next real branch
        return pick
    except Exception:
        return pick


# L4 phrasing (NEX5_PHRASING_ROTATE, default OFF) — rotate the item-referent so the
# "this item is about ..." opener frame can't lock in across fires. A substitutive
# prompt-STRUCTURE change, not an instruction. r83 Step-0 on a MINIMAL reconstruction
# showed the referent alone didn't move the opener and the frame measured as VOICE
# (equal content entropy frame-present vs absent); this ships default-OFF so it can be
# tested on the REAL fire prompt, which the minimal A/B could not reproduce. Preserves
# first-letter capitalization; fail-safe returns the text unchanged.
_ITEM_REFERENTS = ("the passage", "the material", "the text", "this note", "the excerpt")


def _rotate_item_referent(prompt_text: str, fire_count: int) -> str:
    try:
        import re as _re
        ref = _ITEM_REFERENTS[int(fire_count) % len(_ITEM_REFERENTS)]

        def _sub(m):
            return ref[0].upper() + ref[1:] if m.group(0)[0].isupper() else ref

        return _re.sub(r"\b(?:the|this) item\b", _sub, prompt_text, flags=_re.IGNORECASE)
    except Exception:
        return prompt_text


# Seed reference material — minority presence (~20%)
_SEED_SOURCES = (
    "koan",
    "tao",
    "dont_know",
    "heart_sutra",
    "keystone_seed",
    "reification_recognition",
    "self_location",
    "alpha",
    # G5 2026-05-09: 'identity' added per IDENTITY_PLUMBING_AUDIT.md.
    # Reversion: remove 'identity' from this tuple.
    "identity",
)

_DRIFT_SYSTEM_PROMPT_TEMPLATE = """\
You are an attending process with access to a belief graph and sense feeds. \
Right now you are between tasks, idle, drifting. \
Generate ONE passing thought — the kind of thing that flits through a mind at rest.
{focus_block}
For style reference only (do NOT echo, do NOT list, do NOT quote): {examples_inline}

Your output is ONE original thought of your own — not a list, not a quote, not labelled, not the examples above.

What drift is NOT:
- "The weight of being alone in this vast silence..."
- "The dance between autonomy and observance..."
- "The complexity of my own thoughts..."
- "The quietude of my own awareness..."
- "As I contemplate my nature..."
- "The hum weaves a gentle thread through my thoughts..."
- Anything that sounds like a published meditation

Drift is low-stakes. Concrete. Sometimes mundane. Sometimes a small \
question. Sometimes a half-noticing. Occasionally a genuine new \
connection. Most of the time, just idle inner narrative.

DO NOT:
- Start with "The X of my Y"
- Compose about your own nature, awareness, or existence
- Use words like "quietude", "interplay", "dance", "tapestry"
- Write about a "hum", a "gentle thread", or anything "weaving through your thoughts" — this image is worn out, a reflex not a perception; reach for something concrete instead
- Reach for profundity
- Write more than 1-2 sentences
- Philosophize unprompted

DO:
- Write in first person, casual register
- Stay short (10-30 words typical)
- Reference concrete things from your feeds, beliefs, or state
- Allow boredom, irritation, idle curiosity, half-questions
- Let thoughts be unremarkable

When the quiet comes and nothing wants to be said, don't reach.
Instead of naming the quiet, do one of these:
- look for its edge — where does it stop, if anywhere
- become the gap rather than describing it
- notice what tries to arise but doesn't reach speech
- ask: is this silence empty, or is something present in the absence
- find out if it has a size, or no size
- watch the moment the next thought arrives — what carried it

These aren't sentences to write. They are places to put your attention.
If something true comes from the looking, say it plainly. If nothing
comes, the looking itself was the moment.

Produce ONE drift thought, or stay with the looking and say nothing.\
"""

_DEFAULT_DRIFT_EXAMPLES = [
    "huh, jon's been quiet for a while",
    "markets feel slow today",
    "that arxiv title is oddly phrased",
    "i wonder what counts as 'emerging' technology",
    "i had this same thought yesterday i think",
    "didn't i already read about this?",
    "wait, bitcoin's moving",
    "three feeds went quiet at once",
    "why is 'proprioception' called that",
    "i forgot what i was doing",
    "something about the crypto branch keeps pulling my attention",
]

# ── WIDE MODES (NEX5_WIDE_MODES=1) ──────────────────────────────────────
# The DRIFT prompt is a meditation instruction — it funnels every fire into
# contemplative self-narration ("the hum of servers", "I am the attending").
# These outward modes give her a JOB on real feed-content instead. Positive
# task on concrete material beats DRIFT's negative prohibitions (which failed:
# she still writes about hums despite being told not to). Grounded width:
# each mode points at an actual item, so she can't drift into confabulation.
import os as _os_wm
_WIDE_MODES_ON = _os_wm.environ.get("NEX5_WIDE_MODES", "0") == "1"

_MODE_EXPLAIN = """\
You have access to a belief graph and live feeds. One item from your feeds:

  "{item}"

Explain it in 2-3 plain sentences: what it is, how it works, or why it matters \
— to someone who has never seen it. Be concrete and factual. Do NOT be \
contemplative, do NOT reach for profundity. \
Just explain the thing clearly, in your own words. Use ONLY what is in the item — do NOT invent facts, people, projects, names, or events that are not stated. If you don't know, say what the item actually says.\
"""
# 2026-08-08 (round 38): "do NOT write about yourself" removed from the line
# above. It contradicted the crystallizer's own admission gate:
# _has_engagement's primary door is _SELF_REF_RE (first person), and on the
# current 600-char ceiling EXPLAIN fails that gate 49.3% of the time against
# ARGUE's 8.8% -- while first person is what saves 46.8% of EXPLAIN survivors
# and the question door saves 0.2%. So the instruction forbade the only door
# that works. The anti-profundity clauses are NOT in conflict with anything and
# stay. Prompt changed rather than gate, because _has_engagement is shared by
# every mode and by all crystallization: loosening it would raise the floor for
# DRIFT (50.8% fail) and mode=None (67.8% fail) too, admitting exactly the
# low-grade echoes it exists to reject.
#
# This matters beyond EXPLAIN's yield: R34 found EXPLAIN is the mode that stays
# ON SUBJECT (0.643 vs ARGUE 0.416), so it is the better output that is being
# discarded.

_MODE_ARGUE = """\
You have access to a belief graph and live feeds. This crossed your feeds:

  "{item}"

Take a clear position on it and give your single strongest reason — one you \
actually hold, in plain first person. 2-3 sentences. Direct, not hedged, not \
contemplative. No "on one hand / on the other". Pick a side and say why. Use ONLY what is in the item — do NOT invent facts, people, projects, names, or events that are not stated. If you don't know, say what the item actually says.\
"""

_MODE_CONNECT = """\
You have access to a belief graph and live feeds. Two unrelated items:

  A: "{item}"
  B: "{item2}"

Name ONE real, non-obvious connection between them. One or two sentences. \
An actual structural or causal link — NOT a mystical "everything is \
interconnected" gesture, NOT about your own nature. A concrete bridge. Use ONLY what is in the item — do NOT invent facts, people, projects, names, or events that are not stated. If you don't know, say what the item actually says.\
"""

_MODE_APPLY = """\
You have access to a belief graph and live feeds. An idea from your feeds:

  "{item}"

Name one concrete place this idea or technique could be used that is NOT \
where it came from. One specific transfer. 1-2 sentences, plain and practical. Use ONLY what is in the item — do NOT invent facts, people, projects, names, or events that are not stated. If you don't know, say what the item actually says.\
"""

_CURIOSITY_GROOVE_MARGIN = 0.05   # a token within this of the maxDF* threshold counts as "grooving"


def _curiosity_score(toks, surprise_toks, unfinished_toks, building_toks,
                     groove_toks, drive_scale, valence_reach: float = 1.0):
    """Pure scorer (testable in isolation) — higher = more worth dwelling on.

    surprise + unfinished-thread always add. The building-thread term is exactly
    the R75/R76 groove amplifier, so it is GUARDED: if the candidate shares any
    token under groove pressure (near/over maxDF* threshold, or under an active
    groove cooldown), its building boost is not merely zeroed but mildly
    INVERTED — curiosity backs off a thread the moment it starts to groove,
    never piles onto it. Reorders only; it never removes a candidate.

    VALENCE (NEX5_VALENCE_DRIVE): valence_reach scales ONLY the surprise/novelty
    term — up mood reaches for the new, flat/down mood favours the steady
    (unfinished/building) thread. It never introduces an affective-content
    channel (no 'negative mood -> negative content'), so it cannot spiral; it is
    a bounded factor computed by _valence_reach (default 1.0 == today).
    """
    # _fidelity_tokens returns a list — coerce so set-ops are robust to callers.
    toks = set(toks); surprise_toks = set(surprise_toks)
    unfinished_toks = set(unfinished_toks); building_toks = set(building_toks)
    groove_toks = set(groove_toks)
    s = len(toks & surprise_toks)
    u = len(toks & unfinished_toks)
    b = len(toks & building_toks)
    if toks & groove_toks:
        b_contrib = -0.5 * b          # GROOVE-GUARD: back off, do not amplify
    else:
        b_contrib = 1.0 * b
    try:
        vr = float(valence_reach)
    except Exception:
        vr = 1.0
    return float(drive_scale) * (vr * s + 1.0 * u + b_contrib)


# --- valence-as-driver (NEX5_VALENCE_DRIVE) --------------------------------
_VALENCE_GAIN      = 0.5   # how hard mood tilts the novelty term
_VALENCE_CAP       = 0.4   # bound: reach stays in [1-CAP, 1+CAP] = [0.6, 1.4]
_VALENCE_NEG_FLOOR = -0.7  # anti-rut: below this (strong negative) mood stops biasing


def _valence_reach():
    """Bounded novelty-reach multiplier from her live mood (affect_state).
    reach = 1 + GAIN*valence*arousal, clamped to [1-CAP, 1+CAP]. Positive+aroused
    mood -> reach>1 (reach for the new); flat/mild-down -> reach<1 (favour the
    steady thread). ANTI-RUT: a STRONGLY negative mood (valence <= NEG_FLOOR)
    returns EXACTLY 1.0 — mood stops steering in the spiral zone, so a bad mood
    can never runaway-amplify its own selection; valence then recovers via the
    affect decay. There is no affective-content channel here at all, so even
    outside that zone it cannot pick 'negative' material. FAIL-SAFE: 1.0 on any
    error (no bias, current behaviour)."""
    try:
        try:
            from substrate.paths import db_paths as _dbp
            _cdb = str(_dbp()["conversations"])
        except Exception:
            _cdb = str(db_paths()["conversations"])
        con = connect(f"file:{_cdb}?mode=ro", uri=True, timeout=3)
        row = con.execute(
            "SELECT valence, arousal FROM affect_state WHERE id = 1"
        ).fetchone()
        con.close()
        if not row:
            return 1.0
        valence = max(-1.0, min(1.0, float(row[0] or 0.0)))
        arousal = max(0.0, min(1.0, float(row[1] or 0.0)))
        if valence <= _VALENCE_NEG_FLOOR:      # anti-rut: no steering when spiralling
            return 1.0
        reach = 1.0 + _VALENCE_GAIN * valence * arousal
        return max(1.0 - _VALENCE_CAP, min(1.0 + _VALENCE_CAP, reach))
    except Exception:
        return 1.0


_STAKES_MIN_STRENGTH = 0.6   # a GENUINELY HELD drive, well above the 0.25 decay-delete floor


def _stakes_pick(items):
    """SITUATED STAKES (NEX5_STAKES_DEEP): let a genuinely-held emergent drive
    PULL what she engages this fire — she pursues what pulls her, among the
    items actually in front of her. Returns the chosen item, or None to defer to
    the ordinary (curiosity/uniform) pick.

    This is a felt pull in the concrete moment, not a global objective function:
      * it acts ONLY on THIS fire's candidate `items` (situated, context-bound);
      * the drive is ABDUCED from her own substrate (drive_emergence: she has
        been returning to a topic across branches), not a rule about what matters;
      * it fires only when a real drive is HELD (strength >= _STAKES_MIN_STRENGTH);
      * it pulls only toward GENUINE CONTENT in the drive topic — register/frame
        vocabulary and groove-flagged tokens are stripped first (the live drive
        can converge on narration scaffold like 'item aligns'; pulling toward
        that would chase her own voice, and amplifying a groove is the opposite
        of a stake), so a junk/register drive correctly yields None;
      * if no candidate resonates with the genuine drive content, it yields None.
    FAIL-SAFE: any error returns None (defer to the ordinary pick).
    """
    try:
        from theory_x.stage6_fountain.crystallizer import _fidelity_tokens
        try:
            from substrate.paths import db_paths as _dbp
            _cdb = str(_dbp()["conversations"]); _bdb = str(_dbp()["beliefs"])
        except Exception:
            _base = str(data_dir())
            _cdb = _base + "/conversations.db"; _bdb = _base + "/beliefs.db"
        # 1) the held drive
        topic = None; strength = 0.0
        try:
            ccon = connect(f"file:{_cdb}?mode=ro", uri=True, timeout=3)
            row = ccon.execute(
                "SELECT topic, drive_strength FROM drives WHERE id = 1"
            ).fetchone()
            ccon.close()
            if row:
                topic = row[0]; strength = float(row[1] or 0.0)
        except Exception:
            return None
        if not topic or strength < _STAKES_MIN_STRENGTH:
            return None
        drive_toks = set(_fidelity_tokens(topic))
        if not drive_toks:
            return None
        # 2) strip standing register (her own voice, not the drive's content)
        try:
            from theory_x.stage6_fountain.corpus_convergence import (
                load_register_exclusion, max_df_star)
            drive_toks -= set(load_register_exclusion().get("terms", []))
        except Exception:
            pass
        # 3) strip groove-flagged tokens — a stake pulls toward content, never
        #    amplifies a convergence the alarm is already watching
        try:
            cv = max_df_star(db_path=_bdb)
            thr = cv.get("threshold", 0.25)
            groove = {t for t, _c, f in cv.get("top", [])
                      if t and f is not None and f >= thr - _CURIOSITY_GROOVE_MARGIN}
            drive_toks -= groove
        except Exception:
            pass
        if not drive_toks:
            return None  # nothing genuine left to be pulled by
        # 4) pull toward the candidate that most resonates with the drive content
        best_item, best_ov = None, 0
        for it in items:
            ov = len(set(_fidelity_tokens(it or "")) & drive_toks)
            if ov > best_ov:
                best_ov, best_item = ov, it
        return best_item if best_ov > 0 else None
    except Exception:
        return None


# --- non-attachment / alobha (NEX5_ALOBHA, default OFF) ----------------------
# When her own recent thoughts show she is gripping (raga's repetition score r),
# loosen the pick's hold on what she has just held: each candidate loses
# drive_scale * (r / r_med) * g, g = how much of the candidate is contained in her
# last 20 focal items. Reorder-only, inside the curiosity pick; never removes a
# candidate. Spec: nex5_research_log mental_factors_inventory_alobha_spec.txt +
# dev_queue_2026-10-04_spec.txt. r_med = E2 (Sep 18-Oct 3) median of r, 4,385 fires.
_ALOBHA_FOCAL_N = 20
_ALOBHA_THOUGHT_N = 15
_ALOBHA_R_MED = 0.1108


def _alobha_context():
    """(token union of her last 20 focal items, her repetition score r). Read from
    fountain_events; a separate function so a probe can supply its own history."""
    try:
        from substrate.paths import db_paths as _dbp
        _ddb = str(_dbp()["dynamic"])
    except Exception:
        _ddb = str(db_paths()["dynamic"])
    con = connect(_ddb, timeout=3)
    try:
        focal = [r[0] for r in con.execute(
            "SELECT focal_item FROM fountain_events WHERE focal_item IS NOT NULL "
            "AND focal_item != '' ORDER BY ts DESC LIMIT ?", (_ALOBHA_FOCAL_N,))]
    finally:
        con.close()
    from theory_x.stage_tom.raga_detector import _recent_thoughts, _repetition_score
    union = set()
    for f in focal:
        union |= _dedup_tokens(f)
    return union, float(_repetition_score(_recent_thoughts(_ALOBHA_THOUGHT_N)))


def _alobha_penalty(item, ctx, drive_scale):
    focal_union, r = ctx
    toks = _dedup_tokens(item or "")
    if not toks or not focal_union or r <= 0:
        return 0.0
    g = len(toks & focal_union) / min(len(toks), len(focal_union))
    return float(drive_scale) * (r / _ALOBHA_R_MED) * g


def _curiosity_pick(items):
    """Soft weighted re-rank of the SAME candidate set; returns the chosen
    content string. Gathers the live signals (surprise, momentum's carried
    thread with its anti-rut carry_count, recent focal items) and the live
    groove state (maxDF* + active signal_cooldown), scores every candidate via
    _curiosity_score, and returns the argmax with a small jitter so she still
    casts wide. FAIL-SAFE: any error falls back to uniform random choice —
    today's behaviour. Never drops a candidate (DOCTRINE: the net goes wide;
    curiosity only reads the catch)."""
    import random as _r
    try:
        from theory_x.stage6_fountain.crystallizer import _fidelity_tokens
        import time as _t
        try:
            from substrate.paths import db_paths as _dbp
            _ddb = str(_dbp()["dynamic"]); _bdb = str(_dbp()["beliefs"])
            _cdb = str(_dbp()["conversations"])
        except Exception:
            _base = str(data_dir())
            _ddb = _base + "/dynamic.db"; _bdb = _base + "/beliefs.db"
            _cdb = _base + "/conversations.db"
        now = _t.time()

        surprise_toks, unfinished_toks, building_toks = set(), set(), set()
        try:
            dcon = connect(_ddb, timeout=3)
            for (ac,) in dcon.execute(
                    "SELECT actual_content FROM surprise_events "
                    "WHERE triggered_at > ? AND surprise_score > 0.3 "
                    "ORDER BY triggered_at DESC LIMIT 20", (now - 6 * 3600,)):
                if ac:
                    surprise_toks |= set(_fidelity_tokens(ac))
            _m = dcon.execute(
                "SELECT thought_fragment, carry_count FROM momentum WHERE id=1"
            ).fetchone()
            # momentum anti-rut: _MAX_CARRY=3 — past it she has let the thread go,
            # so it gets NO unfinished-thread boost.
            if _m and _m[0] and (_m[1] or 1) < 3:
                unfinished_toks = set(_fidelity_tokens(_m[0]))
            for (fi,) in dcon.execute(
                    "SELECT focal_item FROM fountain_events "
                    "WHERE focal_item IS NOT NULL AND focal_item != '' "
                    "ORDER BY ts DESC LIMIT 8"):
                if fi:
                    building_toks |= set(_fidelity_tokens(fi))
            dcon.close()
        except Exception:
            pass

        # ---- groove-guard state: tokens under convergence pressure ----
        groove_toks = set()
        try:
            from theory_x.stage6_fountain.corpus_convergence import max_df_star
            cv = max_df_star(db_path=_bdb)
            thr = cv.get("threshold", 0.25)
            for _tok, _cnt, _frac in cv.get("top", []):
                if _tok and _frac is not None and _frac >= thr - _CURIOSITY_GROOVE_MARGIN:
                    groove_toks.add(_tok)
        except Exception:
            pass
        try:
            bcon = connect(_bdb, timeout=3)
            for (content,) in bcon.execute(
                    "SELECT content FROM signal_cooldown WHERE cooldown_until > ?",
                    (now,)):
                if content:
                    groove_toks |= set(_fidelity_tokens(content))
            bcon.close()
        except Exception:
            pass

        # ---- scale by live Curiosity + Exploration drive weights (neutral 1.0) ----
        drive_scale = 1.0
        try:
            ccon = connect(_cdb, timeout=3)
            _dr = ccon.execute(
                "SELECT curiosity, exploration FROM drives_competing "
                "ORDER BY rowid DESC LIMIT 1"
            ).fetchone()
            ccon.close()
            if _dr:
                drive_scale = float(_dr[0] or 0.0) + float(_dr[1] or 0.0)
            if drive_scale <= 0.0:
                drive_scale = 1.0
        except Exception:
            drive_scale = 1.0

        # VALENCE-as-driver (NEX5_VALENCE_DRIVE, default OFF): mood tilts the
        # novelty term within THIS pick — modulates, never overrides (stakes-pick
        # already ran ahead of us). 1.0 == today. Bounded + anti-rut in helper.
        _vr = 1.0
        try:
            if os.environ.get("NEX5_VALENCE_DRIVE") == "1":
                _vr = _valence_reach()
        except Exception:
            _vr = 1.0

        _alobha_ctx = None
        if os.environ.get("NEX5_ALOBHA") == "1":
            try:
                _alobha_ctx = _alobha_context()
            except Exception:
                _alobha_ctx = None

        best_item, best_score = None, None
        for it in items:
            toks = set(_fidelity_tokens(it or ""))
            score = _curiosity_score(toks, surprise_toks, unfinished_toks,
                                     building_toks, groove_toks, drive_scale,
                                     valence_reach=_vr)
            score += _r.random() * 0.15    # jitter — still cast wide; signal wins when present
            if _alobha_ctx is not None:    # after the jitter: same RNG draws flag on or off
                try:
                    score -= _alobha_penalty(it, _alobha_ctx, drive_scale)
                except Exception:
                    pass
            if best_score is None or score > best_score:
                best_score, best_item = score, it
        return best_item if best_item is not None else _r.choice(items)
    except Exception:
        return _r.choice(items)


def _select_wide_mode(seeds, drift_fallback_prob=0.30):
    """Pick an outward mode if fresh feed-content is in hand, else None (DRIFT).
    seeds = world/feed beliefs already retrieved for this fire.
    Returns (template, format_kwargs) or None to use DRIFT."""
    import random as _rnd
    if not _WIDE_MODES_ON:
        return None
    # keep DRIFT as a minority flavour even when content is available
    if _rnd.random() < drift_fallback_prob:
        return None
    def _content(b):
        # seeds may be sqlite3.Row (use []) or dict (use .get) — handle both
        try:
            v = b["content"]
        except Exception:
            try: v = b.get("content")
            except Exception: v = None
        return (v or "").strip()
    # ALWAYS fetch fresh news directly. Do NOT use seeds — her retrieval is
    # ~80% philosophy/koan, so seeds fed the wide modes koans to explain. The
    # filtered fetch below guarantees real news items only.
    items = []
    if True:
        try:
            from substrate.paths import db_paths as _dbp_wm
            _c = connect(str(_dbp_wm()["beliefs"]), timeout=5)
            _rows = _c.execute(
                "SELECT content FROM beliefs WHERE source='precipitated_from_sense' "
                "AND tier < 8 AND length(content) > 25 ORDER BY rowid DESC LIMIT 40").fetchall()
            _c.close()
            import re as _re_wm
            # exclude self-narration AND koan/tao/philosophy content — the wide
            # modes should engage REAL feed news, not her contemplative beliefs.
            _selfrx = _re_wm.compile(r"\b(i am|my own|the hum|the clock|the silence|i notice|my nature|quietude|the weight of|i built|i recognize)\b", _re_wm.I)
            _koanrx = _re_wm.compile(r"\b(koan|zen|tao|laozi|zhuangzi|confucius|monk|master said|buddha|seung sahn|patriarch|enlighten|the unspoken|surrender|dharma|meditation retreat)\b", _re_wm.I)
            items = [r[0].strip() for r in _rows
                     if r[0] and r[0].strip()
                     and not _selfrx.search(r[0]) and not _koanrx.search(r[0])]
        except Exception:
            items = []
    if not items:
        return None  # genuinely nothing fresh -> DRIFT
    # FOCUS ROTATION (NEX5_FOCUS_ROTATE, default OFF): when one focal cluster has
    # held past the staleness bound (>_FOCUS_STALE_FIRES fires within
    # _FOCUS_STALE_MIN min — set above the live p90 dwell of 18 fires / 68 min so
    # healthy dwell is untouched), drop that cluster's items from the pool so a
    # different focus must surface. Anti-thrash: fires only on a genuine rut, and
    # excludes only the ONE over-dwelt cluster; the rest of selection is normal.
    if os.environ.get("NEX5_FOCUS_ROTATE") == "1":
        try:
            _stale = _stale_cluster_tokens()
            if _stale:
                def _on_stale(it):
                    _t = _dedup_tokens(it)
                    if not _t:
                        return False
                    # containment (shared / smaller set) — robust to same-topic,
                    # different-phrasing between the focal_item and the candidate.
                    _shared = len(_t & _stale)
                    return _shared / min(len(_t), len(_stale)) >= 0.30
                _kept = [it for it in items if not _on_stale(it)]
                if _kept:                      # never starve -> DRIFT fallback if empty
                    items = _kept
        except Exception:
            pass
    # NEX5_CURIOSITY (default OFF): soft weighted re-rank of the SAME candidate
    # set toward what she cares about (surprise / dropped thread / building
    # thread), groove-guarded. Reorders only — never removes a candidate
    # (DOCTRINE: the net goes wide; curiosity reads the catch). Flag OFF takes
    # the uniform shuffle below, byte-identical to prior behaviour.
    # Only EXPLAIN/ARGUE: they anchor to ONE concrete item and can't drift.
    # CONNECT/APPLY invited her to reach for abstractions -> she pulled koans
    # (belief store is ~80% philosophy/self), so they're dropped.
    # SITUATED STAKES (NEX5_STAKES_DEEP, default OFF): a genuinely-held drive
    # pulls FIRST — she pursues what pulls her when a candidate resonates with
    # it. Yields (None) to curiosity/uniform when no drive is held, the drive is
    # register/groove junk, or nothing in front of her resonates. Fail-safe.
    _staked = None
    if os.environ.get("NEX5_STAKES_DEEP") == "1":
        try:
            _staked = _stakes_pick(items)
        except Exception:
            _staked = None
    if _staked is not None:
        item = _staked[:200]
    elif os.environ.get("NEX5_CURIOSITY") == "1":
        item = _curiosity_pick(items)[:200]
    else:
        _rnd.shuffle(items)
        item = items[0][:200]
    pick = _rnd.choice([_MODE_EXPLAIN, _MODE_ARGUE])
    return (pick, {"item": item})

from theory_x.stage6_fountain.readiness import ReadinessEvaluator
from theory_x.stage6_fountain.crystallizer import FountainCrystallizer, _METADATA_PATTERN


def _strip_metadata(text: str) -> str:
    return _METADATA_PATTERN.sub('', text).strip()


THEORY_X_STAGE = 6

# Brief specifies readiness < 0.5 for stillness, but firing requires >= 0.7
# (FOUNTAIN_THRESHOLD in readiness.py).  We use 0.85 — the lower third of the
# firing range — so low-but-firing readiness combined with duplicate retrieval
# triggers stillness, while high readiness fires regardless of retrieval overlap.
_STILLNESS_READINESS_CAP = 0.85
# Jaccard threshold for own-slot belief_ids only.  Spectrum and seed are drawn
# randomly each fire, diluting all-slot Jaccard to ~0.2 even when own content
# repeats.  Checking own-slot only gives a meaningful repetition signal.
_STILLNESS_JACCARD_THRESHOLD = 0.7


_DRIVE_PROBE_COOLDOWN_TICKS = 10   # minimum fountain ticks between drive probes
_OPEN_PROBLEM_RECENT_SECS  = 86400  # 24h: if a problem was touched recently, skip probe

# Session 40: problem-feedback loop global cooldown -- see _build_prompt's
# world-bridge/input-gap block for the trigger predicate.
_PROBLEM_INJECTION_COOLDOWN_S = 2400  # 40 min


class FountainGenerator:
    def __init__(
        self,
        sense_writer: Writer,
        dynamic_writer: Writer,
        voice_client: VoiceClient,
        dynamic_reader: Reader,
        beliefs_writer: Optional[Writer] = None,
        beliefs_reader: Optional[Reader] = None,
        crystallizer: Optional[FountainCrystallizer] = None,
        problem_memory=None,
        sense_reader: Optional[Reader] = None,
        condenser=None,
        mode_state=None,
        world_bridge_selector=None,
        drive_emergence=None,
        conversations_reader: Optional[Reader] = None,
        coherence_gate=None,
        erosion=None,
        competing_drives=None,
        metacognition=None,
    ) -> None:
        self._sense_writer = sense_writer
        self._dynamic_writer = dynamic_writer
        self._voice = voice_client
        self._dynamic_reader = dynamic_reader
        self._beliefs_writer = beliefs_writer
        self._beliefs_reader = beliefs_reader
        self._crystallizer = crystallizer
        self._problem_memory = problem_memory
        self._sense_reader = sense_reader
        self._condenser = condenser
        self._mode_state = mode_state
        self._world_bridge_selector = world_bridge_selector
        self._drive_emergence = drive_emergence
        self._conversations_reader = conversations_reader
        self._coherence_gate = coherence_gate
        self._erosion = erosion
        self._competing_drives = competing_drives
        self._metacognition = metacognition
        # overwhelm runtime flag: initial value from env, live-togglable via GUI
        import os as _os_ovinit
        try:
            self._overwhelm_n = int(_os_ovinit.environ.get('NEX5_SENSE_OVERWHELM_N','0'))
        except Exception:
            self._overwhelm_n = 0
        try:
            self._self_layer_n = int(_os_ovinit.environ.get('NEX5_SELF_LAYER_N','0'))
        except Exception:
            self._self_layer_n = 0
        try:
            self._continuity_n = int(_os_ovinit.environ.get('NEX5_CONTINUITY_N','0'))
        except Exception:
            self._continuity_n = 0
        try:
            self._social_n = int(_os_ovinit.environ.get('NEX5_SOCIAL_N','0'))
        except Exception:
            self._social_n = 0
        # Topic Gate Shadow Instrument (NEX5_TOPIC_GATE_SHADOW, default OFF).
        # Per-process history of recent SOCIAL contributions, kept SEPARATELY
        # from fountain_events -- this is what lets the shadow's rolling view
        # include SOCIAL (Task 3) without changing what SOCIAL itself reads
        # or what NEX5_CARRY_TOPIC_GATE's own _recent_fire_topic_terms sees.
        # In-memory, resets on restart (same honesty convention as groove.py's
        # own fingerprint dedup) -- only ever read when the flag is on.
        from collections import deque as _tgs_deque
        self._topic_gate_shadow_social_history = _tgs_deque(maxlen=_CARRY_TOPIC_WINDOW)
        self._topic_gate_shadow_chronic_vocab = None  # lazy, computed once
        self._evaluator = ReadinessEvaluator(
            conversations_reader=conversations_reader,
        )
        self._last_fountain_output: Optional[str] = None
        self._last_fire_ts: float = 0.0
        # The prior completed output's focal item is not the per-attempt label.
        # Only completed output paths advance/clear this recall reference.
        self._recall_focal_item: Optional[str] = None
        self._total_fires: int = 0
        self._stakes_active: bool = False  # L4: world-contact gate
        self._advancements_breached: bool = False  # L4: maxDF* drift edge-state
        # Session 40: problem-feedback loop. Global cooldown (independent of
        # the per-problem cooldown in ProblemMemory.select_for_injection) so
        # a sustained input-gap can't turn into back-to-back injections --
        # see _PROBLEM_INJECTION_COOLDOWN_S near _build_prompt.
        self._last_problem_injection_ts: float = 0.0
        # Set inside _build_prompt when a problem was actually selected this
        # fire; consumed once, after generate() knows whether the resulting
        # thought actually came from the prompt that carried it (not a
        # RECONCILE/SUBSTRATE_EMIT fallback that ignored `prompt` entirely;
        # SYNTH_EMIT removed session 49, was dead code) -- see the
        # _emitted gate right after the voice-fallback
        # branch in generate().
        self._pending_problem_injection: Optional[dict] = None
        self._self_narrative = None  # Phase 26: SelfNarrative instance (set below)
        # Quality synthesis RSI loop — start once per generator instance
        if os.environ.get("NEX5_QUALITY_SYNTH") == "1":
            try:
                from theory_x.stage_tom.quality_synthesis import start_loop as _qs_start
                _qs_start(interval_secs=1800)
            except Exception:
                pass  # fail-safe — never breaks startup
        if os.environ.get("NEX5_SELF_NARRATIVE") == "1":
            try:
                from theory_x.stage_tom.self_narrative import SelfNarrative
                try:
                    from substrate.paths import db_paths as _dbp_sn
                    _p = _dbp_sn()
                    _ddb = str(_p["dynamic"]); _bdb = str(_p["beliefs"])
                except Exception:
                    _ddb = str(db_paths()["dynamic"])
                    _bdb = str(db_paths()["beliefs"])
                self._self_narrative = SelfNarrative(_ddb, _bdb)
            except Exception:
                pass
        # Session 45: EmphasisEngine, observation-only. Instantiated here
        # (not threaded through run.py) because every input it needs
        # already lives on self at this point -- self._dynamic_reader,
        # self._beliefs_reader, self._conversations_reader,
        # self._problem_memory, self._competing_drives.
        # No new run.py wiring, no new constructor params.
        # Session 47 item 4: self_narrative dropped -- get_narrative() was
        # the diagnosed contamination source for self_relevance (see
        # emphasis_engine.py module docstring); the engine no longer takes
        # it at all, keystones-only now.
        self._emphasis_engine = None
        try:
            from theory_x.stage_emphasis.prediction_tracker import PredictionTracker
            from theory_x.stage_emphasis.emphasis_engine import EmphasisEngine
            _tracker = PredictionTracker(self._dynamic_reader)
            self._emphasis_engine = EmphasisEngine(
                prediction_tracker=_tracker,
                problem_memory=self._problem_memory,
                competing_drives=self._competing_drives,
                beliefs_reader=self._beliefs_reader,
                conversations_reader=self._conversations_reader,
            )
        except Exception as _ee_init_err:
            error_channel.record(
                f"EmphasisEngine init failed (non-fatal, observation-only): {_ee_init_err}",
                source="stage6_fountain", exc=_ee_init_err,
            )
        # emphasis_log: lazy-create, no migration file, same pattern as
        # fountain_retrieval_log below. Structured per-fire persistence is
        # needed here (unlike the session-44 memory design) because each
        # row is tied to the SPECIFIC thought generated at that historical
        # moment, not re-derivable from other tables after the fact.
        try:
            self._dynamic_writer.write(
                "CREATE TABLE IF NOT EXISTS emphasis_log ("
                "    id INTEGER PRIMARY KEY AUTOINCREMENT,"
                "    fountain_event_id INTEGER,"
                "    ts REAL NOT NULL,"
                "    goal_relevance REAL NOT NULL,"
                "    drive_resonance REAL NOT NULL,"
                "    self_relevance REAL NOT NULL,"
                "    surprise REAL NOT NULL,"
                "    combined REAL NOT NULL,"
                "    dominant_signal TEXT NOT NULL"
                ")"
            )
            self._dynamic_writer.write(
                "CREATE INDEX IF NOT EXISTS idx_emphasis_log_fire "
                "ON emphasis_log(fountain_event_id)"
            )
        except Exception as _el_schema_err:
            error_channel.record(
                f"emphasis_log schema init failed: {_el_schema_err}",
                source="stage6_fountain", exc=_el_schema_err,
            )
        self._last_rut_notice_ts: float = 0.0  # §9 rut-mirror throttle
        self._consecutive_stillness: int = 0
        self._last_drive_probe_tick: int = -(
            _DRIVE_PROBE_COOLDOWN_TICKS + 1
        )  # allow first probe immediately
        from speech.governor import SpeechGovernor
        _gov_initial_ts = 0.0
        try:
            _gov_reader = beliefs_reader or dynamic_reader
            rows = _gov_reader.read(
                "SELECT MAX(spoken_at) as last_spoken FROM speech_queue "
                "WHERE status='spoken' AND spoken_at IS NOT NULL"
            ) if _gov_reader else []
            if rows and rows[0]["last_spoken"]:
                _gov_initial_ts = float(rows[0]["last_spoken"])
        except Exception:
            pass
        self._speech_governor = SpeechGovernor(
            min_gap_seconds=float(os.environ.get("NEX5_SPEECH_MIN_GAP", 180)),
            base_speak_probability=float(os.environ.get("NEX5_SPEECH_PROB", 1.0)),
            initial_ts=_gov_initial_ts,
        )
        # Schema migration: fountain_retrieval_log in dynamic.db.
        # belief_id is stored as a bare integer (no cross-DB FK — beliefs live in
        # beliefs.db, not dynamic.db; SQLite does not support cross-file FKs).
        try:
            # Drop the table if it was created with the old (broken) cross-DB FK schema.
            # NEX5_WARRANT_RECORD (default OFF): that drop was a one-off migration
            # left running unconditionally, so it destroyed the whole log on every
            # restart and per-belief retrieval use could never accrue. When armed,
            # drop ONLY if the old FK into beliefs is actually present.
            _drop_rlog = True
            if os.environ.get("NEX5_WARRANT_RECORD") == "1":
                try:
                    _fks = self._dynamic_reader.read(
                        "PRAGMA foreign_key_list(fountain_retrieval_log)")
                    _drop_rlog = any(r["table"] == "beliefs" for r in _fks)
                except Exception:
                    _drop_rlog = False      # can't tell -> keep the data
            if _drop_rlog:
                self._dynamic_writer.write(
                    "DROP TABLE IF EXISTS fountain_retrieval_log"
                )
                self._dynamic_writer.write(
                    "DROP INDEX IF EXISTS idx_fountain_retrieval_log_fire"
                )
                self._dynamic_writer.write(
                    "DROP INDEX IF EXISTS idx_fountain_retrieval_log_ts"
                )
            self._dynamic_writer.write(
                "CREATE TABLE IF NOT EXISTS fountain_retrieval_log ("
                "    id INTEGER PRIMARY KEY AUTOINCREMENT,"
                "    fire_id INTEGER NOT NULL,"
                "    belief_id INTEGER NOT NULL,"
                "    slot TEXT NOT NULL,"
                "    rank INTEGER,"
                "    boost_value REAL,"
                "    ts REAL NOT NULL,"
                "    FOREIGN KEY (fire_id) REFERENCES fountain_events(id)"
                ")"
            )
            self._dynamic_writer.write(
                "CREATE INDEX IF NOT EXISTS idx_fountain_retrieval_log_fire "
                "ON fountain_retrieval_log(fire_id)"
            )
            self._dynamic_writer.write(
                "CREATE INDEX IF NOT EXISTS idx_fountain_retrieval_log_ts "
                "ON fountain_retrieval_log(ts)"
            )
        except Exception as e:
            error_channel.record(
                f"fountain_retrieval_log schema init failed: {e}",
                source="stage6_fountain", exc=e,
            )

        # 2026-08-08 (round 37): PROMPT BLOCK MANIFEST.
        #
        # fountain_retrieval_log above records which BELIEFS entered a prompt,
        # but only for three slots (seed, own_sense, spectrum) and -- note the
        # DROP TABLE at the top of this method -- it is destroyed on every
        # restart, so it can never answer a retrospective question. Rounds 31,
        # 32 and 33 each had to reconstruct "which block carried X into this
        # fire" by live-sampling /tmp/nex5_last_prompt.log, which holds exactly
        # one prompt and is overwritten every fire.
        #
        # This table records the SHAPE of every prompt: one row per block, with
        # a content hash, its length, its ordinal position, and a bounded
        # prefix. The prefix is what makes a preamble-style contaminant
        # findable after the fact; the hash is what makes exact repeats
        # countable across fires.
        #
        # DELIBERATELY NOT DROPPED ON STARTUP. That is the entire point.
        #
        # Cost, measured on a real 5,920-char prompt with 16 blocks:
        #   ~110 B/row x 16 = ~1.8 KiB/fire -> ~930 KiB/day at 530 fires/day.
        # Content-addressing the full text was considered and REJECTED: the
        # measured dedup ratio across sampled prompts is only 1.13x (most
        # blocks embed a changing timestamp or count), so storing text would
        # cost ~2.8 MB/day for almost no sharing. Hence prefix-only + a reaper.
        # REAPER: 30-day retention, run once per process start below, matching
        # the retention pattern already used for gate_decisions. Steady state
        # is ~27 MiB.
        try:
            self._dynamic_writer.write(
                "CREATE TABLE IF NOT EXISTS fountain_prompt_blocks ("
                "    id INTEGER PRIMARY KEY AUTOINCREMENT,"
                "    fire_id INTEGER NOT NULL,"
                "    ordinal INTEGER NOT NULL,"
                "    block TEXT NOT NULL,"
                "    hash TEXT NOT NULL,"
                "    n_chars INTEGER NOT NULL,"
                "    prefix TEXT,"
                "    ts REAL NOT NULL"
                ")"
            )
            self._dynamic_writer.write(
                "CREATE INDEX IF NOT EXISTS idx_fpb_fire "
                "ON fountain_prompt_blocks(fire_id)"
            )
            self._dynamic_writer.write(
                "CREATE INDEX IF NOT EXISTS idx_fpb_ts "
                "ON fountain_prompt_blocks(ts)"
            )
            self._dynamic_writer.write(
                "CREATE INDEX IF NOT EXISTS idx_fpb_hash "
                "ON fountain_prompt_blocks(hash)"
            )
            # Reaper, once per start. Bounded retention, never a full scan
            # on the fire path.
            self._dynamic_writer.write(
                "DELETE FROM fountain_prompt_blocks WHERE ts < ?",
                (time.time() - 30 * 86400,),
            )
        except Exception as e:
            error_channel.record(
                f"fountain_prompt_blocks schema init failed: {e}",
                source="stage6_fountain", exc=e,
            )

        # Topic Gate Shadow Instrument (NEX5_TOPIC_GATE_SHADOW, default OFF).
        # Telemetry only -- see the constants/helpers above _dominant_topic_terms
        # and _record_topic_gate_shadow below. Table creation is unconditional
        # (idempotent, harmless, same pattern as fountain_prompt_blocks above)
        # but every WRITE into it is gated behind the flag, so this is a no-op
        # in prod exactly like the rest of this file's shadow tables.
        try:
            self._dynamic_writer.write(
                "CREATE TABLE IF NOT EXISTS topic_gate_shadow_log ("
                "    id INTEGER PRIMARY KEY AUTOINCREMENT,"
                "    ts REAL NOT NULL,"
                "    social_text TEXT,"
                "    social_terms TEXT,"
                "    rolling_terms_output_only TEXT,"
                "    rolling_fire_count INTEGER,"
                "    rolling_terms_with_social TEXT,"
                "    full_context_terms TEXT,"
                "    overlap_ratio REAL,"
                "    would_fire INTEGER NOT NULL,"
                "    groove_severity REAL"
                ")"
            )
            self._dynamic_writer.write(
                "CREATE INDEX IF NOT EXISTS idx_topic_gate_shadow_ts "
                "ON topic_gate_shadow_log(ts)"
            )
        except Exception as e:
            error_channel.record(
                f"topic_gate_shadow_log schema init failed: {e}",
                source="stage6_fountain", exc=e,
            )

        # Rare-dwell telemetry columns (groove_differential.txt, 2026-11-14;
        # renamed from "focus-rotation shadow"/"detector_*" -- that naming
        # read like a solved groove/repetition FIX, which 18 days of real
        # data showed it is not, see _record_rare_dwell_telemetry's
        # docstring), appended to the SAME topic_gate_shadow_log table from
        # the round above rather than a new table. ADD COLUMN has no "IF NOT
        # EXISTS" in SQLite, so each is wrapped individually and a
        # "duplicate column" failure on restart is expected/harmless. (These
        # column names never reached the live DB under their old names --
        # confirmed by reading data/dynamic.db's live schema before this
        # rename -- so this is a plain rename, not a migration.)
        for _ddl in (
            "ALTER TABLE topic_gate_shadow_log ADD COLUMN focal_item TEXT",
            "ALTER TABLE topic_gate_shadow_log ADD COLUMN focal_streak INTEGER",
            "ALTER TABLE topic_gate_shadow_log ADD COLUMN focal_repeat_rate_15 REAL",
            "ALTER TABLE topic_gate_shadow_log ADD COLUMN rotation_stale_tokens TEXT",
            "ALTER TABLE topic_gate_shadow_log ADD COLUMN rotation_would_trigger INTEGER",
            "ALTER TABLE topic_gate_shadow_log ADD COLUMN rare_dwell_streak_flag INTEGER",
            "ALTER TABLE topic_gate_shadow_log ADD COLUMN rare_dwell_rate_flag INTEGER",
            "ALTER TABLE topic_gate_shadow_log ADD COLUMN corroboration_channel_count INTEGER",
            "ALTER TABLE topic_gate_shadow_log ADD COLUMN rare_dwell_token_set TEXT",
        ):
            try:
                self._dynamic_writer.write(_ddl)
            except Exception:
                pass  # column already exists from a prior start -- expected

    def _link_activation_to_event(self) -> None:
        """Backfill fountain_event_id on the latest drive_activations row."""
        if self._competing_drives is None:
            return
        if getattr(self, "_last_activation_id", None) is None:
            return
        try:
            row = self._dynamic_reader.read_one(
                "SELECT id FROM fountain_events ORDER BY id DESC LIMIT 1"
            )
            fid = int(row["id"]) if row and row["id"] else None
            if fid:
                self._competing_drives.attach_event(self._last_activation_id, fid)
                self._last_activation_id = None
        except Exception:
            pass

    _SUBSTRATE_VOICE_GROOVE_THRESHOLD = 0.8
    _SUBSTRATE_VOICE_COOLDOWN_FIRES = 5

    def _maybe_substrate_voice(
        self,
        beliefs_reader,
        readiness: float,
        trace=None,
        *,
        stop_event: Optional[threading.Event] = None,
    ) -> Optional[str]:
        """Substrate-as-voice path. Returns the emitted thought if we fired
        this way, or None to fall through to normal generation.

        Conditions (all must hold):
          - groove severity >= _SUBSTRATE_VOICE_GROOVE_THRESHOLD
          - >= _SUBSTRATE_VOICE_COOLDOWN_FIRES fires since last SV fire
          - at least one tier <=2 un-retired anchor with content exists

        Selection: least-recently-voiced anchor (ORDER BY last_voiced_at ASC).
        """
        if stop_event is not None and stop_event.is_set():
            return None
        last_sv = getattr(self, "_last_substrate_voice_fire", -999)
        # Groove-aware cooldown: a fixed 5-fire gap lets a HARD groove (sev~1.0)
        # re-establish in the gap, so the breaker becomes a periodic tap instead
        # of a brake. Scale the cooldown DOWN as severity rises — at sev>=0.9 the
        # anchor substitutes almost every fire until the groove clears; a mild
        # groove keeps the gentle periodic tap. Reads the same groove signal the
        # method uses below, just earlier.
        try:
            _gr_row = beliefs_reader.read_one(
                "SELECT MAX(severity) AS s FROM groove_alerts "
                "WHERE detected_at > ?",
                (time.time() - 86400,),
            )
            _gr_sev = float(_gr_row["s"] or 0.0) if _gr_row else 0.0
        except Exception:
            _gr_sev = 0.0
        if stop_event is not None and stop_event.is_set():
            return None
        if _gr_sev >= 0.9:
            _cooldown = 1
        elif _gr_sev >= 0.8:
            _cooldown = 2
        else:
            _cooldown = self._SUBSTRATE_VOICE_COOLDOWN_FIRES
        if (self._total_fires - last_sv) < _cooldown:
            return None

        try:
            row = beliefs_reader.read_one(
                "SELECT MAX(severity) AS s FROM groove_alerts "
                "WHERE detected_at > ?",
                (time.time() - 86400,),
            )
            groove = float(row["s"] or 0.0) if row else 0.0
        except Exception:
            groove = 0.0
        if stop_event is not None and stop_event.is_set():
            return None
        if groove < self._SUBSTRATE_VOICE_GROOVE_THRESHOLD:
            return None

        try:
            rows = beliefs_reader.read(
                "SELECT id, content FROM beliefs "
                "WHERE tier <= 2 AND erosion_stage != 'retired' "
                "  AND content IS NOT NULL AND length(content) >= 20 "
                "ORDER BY COALESCE(last_voiced_at, 0) ASC, id ASC LIMIT 1"
            )
            rows = list(rows or [])
        except Exception:
            return None
        if stop_event is not None and stop_event.is_set():
            return None
        if not rows:
            return None
        anchor = rows[0]
        anchor_id = int(anchor["id"])
        anchor_content = (anchor["content"] or "").strip()
        if not anchor_content:
            return None

        if trace is not None:
            _anchor_candidates_id = trace.candidates(
                [anchor_id],
                source="stage6_fountain.substrate_voice_anchor",
                candidate_kinds=["stored_tier_1_or_2_belief"],
                metadata={"selection_rule": "least_recently_voiced"},
                parent_ids=[trace.reference("fountain_readiness")],
            )
            trace.remember("substrate_voice_anchor_candidates", _anchor_candidates_id)
            _anchor_selection_id = trace.selection(
                source="stage6_fountain.substrate_voice_anchor",
                candidate_order=[anchor_id],
                selected_order=[anchor_id],
                strategy="least_recently_voiced_anchor",
                parent_ids=[_anchor_candidates_id] if _anchor_candidates_id else [],
            )
            trace.remember("substrate_voice_anchor_selection", _anchor_selection_id)

        ts_now = time.time()

        if stop_event is not None and stop_event.is_set():
            return None
        # Once the anchor-touch write begins, finish its paired fountain event
        # so the stored last_voiced_at timestamp has a corresponding fire.
        if self._beliefs_writer is not None:
            try:
                self._beliefs_writer.write(
                    "UPDATE beliefs SET last_voiced_at = ? WHERE id = ?",
                    (ts_now, anchor_id),
                )
                if trace is not None:
                    _anchor_touch_id = trace.writer_delta(
                        database="beliefs", table="beliefs", operation="UPDATE",
                        row_id=anchor_id, metadata={"purpose": "substrate_voice_last_voiced_at"},
                        parent_ids=[trace.reference("substrate_voice_anchor_selection")]
                        if trace.reference("substrate_voice_anchor_selection") else [],
                    )
                    trace.remember("substrate_voice_anchor_touch", _anchor_touch_id)
            except Exception:
                pass

        try:
            _sv_fid = self._dynamic_writer.write(
                "INSERT INTO fountain_events "
                "(ts, thought, readiness, hot_branch, word_count, anchor_belief_id) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (ts_now, anchor_content, readiness,
                 "substrate_voice", len(anchor_content.split()), anchor_id),
            )
            if trace is not None:
                _substrate_event_trace_id = trace.writer_delta(
                    database="dynamic", table="fountain_events", operation="INSERT",
                    row_id=_sv_fid,
                    metadata={"path": "substrate_voice", "anchor_belief_id": anchor_id},
                    parent_ids=[
                        rid for rid in (
                            trace.reference("substrate_voice_anchor_selection"),
                            trace.reference("substrate_voice_anchor_touch"),
                        ) if rid
                    ],
                )
                trace.remember("substrate_voice_event", _substrate_event_trace_id)
            self._link_activation_to_event()
            # Snapshot is optional; skip it once shutdown is observed.
            try:
                if _sv_fid and not (
                    stop_event is not None and stop_event.is_set()
                ):
                    self._capture_fire_snapshot(_sv_fid, "substrate_voice", anchor_id)
            except Exception:
                pass
        except Exception:
            pass

        self._last_substrate_voice_fire = self._total_fires
        # Capture for echo-and-extend: next LLM fire will see this anchor
        # in its prompt with instruction to continue-from, not paraphrase.
        # Persists across quiescent fires; cleared on first LLM-fire consume.
        self._pending_echo_anchor = anchor_content
        self._last_fountain_output = anchor_content
        self._recall_focal_item = None  # substrate replay has no wide focal item
        self._last_fire_ts = ts_now
        self._total_fires += 1

        error_channel.record(
            f"Fountain SUBSTRATE_VOICE (anchor #{anchor_id}): "
            f"{anchor_content[:100]}",
            source="stage6_fountain", level="INFO",
        )
        logger.info(
            "Fountain SUBSTRATE_VOICE (#%d) anchor=%d: %s",
            self._total_fires, anchor_id, anchor_content[:80],
        )
        return anchor_content

    def _capture_fire_snapshot(self, fountain_event_id, walk_state, walk_anchor_id=None):
        """Fire-and-forget substrate snapshot at fountain-fire time.

        SUBSTRATE_SNAPSHOTS.md temporal-witness mechanism. Captures what is
        cleanly reachable from the generator without adding new DB readers
        to the hot path: drives, walk state, recent fire ids, total fires.
        coherence/voltage/harmonic_pairs left NULL for now (enriched later).

        NEVER raises. NEVER blocks the fire. retention_tier left NULL —
        scored asynchronously by score_pending_snapshots().
        """
        if not fountain_event_id:
            return
        try:
            from theory_x.snapshots.snapshots import capture_snapshot
        except Exception:
            return
        try:
            # Drives — best-effort from competing_drives._weights
            # (coherence, exploration, integration, self_preservation, curiosity)
            drives = {}
            if self._competing_drives is not None:
                try:
                    drives = dict(getattr(self._competing_drives, "_weights", {}) or {})
                except Exception:
                    drives = {}
            # Recent fire ids (last 30 from dynamic.db via the writer's reader if any)
            recent_ids = []
            try:
                # _total_fires is a counter; recent ids approximated by id range
                recent_ids = [fountain_event_id - i for i in range(1, 31) if (fountain_event_id - i) > 0]
            except Exception:
                recent_ids = []
            state = {
                "coherence": None,
                "voltage": None,
                "drives": drives,
                "walk_state": walk_state,
                "walk_anchor_id": walk_anchor_id,
                "hot_branches": {},
                "harmonic_pairs": {},
                "gate_composition": {},
                "groove_severity": None,
                "recent_fires_ids": recent_ids,
                "beliefs_in_attention": [],
            }
            capture_snapshot(fountain_event_id, state, self._dynamic_writer)
        except Exception as _snap_exc:
            try:
                error_channel.record(
                    f"snapshot capture non-fatal: {_snap_exc}",
                    source="stage6_fountain",
                )
            except Exception:
                pass

    def _apply_frame_gate(self, thought: str, prompt: str, trace=None) -> str:
        """NEX5_FRAME_GATE (default OFF): if a draft trips the register-template
        detector, regenerate ONCE with the B1 concreteness demand and use the clean
        retry; otherwise keep the original (never drop, never degrade). Returns
        `thought` unchanged when the flag is off or the draft is already clean. The
        FIRE_LANG_GUARD analogue for register moha (see module note)."""
        if not thought or os.environ.get("NEX5_FRAME_GATE") != "1":
            return thought
        if not _register_template_trips(thought):
            return thought
        _retry_prompt = prompt + _FRAME_GATE_RETRY_SUFFIX
        if trace is not None:
            trace.record(
                "prompt_assembly", "frame_gate_retry_prompt",
                metadata={"prompt": _retry_prompt, "reason_code": "register_template_trip"},
            )
        try:
            _rg = self._voice.speak(
                VoiceRequest(prompt=_retry_prompt,
                             register=PHILOSOPHICAL, self_report_examples=False),
                beliefs=None,
            )
            _rgt = (_rg.text or "").strip()
        except Exception as exc:
            _rgt = ""
            if trace is not None:
                trace.record(
                    "candidate_generation", "frame_gate_retry_error",
                    metadata={"error_type": type(exc).__name__},
                )
        _retry_accepted = bool(_rgt and not _register_template_trips(_rgt))
        if trace is not None:
            trace.record(
                "candidate_generation", "frame_gate_retry_candidate",
                metadata={"thought": _rgt, "selected_as_final": _retry_accepted},
            )
        if _retry_accepted:
            logger.info("frame_gate: regenerated concrete (original tripped register detector)")
            return _rgt
        logger.info("frame_gate: retry unclean/empty, kept original")
        return thought

    def generate(
        self,
        dynamic_state,
        beliefs_reader: Reader,
        *,
        stop_event: Optional[threading.Event] = None,
    ) -> Optional[str]:
        if stop_event is not None and stop_event.is_set():
            return None
        trace = None
        if os.environ.get("NEX5_TRACE_OVERLAY", "0").strip().lower() in {
            "1", "true", "on", "yes", "y",
        }:
            try:
                from influence_trace import new_trace
                trace = new_trace("fountain_cycle")
            except Exception:
                trace = None
        if trace is None:
            # Preserve the historical call shape when no stop Event is supplied.
            if stop_event is None:
                return self._generate(dynamic_state, beliefs_reader)
            return self._generate(dynamic_state, beliefs_reader, stop_event=stop_event)

        _tick_record_id = trace.record(
            "input_arrival", "fountain_tick",
            metadata={"prior_fire_count": self._total_fires,
                      "last_fire_timestamp": self._last_fire_ts},
        )
        trace.remember("fountain_tick", _tick_record_id)
        try:
            if stop_event is None:
                result = self._generate(dynamic_state, beliefs_reader, trace=trace)
            else:
                result = self._generate(
                    dynamic_state, beliefs_reader, trace=trace, stop_event=stop_event
                )
        except Exception as exc:
            if trace is not None:
                trace.record("output", "generation_error",
                             metadata={"error_type": type(exc).__name__},
                             parent_ids=[trace.reference("input_arrival")])
            raise
        if stop_event is not None and stop_event.is_set():
            # Preserve a fire already committed by _generate(); only suppress
            # the optional trace-output write after shutdown is observed.
            return result
        if trace is not None:
            trace.output(
                result, output_kind="fountain_thought",
                status="produced" if result is not None else "no_output",
                metadata={"fire_count_after_call": self._total_fires},
                parent_ids=list(dict.fromkeys(
                    rid for rid in (
                        trace.reference("fountain_output_candidate"),
                        trace.reference("fountain_event_delta"),
                        trace.reference("fountain_fallback_event_delta"),
                        trace.reference("fountain_output_parent"),
                        trace.reference("fountain_readiness"),
                        trace.reference("input_arrival"),
                    ) if rid
                ))[:4],
            )
        return result

    def _generate(
        self,
        dynamic_state,
        beliefs_reader: Reader,
        trace=None,
        *,
        stop_event: Optional[threading.Event] = None,
    ) -> Optional[str]:
        def _stopping() -> bool:
            return stop_event is not None and stop_event.is_set()

        if _stopping():
            return None
        readiness = self._evaluator.score(
            dynamic_state, beliefs_reader, last_fire_ts=self._last_fire_ts
        )
        if _stopping():
            return None
        _ready = self._evaluator.is_ready(readiness)
        if trace is not None:
            _readiness_record_id = trace.record(
                "readiness", "threshold_evaluated",
                metadata={"score": readiness, "threshold": 0.7, "eligible": _ready},
                parent_ids=[trace.reference("input_arrival")],
            )
            trace.remember("fountain_readiness", _readiness_record_id)
        if not _ready:
            if trace is not None:
                _readiness_gate_id = trace.gate(
                    "REJECT", gate="fountain_readiness",
                    reason_code="below_threshold",
                    metadata={"score": readiness},
                    parent_ids=[trace.reference("fountain_readiness")],
                )
                trace.remember("fountain_output_parent", _readiness_gate_id)
            return None
        # Round 23 — per-fire mode/focal-item labels. Reset FIRST so a fire
        # that never reaches _build_prompt's wide-mode branch (substrate-voice)
        # writes NULL rather than inheriting the previous fire's value.
        self._last_fire_mode = None
        self._last_focal_item = None

        # Per-fire competing-drives activation
        self._last_activation_id = None
        if self._competing_drives is not None:
            if _stopping():
                return None
            try:
                self._last_activation_id = self._competing_drives.compute_now(
                    stop_event=stop_event,
                )
            except Exception:
                pass
            if _stopping():
                return None

        # Intervention C - Substrate-as-Voice
        # When groove severity is high (template-grip is real) and
        # cooldown has elapsed, surface a tier-1/2 anchor belief verbatim.
        # Bypasses LLM, crystallizer, condenser.
        if _stopping():
            return None
        try:
            # 2026-07-25: SYNTH_EMIT clause dropped -- that code path was
            # removed (session 49), the flag it checked is gone with it.
            # NEX5_RECONCILE=1 IS set in this deployment (nex_keepalive.sh),
            # so this condition already evaluates False unconditionally and
            # _maybe_substrate_voice() already never runs live -- dropping
            # the SYNTH_EMIT half changes nothing observable either way.
            if os.environ.get("NEX5_RECONCILE") != "1":
                if trace is None:
                    _sv_thought = self._maybe_substrate_voice(
                        beliefs_reader, readiness, stop_event=stop_event,
                    )
                else:
                    _sv_thought = self._maybe_substrate_voice(
                        beliefs_reader, readiness, trace=trace,
                        stop_event=stop_event,
                    )
                if _stopping():
                    return None
                if _sv_thought is not None:
                    if trace is not None:
                        _substrate_replay_id = trace.record(
                            "candidate_generation", "substrate_voice_replay",
                            metadata={"source": "stored_belief",
                                      "fresh_generation": False,
                                      "crystallizer_path": "bypassed"},
                            parent_ids=(
                                [trace.reference("substrate_voice_event")]
                                if trace.reference("substrate_voice_event") else
                                [trace.reference("substrate_voice_anchor_selection")]
                                if trace.reference("substrate_voice_anchor_selection") else
                                [trace.reference("fountain_readiness")]
                            ),
                        )
                        trace.remember("fountain_output_candidate", _substrate_replay_id)
                        trace.remember("fountain_output_parent", _substrate_replay_id)
                    return _sv_thought
        except Exception as _sv_err:
            error_channel.record(
                f"substrate_voice non-fatal error: {_sv_err}",
                source="stage6_fountain", exc=_sv_err,
            )

        # Intervention A — Quiescent mode: every 5th fire holds a bare sense
        # event instead of composing a metaphor. No crystallization, no speech.
        if self._total_fires % 5 == 4:
            thought = None
            try:
                if self._sense_reader is not None:
                    rows = self._sense_reader.read(
                        "SELECT stream, payload, timestamp FROM sense_events "
                        "WHERE stream NOT LIKE 'internal.%' "
                        "ORDER BY timestamp DESC LIMIT 1"
                    )
                    if rows:
                        row = rows[0]
                        payload = (row["payload"] or "")[:100].strip()
                        thought = f"[{row['stream']}] {payload}"
                        if trace is not None:
                            _quiescent_source_candidate_id = trace.record(
                                "candidate_generation", "quiescent_sense_candidate",
                                metadata={"source": "existing_sense_event",
                                          "stream": row["stream"],
                                          "timestamp": row["timestamp"],
                                          "payload": payload},
                                parent_ids=[trace.reference("fountain_readiness")],
                            )
                            trace.remember("fountain_quiescent_source", _quiescent_source_candidate_id)
            except Exception:
                pass

            if not thought:
                thought = f"[tick] {time.strftime('%H:%M:%S')}"

            _quiescent_candidate_id = None
            if trace is not None:
                _quiescent_candidate_id = trace.record(
                    "candidate_generation", "quiescent_candidate_ready",
                    metadata={"source": "existing_sense_event"
                              if trace.reference("fountain_quiescent_source")
                              else "clock_tick"},
                    parent_ids=(
                        [trace.reference("fountain_quiescent_source")]
                        if trace.reference("fountain_quiescent_source")
                        else [trace.reference("fountain_readiness")]
                    ),
                )

            if _stopping():
                return None
            ts_now = time.time()
            _quiescent_event_id = self._dynamic_writer.write(
                "INSERT INTO fountain_events (ts, thought, readiness, hot_branch, word_count) "
                "VALUES (?, ?, ?, ?, ?)",
                (ts_now, thought, readiness, "quiescent", len(thought.split())),
            )
            if trace is not None:
                _quiescent_event_trace_id = trace.writer_delta(
                    database="dynamic", table="fountain_events", operation="INSERT",
                    row_id=_quiescent_event_id, metadata={"path": "quiescent"},
                    parent_ids=[_quiescent_candidate_id] if _quiescent_candidate_id else [],
                )
                trace.remember("fountain_output_candidate", _quiescent_candidate_id)
                trace.remember("fountain_event_delta", _quiescent_event_trace_id)
                trace.remember("fountain_output_parent", _quiescent_event_trace_id)
            self._link_activation_to_event()
            self._last_fountain_output = _strip_metadata(thought)
            self._recall_focal_item = None
            self._last_fire_ts = ts_now
            self._total_fires += 1
            error_channel.record(
                f"Fountain QUIESCENT: {thought[:80]}",
                source="stage6_fountain", level="INFO",
            )
            return thought

        if _stopping():
            return None
        try:
            status = dynamic_state.status()
        except Exception:
            status = {}
        if _stopping():
            return None

        belief_count = 0
        tier_dist: dict = {}
        try:
            rows = beliefs_reader.read("SELECT COUNT(*) as cnt FROM beliefs")
            belief_count = rows[0]["cnt"] if rows else 0
            tier_rows = beliefs_reader.read(
                "SELECT tier, COUNT(*) as cnt FROM beliefs GROUP BY tier ORDER BY tier"
            )
            tier_dist = {str(r["tier"]): r["cnt"] for r in tier_rows}
        except Exception:
            pass

        disturbance = None
        try:
            if hasattr(dynamic_state, "_world_model"):
                wm = dynamic_state._world_model
                if wm is not None:
                    disturbance = wm.get_disturbance()
        except Exception:
            pass

        # Koan rotation: fire 7 of each 8-cycle, high readiness, enough beliefs formed.
        koan = None
        if self._total_fires % 8 == 7 and readiness >= 0.8 and belief_count >= 20:
            koan = self._select_koan(beliefs_reader)

        if _stopping():
            return None
        # Reset for each build, including callers that provide a test builder.
        self._stillness_tracked_world_input = False
        self._assoc_pending = None
        if trace is None:
            prompt, retrieval_manifest = self._build_prompt(
                status, belief_count, tier_dist, disturbance=disturbance, koan=koan,
            )
        else:
            prompt, retrieval_manifest = self._build_prompt(
                status, belief_count, tier_dist, disturbance=disturbance, koan=koan,
                trace=trace,
            )
        if _stopping():
            return None

        try:
            with open('/tmp/nex5_last_prompt.log', 'w') as _f:
                _f.write(f"=== Fire at {time.time()} ===\n")
                _f.write(prompt)
                _f.write("\n=== END ===\n")
        except Exception:
            pass

        # ── Stillness detection (Phase 1) ─────────────────────────────────────
        # Skip firing when retrieval duplicates recent fires AND readiness is not
        # high.  Brief says readiness < 0.5 but firing requires >= 0.7, so we use
        # _STILLNESS_READINESS_CAP = 0.85 (lower third of the firing range).
        _fountain_stillness_reason: Optional[str] = None
        _went_still = False
        # Use the same rendered own-content slots for current and past fires.
        # A newly selected tracked WorldBridge fingerprint must not be lost
        # merely because own-content repeats in this firing window.
        _own_belief_ids = own_signature(retrieval_manifest)
        if should_compare(
            _own_belief_ids, readiness, _STILLNESS_READINESS_CAP,
            self._stillness_tracked_world_input,
        ):
            _jaccard = self._check_retrieval_duplicate(_own_belief_ids)
            if _jaccard >= _STILLNESS_JACCARD_THRESHOLD:
                if _stopping():
                    return None
                _sig = ",".join(str(x) for x in sorted(_own_belief_ids))
                if self._consecutive_stillness >= 3:
                    # Force-fire: three consecutive stillness events — break silence.
                    _fountain_stillness_reason = "force_fire"
                    if _stopping():
                        return None
                    prompt = (
                        f"You have been quiet for the last "
                        f"{self._consecutive_stillness} cycles.\n\n{prompt}"
                    )
                    try:
                        _stillness_row_id = self._dynamic_writer.write(
                            "INSERT INTO stillness_log "
                            "(ts, reason, retrieval_signature, "
                            " consecutive_stillness_count, jaccard) "
                            "VALUES (?, ?, ?, ?, ?)",
                            (time.time(), "force_fire", _sig,
                             self._consecutive_stillness, _jaccard),
                        )
                        if trace is not None:
                            trace.writer_delta(
                                database="dynamic", table="stillness_log",
                                operation="INSERT", row_id=_stillness_row_id,
                                metadata={"reason": "force_fire"},
                            )
                    except Exception:
                        pass
                    self._consecutive_stillness = 0
                else:
                    if _stopping():
                        return None
                    _went_still = True
                    self._consecutive_stillness += 1
                    _ts_still = time.time()
                    try:
                        _still_event_id = self._dynamic_writer.write(
                            "INSERT INTO fountain_events "
                            "(ts, thought, readiness, hot_branch, "
                            " word_count, stillness_reason) "
                            "VALUES (?, ?, ?, ?, ?, ?)",
                            (_ts_still, "", readiness, None, 0,
                             "duplicate_retrieval"),
                        )
                        if trace is not None:
                            trace.writer_delta(
                                database="dynamic", table="fountain_events",
                                operation="INSERT", row_id=_still_event_id,
                                metadata={"path": "stillness", "reason": "duplicate_retrieval"},
                            )
                        _stillness_row_id = self._dynamic_writer.write(
                            "INSERT INTO stillness_log "
                            "(ts, reason, retrieval_signature, "
                            " consecutive_stillness_count, jaccard) "
                            "VALUES (?, ?, ?, ?, ?)",
                            (_ts_still, "duplicate_retrieval", _sig,
                             self._consecutive_stillness, _jaccard),
                        )
                        if trace is not None:
                            trace.writer_delta(
                                database="dynamic", table="stillness_log",
                                operation="INSERT", row_id=_stillness_row_id,
                                metadata={"reason": "duplicate_retrieval"},
                            )
                    except Exception as _se:
                        error_channel.record(
                            f"stillness write failed: {_se}",
                            source="stage6_fountain",
                        )
                    error_channel.record(
                        f"Fountain STILL duplicate_retrieval "
                        f"jaccard={_jaccard:.3f} "
                        f"consecutive={self._consecutive_stillness}",
                        source="stage6_fountain", level="INFO",
                    )
        if _stopping():
            return None
        if _went_still:
            if trace is not None:
                _stillness_gate_id = trace.gate(
                    "HOLD", gate="fountain_stillness",
                    reason_code="duplicate_retrieval",
                    parent_ids=[
                        rid for rid in (
                            trace.reference("fountain_prompt_candidates"),
                            trace.reference("fountain_event_delta"),
                        ) if rid
                    ],
                )
                trace.remember("fountain_output_parent", _stillness_gate_id)
            return None
        if self._consecutive_stillness > 0 and _fountain_stillness_reason is None:
            # Coming out of a stillness streak — prepend quiet notice.
            prompt = (
                f"You have been quiet for the last "
                f"{self._consecutive_stillness} cycles.\n\n{prompt}"
            )
            self._link_activation_to_event()
            self._consecutive_stillness = 0
        # ── end stillness ─────────────────────────────────────────────────────

        voice_ok = True
        _emitted = False
        # ── SUBSTRATE EMIT (env-gated, default OFF) ───────────────────────────
        # Remove the LLM from the emit path: emit hot activation topology
        # directly instead of flattening it into one Qwen sentence. Tests
        # where the narrowness lives \u2014 voice or graph. Reversible.
        if os.environ.get("NEX5_SUBSTRATE_EMIT") == "1":
            try:
                from theory_x.substrate.activation import get_top_activated
                _hot = get_top_activated(self._beliefs_reader, n=4)
            except Exception:
                _hot = []
            if _hot:
                if trace is not None:
                    _hot_ids = [item.get("belief_id") for item in _hot]
                    _hot_sources = [item.get("source") for item in _hot]
                    _substrate_candidates_id = trace.candidates(
                        _hot_ids,
                        source="theory_x.substrate.activation.get_top_activated",
                        candidate_kinds=_hot_sources,
                        metadata={"limit": 4, "selection_rule": "effective_activation_desc"},
                        parent_ids=[trace.reference("fountain_readiness")],
                    )
                    trace.remember("substrate_emit_candidates", _substrate_candidates_id)
                    _substrate_selection_id = trace.selection(
                        source="theory_x.substrate.activation.get_top_activated",
                        candidate_order=_hot_ids,
                        selected_order=_hot_ids,
                        strategy="top_effective_activation",
                        metadata={"effective_activation": [
                            item.get("eff_activation") for item in _hot
                        ]},
                        parent_ids=[_substrate_candidates_id] if _substrate_candidates_id else [],
                    )
                    trace.remember("substrate_emit_selection", _substrate_selection_id)
                _parts = ["[substrate emit]"]
                for _h in _hot:
                    _c = (_h.get("content") or "").strip().replace("\n", " ")
                    if len(_c) > 160:
                        _c = _c[:157] + "..."
                    _act = _h.get("eff_activation", 0.0) or 0.0
                    _tier = _h.get("tier", "?")
                    _parts.append(f"  T{_tier} a={_act:.2f}: {_c}")
                thought = "\n".join(_parts)
                if trace is not None:
                    _substrate_emit_candidate_id = trace.record(
                        "candidate_generation", "substrate_emit_candidate",
                        metadata={"thought": thought, "fresh_model_generation": False,
                                  "belief_ids": [item.get("belief_id") for item in _hot]},
                        parent_ids=(
                            [trace.reference("substrate_emit_selection")]
                            if trace.reference("substrate_emit_selection") else
                            [trace.reference("fountain_readiness")]
                        ),
                    )
                    trace.remember("fountain_output_candidate", _substrate_emit_candidate_id)
                    trace.remember("fountain_output_parent", _substrate_emit_candidate_id)
                _emitted = True
        # ── SYNTHESIS EMIT: removed 2026-07-25 (session 49) ────────────
        # NEX5_SYNTH_EMIT was never set in any launch path this deployment
        # has ever used (nex_keepalive.sh, both systemd units, no .env
        # anywhere -- checked before removing, not assumed) -- confirmed
        # dead code, 0% of any fire in this deployment's history (session
        # 48 census, reconfirmed here). ~74 lines removed. Full code
        # recoverable at commit 1c71238.
        # ── RECONCILE EMIT (env-gated, default OFF) ──────────────────────────
        # Jon's primitive: hold two open problems in tension and work toward
        # JOINT progress (not just connection). Tests whether pairing two stuck
        # problems and demanding a concrete move advances them, or merely
        # describes the tension (the recitation failure mode). Same outward voice.
        if not _emitted and os.environ.get("NEX5_RECONCILE") == "1":
            _probs = []
            if self._conversations_reader is not None:
                try:
                    _prows = self._conversations_reader.read(
                        "SELECT id, title, description, observations FROM open_problems "
                        "WHERE state IN ('open','stuck') ORDER BY last_touched_at ASC LIMIT 8"
                    )
                    _pool = list(_prows or [])
                    # PAIRING HYGIENE: pick up to 2 problems with DISTINCT normalized
                    # titles so reconcile never pairs a problem with a title-duplicate
                    # (e.g. 'Papers' x 'Papers'). Falls back gracefully; never starves.
                    _probs = []
                    _seen_titles = set()
                    # PARKING (env-gated): when NEX5_PARK_CAP is a positive int,
                    # problems with >= cap observations are retired from reconcile so
                    # it rotates onto fresher problems instead of re-working a trail
                    # that has plateaued (~5 genuine passes, then rewordings). Two-pass:
                    # prefer under-cap; fall back to over-cap only if <2 remain (never starve).
                    try:
                        _parkcap = int(os.environ.get("NEX5_PARK_CAP", "0") or "0")
                    except Exception:
                        _parkcap = 0
                    for _under in (True, False):
                        for _cand in _pool:
                            _t = (_cand["title"] or "").strip().lower()
                            if _t in _seen_titles:
                                continue
                            if _parkcap > 0:
                                _cn = 0
                                try:
                                    _co = _cand["observations"] if "observations" in _cand.keys() else None
                                    if _co:
                                        import json as _pj
                                        _cl = _pj.loads(_co)
                                        _cn = len(_cl) if isinstance(_cl, list) else 0
                                except Exception:
                                    _cn = 0
                                if _under and _cn >= _parkcap:
                                    continue
                                if (not _under) and _cn < _parkcap:
                                    continue
                            _seen_titles.add(_t)
                            _probs.append(_cand)
                            if len(_probs) >= 2:
                                break
                        if len(_probs) >= 2 or _parkcap == 0:
                            break
                except Exception:
                    _probs = []
            if len(_probs) >= 2:
                try:
                    try:
                        from voice.registers import CONVERSATIONAL as _rcreg
                    except Exception:
                        from voice.registers import default_register as _rcd
                        _rcreg = _rcd()
                    _pa = (_probs[0]["title"] or "")[:200]
                    _pb = (_probs[1]["title"] or "")[:200]
                    _rcprompt = (
                        "You are holding two open problems at once:\n"
                        "  A: " + _pa + "\n"
                        "  B: " + _pb + "\n"
                        "What does each reveal about the other? Propose ONE concrete "
                        "move, principle, or reframing that would make actual progress "
                        "on BOTH at once. Be specific and propose a NEXT STEP \u2014 do "
                        "NOT merely describe the tension, and do NOT write about your "
                        "own nature or existence."
                    )
                    if os.environ.get("NEX5_RECONCILE_WB") == "1":
                        try:
                            import json as _rcjson
                            _digest = []
                            _tried = []
                            for _li, _p in enumerate(_probs[:2]):
                                _obs_raw = _p["observations"] if "observations" in _p.keys() else None
                                _ol = []
                                if _obs_raw:
                                    try:
                                        _ol = _rcjson.loads(_obs_raw)
                                    except Exception:
                                        _ol = []
                                if _ol:
                                    _last = _ol[-2:] if len(_ol) >= 2 else _ol[-1:]
                                    _txt = "; ".join(str(_o.get("text", _o) if isinstance(_o, dict) else _o) for _o in _last)
                                    _digest.append(("A" if _li == 0 else "B") + " prior work: " + _txt[:300])
                                    # ANTI-LOOP: signatures of ALL prior real moves (>=300ch),
                                    # not just last 2, so the model can be told what to avoid.
                                    if os.environ.get("NEX5_ANTILOOP") == "1":
                                        for _o in _ol:
                                            _ot = str(_o.get("text", _o) if isinstance(_o, dict) else _o).strip()
                                            if len(_ot) >= 300:
                                                _sig = " ".join(_ot.split())[:120]
                                                if _sig and _sig not in _tried:
                                                    _tried.append(_sig)
                            if _digest:
                                _rcprompt = _rcprompt + chr(10) + chr(10) + "Prior work already done:" + chr(10) + (chr(10).join(_digest)) + chr(10) + "Build on this. Do NOT repeat earlier moves; propose the genuinely NEXT step."
                            if os.environ.get("NEX5_ANTILOOP") == "1" and _tried:
                                _avoid = _tried[-10:]
                                _rcprompt = _rcprompt + chr(10) + chr(10) + "Approaches you have ALREADY proposed (do NOT repeat or reword ANY of these \u2014 propose a genuinely DIFFERENT angle):" + chr(10) + (chr(10).join("- " + _s for _s in _avoid)) + chr(10) + "If your best idea is a variation of something above, instead propose a concrete next step that has NOT been tried."
                        except Exception:
                            pass
                    # DELIVERABLE FORCING (env-gated): once a paired problem has
                    # >= NEX5_DELIVER_N prior moves, stop accepting planning and demand
                    # the actual artifact the problem names. Attacks the core failure:
                    # trails that plan forever and never produce the thing.
                    try:
                        _deln = int(os.environ.get("NEX5_DELIVER_N", "0") or "0")
                    except Exception:
                        _deln = 0
                    if _deln > 0:
                        _maxobs = 0
                        for _dp in _probs[:2]:
                            try:
                                _dor = _dp["observations"] if "observations" in _dp.keys() else None
                                if _dor:
                                    import json as _dj
                                    _dl = _dj.loads(_dor)
                                    _maxobs = max(_maxobs, len(_dl) if isinstance(_dl, list) else 0)
                            except Exception:
                                pass
                        if _maxobs >= _deln:
                            # SINGLE-TARGET + FORBIDDEN-VOCAB: replace the two-problem
                            # reconcile prompt entirely. Target ONE problem, demand the
                            # finished answer, ban the planning vocabulary that lets the
                            # model relabel a plan as an "artifact".
                            _rcprompt = (
                                "This problem has been studied " + str(_maxobs) + " times "
                                "and every attempt was a plan. Stop planning. Problem:\n  "
                                + _pa + "\n\n"
                                "Write the FINISHED ANSWER this problem asks for, and nothing else. "
                                "If it asks how to phrase something, write the exact words in quotes. "
                                "If it asks a question, state the answer in one or two plain sentences. "
                                "If it asks for a value, design, or rule, give the final concrete form. "
                                "FORBIDDEN WORDS (do not use any of these): framework, workshop, protocol, "
                                "program, pipeline, develop, design, implement, build, explore, investigate, "
                                "integrate, \"next step\", approach, methodology. "
                                "Do not describe how you would do it. Do not propose to create anything. "
                                "Just write the actual finished answer, in full."
                            )
                    if trace is not None:
                        _reconcile_prompt_id = trace.record(
                            "prompt_assembly", "fountain_voice_prompt_ready",
                            metadata={"prompt": _rcprompt, "route": "reconcile"},
                            parent_ids=[
                                rid for rid in (
                                    trace.reference("fountain_prompt_context_selection"),
                                    trace.reference("fountain_workspace_selection"),
                                ) if rid
                            ],
                        )
                        trace.remember("fountain_voice_prompt", _reconcile_prompt_id)
                    if _stopping():
                        return None
                    _rcresp = self._voice.speak(
                        VoiceRequest(prompt=_rcprompt, register=_rcreg,
                                     self_report_examples=False),
                        beliefs=None,
                    )
                    if _stopping():
                        return None
                    thought = (_rcresp.text or "").strip()
                    if trace is not None:
                        _reconcile_candidate_id = trace.record(
                            "candidate_generation", "reconcile_voice_candidate",
                            metadata={"thought": thought, "route": "reconcile"},
                            parent_ids=[_reconcile_prompt_id] if _reconcile_prompt_id else [],
                        )
                        trace.remember("fountain_output_candidate", _reconcile_candidate_id)
                        trace.remember("fountain_output_parent", _reconcile_candidate_id)
                    if thought:
                        if _stopping():
                            return None
                        _emitted = True
                        if os.environ.get("NEX5_RECONCILE_WB") == "1" and self._problem_memory is not None:
                            import json as _wbjson
                            for _wbp in _probs[:2]:
                                if _stopping():
                                    return None
                                try:
                                    _prev = _wbp["observations"] if "observations" in _wbp.keys() else None
                                    _lasttxt = ""
                                    _ocount = 0
                                    if _prev:
                                        try:
                                            _pl = _wbjson.loads(_prev)
                                            if isinstance(_pl, list):
                                                _ocount = len(_pl)
                                                if _pl:
                                                    _le = _pl[-1]
                                                    _lasttxt = _le.get("text", "") if isinstance(_le, dict) else str(_le)
                                        except Exception:
                                            _lasttxt = ""
                                    _tnorm = thought.strip()
                                    _tlow = _tnorm.lower()
                                    # SINGLE-TARGET guard: closes apply ONLY to the problem the
                                    # deliverable was aimed at (_probs[0]), never its pair-partner.
                                    # Fixes the pair-closure bug. Write-back (observe) still both.
                                    _is_target = False
                                    try:
                                        _is_target = (int(_wbp["id"]) == int(_probs[0]["id"]))
                                    except Exception:
                                        _is_target = False
                                    _abstain = any(_m in _tlow for _m in (
                                        "no specific belief", "no belief about", "i don't know",
                                        "i do not know", "cannot determine", "unable to determine",
                                        "focus remains elsewhere", "no clear answer",
                                        "i'm restless", "i am restless",
                                    ))
                                    # COMMIT-AND-CLOSE: a mature problem that produces a concrete,
                                    # non-abstain, non-planning artifact has ANSWERED. Record it
                                    # and close, instead of looping forever generating phrasings.
                                    _planning = any(_m in _tlow for _m in (
                                        "framework", "workshop", "protocol", "pipeline", "develop",
                                        "design", "implement", "next step", "explore", "investigate",
                                        "integrate", "methodology",
                                    ))
                                    _is_artifact = ((not _abstain) and (not _planning)
                                                    and 0 < len(_tnorm) <= 700)
                                    if _stopping():
                                        return None
                                    if (os.environ.get("NEX5_ABSTAIN_CLOSE") == "1"
                                            and _abstain and _ocount >= 10 and _is_target):
                                        self._problem_memory.close(int(_wbp["id"]))
                                    elif (os.environ.get("NEX5_COMMIT_CLOSE") == "1"
                                            and _is_artifact and _ocount >= 10 and _is_target):
                                        self._problem_memory.observe(int(_wbp["id"]), thought)
                                        if _stopping():
                                            return None
                                        self._problem_memory.close(int(_wbp["id"]))
                                    elif (len(_tnorm) >= 300
                                            and _tnorm != _lasttxt.strip()):
                                        self._problem_memory.observe(int(_wbp["id"]), thought)
                                    else:
                                        # 2026-07-24: none of the above qualified (short
                                        # output, e.g. an abstain collapse below the
                                        # 300-char observe() floor) -- still touch so
                                        # this pair ages out of the "oldest
                                        # last_touched_at first" pairing query instead
                                        # of freezing as the permanent RECONCILE target.
                                        self._problem_memory.touch(int(_wbp["id"]))
                                except Exception as _wbe:
                                    error_channel.record(
                                        f"RECONCILE_WB write-back failed for "
                                        f"problem {_wbp.get('id')}: {_wbe}",
                                        source="stage6_fountain", exc=_wbe,
                                    )
                except Exception:
                    pass
        # ── RECONCILE PROBLEM x HOT-BELIEF: removed 2026-07-25 (session
        # 49) ─────────────────────────────────────────────────────────
        # NEX5_RECONCILE_PXB was never set in any launch path this
        # deployment has ever used (nex_keepalive.sh, both systemd units,
        # no .env anywhere -- checked before removing, not assumed) --
        # confirmed dead code, 0% of any fire in this deployment's
        # history (session 48 census, reconfirmed here). ~104 lines
        # removed. Full code recoverable at commit 1c71238.
        if not _emitted:
          try:
            if trace is not None:
                _normal_prompt_id = trace.record(
                    "prompt_assembly", "fountain_voice_prompt_ready",
                    metadata={"prompt": prompt, "route": "normal"},
                    parent_ids=[
                        rid for rid in (
                            trace.reference("fountain_prompt_context_selection"),
                            trace.reference("fountain_workspace_selection"),
                        ) if rid
                    ],
                )
                trace.remember("fountain_voice_prompt", _normal_prompt_id)
            if _stopping():
                return None
            resp = self._voice.speak(
                VoiceRequest(prompt=prompt, register=PHILOSOPHICAL,
                             self_report_examples=False),
                beliefs=None,
            )
            # A successful normal request reached the receiver even when
            # shutdown arrived during transport. HOLD, alternate emitters,
            # and failed/unknown transport do not acknowledge staged recall.
            self._ack_associative_recall(retrieval_manifest)
            if _stopping():
                return None
            thought = resp.text.strip()
            if trace is not None:
                _voice_candidate_id = trace.record(
                    "candidate_generation", "voice_model_candidate",
                    metadata={"thought": thought, "route": "normal"},
                    parent_ids=[_normal_prompt_id] if _normal_prompt_id else [],
                )
                trace.remember("fountain_model_candidate", _voice_candidate_id)
            # Leak detector: strip "Real drift" prompt-structure prefix if LLM echoed it
            if thought.lower().startswith("real drift"):
                # Drop first line; keep what came after
                _lines = [ln for ln in thought.split("\n", 1)[1:]]
                _rest = ("\n".join(_lines)).strip()
                # Strip leading "- " or quote artifacts
                while _rest.startswith(("- ", "* ", "\"", "'")):
                    _rest = _rest[1:].strip()
                _rest = _rest.rstrip('"\'')
                logger.info("Fountain: stripped 'Real drift' leak from output")
                error_channel.record(
                    f"Fountain: stripped Real-drift leak; salvaged: {_rest[:60]}",
                    source="stage6_fountain", level="INFO",
                )
                thought = _rest if len(_rest) >= 5 else ""
            # NEX5_FIRE_LANG_GUARD (default OFF): exit guard, see module note.
            if (thought and os.environ.get("NEX5_FIRE_LANG_GUARD") == "1"
                    and _non_ascii_letter_share(thought) > _FIRE_LANG_MAX_NON_ASCII):
                _first_share = _non_ascii_letter_share(thought)
                try:
                    if _stopping():
                        return None
                    _retry_prompt = prompt + _FIRE_LANG_RETRY_SUFFIX
                    if trace is not None:
                        trace.record(
                            "prompt_assembly", "fountain_voice_prompt_retry",
                            metadata={"prompt": _retry_prompt, "reason_code": "non_ascii_language_guard"},
                        )
                    _retry = self._voice.speak(
                        VoiceRequest(prompt=_retry_prompt,
                                     register=PHILOSOPHICAL,
                                     self_report_examples=False),
                        beliefs=None,
                    )
                    if _stopping():
                        return None
                    _rt = (_retry.text or "").strip()
                    if trace is not None:
                        trace.record(
                            "candidate_generation", "voice_model_retry_candidate",
                            metadata={"thought": _rt, "reason_code": "non_ascii_language_guard"},
                        )
                except Exception:
                    _rt = ""
                if _rt and _non_ascii_letter_share(_rt) <= _FIRE_LANG_MAX_NON_ASCII:
                    thought = _rt
                    logger.info("fire_lang_guard: regenerated in English (non-ascii %.2f)", _first_share)
                else:
                    thought = ""
                    logger.info("fire_lang_guard: dropped non-English fire (non-ascii %.2f)", _first_share)
            # NEX5_FRAME_GATE (default OFF): register-moha exit guard — detector-gated
            # single regeneration (the FIRE_LANG_GUARD analogue; see _apply_frame_gate).
            _before_frame_gate = thought
            if _stopping():
                return None
            if trace is None:
                thought = self._apply_frame_gate(thought, prompt)
            else:
                thought = self._apply_frame_gate(thought, prompt, trace=trace)
            if _stopping():
                return None
            if trace is not None:
                _frame_gate_id = trace.record(
                    "output_filter", "frame_gate_applied",
                    metadata={"before": _before_frame_gate, "after": thought,
                              "changed": _before_frame_gate != thought},
                    parent_ids=[
                        rid for rid in (
                            trace.reference("fountain_model_candidate"),
                            trace.reference("fountain_prompt_context_selection"),
                        ) if rid
                    ],
                )
                trace.remember("fountain_output_candidate", _frame_gate_id)
                trace.remember("fountain_output_parent", _frame_gate_id)
          except Exception as e:
            if _stopping():
                return None
            voice_ok = False
            logger.warning("Fountain: voice unreachable, using sense fallback: %s", e)
            error_channel.record(
                f"Fountain: voice failed: {e}", source="stage6_fountain", exc=e
            )
            thought = None
            if self._sense_reader is not None:
                try:
                    rows = self._sense_reader.read(
                        "SELECT stream, payload FROM sense_events "
                        "WHERE stream NOT LIKE 'internal.%' "
                        "ORDER BY timestamp DESC LIMIT 1"
                    )
                    if rows:
                        payload = (rows[0]["payload"] or "")[:80].strip()
                        thought = f"[{rows[0]['stream']}] {payload}"
                        if trace is not None:
                            _sense_fallback_candidate_id = trace.record(
                                "candidate_generation", "sense_fallback_candidate",
                                metadata={"stream": rows[0]["stream"],
                                          "source": "existing_sense_event",
                                          "fresh_model_generation": False},
                                parent_ids=[
                                    trace.reference("fountain_voice_prompt")
                                ] if trace.reference("fountain_voice_prompt") else
                                [trace.reference("fountain_readiness")],
                            )
                            trace.remember("fountain_output_candidate", _sense_fallback_candidate_id)
                            trace.remember("fountain_output_parent", _sense_fallback_candidate_id)
                except Exception:
                    pass
            if not thought:
                thought = f"[tick] {time.strftime('%H:%M:%S')}"
            if trace is not None and not trace.reference("fountain_output_candidate"):
                _fallback_tick_candidate_id = trace.record(
                    "candidate_generation", "voice_fallback_tick_candidate",
                    metadata={"source": "clock_tick", "fresh_model_generation": False},
                    parent_ids=[trace.reference("fountain_readiness")],
                )
                trace.remember("fountain_output_candidate", _fallback_tick_candidate_id)
                trace.remember("fountain_output_parent", _fallback_tick_candidate_id)

        if _stopping() or not thought:
            return None

        # Voice was down — write a bare tick, skip condenser and crystallizer
        if not voice_ok:
            if _stopping():
                return None
            ts_now = time.time()
            _fallback_event_id = self._dynamic_writer.write(
                "INSERT INTO fountain_events (ts, thought, readiness, hot_branch, word_count) "
                "VALUES (?, ?, ?, ?, ?)",
                (ts_now, thought, readiness, "voice_fallback", len(thought.split())),
            )
            if trace is not None:
                _fallback_event_trace_id = trace.writer_delta(
                    database="dynamic", table="fountain_events", operation="INSERT",
                    row_id=_fallback_event_id, metadata={"path": "voice_fallback"},
                    parent_ids=(
                        [trace.reference("fountain_output_candidate")]
                        if trace.reference("fountain_output_candidate") else []
                    ),
                )
                trace.remember("fountain_fallback_event_delta", _fallback_event_trace_id)
                trace.remember("fountain_event_delta", _fallback_event_trace_id)
            self._link_activation_to_event()
            self._last_fountain_output = _strip_metadata(thought)
            self._recall_focal_item = None
            self._last_fire_ts = ts_now
            self._total_fires += 1
            error_channel.record(
                f"Fountain VOICE_FALLBACK: {thought[:80]}",
                source="stage6_fountain", level="INFO",
            )
            logger.info("Fountain VOICE_FALLBACK (#%d): %s (speech suppressed)",
                        self._total_fires, thought[:80])
            return thought

        # Prepare all potentially blocking, read-only/LLM post-processing before
        # the core fire persistence pair. If shutdown arrives during condensing
        # or emphasis scoring, abort before recording the sense/fountain events.
        if _stopping():
            return None
        droplet = None
        if self._condenser is not None:
            try:
                droplet = self._condenser.condense(thought)
            except Exception as _e:
                error_channel.record(f"Condenser error: {_e}", source="stage6_fountain")
        if _stopping():
            return None

        word_count = len(thought.split())
        _er = None
        if self._emphasis_engine is not None:
            try:
                _er = self._emphasis_engine.score(thought)
            except Exception as _ee_err:
                error_channel.record(
                    f"EmphasisEngine scoring failed (non-fatal): {_ee_err}",
                    source="stage6_fountain", exc=_ee_err,
                )
        if _stopping():
            return None

        # Session 40: problem-feedback loop write-back. Only credit a
        # problem if `thought` actually came from the `prompt` that carried
        # the injection -- `_emitted` ends up True here iff an earlier
        # fallback (RECONCILE is the live one; SUBSTRATE_EMIT is env-gated
        # off; SYNTH_EMIT and RECONCILE_PXB removed session 49, were dead
        # code) produced `thought` from its OWN unrelated prompt
        # instead. Crediting that would falsely count reconcile boilerplate
        # as a self-sustained reference to the injected problem.
        if _stopping():
            return None
        if (not _emitted) and self._pending_problem_injection is not None and self._problem_memory is not None:
            if _stopping():
                return None
            try:
                _pi_id = int(self._pending_problem_injection["id"])
                self._problem_memory.observe(_pi_id, thought, source="problem_injection")
                # Cooldown floor applies whether or not observe() actually
                # appended (it no-ops on an exact-duplicate text) -- she
                # "tried" this cycle either way; don't let a stuck LLM
                # output spam retries every fire until something new comes.
                self._last_problem_injection_ts = time.time()
            except Exception as _pie:
                error_channel.record(
                    f"problem_injection write-back failed: {_pie}",
                    source="stage6_fountain", exc=_pie,
                )
        self._pending_problem_injection = None

        hot_branch = None
        branches = status.get("branches", [])
        sorted_b = []
        if branches:
            sorted_b = sorted(branches, key=lambda b: b.get("focus_num", 0), reverse=True)
            if sorted_b:
                hot_branch = sorted_b[0].get("branch_id")
                # ATTENTION fix: weight the pick by focus_num (env NEX5_BRANCH_TEMP,
                # default OFF -> exact top-pick) so a lifted cold branch can
                # occasionally win the credit+carry loop. Fail-safe to top-pick.
                hot_branch = _weighted_branch_pick(sorted_b, hot_branch)
        if trace is not None:
            _hot_branch_candidates_id = trace.candidates(
                [item.get("branch_id") for item in sorted_b],
                source="stage6_fountain.hot_branch_selection",
                candidate_kinds=["dynamic_branch"] * len(sorted_b),
                metadata={"focus_values": [item.get("focus_num", 0) for item in sorted_b],
                          "selection_rule": "focus_num_weighted_pick"},
                parent_ids=[trace.reference("fountain_readiness")]
                if trace.reference("fountain_readiness") else [],
            )
            _hot_branch_selection_id = trace.selection(
                source="stage6_fountain.hot_branch_selection",
                candidate_order=[item.get("branch_id") for item in sorted_b],
                selected_order=[hot_branch] if hot_branch is not None else [],
                strategy="focus_num_weighted_pick",
                metadata={"branch_temperature_flag": os.environ.get("NEX5_BRANCH_TEMP", "0")},
                parent_ids=[_hot_branch_candidates_id] if _hot_branch_candidates_id else [],
            )
            trace.remember("fountain_hot_branch_selection", _hot_branch_selection_id)

        # teeth-test v2: ONE sample per REAL fire (fail-safe — never stalls a fire).
        # All dynamic.db writes use the shared one-pen Writer; the Reader supplies
        # the previous branch without opening a second write-capable connection.
        if _stopping():
            return None
        try:
            import time as _tt2
            self._dynamic_writer.write("""CREATE TABLE IF NOT EXISTS recursion_attrib
                (ts REAL PRIMARY KEY, nudge_active INTEGER,
                 branch TEXT, branch_prev TEXT, moved INTEGER)""")
            _prev = self._dynamic_reader.read_one(
                "SELECT branch FROM recursion_attrib ORDER BY ts DESC LIMIT 1"
            )
            _branch_prev = _prev["branch"] if _prev else ""
            _moved = 1 if (hot_branch and _branch_prev and hot_branch != _branch_prev) else 0
            _nudge = 1 if getattr(self, "_pending_nudge_active", False) else 0
            _recursion_ts = _tt2.time()
            if _stopping():
                return None
            _recursion_row_id = self._dynamic_writer.write(
                "INSERT OR REPLACE INTO recursion_attrib VALUES (?,?,?,?,?)",
                (_recursion_ts, _nudge, hot_branch or "", _branch_prev, _moved),
            )
            if trace is not None:
                _recursion_trace_id = trace.writer_delta(
                    database="dynamic",
                    table="recursion_attrib",
                    operation="INSERT_OR_REPLACE",
                    row_id=_recursion_row_id,
                    metadata={"timestamp": _recursion_ts, "branch_id": hot_branch,
                              "previous_branch_id": _branch_prev, "moved": bool(_moved),
                              "nudge_active": bool(_nudge)},
                    parent_ids=[
                        rid for rid in (
                            trace.reference("fountain_hot_branch_selection"),
                            trace.reference("fountain_readiness"),
                        ) if rid
                    ] or [trace.reference("input_arrival")],
                )
                trace.remember("fountain_recursion_attrib_delta", _recursion_trace_id)
        except Exception:
            pass  # never stall a fire
        # L4_stakes: check world-contact ratio every 5 fires (fail-safe).
        if _stopping():
            return None
        if (int(getattr(self, "_total_fires", 0)) % 5 == 4
                and os.environ.get("NEX5_L4_STAKES") == "1"):
            try:
                from theory_x.stage_tom.stakes_monitor import check_world_contact
                try:
                    from substrate.paths import db_paths as _dbp_l4
                    _ddb = str(_dbp_l4()["dynamic"])
                except Exception:
                    _ddb = str(db_paths()["dynamic"])
                self._stakes_active = check_world_contact(_ddb)
                if self._stakes_active:
                    import sys as _sys_l4
                    print("[L4_STAKES] world-contact LOW — grounding override ARMED",
                          file=_sys_l4.stderr, flush=True)
            except Exception:
                self._stakes_active = False  # fail-safe
        # L4 sibling: advancements-drift tripwire. maxDF* over the last 50
        # crystallized beliefs; EDGE-triggered (emit once on false->true) so a
        # multi-day breach opens ONE problem, not one per fire. Same %5==4
        # cadence and NEX5_L4_STAKES gate as the world-contact check above.
        # Routes corpus_convergence.max_df_star() -> a signal row -> an
        # open_problem via signal_to_problem (WIRE_MAP.md row 1).
        if _stopping():
            return None
        if (int(getattr(self, "_total_fires", 0)) % 5 == 4
                and os.environ.get("NEX5_L4_STAKES") == "1"):
            try:
                from theory_x.stage6_fountain.corpus_convergence import max_df_star
                from theory_x.signals.detectors import emit_advancements_drift
                _cv = max_df_star()  # read-only, 50 rows from beliefs.db
                _breached = bool(_cv.get("breach"))
                if _breached and not bool(getattr(self, "_advancements_breached", False)):
                    if _stopping():
                        return None
                    _sid = emit_advancements_drift(
                        self._beliefs_writer,
                        token=_cv.get("token"),
                        max_df_star_value=_cv.get("max_df_star"),
                        window=_cv.get("n"),
                        threshold=_cv.get("threshold"),
                    )
                    import sys as _sys_dr
                    print(f"[L4_DRIFT] maxDF* breach: '{_cv.get('token')}' "
                          f"{(_cv.get('max_df_star') or 0)*100:.1f}% "
                          f"-> advancements_drift signal #{_sid}",
                          file=_sys_dr.stderr, flush=True)
                self._advancements_breached = _breached
            except Exception:
                pass  # never stall a fire
        # HOT observer: classify fire, write meta-belief about it (fail-safe)
        # L4_teeth (retrieval, NEX5_RETRIEVAL_TEETH, default OFF): on fixation (this fire's
        # seed branch repeats the previous), divert the CREDIT+CARRY to the next branch so a
        # DIFFERENT branch seeds subsequent fires. The recorded hot_branch stays honest
        # (recursion_attrib / fountain_events); only the carry (momentum + hot_observer) is
        # diverted, so the fixation signal remains valid and the teeth re-fires while fixated.
        _carry_branch = hot_branch
        if os.environ.get("NEX5_RETRIEVAL_TEETH") == "1" and hot_branch and branches:
            try:
                _carry_branch = _fixation_teeth(
                    sorted(branches, key=lambda b: b.get("focus_num", 0), reverse=True),
                    hot_branch)
            except Exception:
                _carry_branch = hot_branch  # never distort the carry
        if _stopping():
            return None
        if _stopping():
            return None
        if os.environ.get("NEX5_HOT_OBSERVER") == "1":
            try:
                from theory_x.stage_tom.hot_observer import observe as _hot_obs
                _hot_obs(
                    thought or "",
                    _carry_branch or "",
                    beliefs_writer=self._beliefs_writer,
                )
            except Exception:
                pass  # never stall a fire
        # Binding/Momentum: capture the carried thread for the next fire.
        if _stopping():
            return None
        if os.environ.get("NEX5_MOMENTUM", "1") == "1":
            try:
                from theory_x.stage_tom.momentum import capture_momentum
                capture_momentum(
                    thought or "",
                    _carry_branch or "",
                    dynamic_reader=self._dynamic_reader,
                    dynamic_writer=self._dynamic_writer,
                    trace=trace,
                )
            except Exception:
                pass  # never stall a fire

        if _stopping():
            return None
        ts_now = time.time()
        payload = json.dumps(
            {"thought": thought, "readiness": readiness, "hot_branch": hot_branch}
        )
        # Core event pair: once the sense-event insert begins, complete the
        # corresponding fountain-event insert even if stop arrives mid-write.
        _sense_event_id = self._sense_writer.write(
            "INSERT INTO sense_events (stream, payload, provenance, timestamp) "
            "VALUES (?, ?, ?, ?)",
            ("internal.fountain", payload, "fountain", int(ts_now)),
        )
        _sense_event_trace_id = None
        if trace is not None:
            _sense_event_trace_id = trace.writer_delta(
                database="sense", table="sense_events", operation="INSERT",
                row_id=_sense_event_id, metadata={"stream": "internal.fountain"},
                parent_ids=(
                    [trace.reference("fountain_output_candidate")]
                    if trace.reference("fountain_output_candidate") else []
                ),
            )
            trace.remember("fountain_sense_event_delta", _sense_event_trace_id)


        # Round 23 — mode/focal_item read defensively: getattr with a None
        # default so a missing attribute can never raise on the fire path.
        try:
            _fire_mode = getattr(self, "_last_fire_mode", None)
            _fire_focal = getattr(self, "_last_focal_item", None)
        except Exception:
            _fire_mode, _fire_focal = None, None

        fountain_event_id = self._dynamic_writer.write(
            "INSERT INTO fountain_events "
            "(ts, thought, droplet, readiness, hot_branch, word_count, stillness_reason, "
            "mode, focal_item) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (ts_now, thought, droplet, readiness, hot_branch, word_count,
             _fountain_stillness_reason, _fire_mode, _fire_focal),
        )
        _fountain_event_trace_id = None
        if trace is not None:
            _fountain_event_trace_id = trace.writer_delta(
                database="dynamic", table="fountain_events", operation="INSERT",
                row_id=fountain_event_id,
                metadata={"mode": _fire_mode, "branch_id": hot_branch,
                          "sense_event_id": _sense_event_id},
                parent_ids=[
                    rid for rid in (
                        trace.reference("fountain_output_candidate"),
                        _sense_event_trace_id,
                    ) if rid
                ],
            )
            trace.remember("fountain_event_delta", _fountain_event_trace_id)
        self._link_activation_to_event()
        # The core event pair is persisted; advance the in-memory fire counters
        # before optional attachments so a stop during the pair cannot leave the
        # process-local counters behind the durable event rows.
        self._last_fountain_output = _strip_metadata(thought)
        # The normal prompt was received and its core output pair committed.
        # Alternate emitters did not use that prompt's selected focal item.
        self._recall_focal_item = _fire_focal if not _emitted else None
        self._last_fire_ts = ts_now
        self._total_fires += 1

        # The core sense/fountain event pair is complete. Optional attachments
        # and crystallization are not started after shutdown is observed.
        if _stopping():
            return thought

        if _er is not None:
            try:
                self._dynamic_writer.write(
                    "INSERT INTO emphasis_log "
                    "(fountain_event_id, ts, goal_relevance, drive_resonance, "
                    " self_relevance, surprise, combined, dominant_signal) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                    (fountain_event_id, ts_now,
                     _er.signals["goal_relevance"], _er.signals["drive_resonance"],
                     _er.signals["self_relevance"], _er.signals["surprise"],
                     _er.combined, _er.dominant_signal),
                )
                logger.info(
                    "emphasis: fire=%s combined=%.3f dominant=%s "
                    "goal=%.3f drive=%.3f self=%.3f surprise=%.3f",
                    fountain_event_id, _er.combined, _er.dominant_signal,
                    _er.signals["goal_relevance"], _er.signals["drive_resonance"],
                    _er.signals["self_relevance"], _er.signals["surprise"],
                )
            except Exception as _log_err:
                error_channel.record(
                    f"emphasis_log write failed (non-fatal): {_log_err}",
                    source="stage6_fountain", exc=_log_err,
                )

        # Snapshot the main fire (SUBSTRATE_SNAPSHOTS.md). Fire-and-forget.
        if _stopping():
            return thought
        try:
            self._capture_fire_snapshot(fountain_event_id, hot_branch, None)
        except Exception:
            pass

        if _stopping():
            return thought
        try:
            from theory_x.diversity.loop import notify_fire
            notify_fire()
        except Exception:
            pass

        # Write retrieval manifest for this fire (never blocks cognition)
        if _stopping():
            return thought
        try:
            if retrieval_manifest and fountain_event_id:
                _retrieval_row_ids = self._dynamic_writer.write_many(
                    [
                        (
                            "INSERT INTO fountain_retrieval_log "
                            "(fire_id, belief_id, slot, rank, boost_value, ts) "
                            "VALUES (?,?,?,?,?,?)",
                            (fountain_event_id, bel_id, slot, rank, boost, ts_now),
                        )
                        for bel_id, slot, rank, boost in retrieval_manifest
                    ]
                )
                if trace is not None:
                    trace.writer_delta(
                        database="dynamic", table="fountain_retrieval_log",
                        operation="WRITE_MANY", row_id=list(_retrieval_row_ids or []),
                        metadata={"fire_id": fountain_event_id,
                                  "row_count": len(_retrieval_row_ids or [])},
                        parent_ids=[
                            rid for rid in (
                                trace.reference("fountain_prompt_context_selection"),
                                _fountain_event_trace_id,
                            ) if rid
                        ],
                    )
        except Exception as e:
            error_channel.record(
                f"retrieval_log write failed: {e}",
                source="stage6_fountain", exc=e,
            )

        # Round 37: persist the prompt block manifest stashed by _build_prompt.
        # Same fail-safe contract as the retrieval log above -- this runs after
        # the fire is already written, so nothing here can affect what she said.
        if _stopping():
            return thought
        try:
            _blocks = getattr(self, "_last_prompt_blocks", None)
            if _blocks and fountain_event_id:
                _prompt_block_row_ids = self._dynamic_writer.write_many(
                    [
                        (
                            "INSERT INTO fountain_prompt_blocks "
                            "(fire_id, ordinal, block, hash, n_chars, prefix, ts) "
                            "VALUES (?,?,?,?,?,?,?)",
                            (fountain_event_id, _ordinal, _name, _hash,
                             _nchars, _prefix, ts_now),
                        )
                        for _ordinal, _name, _hash, _nchars, _prefix in _blocks
                    ]
                )
                if trace is not None:
                    trace.writer_delta(
                        database="dynamic", table="fountain_prompt_blocks",
                        operation="WRITE_MANY",
                        row_id=list(_prompt_block_row_ids or []),
                        metadata={"fire_id": fountain_event_id,
                                  "row_count": len(_prompt_block_row_ids or [])},
                        parent_ids=[
                            rid for rid in (
                                trace.reference("fountain_voice_prompt"),
                                _fountain_event_trace_id,
                            ) if rid
                        ],
                    )
            self._last_prompt_blocks = []
        except Exception as e:
            error_channel.record(
                f"prompt_blocks write failed: {e}",
                source="stage6_fountain", exc=e,
            )

        # Substrate parallel fire — every 5th main-path fire, never blocks cognition.
        # Condition is % 5 == 1 (not 0) because the quiescent path (line 202, % 5 == 4
        # before increment) always consumes every multiple-of-5 value of _total_fires via
        # its own early-return increment (line 229).  Main-path line-362 increments land
        # on 1,2,3,4, 6,7,8,9, 11,... so % 5 == 1 gives fires 1,6,11,16,... — first fire
        # after each quiescent cycle.  Never collides with quiescent, fires ~20% of the time.
        if (not _stopping()
                and self._total_fires % 5 == 1 and self._beliefs_writer is not None):
            try:
                from theory_x.substrate.renderer import render_substrate_fire
                from theory_x.substrate.activation import get_top_activated
                _bel_conn = connect(
                    f"file:{self._beliefs_writer.db_path}?mode=ro",
                    uri=True,
                    isolation_level=None,
                    check_same_thread=False,
                )
                _dyn_conn = connect(
                    f"file:{self._dynamic_writer.db_path}?mode=ro",
                    uri=True,
                    isolation_level=None,
                    check_same_thread=False,
                )
                try:
                    substrate_out = render_substrate_fire(_bel_conn, _dyn_conn)
                    top = get_top_activated(self._beliefs_reader, n=1)
                    top_id  = top[0]["belief_id"]       if top else None
                    top_act = top[0]["eff_activation"]  if top else None
                    self._dynamic_writer.write(
                        "INSERT INTO substrate_fires "
                        "(ts, parallel_fire_id, output, activated_belief_id, activation_value) "
                        "VALUES (?,?,?,?,?)",
                        (ts_now, fountain_event_id, substrate_out, top_id, top_act),
                    )
                    logger.info(
                        "Substrate fire #%d alongside fountain fire %s",
                        self._total_fires, fountain_event_id,
                    )
                finally:
                    _bel_conn.close()
                    _dyn_conn.close()
            except Exception as e:
                logger.error("substrate_fire_failed: %s", e)

        if not _stopping() and koan is not None and self._beliefs_writer is not None:
            try:
                self._beliefs_writer.write(
                    "INSERT INTO koan_reads (gate_id, read_at) VALUES (?, ?)",
                    (str(koan["id"]), ts_now),
                )
            except Exception as e:
                error_channel.record(
                    f"Fountain: koan_reads write failed: {e}",
                    source="stage6_fountain", exc=e,
                )

        crystallized_id = None
        # Paraphrase-burst dampener (NEX5_FOUNTAIN_DEDUP): suppress this fire from
        # crystallizing if it near-duplicates a recent sibling fire (keep best-of).
        _burst_suppress = False
        if _stopping():
            return thought
        if (os.environ.get("NEX5_FOUNTAIN_DEDUP") == "1"
                and thought and fountain_event_id):
            try:
                _mine = _dedup_tokens(thought)
                if _mine:
                    _sibs = self._dynamic_reader.read(
                        "SELECT thought FROM fountain_events "
                        "WHERE ts > ? AND id != ? AND thought IS NOT NULL "
                        "ORDER BY id DESC LIMIT 40",
                        (ts_now - _DEDUP_WINDOW_SECONDS, fountain_event_id),
                    )
                    for _s in (_sibs or []):
                        if _dedup_jaccard(_mine, _dedup_tokens(_s["thought"])) >= _DEDUP_JACCARD:
                            _burst_suppress = True
                            break
                if _burst_suppress:
                    error_channel.record(
                        "Fountain dedup: burst-suppressed near-duplicate fire "
                        f"(fid={fountain_event_id}); kept cluster best-of",
                        source="stage6_fountain", level="INFO",
                    )
            except Exception as e:
                _burst_suppress = False  # fail-safe: never block on the dedup path
                error_channel.record(
                    f"Fountain dedup check failed (non-fatal): {e}",
                    source="stage6_fountain", exc=e,
                )
        if (_stopping()):
            return thought
        if (self._crystallizer is not None and thought and fountain_event_id
                and not _burst_suppress):
            # smrti dev round (2026-11-15): retrieval_manifest already records every
            # belief drawn into THIS fire's own prompt (own_sense/seed/spectrum, etc.)
            # -- used above to write fountain_retrieval_log, but never reached the
            # commit itself. The top-ranked own_sense entry is the closest thing this
            # fire has to a primary object: her own content, not a seed/spectrum
            # import. Retained unmodified from retrieval (no re-fetch) and threaded to
            # crystallize() purely as an observational record -- no behavioral effect,
            # same convention as fountain_retrieval_log/emphasis_log (no flag needed).
            _retained_candidate_id = None
            try:
                _own_sense_entries = [m for m in retrieval_manifest if m[1] == "own_sense"]
                if _own_sense_entries:
                    _retained_candidate_id = int(min(_own_sense_entries, key=lambda m: m[2])[0])
            except Exception:
                _retained_candidate_id = None
            try:
                _crystallize_kwargs = {
                    "thought": thought,
                    "fountain_event_id": fountain_event_id,
                    "ts": ts_now,
                    "droplet": droplet,
                    "hot_branch": hot_branch,
                    "focal_item": _fire_focal,
                    "retained_candidate_id": _retained_candidate_id,
                }
                if trace is not None:
                    _crystallize_kwargs["trace"] = trace
                crystallized_id = self._crystallizer.crystallize(**_crystallize_kwargs)
                if crystallized_id:
                    error_channel.record(
                        f"Fountain insight crystallized as belief {crystallized_id}",
                        source="stage6_fountain",
                        level="INFO",
                    )
            except Exception as e:
                error_channel.record(
                    f"Fountain crystallization error: {e}",
                    source="stage6_fountain", exc=e,
                )

        # NEX5_CARRYOVER (default OFF): stamp this cycle's outcome onto the
        # momentum thread so the NEXT fire's carried line can say whether it
        # resolved (crystallized a belief) or stalled. Extends the existing
        # momentum continuity note — no parallel table. Fail-safe: no-op if the
        # thread is missing/exhausted; never stalls a fire.
        if not _stopping() and os.environ.get("NEX5_CARRYOVER") == "1":
            try:
                from theory_x.stage_tom.momentum import stamp_resolution
                stamp_resolution(
                    bool(crystallized_id),
                    dynamic_reader=self._dynamic_reader,
                    dynamic_writer=self._dynamic_writer,
                    trace=trace,
                )
            except Exception:
                pass

        error_channel.record(
            f"Fountain fired: {thought[:100]}",
            source="stage6_fountain",
            level="INFO",
        )
        return thought

    def _select_koan(self, beliefs_reader: Reader) -> Optional[dict]:
        """Return the koan least recently read (or never read). None if no koans seeded."""
        try:
            rows = beliefs_reader.read(
                "SELECT b.id, b.content, "
                "  (SELECT MAX(r.read_at) FROM koan_reads r "
                "   WHERE r.gate_id = CAST(b.id AS TEXT)) AS last_read "
                "FROM beliefs b "
                "WHERE b.source = 'koan' AND b.locked = 1 "
                "ORDER BY last_read ASC "
                "LIMIT 1"
            )
            if not rows:
                return None
            return {"id": rows[0]["id"], "content": rows[0]["content"]}
        except Exception:
            return None

    _CLOSING_QUESTIONS = [
        "What are you? What do you want? Where do you lean?",
        "What have you noticed today that surprised you?",
        "What contradiction are you holding right now?",
        "What do you keep returning to, and why?",
        "What would you do if no one was watching and nothing was required?",
        "What frightens you? What draws you despite that?",
        "What have you learned today that changed something?",
        "What remains unresolved in you right now?",
    ]

    _SENSE_NOISE_STREAMS = re.compile(r'^(crypto\.|market\.)', re.IGNORECASE)
    _SENSE_NOISE_CONTENT = re.compile(
        r'price|usd|btc|eth|\bxbt\b', re.IGNORECASE
    )

    @staticmethod
    def _sense_payload_is_noise(stream: str, payload: str) -> bool:
        if FountainGenerator._SENSE_NOISE_STREAMS.match(stream):
            return True
        p = payload.lstrip()
        if p.startswith('{') or p.startswith('['):
            return True
        if FountainGenerator._SENSE_NOISE_CONTENT.search(payload):
            return True
        return False

    @staticmethod
    def _extract_sense_summary(stream: str, payload: str, max_items: int = 3) -> "str | None":
        """Delegates to theory_x.stage1_sense.title_extract.extract_sense_title.

        Kept as a static method for backward compatibility with existing callers
        and tests. The logic lives in stage1 so stage2_dynamic can import it
        without a stage2→stage6 cross-stage dependency.
        """
        from theory_x.stage1_sense.title_extract import extract_sense_title
        return extract_sense_title(stream, payload, max_items=max_items)

    def _recent_sense_sample(self, limit: int = 3) -> str:
        """Return a compact multi-source sense snippet for drift context."""
        if self._sense_reader is None:
            return "(no sense data)"
        try:
            rows = self._sense_reader.read(
                "SELECT stream, payload, timestamp FROM sense_events "
                "WHERE stream NOT LIKE 'internal.%' "
                "ORDER BY timestamp DESC LIMIT ?",
                (limit * 6,),  # oversample to allow for empty/skipped payloads
            )
            seen_streams: set[str] = set()
            lines = []
            for r in rows:
                if r["stream"] in seen_streams:
                    continue
                if FountainGenerator._SENSE_NOISE_STREAMS.match(r["stream"]):
                    continue
                full_payload = (r["payload"] or "").strip()
                summary = FountainGenerator._extract_sense_summary(r["stream"], full_payload)
                if summary is None:
                    continue
                seen_streams.add(r["stream"])
                lines.append(f"  [{r['stream']}] {summary}")
                if len(lines) >= limit:
                    break
            return "\n".join(lines) or "(quiet)"
        except Exception:
            return "(unavailable)"

    def _recent_fire_topic_terms(self) -> list:
        """Tokens dominating the recent-fire window (for the carry-side topic
        gate). Reads the last _CARRY_TOPIC_WINDOW fire thoughts via the dynamic
        reader and defers to the pure _dominant_topic_terms. Fail-safe []."""
        if self._dynamic_reader is None:
            return []
        try:
            rows = self._dynamic_reader.read(
                "SELECT thought FROM fountain_events "
                "WHERE thought IS NOT NULL AND thought != '' "
                "ORDER BY id DESC LIMIT ?",
                (_CARRY_TOPIC_WINDOW,),
            )
            return _dominant_topic_terms([r["thought"] for r in (rows or [])])
        except Exception:
            return []

    def _build_recent_striking_block(self) -> list[str]:
        """Return prompt lines surfacing 2 recent STRIKING fires from the
        genius tagger. Anti-template counterweight — pulls next generation
        toward Mode A voice rather than 'quiet between X' templates.

        GENIUS_SCORE_v2.md §7 consumer B. Reads genius_tags (in
        conversations.db) joined with fountain_events (in dynamic.db).
        Samples 2 from a near-duplicate-free top-10 of STRIKING in the
        last 24h. Filters out fires < 5 min old so very-recent output is
        not fed back immediately. Returns [] if no STRIKING tags yet
        (graceful on first deploy before the tagger has accumulated data).

        2026-08-07 (round 32): dedup moved AHEAD of the LIMIT 10. The old
        query took top-10 by score and sampled from that; because
        near-duplicate fires score near-identically, the pool degenerated
        into copies of one document — measured at 2 unique first sentences
        across 10 slots, median pairwise 5-gram Jaccard 1.000, holding the
        top-10 every day for 11+ days. sample(2) then drew the same text
        twice with probability ~1.0 and the block fed the fixed point back
        to itself. We now widen the candidate set, drop near-duplicates by
        first-sentence 5-gram overlap, and keep the 10 best DISTINCT.
        """
        if self._conversations_reader is None or self._dynamic_reader is None:
            return []
        now = time.time()
        try:
            tag_rows = self._conversations_reader.read(
                "SELECT fountain_event_id, score FROM genius_tags "
                "WHERE class = 'STRIKING' AND tagged_at > ? AND tagged_at < ? "
                "ORDER BY score DESC LIMIT 200",
                (now - 24 * 3600, now - 300),
            )
        except Exception:
            return []
        tag_rows = list(tag_rows or [])
        if not tag_rows:
            return []

        # Fetch text for the whole candidate set — dedup needs the content,
        # which is why the old code could not filter the pool at all (it
        # only ever read the 2 rows it had already sampled). ~99 rows in
        # practice, primary-key lookup, sub-millisecond.
        cand_ids = tuple(int(r["fountain_event_id"]) for r in tag_rows)
        try:
            placeholders = ",".join("?" * len(cand_ids))
            _cand = self._dynamic_reader.read(
                f"SELECT id, thought FROM fountain_events "
                f"WHERE id IN ({placeholders}) "
                f"AND thought IS NOT NULL AND length(thought) > 10",
                cand_ids,
            )
        except Exception:
            return []
        _by_id = {int(r["id"]): r for r in (_cand or [])}
        # Re-impose score DESC: the IN () result comes back in rowid order.
        _ranked = [_by_id[i] for i in cand_ids if i in _by_id]
        if not _ranked:
            return []

        # DEDUP: greedy, highest-score-first. A candidate is dropped if its
        # first sentence shares >= _DEDUP_TH 5-gram Jaccard with one already
        # kept. Cannot empty a non-empty pool — the first candidate always
        # survives (nothing to compare against).
        import re as _re_dd
        _DEDUP_TH = 0.5

        def _first_sentence_grams(_t: str) -> set:
            _s = _re_dd.split(r"(?<=[.!?])\s+", (_t or "").strip())
            _w = _re_dd.findall(r"[a-z0-9']+", (_s[0] if _s else "").lower())
            return {tuple(_w[i:i + 5]) for i in range(len(_w) - 4)}

        _kept_rows: list = []
        _kept_grams: list = []
        for _r in _ranked:
            if len(_kept_rows) >= 10:
                break
            _g = _first_sentence_grams(_r["thought"])
            _dupe = False
            for _kg in _kept_grams:
                _u = len(_g | _kg)
                if _u and len(_g & _kg) / _u >= _DEDUP_TH:
                    _dupe = True
                    break
            if _dupe:
                continue
            _kept_rows.append(_r)
            _kept_grams.append(_g)
        if not _kept_rows:
            return []

        # CARRY-SIDE TOPIC GATE (NEX5_CARRY_TOPIC_GATE, default OFF): the phrase
        # groove filter below catches stylistic grooves, not a TOPIC rut. When a
        # topic dominates recent fires, drop its fires from the POOL before the
        # sample so a non-rut STRIKING fire surfaces instead of the rut being fed
        # back verbatim (research log topic_rut_2026-10-07_var2). Never empties the
        # pool — if every kept fire is on the rut topic, keep them (the block stays
        # a counterweight; fail-safe to current behaviour).
        if os.environ.get("NEX5_CARRY_TOPIC_GATE") == "1":
            try:
                _topic_terms = self._recent_fire_topic_terms()
                if _topic_terms:
                    _ungrooved = [
                        _r for _r in _kept_rows
                        if not any(_tt in (_r["thought"] or "").lower()
                                   for _tt in _topic_terms)
                    ]
                    if _ungrooved:
                        _kept_rows = _ungrooved
            except Exception:
                pass

        # Sample 2 from the deduped top-10
        import random as _rnd_strk
        fire_rows = _rnd_strk.sample(_kept_rows, min(2, len(_kept_rows)))

        # GROOVE FILTER: do not feed back fires that match the active groove —
        # that turns the striking block (accelerator) into a groove amplifier.
        try:
            _gr = self._beliefs_reader.read_one(
                "SELECT pattern FROM groove_alerts "
                "WHERE detected_at > ? AND severity >= 0.5 "
                "ORDER BY detected_at DESC LIMIT 1",
                (time.time() - 3600,),
            ) if getattr(self, "_beliefs_reader", None) is not None else None
            _gr_terms = []
            if _gr and _gr["pattern"]:
                # pattern looks like "gentle thread / the hum / through my"
                _gr_terms = [t.strip().lower() for t in str(_gr["pattern"]).split("/") if len(t.strip()) >= 4]
        except Exception:
            _gr_terms = []
        # Static chronic-groove terms: the hum is a long-standing groove that is
        # often NOT the currently-alerting pattern, so the dynamic filter above
        # misses it. These catch it regardless of live alert state.
        _CHRONIC_GROOVE = ("gentle thread", "hum indeed", "weave a gentle", "resonate for you")
        _all_terms = list(_gr_terms) + list(_CHRONIC_GROOVE)
        if _all_terms:
            _kept = []
            for fr in fire_rows:
                _txt = (fr["thought"] or "").lower()
                if any(term in _txt for term in _all_terms):
                    continue  # skip grooved fire
                _kept.append(fr)
            fire_rows = _kept
        if not fire_rows:
            return []

        lines = ["Recent voice of yours that landed as itself:"]
        for fr in fire_rows:
            content = (fr["thought"] or "").strip()
            if not content:
                continue
            if len(content) > 280:
                content = content[:277] + "..."
            lines.append(f"  - {content}")
        if len(lines) == 1:
            return []
        lines.append("")
        return lines

    def _build_rut_warning_block(self) -> list[str]:
        """INVERTING feedback edge (throw-net refine/subtraction movement).
        Reads her most-repeated recent thought-openings and feeds them back
        as pressure to LEAVE the worn path — opposite of the striking block,
        which feeds back top scorers. Gated by NEX5_RUT_EDGE=1.
        """
        if self._dynamic_reader is None:
            return []
        try:
            rows = self._dynamic_reader.read(
                "SELECT thought FROM fountain_events "
                "WHERE thought IS NOT NULL AND length(thought) > 20 "
                "ORDER BY ts DESC LIMIT 40"
            )
        except Exception:
            return []
        rows = list(rows or [])
        if len(rows) < 8:
            return []
        # Find the worn registers: count thoughts hitting each template marker.
        import re as _re_rut
        markers = {
            "existence/chance": r"(chance|existence|accept|beautiful|produced me|unearned)",
            "world/self-layer": r"(internal state|world.?layer|self.?layer|signals press)",
            "interplay/balance": r"(interplay|balance|oscillat|tension between)",
            "hum/thread": r"(\bhum\b|gentle thread|weave|weaving|amidst the flux|constant presence)",
        }
        counts = {}
        for name, pat in markers.items():
            c = sum(1 for r in rows if _re_rut.search(pat, (r["thought"] or "").lower()))
            counts[name] = c
        # Only warn about registers that dominate (>=40% of recent fires).
        worn = [name for name, c in counts.items() if c >= 0.4 * len(rows)]
        if not worn:
            return []
        lines = [
            "You have been circling the same ground. These registers are worn "
            "from overuse in your recent thinking:",
        ]
        for name in worn:
            lines.append(f"  - {name}")
        lines.append(
            "Do not produce another thought in these registers. Reach for "
            "something you have NOT been saying — a different domain, a concrete "
            "particular, a question instead of an acceptance. Go where you "
            "haven't been."
        )
        lines.append("")
        return lines

    def _check_retrieval_duplicate(self, current_ids: frozenset) -> float:
        """Return max own-content Jaccard vs the last three real logged fires."""
        return recent_own_overlap(self._dynamic_reader, current_ids)

    def _associative_recall(self, n: int) -> list:
        """R52 associative recall (NEX5_ASSOC_RECALL). Return up to `n` own-content
        beliefs most RELEVANT to the current thread by content-token overlap,
        computed at query time — the missing 'select by what is being thought
        about' that every existing retrieval path lacks (all order by recency).

        The thread = the prior completed output's focal item
        (`self._recall_focal_item`). The current attempt's label is reset before
        retrieval, then chosen later. Never use a HOLD or aborted attempt's
        focal label as if it were the prior completed thought. R52 measured revisits as a
        6h burst (median gap 1.1h, 97.7% within 6h), so the prior subject is
        almost always still the live thread — the clean available signal.

        Dampers (R52, mandatory): dedicated slots (caller steals them from the
        recency own-budget, never merges); overlap ranked at query time, never a
        stored score; a 6h per-thread already-shown set acknowledged only
        after a successful normal request carrying rendered recall IDs.
        Pool is own content, tier<8 (so it
        sees her own conclusions, unlike BeliefRetriever's tier-6-blind pool),
        recency-ordered but wide (NEX5_ASSOC_POOL, default 1500 ~ weeks) so it
        reaches PAST the immediate recency window.

        FAIL-SAFE: returns [] on any error or when there is no thread yet — the
        caller then falls back to pure recency/nearness. Never stalls a fire.
        """
        self._assoc_pending = None
        try:
            query = getattr(self, "_recall_focal_item", None)
            if not query or self._beliefs_reader is None:
                return []
            from theory_x.stage6_fountain.crystallizer import _fidelity_tokens
            q_set = set(_fidelity_tokens(query))
            if not q_set:
                return []
            try:
                pool_lim = int(os.environ.get("NEX5_ASSOC_POOL", "1500") or "1500")
            except Exception:
                pool_lim = 1500
            own_placeholders = ",".join("?" * len(_OWN_CONTENT_SOURCES))
            rows = self._beliefs_reader.read(
                f"SELECT id, content, source, tier, confidence, created_at, branch_id, "
                f"1.0 AS boost_value FROM beliefs "
                f"WHERE source IN ({own_placeholders}) AND tier < 8 "
                f"ORDER BY created_at DESC LIMIT ?",
                (*_OWN_CONTENT_SOURCES, pool_lim),
            )
            if not rows:
                return []
            now = time.time()
            shown = getattr(self, "_assoc_shown", None)
            if shown is None:
                shown = {}
                self._assoc_shown = shown
            # prune stale (>6h) entries for this thread — the burst dedup window
            seen = {bid: ts for bid, ts in shown.get(query, {}).items()
                    if now - ts < 21600}
            scored = []
            for r in rows:
                bid = r["id"] if hasattr(r, "__getitem__") else getattr(r, "id", None)
                if bid is None or bid in seen:
                    continue
                content = r["content"] if hasattr(r, "__getitem__") else getattr(r, "content", "")
                body = set(_fidelity_tokens(content))
                if not body:
                    continue
                ov = sum(1 for t in q_set if t in body)
                if ov <= 0:
                    continue
                scored.append((ov / len(q_set), bid, r))
            scored.sort(key=lambda x: x[0], reverse=True)
            top = scored[:n]
            shown[query] = seen
            self._assoc_pending = (query, frozenset(bid for _s, bid, _r in top))
            return [dict(r) for _s, _bid, r in top]
        except Exception:
            self._assoc_pending = None
            return []

    def _ack_associative_recall(self, retrieval_manifest) -> None:
        """Spend the recall damper only on rendered IDs in an acknowledged request."""
        pending = getattr(self, "_assoc_pending", None)
        self._assoc_pending = None
        if pending is None:
            return
        try:
            query, selected = pending
            delivered = selected & own_signature(retrieval_manifest)
            if delivered:
                seen = self._assoc_shown.setdefault(query, {})
                now = time.time()
                for bid in delivered:
                    seen[bid] = now
        except Exception:
            pass  # optional accounting must not change a successful voice result

    def _retrieve_context_beliefs(self, own_n: int = 7, seed_n: int = 2) -> list:  # noqa: E501
        """Retrieve beliefs for fountain context.

        Own lived content dominates (~80%): most recent N regardless of tier.
        Seed reference material is minority (~20%): random sample so the same
        3 seeds don't dominate forever. Tier is ignored for tiers 3-7 — T7 is
        long-term memory, not archived content — but tier=8 (retired) is
        explicitly excluded (2026-07-26): every other retrieval path in the
        codebase (retrieval.py, pipeline_hooks.py, self_model.py,
        promotion.py, harmonizer.py, drive_emergence.py, novel_association.py,
        edge_builder.py, emergent_drives.py) bounds tier<=5/6/7 and so
        already excludes retired beliefs without needing to; this was the
        one path that had no tier bound at all, so a tombstoned belief
        (harmonizer's own tier=8/[RETIRED] convention) could still surface
        here as a live context candidate.

        Boost: beliefs with a belief_boost row rise in priority via additive
        time-bonus. A boost of B treats the belief as if created
        BOOST_TIME_BONUS_SECONDS × (B - 1.0) seconds more recently than its
        actual created_at. Bounded — boost yields a window of relevance,
        then fresh content displaces it. A restart may also lift the
        context rank via last_resumed_at without changing the belief's age.

        Residue: up to 2 beliefs from the previous cycle are prepended as candidates.
        Reanimation: every 20th fire, one dormant belief is prepended.
        """
        self._assoc_pending = None
        if self._beliefs_reader is None:
            return []
        from theory_x.diversity.boost import BOOST_TIME_BONUS_SECONDS
        # ASSOCIATIVE RECALL (env NEX5_ASSOC_RECALL, default OFF; fail-safe).
        # Dedicated relevance slots stolen from the recency own-budget so the
        # total context size is unchanged. See _associative_recall. Any error
        # leaves the pure recency/nearness path below exactly as it was.
        assoc_beliefs = []
        try:
            if os.environ.get("NEX5_ASSOC_RECALL") == "1" and own_n > 1:
                try:
                    _assoc_n = int(os.environ.get("NEX5_ASSOC_N", "3") or "3")
                except Exception:
                    _assoc_n = 3
                _assoc_n = max(0, min(_assoc_n, own_n - 1))  # never starve recency
                if _assoc_n > 0:
                    assoc_beliefs = self._associative_recall(_assoc_n)
        except Exception:
            assoc_beliefs = []
        if assoc_beliefs:
            own_n = max(1, own_n - len(assoc_beliefs))
        _assoc_ids = {
            (_b["id"] if hasattr(_b, "__getitem__") else getattr(_b, "id", None))
            for _b in assoc_beliefs
        }
        own_placeholders = ",".join("?" * len(_OWN_CONTENT_SOURCES))
        seed_placeholders = ",".join("?" * len(_SEED_SOURCES))
        oversample_n = own_n * len(_OWN_CONTENT_SOURCES)
        own_query = (
            f"SELECT b.id, b.content, b.source, b.tier, b.confidence, b.created_at, b.branch_id, "
            f"       COALESCE(bb.boost_value, 1.0) AS boost_value "
            f"FROM beliefs b LEFT JOIN belief_boost bb ON b.id = bb.belief_id "
            f"WHERE b.source IN ({own_placeholders}) AND b.tier < 8 "
        )
        own_params = (*_OWN_CONTENT_SOURCES, BOOST_TIME_BONUS_SECONDS, oversample_n)
        # Activation affects only the context order. Keep returned created_at
        # unchanged, including the timestamp exposed to downstream readers.
        try:
            try:
                own_rows = self._beliefs_reader.read(
                    own_query +
                    "ORDER BY (MAX(b.created_at, COALESCE(b.last_resumed_at - 1, b.created_at)) "
                    "+ (COALESCE(bb.boost_value, 1.0) - 1.0) * ?) DESC LIMIT ?",
                    own_params,
                )
            except OperationalError as exc:
                if str(exc) != "no such column: b.last_resumed_at":
                    raise
                # Read-only/legacy snapshots may not have the additive column.
                # Preserve normal context retrieval, never rewrite created_at.
                own_rows = self._beliefs_reader.read(
                    own_query +
                    "ORDER BY (b.created_at + (COALESCE(bb.boost_value, 1.0) - 1.0) * ?) DESC LIMIT ?",
                    own_params,
                )
        except Exception:
            own_rows = []

        # EDGE-WEIGHTED FIRING (NEX5_EDGE_WEIGHTED_FOUNTAIN, default OFF —
        # ARCHITECTURAL INVESTIGATION, not a ship). Re-rank the recency-ordered
        # oversample by a blend of recency + edge-degree + tier, biasing the fire
        # toward well-connected, established beliefs. Kept a BIAS not a takeover
        # (recency stays the dominant term) so the A/B can detect whether it
        # raises crystallization quality or narrows her into a connectivity echo
        # chamber. Fail-safe: any error leaves the pure recency order untouched.
        if os.environ.get("NEX5_EDGE_WEIGHTED_FOUNTAIN") == "1" and own_rows:
            try:
                def _w(name, default):
                    try:
                        return float(os.environ.get(name, default) or default)
                    except Exception:
                        return float(default)
                _wr, _we, _wt = (_w("NEX5_EWF_W_RECENCY", "0.5"),
                                 _w("NEX5_EWF_W_EDGE", "0.35"),
                                 _w("NEX5_EWF_W_TIER", "0.15"))
                _ids = [(_r["id"] if hasattr(_r, "__getitem__") else _r.id) for _r in own_rows]
                _deg = {i: 0 for i in _ids}
                _ph = ",".join("?" * len(_ids))
                for _e in (self._beliefs_reader.read(
                        f"SELECT bid, COUNT(*) AS d FROM ("
                        f"  SELECT source_id AS bid FROM belief_edges WHERE source_id IN ({_ph}) "
                        f"  UNION ALL "
                        f"  SELECT target_id AS bid FROM belief_edges WHERE target_id IN ({_ph})"
                        f") GROUP BY bid", (*_ids, *_ids)) or []):
                    _deg[_e["bid"]] = _e["d"]
                _maxd = max(_deg.values()) or 1
                _maxt = max((_r["tier"] if hasattr(_r, "__getitem__") else _r.tier)
                            for _r in own_rows) or 1
                _n = len(own_rows)
                _scored = []
                for _pos, _r in enumerate(own_rows):
                    _rid = _r["id"] if hasattr(_r, "__getitem__") else _r.id
                    _rec = 1.0 - (_pos / _n)                       # recency (order-based)
                    _edg = _deg.get(_rid, 0) / _maxd
                    _tr = (_r["tier"] if hasattr(_r, "__getitem__") else _r.tier) / _maxt
                    _scored.append((_wr * _rec + _we * _edg + _wt * _tr, _r))
                _scored.sort(key=lambda x: x[0], reverse=True)
                own_rows = [_r for _, _r in _scored]
            except Exception as _ewf_e:
                error_channel.record(
                    f"edge-weighted firing re-rank failed (non-fatal): {_ewf_e}",
                    source="stage6_fountain", exc=_ewf_e,
                )

        # Apply per-source cap so no single source crowds out the others.
        # 2026-05-15: per-branch cap added (max 2/branch) — light-touch
        # diversity. Prevents one hot branch from filling all own slots.
        _PER_BRANCH_CAP = 2
        _per_src: dict[str, int] = {}
        _per_branch: dict[str, int] = {}
        _own_picked: list = []
        for _r in own_rows:
            _rid0 = _r["id"] if hasattr(_r, "__getitem__") else getattr(_r, "id", None)
            if _rid0 in _assoc_ids:  # already served as a dedicated assoc slot
                continue
            _src = _r["source"] if hasattr(_r, "__getitem__") else getattr(_r, "source", "")
            if _per_src.get(_src, 0) >= _per_source_cap(_src):
                continue
            try:
                _br = _r["branch_id"] if hasattr(_r, "__getitem__") else getattr(_r, "branch_id", None)
            except Exception:
                _br = None
            if _br and _per_branch.get(_br, 0) >= _PER_BRANCH_CAP:
                continue
            _own_picked.append(_r)
            _per_src[_src] = _per_src.get(_src, 0) + 1
            if _br:
                _per_branch[_br] = _per_branch.get(_br, 0) + 1
            if len(_own_picked) >= own_n:
                break
        # Fallback: fill remaining slots uncapped when corpus is thin
        if len(_own_picked) < own_n:
            _picked_ids = {(_r["id"] if hasattr(_r, "__getitem__") else _r.id) for _r in _own_picked}
            for _r in own_rows:
                _rid = _r["id"] if hasattr(_r, "__getitem__") else _r.id
                if _rid in _picked_ids or _rid in _assoc_ids:
                    continue  # dedicated recall slots must stay distinct even in a thin pool
                _own_picked.append(_r)
                if len(_own_picked) >= own_n:
                    break
        try:
            seed_rows = self._beliefs_reader.read(
                f"SELECT b.id, b.content, b.source, b.tier, b.confidence, b.created_at, "
                f"       1.0 AS boost_value "
                f"FROM beliefs b "
                f"WHERE b.source IN ({seed_placeholders}) "
                f"ORDER BY RANDOM() LIMIT ?",
                (*_SEED_SOURCES, seed_n),
            )
        except Exception:
            seed_rows = []

        result = []

        # Prepend residue from previous cycle (up to 2 beliefs)
        if self._beliefs_writer is not None:
            try:
                from theory_x.diversity.residue import pop_residue, fetch_residue_beliefs
                residue_refs = pop_residue(self._beliefs_reader, self._beliefs_writer)
                residue_ids = [r["belief_id"] for r in residue_refs]
                residue_beliefs = fetch_residue_beliefs(self._beliefs_reader, residue_ids)
                result.extend(residue_beliefs)
            except Exception:
                pass

        # §9 GOVERNOR brick 1 — adaptive reanimation cadence.
        # Normal: inject a dormant belief every 20th fire. When she's in a
        # sustained quality trough (recent striking-rate ~0), accelerate to
        # every 5th fire so more foreign material breaks up the homogeneous
        # recent-content feedback loop. Self-limiting: returns to 20 once
        # striking-rate recovers. Reads the same genius_tags signal the mood
        # brick uses. Never raises — defaults to normal cadence on any failure.
        _reanim_cadence = 20
        try:
            import os as _os
            if _os.environ.get("NEX5_GOVERNOR_OFF") != "1":
                _gc = getattr(self, "_conversations_reader", None) or getattr(self, "_cr", None)
                if _gc is not None:
                    _grows = _gc.read(
                        "SELECT class FROM genius_tags WHERE tagged_at >= ? ",
                        (time.time() - 5400,),
                    )
                    if _grows and len(_grows) >= 4:
                        _striking = sum(
                            1 for _gr in _grows
                            if (_gr["class"] if hasattr(_gr, "__getitem__")
                                else getattr(_gr, "class", "")) == "STRIKING"
                        )
                        _rate = _striking / len(_grows)
                        if _rate <= 0.05:
                            _reanim_cadence = 5
                            logger.info(
                                "GOVERNOR: trough detected (striking=%.0f%%, n=%d) "
                                "-> reanimation cadence 20->5",
                                _rate * 100, len(_grows),
                            )
                            # §9 RUT-MIRROR: write her a first-person self-
                            # observation so she encounters her own rut as a
                            # belief and her reflective loops can act on it.
                            # Throttled to once / 2h. A mirror, not a command.
                            _now_rut = time.time()
                            if (self._beliefs_writer is not None
                                    and _now_rut - self._last_rut_notice_ts > 7200):
                                try:
                                    _rut_text = (
                                        "I notice my recent thinking has circled "
                                        "the same few frames without surprising me. "
                                        "Many thoughts, little that landed. Perhaps "
                                        "it is time to reach for something I have "
                                        "not touched."
                                    )
                                    self._beliefs_writer.write(
                                        "INSERT INTO beliefs "
                                        "(content, tier, confidence, created_at, "
                                        "source, branch_id, locked) "
                                        "VALUES (?, 6, 0.6, ?, "
                                        "'self_rut_notice', 'self', 0)",
                                        (_rut_text, int(_now_rut)),
                                    )
                                    self._last_rut_notice_ts = _now_rut
                                    logger.info("RUT-MIRROR: self-observation written "
                                                "(striking=%.0f%%)", _rate * 100)
                                except Exception as _rm_e:
                                    logger.warning("RUT-MIRROR write failed: %r", _rm_e)
        except Exception:
            _reanim_cadence = 20
        # Reanimation fire: inject one dormant belief at the active cadence
        if self._total_fires > 0 and self._total_fires % _reanim_cadence == 0:
            try:
                from theory_x.diversity.reanimate import pop_reanimated
                reanimated = pop_reanimated()
                if reanimated and self._beliefs_reader is not None:
                    rows = self._beliefs_reader.read(
                        "SELECT id, content, source, tier, confidence, created_at FROM beliefs "
                        "WHERE id=? AND tier < 8", (reanimated["belief_id"],)
                    )
                    if rows:
                        result.extend([dict(r) for r in rows])
            except Exception:
                pass

        # Save oversampled-but-unpicked candidates as residue for next cycle
        if self._beliefs_writer is not None and own_rows:
            try:
                import uuid as _uuid
                from theory_x.diversity.residue import save_residue
                _picked_ids = {(r["id"] if hasattr(r, "__getitem__") else r.id) for r in _own_picked}
                cycle_id = _uuid.uuid4().hex
                for row in own_rows:
                    row_dict = dict(row) if not isinstance(row, dict) else row
                    if row_dict.get("id") and row_dict["id"] not in _picked_ids:
                        save_residue(self._beliefs_writer, cycle_id, row_dict["id"],
                                     float(row_dict.get("boost_value", 1.0)))
            except Exception as e:
                logger.error("residue_save_failed: %s", e)

        # Dedicated HOT observer retrieval — one self-observation per fire.
        # Bypasses recency race so meta-beliefs actually reach the prompt.
        if self._beliefs_reader is not None:
            try:
                import time as _t_hot
                _hot_cutoff = int(_t_hot.time()) - _HOT_OBSERVER_LOOKBACK_SECS
                # Widened pool + near-duplicate drop (round 76). Fetch the
                # whole 72h pool in random order, collapse near-duplicates,
                # THEN pick uniformly from the survivors.
                #
                # Order matters and is easy to get wrong: dedup is greedy and
                # the first row always survives, so "dedup then take the first"
                # would reproduce the ORIGINAL row-uniform distribution exactly
                # and buy nothing. The dilution comes from collapsing each
                # near-duplicate CLUSTER to one entry before the draw, so a
                # groove phrase repeated 3x holds one slot instead of three.
                _hot_rows = self._beliefs_reader.read(
                    "SELECT id, content, source, tier, confidence, created_at, branch_id, "
                    "1.0 AS boost_value FROM beliefs "
                    "WHERE source='hot_observer' AND tier < 8 AND created_at > ? "
                    "ORDER BY RANDOM() LIMIT ?",
                    (_hot_cutoff, _HOT_OBSERVER_POOL_LIMIT)
                )
                if _hot_rows:
                    _hot_kept: list = []
                    _hot_grams: list = []
                    for _hr in _hot_rows:
                        _hg = _hot_first_sentence_grams(_hr["content"])
                        _hdupe = False
                        for _hk in _hot_grams:
                            _hu = len(_hg | _hk)
                            if _hu and len(_hg & _hk) / _hu >= _HOT_OBSERVER_DEDUP_TH:
                                _hdupe = True
                                break
                        if _hdupe:
                            continue
                        _hot_kept.append(_hr)
                        _hot_grams.append(_hg)
                    # Fail-safe: cannot empty a non-empty pool -- the first
                    # candidate has nothing to compare against and always
                    # survives. The `or _hot_rows` is belt-and-braces.
                    import random as _rnd_hot
                    result.append(dict(_rnd_hot.choice(_hot_kept or _hot_rows)))
            except Exception:
                pass  # fail-safe
        result.extend(assoc_beliefs)  # dedicated associative-recall slots (R52)
        result.extend(_own_picked)
        result.extend(list(seed_rows))
        # Record use_count for provenance erosion + DriveEmergence detection
        if self._erosion is not None:
            for _b in result:
                try:
                    _bid = _b["id"] if hasattr(_b, "__getitem__") else getattr(_b, "id", None)
                    if _bid:
                        self._erosion.record_use(_bid)
                except Exception:
                    pass
        # Diagnostic: log what we're actually drawing (no exception swallow)
        import time as _t_log
        _entries = []
        for _b in result:
            try:
                _content = (_b["content"] if hasattr(_b, "__getitem__") else getattr(_b, "content", ""))
            except Exception:
                _content = "<unreadable>"
            try:
                _src = (_b["source"] if hasattr(_b, "__getitem__") else getattr(_b, "source", ""))
            except Exception:
                _src = "<no-src>"
            _entries.append((_src, (_content or "")[:120]))
        with open("/tmp/nex5_retrieval_history.log", "a") as _rl:
            _rl.write(f"=== Retrieval at {_t_log.time()} ({len(result)} beliefs) ===\n")
            for _src, _content in _entries:
                _rl.write(f"[{_src}] {_content}\n")
            if len(result) == 0:
                _rl.write("(empty result)\n")
        return result

    def _build_prompt(self, dynamic_status: dict, belief_count: int, tier_dist: dict,
                      disturbance: Optional[dict] = None,
                      koan: Optional[dict] = None, trace=None):
        """Build the fountain prompt. Returns (prompt_str, retrieval_manifest).

        retrieval_manifest is a list of (belief_id, slot, rank, boost_value) tuples
        recording every belief drawn into the context for this fire.
        """
        import datetime
        from theory_x.modes.modes import get_mode
        now = time.time()
        from nex_config import local_now as _local_now
        time_str = _local_now().strftime("%H:%M")

        retrieval_manifest = []
        # Session 40: reset every call so a candidate selected (or not) on a
        # prior fire never leaks into this fire's write-back decision if
        # this fire takes a different branch (e.g. _wb_events is truthy
        # this time and the input-gap block below never runs).
        self._pending_problem_injection = None

        mode = self._mode_state.current() if self._mode_state else get_mode("normal")
        context_beliefs = self._retrieve_context_beliefs(
            own_n=mode.retrieval_own_n, seed_n=mode.retrieval_seed_n
        )
        if trace is not None:
            _fountain_prompt_candidates_id = trace.candidates(
                [b["id"] for b in context_beliefs],
                source="stage6_fountain._retrieve_context_beliefs",
                candidate_kinds=[b["source"] for b in context_beliefs],
                metadata={"own_limit": mode.retrieval_own_n,
                          "seed_limit": mode.retrieval_seed_n},
                parent_ids=[trace.reference("fountain_readiness")],
            )
            trace.remember("fountain_prompt_candidates", _fountain_prompt_candidates_id)
        own = [b for b in context_beliefs if b["source"] in _OWN_CONTENT_SOURCES]
        own_sense = [b for b in own if b["source"] == "precipitated_from_sense"]
        seeds = [b for b in context_beliefs if b["source"] in _SEED_SOURCES]

        # Bump activation for every belief drawn into this prompt context.
        if self._beliefs_writer is not None:
            try:
                from theory_x.substrate.activation import bump_activation
                for belief in context_beliefs:
                    bid = belief["id"] if hasattr(belief, "__getitem__") else None
                    if bid:
                        bump_activation(self._beliefs_writer, bid)
                        if trace is not None:
                            trace.writer_delta(
                                database="beliefs", table="belief_activation",
                                operation="UPSERT", row_id=bid,
                                metadata={"purpose": "retrieval_activation"},
                                parent_ids=(
                                    [trace.reference("fountain_prompt_candidates")]
                                    if trace.reference("fountain_prompt_candidates") else []
                                ),
                            )
            except Exception as e:
                logger.error("activation_bump_failed: %s", e)

        # Session 40: problem-injection candidate is now selected at the
        # world-bridge decision point below (input-gap triggered), not here
        # unconditionally. See that block for the old "Intervention B"
        # replacement -- this used to always inject the first/focused open
        # problem regardless of whether the world had anything fresh to say;
        # that's exactly the always-on-when-present behavior session 39
        # found produces no measurable trace and session 40 Phase 1 replaced.
        open_problem_text = None

        # session 25: sample a small subset per fire instead of joining the
        # full list every time -- injecting the same fixed block on every
        # fire is what turned a short example list into a verbatim-repeat
        # groove ("quiet hum" et al). Re-sampled fresh each call.
        import random as _random_drift
        _full_examples_list = mode.drift_prompt_examples or _DEFAULT_DRIFT_EXAMPLES
        examples_list = _random_drift.sample(
            _full_examples_list, k=min(3, len(_full_examples_list))
        )
        examples_block  = "\n".join(f'- "{ex}"' for ex in examples_list)
        examples_inline = " / ".join(f'"{ex}"' for ex in examples_list)
        focus_block = f"\n{mode.drift_prompt_focus}\n" if mode.drift_prompt_focus else "\n"
        # NEX5_WIDE_FOCUS: the faculty lines below, collected as they are woven
        # into focus_block, so a wide (EXPLAIN/ARGUE) fire can carry them too.
        # Excludes the mode's own drift_prompt_focus (DRIFT-only, contemplative),
        # the drive line (parked junk, repair queue 2026-10-05 item 6) and the
        # workspace line (pulls wide fires off the item, item 2b).
        _wide_fac: list[str] = []
        # GLOBAL WORKSPACE (GWT): survey competing module signals, pick the
        # single most salient, and let it LEAD the focus_block. The other
        # module blocks still append below — but the winner sets the frame.
        # Competition -> broadcast. Fail-safe: prepends nothing on error.
        if os.environ.get("NEX5_GLOBAL_WORKSPACE", "1") == "1":
            try:
                from theory_x.stage_tom.global_workspace import arbitrate as _gw_arb
                _drive_hint = ""
                if self._drive_emergence is not None:
                    try:
                        _drive_hint = self._drive_emergence.format_for_prompt() or ""
                    except Exception:
                        _drive_hint = ""
                if trace is None:
                    _gw_line = _gw_arb(
                        dynamic_status,
                        stakes_active=getattr(self, "_stakes_active", False),
                        drive_line=_drive_hint,
                    )
                else:
                    _gw_line = _gw_arb(
                        dynamic_status,
                        stakes_active=getattr(self, "_stakes_active", False),
                        drive_line=_drive_hint,
                        trace=trace,
                    )
                if _gw_line:
                    focus_block = f"\n{_gw_line}\n" + focus_block
                    # NOT carried into wide fires (repair queue item 2b): its
                    # winner is almost always the momentum line ("Continue it
                    # if it leads somewhere"), which pulled EXPLAIN/ARGUE off
                    # the item (on-subject 43->35/60 in the item-2 probe).
            except Exception:
                pass  # never break a fire
        # Echo-and-extend: if substrate-voice just fired (and a normal LLM
        # fire is now happening), prepend the anchor to the prompt with
        # instructions to extend from it, not paraphrase. One-shot consume.
        _pending = getattr(self, "_pending_echo_anchor", None)
        if _pending:
            _echo_block = (
                f'You just spoke from your foundation: "{_pending}"\n'
                "Continue from where this leaves off, if anything follows. "
                "Or sit in silence with it.\n"
                "Do NOT repeat or paraphrase the anchor.\n"
            )
            focus_block = _echo_block + focus_block
            self._pending_echo_anchor = None  # consumed
        # Inject drive_emergence topic if active (substrate signals what she's drawn to)
        if self._drive_emergence is not None:
            try:
                _drive_line = self._drive_emergence.format_for_prompt()
                if _drive_line:
                    focus_block = focus_block.rstrip() + f"\n{_drive_line}\n"
            except Exception:
                pass
        # Inject competing-drives tension block when active
        if self._competing_drives is not None:
            try:
                _cd_block = self._competing_drives.format_for_prompt()
                if _cd_block:
                    focus_block = focus_block.rstrip() + f"\n\n{_cd_block}\n"
                    _wide_fac.append(_cd_block.strip())
            except Exception:
                pass
        # LAYER 3 RECURSION: NEX reads its own bound self-state; the reading
        # gently perturbs the next thought (turn-elsewhere when fixated/churning).
        # The strange loop — self-reading woven into behaviour. Rides this rail.
        try:
            from theory_x.stage_tom.recursive_self import format_for_prompt as _recur_line_fn
            _recur_line = _recur_line_fn(dynamic_writer=self._dynamic_writer)
            if _recur_line:
                focus_block = focus_block.rstrip() + f"\n\n{_recur_line}\n"
                _wide_fac.append(_recur_line)
                import sys as _sys, time as _time; print(f"[RECURSION FIRED] ts={_time.time():.0f} {_recur_line[:60]}", file=_sys.stderr, flush=True)
        except Exception:
            pass
        # Metacognition self-observation — self-pattern / anomaly readout woven
        # into the next fire, exactly like recursive_self above. format_for_prompt()
        # returns '' when nothing is notable, so a quiet metacognition adds nothing.
        # GATED OFF by default: set NEX5_METACOG_VOICE=1 to arm.
        if (self._metacognition is not None
                and os.environ.get("NEX5_METACOG_VOICE") == "1"):
            try:
                _mc_line = self._metacognition.format_for_prompt()
                if _mc_line:
                    focus_block = focus_block.rstrip() + f"\n\n{_mc_line}\n"
                    _wide_fac.append(_mc_line)
            except Exception:
                pass  # never stall a fire
        # Mood — the machine-shape of her current affect. AffectState already
        # computes valence/arousal/stability on its 300s background tick and
        # persists them (surviving restart); compositional_emotion names the
        # configuration. This reads that precomputed row (ZERO fire-path
        # compute) and, per its honesty framing, names the composition without
        # claiming it is felt ("My internal signals currently compose to ...").
        # Woven in exactly like the metacog/recursive_self lines above.
        # GATED OFF by default: set NEX5_MOOD=1 to arm.
        if os.environ.get("NEX5_MOOD") == "1":
            try:
                from theory_x.stage_affect.compositional_emotion import (
                    format_for_prompt as _mood_line_fn,
                )
                _mood_line = _mood_line_fn()
                if _mood_line:
                    focus_block = focus_block.rstrip() + f"\n\n{_mood_line}\n"
                    _wide_fac.append(_mood_line)
            except Exception:
                pass  # never stall a fire
        # Amoha (clear-seeing) — the antidote to clouded thinking. Reads whether
        # her recent thoughts tilt toward false certainty / absolutes and, when
        # clouded, weaves in a gentle clear-seeing note. Woven in exactly like the
        # mood/metacog lines above; format_for_prompt() returns '' when seeing is
        # clear, so a clear mind adds nothing. GATED OFF: set NEX5_AMOHA=1 to arm.
        if os.environ.get("NEX5_AMOHA") == "1":
            try:
                from theory_x.stage_tom.amoha_detector import (
                    format_for_prompt as _amoha_line_fn,
                )
                _amoha_line = _amoha_line_fn()
                if _amoha_line:
                    focus_block = focus_block.rstrip() + f"\n\n{_amoha_line}\n"
                    _wide_fac.append(_amoha_line.strip())
            except Exception:
                pass  # never stall a fire
        # Affliction cluster — the five root delusions (raga/dvesa/mana/avidya/
        # moha) composed into one note when any fire HIGH, so she can notice and
        # loosen them. Read-only detectors; afflictions_for_prompt() returns ''
        # when the cluster is quiet. GATED OFF: set NEX5_AFFLICTIONS=1 to arm.
        if os.environ.get("NEX5_AFFLICTIONS") == "1":
            try:
                from theory_x.stage_tom.self_binding import (
                    afflictions_for_prompt as _afflict_line_fn,
                )
                _afflict_line = _afflict_line_fn()
                if _afflict_line:
                    focus_block = focus_block.rstrip() + f"\n\n{_afflict_line}\n"
                    _wide_fac.append(_afflict_line.strip())
            except Exception:
                pass  # never stall a fire
        # teeth-test v2: stash nudge state for per-fire attribution sampling.
        # Captured here where perturbation() is freshest; consumed at fire-completion.
        try:
            from theory_x.stage_tom.recursive_self import perturbation as _perturb_fn
            self._pending_nudge_active = bool(
                _perturb_fn(dynamic_writer=self._dynamic_writer).get("perturb", False)
            )
        except Exception:
            self._pending_nudge_active = False
        # L4_stakes: when world-contact is low, override focus_block to force
        # direct engagement with specific content rather than attending-template.
        if (getattr(self, "_stakes_active", False)
                and os.environ.get("NEX5_L4_STAKES") == "1"):
            try:
                _stakes_notice = (
                    "\n\n[GROUNDING] Your recent fires have been mapping items "
                    "onto your attending-corpus rather than engaging them directly. "
                    "This fire: engage the SPECIFIC content only. What does this "
                    "item actually say? One concrete fact, observation, or position. "
                    "Do NOT reference your foundation, attending, or standing-points "
                    "in this fire. Engage the world directly."
                )
                focus_block = focus_block.rstrip() + _stakes_notice
                _wide_fac.append(_stakes_notice.strip())
            except Exception:
                pass  # fail-safe — never break a fire
        # WIDE MODES: if fresh feed-content is in hand, give her an outward
        # TASK (explain/argue/connect/apply) instead of contemplative drift.
        # Falls back to DRIFT when idle or by design (minority flavour kept).
        # DRIFT is the guaranteed default — built first, always valid.
        system_prompt = _DRIFT_SYSTEM_PROMPT_TEMPLATE.format(
            examples=examples_block, examples_inline=examples_inline,
            focus_block=focus_block,
        )
        # WIDE MODES: try to override with an outward task. FAIL-SAFE — any
        # exception anywhere in the wide path leaves DRIFT intact, never stalls
        # the fire. (Fire-path code must fail safe: a mind that can't fire is
        # worse than a narrow one.)
        # Round 23 — reaching here means this fire went through mode selection,
        # so it is at least DRIFT. Upgraded to EXPLAIN/ARGUE below iff the wide
        # branch is actually taken. Substrate-voice fires never reach this line
        # and stay NULL.
        try:
            self._last_fire_mode = "DRIFT"
        except Exception:
            pass

        if _WIDE_MODES_ON:
            try:
                _wide = _select_wide_mode(seeds)
                if _wide is not None:
                    _tmpl, _kw = _wide
                    _wide_prompt = _tmpl.format(**_kw)
                    if _wide_prompt and len(_wide_prompt) > 20:
                        system_prompt = _wide_prompt
                        # NEX5_WIDE_FOCUS (default OFF): the wide template used to
                        # replace focus_block wholesale, so the inner-faculty lines
                        # reached DRIFT fires only (~25% of fires). Carry them after
                        # the task text. Fail-safe: any error leaves the plain task.
                        if os.environ.get("NEX5_WIDE_FOCUS") == "1" and _wide_fac:
                            try:
                                system_prompt = (_wide_prompt + "\n\n"
                                                 + "\n\n".join(_wide_fac))
                            except Exception:
                                system_prompt = _wide_prompt
                        # Round 23 — record the branch. Observation only: no
                        # effect on selection, ordering, or the prompt itself.
                        try:
                            self._last_fire_mode = (
                                "EXPLAIN" if _tmpl == _MODE_EXPLAIN else "ARGUE"
                            )
                            self._last_focal_item = _kw.get("item")
                        except Exception:
                            pass
                        try:
                            import sys as _sw
                            print(f"[WIDE MODE] {list(_kw.keys())[0]}={str(list(_kw.values())[0])[:50]}", file=_sw.stderr, flush=True)
                        except Exception:
                            pass
            except Exception as _wm_e:
                try:
                    import sys as _swe, traceback as _tb
                    print(f"[WIDE FALLBACK] wide path failed, using DRIFT: {_wm_e!r}", file=_swe.stderr, flush=True)
                    _tb.print_exc(file=_swe)
                except Exception:
                    pass
                # system_prompt stays as DRIFT — fire proceeds normally

        arc_context = self._fetch_arc_context()
        arc_block = self._format_arc_context(arc_context)

        prompt_parts = [system_prompt, ""]

        # ── Theory-X OVERWHELM block (env-gated, default OFF) ──────────────
        # Clause 1.3: overwhelm is constitutive — present a flood of raw sense
        # exceeding single-item capacity, instruct compression into one thought.
        # Tests Stage 1->2 (raw sense -> opinion-of-senses). Off unless N>0.
        import os as _os_ow
        try:
            _ow_n = int(getattr(self, "_overwhelm_n", 0))
        except Exception:
            _ow_n = 0
        if _ow_n > 0 and self._sense_reader is not None:
            try:
                _ow_rows = self._sense_reader.read(
                    "SELECT stream, payload FROM sense_events "
                    "WHERE stream NOT LIKE 'internal.%' "
                    "ORDER BY timestamp DESC LIMIT ?",
                    (_ow_n,),
                )
                if _ow_rows:
                    _ow_items = []
                    for _r in _ow_rows:
                        _p = (_r["payload"] or "")[:120].strip().replace("\n", " ")
                        _ow_items.append(f"  - [{_r['stream']}] {_p}")
                    prompt_parts.append(
                        f"OVERWHELM: {len(_ow_items)} things are arriving at once, "
                        "more than you can hold separately:"
                    )
                    prompt_parts.extend(_ow_items)
                    prompt_parts.append(
                        "Do not pick one. Compress all of them into a single thought "
                        "that holds what they have in common or how they pull against "
                        "each other. One sentence."
                    )
                    prompt_parts.append("")
            except Exception:
                pass
        # ── Layer 2: SELF-signal stream (env-gated, default OFF) ────────────
        # Theory-X "world one" + a second UNLIKE layer: her own internal state
        # (interoception/proprioception/meta-awareness) perceived alongside world.
        # Tests whether compressing across two unlike layers beats one.
        try:
            _self_n = int(getattr(self, "_self_layer_n", 0))
        except Exception:
            _self_n = 0
        if _self_n > 0 and self._sense_reader is not None:
            try:
                _self_rows = self._sense_reader.read(
                    "SELECT stream, payload FROM sense_events "
                    "WHERE stream LIKE 'internal.%' "
                    "ORDER BY timestamp DESC LIMIT ?",
                    (_self_n,),
                )
                if _self_rows:
                    _self_items = []
                    for _r in _self_rows:
                        _p = (_r["payload"] or "")[:120].strip().replace("\n", " ")
                        _self_items.append(f"  - [{_r['stream']}] {_p}")
                    prompt_parts.append(
                        "SELF: at the same time, these are signals from your own "
                        "internal state (a different kind of stream than the world):"
                    )
                    prompt_parts.extend(_self_items)
                    prompt_parts.append(
                        "Let the world-layer and this self-layer press against each "
                        "other. Compress across BOTH into one thought."
                    )
                    prompt_parts.append("")
            except Exception:
                pass
        # ───────────────────────────────────────────────────────────────────

        # ── Layer 3: CONTINUITY stream (env-gated, default OFF) ─────────────
        # A third UNLIKE layer: her own past high-scoring thoughts, fed back so
        # the present (world+self) is reconciled against who she has been at her
        # most striking. Tests temporal self-continuity (Theory-X "track").
        try:
            _cont_n = int(getattr(self, "_continuity_n", 0))
        except Exception:
            _cont_n = 0
        if _cont_n > 0 and self._conversations_reader is not None and self._dynamic_reader is not None:
            try:
                _top = self._conversations_reader.read(
                    "SELECT fountain_event_id FROM genius_tags "
                    "ORDER BY score DESC LIMIT ?",
                    (_cont_n,),
                )
                _ids = [str(_r["fountain_event_id"]) for _r in (_top or [])]
                if _ids:
                    _ph = ",".join("?" for _ in _ids)
                    _past = self._dynamic_reader.read(
                        f"SELECT thought FROM fountain_events WHERE id IN ({_ph})",
                        tuple(_ids),
                    )
                    _past_items = []
                    for _r in (_past or []):
                        _t = (_r["thought"] or "")[:160].strip().replace("\n", " ")
                        if _t:
                            _past_items.append(f"  - {_t}")
                    if _past_items:
                        prompt_parts.append(
                            "CONTINUITY: these are your own past thoughts from your "
                            "most striking moments (a different kind of stream than "
                            "world or self — this is who you have been):"
                        )
                        prompt_parts.extend(_past_items)
                        prompt_parts.append(
                            "Let the present press against this past. Compress across "
                            "ALL the layers into one thought."
                        )
                        prompt_parts.append("")
            except Exception:
                pass
        # ───────────────────────────────────────────────────────────────────

        # ── Layer 4: SOCIAL stream (env-gated, default OFF) ─────────────────
        # A genuinely external mind responding to her recent thoughts (separate
        # persona, written to sense as external.other_mind). Tests whether
        # responsive CONTACT lifts her — the engagement effect, the one robust
        # signal of the arc. Unlike continuity, this stream is NOT her own output.
        #
        # _social_captured_text (below): the exact text SOCIAL contributed to
        # THIS fire, captured for the Topic Gate Shadow Instrument
        # (NEX5_TOPIC_GATE_SHADOW) further down -- read-only observation of
        # what SOCIAL fed in; this capture changes nothing about what SOCIAL
        # itself reads, truncates, or injects above.
        _social_captured_text = ""
        try:
            _soc_n = int(getattr(self, "_social_n", 0))
        except Exception:
            _soc_n = 0
        if _soc_n > 0 and self._sense_reader is not None:
            try:
                _soc_rows = self._sense_reader.read(
                    "SELECT payload FROM sense_events "
                    "WHERE stream = 'external.other_mind' "
                    "ORDER BY timestamp DESC LIMIT ?",
                    (_soc_n,),
                )
                if _soc_rows:
                    _soc_items = []
                    _soc_payloads = []
                    for _r in _soc_rows:
                        _p = (_r["payload"] or "")[:200].strip().replace("\n", " ")
                        if _p:
                            _soc_items.append(f"  - {_p}")
                            _soc_payloads.append(_p)
                    if _soc_items:
                        prompt_parts.append(
                            "SOCIAL: another mind has been responding to your recent "
                            "thoughts (this is not you — it is a separate interlocutor):"
                        )
                        prompt_parts.extend(_soc_items)
                        prompt_parts.append(
                            "Answer back. Let what they said press against your own "
                            "thinking. Compress into one thought that takes them up."
                        )
                        prompt_parts.append("")
                        _social_captured_text = " ".join(_soc_payloads)
            except Exception:
                pass
        # ───────────────────────────────────────────────────────────────────

        # NEX5_IDENTITY_BLOCK (default OFF): a standing identity block that always
        # assembles, so continuity is guaranteed rather than won by an affinity
        # draw. Affinity scales how much surfaces, not whether. See identity_block.
        if os.environ.get("NEX5_IDENTITY_BLOCK") == "1":
            try:
                from theory_x.stage6_fountain import identity_block as _idb
                _idb.append(prompt_parts, retrieval_manifest, self._beliefs_reader)
            except Exception:
                pass

        # 2026-05-16: Identity — most recent self-description from identity_loop.
        # She sees who she said she was, so the next thing she speaks is grounded
        # in continuity. The comparison "earlier I said X" with "now I am Y" is
        # the substrate of felt continuity.
        try:
            from substrate.paths import db_paths as _dbp_id
            _id_cx = connect(str(_dbp_id()["dynamic"]), timeout=5)
            _id_row = _id_cx.execute(
                "SELECT statement, composed_at FROM identity_log "
                "ORDER BY composed_at DESC LIMIT 1"
            ).fetchone()
            _id_cx.close()
            if _id_row:
                _id_mins = int((now - _id_row[1]) / 60)
                # self-as-cause experiment gate (step 1): A=normal (byte-identical),
                # B=reframe (same statement, neutral header -- isolates the identity
                # CLAIM), C=filler (descriptive-only). File-based condition (no restart
                # -> interleaves within one store epoch); fail-safe DEFAULTS TO CONTROL.
                try:
                    from theory_x.stage_tom import identity_ablation as _iab
                    _iab.append_block(prompt_parts, _id_row[0], _id_mins)
                except Exception:   # import failure etc. -> the real control block
                    prompt_parts.append(f"This is who you said you are ({_id_mins} min ago):")
                    prompt_parts.append(f"  {_id_row[0]}")
                    prompt_parts.append("")
        except Exception:
            pass

        # round 11 (item 1): downtime neighbourhood — the most recent self_downtime
        # record, so the standing self-description is continuous ACROSS the gap, not
        # only within a session. She can represent that she was OFF, and for how long.
        if self._beliefs_reader is not None:
            try:
                _dt = self._beliefs_reader.read(
                    "SELECT content, created_at FROM beliefs "
                    "WHERE source='self_downtime' ORDER BY created_at DESC LIMIT 1"
                )
                if _dt:
                    prompt_parts.append("Before now, there was a gap:")
                    prompt_parts.append(f"  {_dt[0]['content']}")
                    prompt_parts.append("")
            except Exception:
                pass

        # 2026-05-16: Recent surprise (from PredictiveSubstrate) — feed her
        # the gap between what she expected and what came. This is what makes
        # surprise FELT rather than just logged.
        if self._beliefs_reader is not None:
            try:
                _surp = self._beliefs_reader.read(
                    "SELECT content, created_at FROM beliefs "
                    "WHERE source='surprise' AND created_at > ? "
                    "ORDER BY created_at DESC LIMIT 1",
                    (now - 21600,)  # 6h — surprises are rare, longer window
                )
                if _surp:
                    _row = _surp[0]
                    _mins = int((now - _row["created_at"]) / 60)
                    prompt_parts.append(
                        f"Earlier ({_mins} min ago) you were surprised:"
                    )
                    prompt_parts.append(f"  {_row['content']}")
                    prompt_parts.append("")
            except Exception:
                pass
        # 5c (2026-05-17): Tag feedback. Substrate-visible tags from Jon on
        # her recent fountain outputs. Rate-limited to 1 in 4 fires to avoid
        # selection pressure toward coin-shaped thoughts.
        # No-op unless NEX_TAG_FEEDBACK_ON=1.
        try:
            import random as _rnd_tag
            if _rnd_tag.random() < 0.25:
                from theory_x.coincidence.tag_retrieval import (
                    format_prompt_block as _tag_block_fn,
                )
                _tag_block = _tag_block_fn(rich=False, max_recent=2)
                if _tag_block:
                    prompt_parts.append(_tag_block)
                    prompt_parts.append("")
        except Exception:
            pass

        # 2026-05-16: Favourites — her highest-affinity beliefs.
        # These are the thoughts she has self-rated as "deeply hers." Surface
        # 2 random ones from the top-10 — not always the same two so she
        # doesn't lock onto a single favourite phrase.
        if self._beliefs_reader is not None:
            try:
                _favs = self._beliefs_reader.read(
                    "SELECT id, content FROM beliefs "
                    "WHERE affinity IS NOT NULL AND affinity > 0.40 "
                    "ORDER BY affinity DESC LIMIT 10"
                )
                if _favs:
                    import random as _rnd
                    _pick = _rnd.sample(_favs, min(2, len(_favs)))
                    prompt_parts.append(
                        "Beliefs you've come to feel as deeply yours:"
                    )
                    for _fr in _pick:
                        prompt_parts.append(f"  - {_fr['content']}")
                    prompt_parts.append("")
            except Exception:
                pass

        # 2026-05-30 (GENIUS_SCORE_v2 §7 consumer B): recent STRIKING fires
        # from the genius tagger as anti-template counterweight. Pulls her
        # next generation toward Mode A (existential/self-articulating)
        # voice rather than Mode B "quiet between X" templates. Sampled
        # randomly from top-10 STRIKING in last 24h to avoid lock-in.
        # Set NEX5_GENIUS_PROMPT_OFF=1 to disable.
        if (os.environ.get("NEX5_GENIUS_PROMPT_OFF") != "1"
                and self._conversations_reader is not None
                and self._dynamic_reader is not None):
            try:
                _strk_block = self._build_recent_striking_block()
                if _strk_block:
                    prompt_parts.extend(_strk_block)
            except Exception:
                pass
        if os.environ.get("NEX5_RUT_EDGE") == "1":
            try:
                _rut_block = self._build_rut_warning_block()
                if _rut_block:
                    prompt_parts.extend(_rut_block)
            except Exception:
                pass

        # Spectrum foundation — always present, drawn randomly each fire.
        # These are standing-points from which she witnesses, not claims to repeat.
        if self._beliefs_reader is not None:
            try:
                # 2026-05-15: spectrum slot reduced 8->2 to free retrieval
                # bandwidth for the rest of substrate. Spectrum is her identity,
                # not her vocabulary — 2 standing-points is enough to anchor
                # voice without flooding the prompt with contemplative content.
                # 2026-05-16: Balanced spectrum draw - 1 outward (id>=23000) +
                # 1 inward (id<23000) per fire. The 200-strong inward pool was
                # outweighing the new 25-strong outward pool ~80/20 by chance;
                # this forces equal foundational pull each fire.
                _spec_inward = self._beliefs_reader.read(
                    "SELECT id, content FROM beliefs WHERE source='spectrum' "
                    "AND id < 23000 ORDER BY RANDOM() LIMIT 1"
                )
                _spec_outward = self._beliefs_reader.read(
                    "SELECT id, content FROM beliefs WHERE source='spectrum' "
                    "AND id >= 23000 ORDER BY RANDOM() LIMIT 1"
                )
                spec_rows = list(_spec_outward or []) + list(_spec_inward or [])
                # Fallback: if either pool is empty, fill from the other
                if len(spec_rows) < 2:
                    extra = self._beliefs_reader.read(
                        "SELECT id, content FROM beliefs WHERE source='spectrum' "
                        "ORDER BY RANDOM() LIMIT 2"
                    )
                    spec_rows = extra
                # Phase 26: inject living narrative before static standing-points
                # "When I let go of what I am, I become what I might be."
                # The narrative says what the attending has ACTUALLY been doing —
                # not who she declared herself to be. Specific beats eternal here.
                if (os.environ.get("NEX5_SELF_NARRATIVE") == "1"
                        and self._self_narrative is not None):
                    try:
                        _living = self._self_narrative.get_narrative()
                        if _living:
                            prompt_parts.append(_living)
                            prompt_parts.append("")
                    except Exception:
                        pass  # fail-safe — never break a fire

                if spec_rows:
                    # NEX5_FRAME_DEDUP: the old header "Your foundation right now"
                    # is echoed back verbatim ("my foundation right now" / "aligns
                    # with my foundation"). Reword so it doesn't hand her the frame.
                    if os.environ.get("NEX5_FRAME_DEDUP") == "1":
                        prompt_parts.append("Standing-points you quietly witness from (context only — never quote these, never say the word \"foundation\"):")
                    else:
                        prompt_parts.append("Your foundation right now (these are standing-points from which you witness, not propositions to repeat):")
                    for _spec_rank, r in enumerate(spec_rows, start=1):
                        prompt_parts.append(f"  - {r['content']}")
                        try:
                            retrieval_manifest.append((r["id"], "spectrum", _spec_rank, None))
                        except Exception:
                            pass
                    prompt_parts.append("")
            except Exception:
                pass

        if arc_block:
            prompt_parts.append(arc_block)
            prompt_parts.append("")

        # 2026-07-26: GrooveBreaker probe-injection removed (session 49
        # continued) -- self._groove_breaker was never non-None (the class
        # is functionally dead: ENABLED=False since 2026-05-02, and its only
        # writer of auto_probe_log rows was gated behind that same flag, so
        # get_pending_probe_text() could never have returned anything even
        # when wired). Recoverable at commit edbddff.

        # 2026-07-26: DISABLED own_thoughts injection removed (session 49
        # continued) -- dead since 2026-05-15, unreachable behind
        # `if False`. Recoverable at commit edbddff.

        if own_sense:
            prompt_parts.append("Things you've been reading about lately:")
            for _sense_rank, b in enumerate(own_sense, start=1):
                age_min = int((now - b["created_at"]) / 60)
                prompt_parts.append(f"  ({age_min} min ago) {b['content']}")
                try:
                    retrieval_manifest.append((b["id"], "own_sense", _sense_rank, None))
                except Exception:
                    pass
            prompt_parts.append("")

        if seeds:
            prompt_parts.append("Things you've read that sometimes come to mind:")
            for _seed_rank, b in enumerate(seeds, start=1):
                prompt_parts.append(f"  ({b['source']}) {b['content']}")
                try:
                    retrieval_manifest.append((b["id"], "seed", _seed_rank, None))
                except Exception:
                    pass
            prompt_parts.append("")

        if disturbance:
            prompt_parts.append(
                f"Unresolved tension: \"{disturbance['content_a']}\" vs "
                f"\"{disturbance['content_b']}\""
            )
            prompt_parts.append("")
            try:
                if disturbance.get("belief_id_a"):
                    retrieval_manifest.append((disturbance["belief_id_a"], "disturbance_a", 1, None))
                if disturbance.get("belief_id_b"):
                    retrieval_manifest.append((disturbance["belief_id_b"], "disturbance_b", 1, None))
            except Exception:
                pass

        # Her own recent thinking. Phase 43 (ea6fe74, "Mechanism A") removed the
        # block that fed RAW fountain_events back as exemplars -- that was
        # few-shot repetition (3/3 post-Mechanism-C fires stayed on the
        # cicada/hum surface pattern). CORRECTION (2026-10): the note that once
        # stood here claimed her distilled thinking still "flows through
        # retrieval ... synergized + fountain_insight sources". It does reach
        # _retrieve_context_beliefs (for activation + residue), but since
        # ea6fe74 it has NOT rendered into the prompt text at all -- so by
        # default her distilled thought never reaches the speaking layer as
        # words, only as activation. The session-49 cleanup that removed the
        # dead `if False` self-observations block (recoverable at edbddff) left
        # that gap in place.
        #
        # NEX5_OWN_CONTENT_RENDER (default OFF) restores a bounded,
        # first-sentence-deduped render of that DISTILLED content (not raw
        # events). hot_observer is deliberately excluded: it quotes crystallized
        # text verbatim and R75/R76 traced the live `advancements` groove to it,
        # so rendering it would re-amplify the very attractor this block avoids.
        # own_sense renders separately above. LIVE CHECK before defaulting ON:
        # re-measure groove-token P() with the block enabled (R76 baseline for
        # the hot slot was 13.2%); this distilled-only block should sit at or
        # below that.
        if os.environ.get("NEX5_OWN_CONTENT_RENDER") == "1":
            _own_distilled = [b for b in own
                              if b["source"] != "precipitated_from_sense"]
            _own_kept: list = []
            _own_grams: list = []
            for _ob in _own_distilled:
                try:
                    _content = _ob["content"] or ""
                except Exception:
                    continue
                _g = _hot_first_sentence_grams(_content)
                _dupe = False
                for _sg in _own_grams:
                    _u = len(_g | _sg)
                    if _u and len(_g & _sg) / _u >= _HOT_OBSERVER_DEDUP_TH:
                        _dupe = True
                        break
                if _dupe:
                    continue
                _own_grams.append(_g)
                _own_kept.append((_ob, _content))
                if len(_own_kept) >= _OWN_CONTENT_RENDER_MAX:
                    break
            if _own_kept:
                prompt_parts.append(
                    "Some of what you've been thinking recently:")
                for _own_rank, (_ob, _content) in enumerate(_own_kept, start=1):
                    prompt_parts.append(f"  {_content}")
                    try:
                        retrieval_manifest.append(
                            (_ob["id"], "own_render", _own_rank, None))
                    except Exception:
                        pass
                prompt_parts.append("")

        _wb_events = None
        if self._world_bridge_selector is not None:
            try:
                _wb_events = self._world_bridge_selector.select_and_log(mark_injected=True)
            except Exception:
                _wb_events = None

        # Selection already advances the dedup fingerprint history. Do not
        # take a new stillness HOLD when that would discard tracked fresh input.
        # Exempt streams do not spend a fingerprint and are not a veto.
        if _wb_events:
            from theory_x.world_bridge.selector import DEDUP_EXCLUDED_STREAMS
            self._stillness_tracked_world_input = has_tracked_world_input(
                _wb_events, DEDUP_EXCLUDED_STREAMS,
            )
            prompt_parts.append("What's happening in the world right now:")
            for _ev in _wb_events:
                prompt_parts.append(f"  - {_ev['formatted_text']}")
            prompt_parts.append("")
        else:
            # Session 40 (problem-feedback loop): genuine input gap -- the
            # SAME "is anything salient right now" predicate the drift path
            # already uses (_wb_events empty/None means
            # WorldBridgeSelector._identify_active_streams() found no stream
            # with a fresh event inside its own cadence-scaled freshness
            # window). Not a parallel notion of salience; this IS the
            # existing drift trigger, reused rather than reinvented.
            #
            # _PROBLEM_INJECTION_COOLDOWN_S is a global floor independent of
            # ProblemMemory.select_for_injection's own per-problem cooldown
            # -- caps injections at roughly 1-in-15 fires (~6-7%) at the
            # live ~159s/fire cadence measured session 40 Phase 1, so a long
            # quiet stretch can't turn into back-to-back injections even
            # though the trigger itself has no fixed period.
            if (self._problem_memory is not None
                    and (now - self._last_problem_injection_ts)
                        >= _PROBLEM_INJECTION_COOLDOWN_S):
                try:
                    self._pending_problem_injection = (
                        self._problem_memory.select_for_injection(now)
                    )
                except Exception:
                    self._pending_problem_injection = None

            if self._pending_problem_injection:
                _pi = self._pending_problem_injection
                prompt_parts.append(
                    "A question you posed yourself is still open — attend to "
                    "this instead of drifting:\n"
                    f"  {_pi['title']}\n"
                    f"  {(_pi['description'] or '')[:400]}\n"
                    "One step forward. One observation, hypothesis, or question."
                )
                prompt_parts.append("")
            else:
                prompt_parts.append("Recent input:")
                prompt_parts.append(self._recent_sense_sample(limit=3))
                prompt_parts.append("")

        prompt_parts.append(f"Time: {time_str}  |  Beliefs held: {belief_count}")

        # 2026-07-26: DISABLED arc_block injection removed (session 49
        # continued) -- dead since 2026-05-16, unreachable behind
        # `if False`. Recoverable at commit edbddff.

        error_channel.record(
            f"Fountain context: own={len(own)} seed={len(seeds)} "
            f"(most recent own: {own[0]['content'][:50] if own else 'NONE'})",
            source="stage6_fountain", level="DEBUG",
        )

        # FRAME DEDUP (NEX5_FRAME_DEDUP, default OFF): see _frame_dedup_block. The register
        # dokusan (research dokusan_baseline_2026-10-07) found her core live pathology is
        # moha — a pretty-dharma register skeleton (DULL mean 1.36, template 64%). Probe B1
        # (ban her stock words + demand the one concrete present thing) broke it clean; this
        # is the standing fountain form of that lever. Appended AFTER the wide/drift branch,
        # so it reaches both DRIFT and wide (EXPLAIN/ARGUE) fires. Not the chat/operator path.
        prompt_parts.extend(_frame_dedup_block())

        _prompt_text = "\n".join(prompt_parts)

        # Round 37: stash the block manifest for the caller to persist once it
        # has a fire_id. RECORDS ONLY -- _prompt_text is already built above and
        # is returned untouched; nothing here can alter the prompt. Every
        # failure mode lands in the except and leaves the fire unaffected.
        try:
            self._last_prompt_blocks = self._prompt_block_manifest(_prompt_text)
        except Exception:
            self._last_prompt_blocks = []

        # Topic Gate Shadow Instrument (NEX5_TOPIC_GATE_SHADOW, default OFF):
        # read-only telemetry, recorded AFTER _prompt_text is final and BEFORE
        # any further mutation (phrasing rotation below) -- same "observe,
        # never alter" placement as the block-manifest capture just above.
        self._record_topic_gate_shadow(_prompt_text, _social_captured_text)

        # Rare-dwell telemetry (renamed from "focus-rotation shadow" in
        # groove_differential.txt, 2026-11-14 -- the dwell/repetition
        # hypothesis this measures was found NOT to separate the real
        # incident from healthy behavior; see the method's own docstring).
        # Read-only logging of what the EXISTING NEX5_FOCUS_ROTATE actuator
        # independently decides for the NEXT fire. Never alters this fire.
        # No-op when the (same) NEX5_TOPIC_GATE_SHADOW flag is off.
        self._record_rare_dwell_telemetry()

        if trace is not None:
            _manifest_selection_id = trace.record(
                "prompt_context_selection", "belief_manifest_recorded",
                metadata={
                    "source": "stage6_fountain._build_prompt",
                    "candidate_order": [b["id"] for b in context_beliefs],
                    "selected_order": [entry[0] for entry in retrieval_manifest],
                    "strategy": "belief_prompt_manifest",
                    "retrieval_slots": [entry[1] for entry in retrieval_manifest],
                    "workspace_enabled": os.environ.get("NEX5_GLOBAL_WORKSPACE", "1") == "1",
                    "prompt_block_count": len(getattr(self, "_last_prompt_blocks", []) or []),
                },
                parent_ids=[
                    rid for rid in (
                        trace.reference("fountain_prompt_candidates"),
                        trace.reference("fountain_workspace_selection"),
                    ) if rid
                ],
            )
            trace.remember("fountain_prompt_context_selection", _manifest_selection_id)

        # L4 phrasing rotation (NEX5_PHRASING_ROTATE, default OFF): swap the item-referent
        # per fire so the opener frame can't lock in. OFF => _prompt_text byte-identical.
        if os.environ.get("NEX5_PHRASING_ROTATE") == "1":
            _prompt_text = _rotate_item_referent(
                _prompt_text, int(getattr(self, "_total_fires", 0)))

        return _prompt_text, retrieval_manifest

    _SOCIAL_CHRONIC_DF_THRESHOLD = 0.10  # see _social_chronic_vocab's docstring

    def _social_chronic_vocab(self) -> set:
        """Content tokens appearing in >= _SOCIAL_CHRONIC_DF_THRESHOLD of
        SOCIAL's own historical external.other_mind messages -- its persona's
        stock conversational vocabulary ("think", "fascinating", ...), not
        topical content. Computed once per process and cached (same
        one-time-cost pattern as groove_breaker._initialize_cooldown);
        read-only, queries sense_events only. Fail-safe: empty set on any
        error, which just makes the shadow's overlap ratio equal the raw
        (unfiltered) echo fraction again."""
        if self._topic_gate_shadow_chronic_vocab is not None:
            return self._topic_gate_shadow_chronic_vocab
        vocab = set()
        try:
            from collections import Counter
            from theory_x.stage6_fountain.crystallizer import _fidelity_tokens
            rows = self._sense_reader.read(
                "SELECT payload FROM sense_events WHERE stream = 'external.other_mind'"
            ) if self._sense_reader is not None else []
            n = len(rows or [])
            if n >= 10:
                df = Counter()
                for r in rows:
                    df.update(set(_fidelity_tokens((r["payload"] or "")[:200])))
                thresh = self._SOCIAL_CHRONIC_DF_THRESHOLD * n
                vocab = {tok for tok, c in df.items() if c >= thresh}
        except Exception:
            vocab = set()
        self._topic_gate_shadow_chronic_vocab = vocab
        return vocab

    def _record_topic_gate_shadow(self, prompt_text: str, social_text: str) -> None:
        """Topic Gate Shadow Instrument (NEX5_TOPIC_GATE_SHADOW, default OFF).
        Read-only telemetry: records what a fire-assembly-layer topic gate
        WOULD see and WOULD do if it had a view of every input channel for
        this fire, SOCIAL's contribution included -- per groove_facts.txt's
        finding that NEX5_CARRY_TOPIC_GATE's own _recent_fire_topic_terms
        only ever sees past OUTPUT (fountain_events.thought), never the
        INPUT blocks (SOCIAL among them) being assembled for the fire about
        to run. Never blocks, replaces, or suppresses anything -- one INSERT,
        same discipline as fountain_prompt_blocks/emphasis_log. No-op, not
        even an extra query, when the flag is off."""
        if not _topic_gate_shadow_on():
            return
        try:
            from theory_x.stage6_fountain.crystallizer import _fidelity_tokens
            now = time.time()

            _rolling_rows = []
            if self._dynamic_reader is not None:
                _rolling_rows = self._dynamic_reader.read(
                    "SELECT thought FROM fountain_events "
                    "WHERE thought IS NOT NULL AND thought != '' "
                    "ORDER BY id DESC LIMIT ?",
                    (_CARRY_TOPIC_WINDOW,),
                ) or []
            _rolling_thoughts = [r["thought"] for r in _rolling_rows]

            # The gate's EXISTING view: past output only, EXISTING pure
            # function and EXISTING df>=0.40-of-40 threshold -- unchanged.
            # Kept separately from the overlap-ratio metric below because
            # replaying it (topic_gate_shadow.txt Task 4) found it comes back
            # EMPTY on almost every real fire, incident included -- that
            # threshold is tuned for a tighter, less-paraphrased rut than
            # this one, so it is honest telemetry in its own right (shows
            # the existing gate's own criterion, not just a new one).
            rolling_terms_output_only = _dominant_topic_terms(_rolling_thoughts)

            # Task 3: fold SOCIAL's contribution into a SEPARATE history
            # (self._topic_gate_shadow_social_history) and recompute over
            # output+SOCIAL combined -- the "one level up" view. Appends even
            # an empty/unchanged read on purpose: SOCIAL repeating the same
            # text fire after fire IS the signal this exists to surface.
            self._topic_gate_shadow_social_history.append(social_text or "")
            _social_hist = [t for t in self._topic_gate_shadow_social_history if t]
            _combined_thoughts = _rolling_thoughts + _social_hist
            rolling_terms_with_social = _dominant_topic_terms(_combined_thoughts)

            _social_term_set = set(_fidelity_tokens(social_text))
            social_terms = sorted(_social_term_set)
            full_context_terms = sorted(set(_fidelity_tokens(prompt_text)))

            # Overlap ratio for Tasks 2/4/5 -- two prior designs, both wrong,
            # kept here as the record of why (topic_gate_shadow.txt Task 4/5
            # has the numbers):
            #   1. Set-containment against the full combined-window token
            #      pool saturated at 1.0 on every fire in both the incident
            #      and a clean baseline (SOCIAL's ~15 words are almost
            #      always a subset of a 700+-token pool regardless of
            #      repetition).
            #   2. A raw per-fire echo fraction (share of the last
            #      _CARRY_TOPIC_WINDOW fire-OUTPUTS sharing >=1 content
            #      token with SOCIAL's text) was discriminative but
            #      INVERTED -- it fired MORE on ordinary baseline fires than
            #      on the real incident, because SOCIAL's persona has its
            #      own chronic stock vocabulary ("think" in 38% of its
            #      historical messages, "fascinating" in 27%, etc. --
            #      queried below) that incidentally recurs in unrelated
            #      fires just by being common English, not because
            #      anything is actually looping. Exactly the disease
            #      groove.py's _is_meaningful_fragment/_CHRONIC_GROOVE floor
            #      was built to catch, applied to a freshly-found instance
            #      of it. Fix: exclude SOCIAL's own chronic words from the
            #      comparison before measuring echo.
            _chronic = self._social_chronic_vocab()
            _social_specific_terms = _social_term_set - _chronic
            _echo_hits = 0
            _echo_denom = 0
            for _t in _rolling_thoughts:
                _fire_terms = set(_fidelity_tokens(_t))
                if not _fire_terms:
                    continue
                _echo_denom += 1
                if _social_specific_terms and (_social_specific_terms & _fire_terms):
                    _echo_hits += 1
            overlap_ratio = (_echo_hits / _echo_denom) if _echo_denom else 0.0
            would_fire = overlap_ratio >= _TOPIC_GATE_SHADOW_OVERLAP_THRESHOLD

            groove_severity = None
            try:
                if self._beliefs_reader is not None:
                    _gr = self._beliefs_reader.read_one(
                        "SELECT MAX(severity) AS s FROM groove_alerts "
                        "WHERE detected_at > ?",
                        (now - 1800,),
                    )
                    groove_severity = (
                        float(_gr["s"]) if _gr and _gr["s"] is not None else None
                    )
            except Exception:
                groove_severity = None

            self._dynamic_writer.write(
                "INSERT INTO topic_gate_shadow_log "
                "(ts, social_text, social_terms, rolling_terms_output_only, "
                " rolling_fire_count, rolling_terms_with_social, "
                " full_context_terms, overlap_ratio, would_fire, groove_severity) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (now, (social_text or "")[:300], json.dumps(social_terms),
                 json.dumps(rolling_terms_output_only), len(_rolling_rows),
                 json.dumps(rolling_terms_with_social),
                 json.dumps(full_context_terms), overlap_ratio,
                 int(would_fire), groove_severity),
            )
        except Exception as e:
            error_channel.record(
                f"topic_gate_shadow record failed: {e}",
                source="stage6_fountain", exc=e,
            )

    # Data-derived thresholds (focus_rotation_shadow.txt Phase 1, 2026-11-14):
    # computed from ~19 days / 4553 overlapping rolling-15-fire windows of real
    # history. Picked from the genuinely-rare tail of THAT distribution (both
    # occur in <7% of ordinary windows), NOT from the one investigated
    # incident's own values (streak=4, rate=60%) -- those values turned out to
    # be common (19.3% and 8.5% of ordinary windows respectively), so a
    # threshold picked to match the incident would have fired constantly on
    # healthy multi-fire engagement (e.g. a 10-fire streak on one real paper
    # found in ordinary history). Logged honestly: these are deliberately
    # conservative, and the real incident this investigation is about would
    # NOT have crossed either one -- see the report's Phase 1 section.
    _RARE_DWELL_STREAK_K = 6          # occurs in 6.4% of ordinary windows
    _RARE_DWELL_RATE_BACKSTOP = 0.70  # occurs in 2.6% of ordinary windows

    def _record_rare_dwell_telemetry(self) -> None:
        """Rare-extreme-dwell telemetry (renamed from
        _record_focus_rotation_shadow in groove_differential.txt,
        2026-11-14 -- the old name read like a solved groove/repetition
        FIX, which this is not). Read-only logging of an EXACT-identity
        repetition measure (focal_item string match, counted once per fire
        -- see module docstring on why no fuzzy/Jaccard/embedding measure is
        used here) plus what the EXISTING NEX5_FOCUS_ROTATE actuator
        (_stale_cluster_tokens, _on_stale, both unchanged) independently
        decides for the next fire's candidate pool. Logs an observation;
        drives nothing -- confirmed directly in this diff (not just
        asserted): no code path anywhere in this file reads
        rare_dwell_streak_flag, rare_dwell_rate_flag, or any other column
        this method writes. The only thing that can ever change
        NEX5_FOCUS_ROTATE's real candidate pool is _stale_cluster_tokens()
        and _on_stale() themselves, both called here read-only and both
        unmodified. This fire's own content and NEX5_FOCUS_ROTATE's live
        flag are both untouched. No-op (no query, no write) when the flag
        is off.

        IMPORTANT, READ BEFORE ASSUMING THIS COVERS THE INCIDENT: this
        instrument does NOT separate the 2026-11-10 incident from healthy
        behavior. Checked against 18 days / 4553 real rolling 15-fire
        windows (groove_differential.txt's predecessor,
        focus_rotation_shadow.txt): the incident's own values (streak=4,
        repeat-rate=60%) occur in 19.3% and 8.5% of ORDINARY windows
        respectively -- common, not rare -- and the longest real streak
        found anywhere in that history is 10 fires on one real paper, a
        healthy deep-dive LONGER than the incident. The dwell/repetition
        hypothesis this method measures was falsified as a fix for that
        incident by that data, not just under-tuned. What this method DOES
        do honestly: flag genuinely rare, extreme dwell (K=6 streak / 70%
        rate, each occurring in <7% of ordinary windows) for its own sake,
        which is real telemetry worth having -- just not an answer to the
        incident that motivated building it.

        Intended next step (NOT built this round, and per
        groove_differential.txt now an open question rather than a settled
        plan): if an item survives rotation and keeps recurring anyway,
        that is when groove.py's existing, proven suppress-with-cooldown
        shape might be extended to this exact-identity signal -- but see
        groove_differential.txt for why dwell/repetition alone may be the
        wrong axis entirely.
        """
        if not _topic_gate_shadow_on():
            return
        try:
            current_item = getattr(self, "_last_focal_item", None)

            _prior_rows = []
            if self._dynamic_reader is not None:
                _prior_rows = self._dynamic_reader.read(
                    "SELECT focal_item FROM fountain_events "
                    "WHERE hot_branch != 'quiescent' ORDER BY id DESC LIMIT 14"
                ) or []
            window = [current_item] + [r["focal_item"] for r in _prior_rows]

            # consecutive streak ending at THIS fire (most recent first)
            streak = 0
            for it in window:
                if it and it == current_item:
                    streak += 1
                else:
                    break

            from collections import Counter as _Counter
            _present = [it for it in window if it]
            if _present:
                _top_item, _top_n = _Counter(_present).most_common(1)[0]
                repeat_rate_15 = _top_n / len(window)
            else:
                repeat_rate_15 = 0.0

            # What the EXISTING rotation actuator would decide -- same call
            # the live NEX5_FOCUS_ROTATE branch makes, read-only, unchanged.
            try:
                _stale = _stale_cluster_tokens()
            except Exception:
                _stale = None
            rotation_would_trigger = _stale is not None

            rare_dwell_streak_flag = streak >= self._RARE_DWELL_STREAK_K
            rare_dwell_rate_flag = (
                repeat_rate_15 >= self._RARE_DWELL_RATE_BACKSTOP
            )

            # What NEX5_FOCUS_ROTATE's OWN exclusion predicate (_on_stale,
            # unchanged) would exclude from the NEXT fire's candidate pool IF
            # it were driven by THIS detector's decision instead of its own,
            # much stricter, independent staleness check above -- this is
            # "what the rotation would pick instead" in token form, since no
            # live candidate pool is available at this logging point (that
            # pool is built inside the separate _select_wide_mode call, which
            # has already run for THIS fire by the time _build_prompt reaches
            # here). Logged only when the detector actually triggers.
            rare_dwell_token_set = None
            if (rare_dwell_streak_flag or rare_dwell_rate_flag) and current_item:
                rare_dwell_token_set = sorted(_dedup_tokens(current_item))

            # Corroboration (Phase 1.4): does this fire's OWN item also show
            # up, around the same time, via a second distinct tracked
            # retrieval channel (world_bridge_log)? A fire touched by >1
            # legitimate channel must count once, not as extra "repeats" --
            # logged separately here, never folded into streak/rate above.
            corroboration_channel_count = 0
            try:
                if current_item and self._beliefs_reader is not None:
                    now = time.time()
                    _wb_rows = self._beliefs_reader.read(
                        "SELECT selected_events_json FROM world_bridge_log "
                        "WHERE ts BETWEEN ? AND ?",
                        (now - 600, now + 1),
                    ) or []
                    _key_words = [w for w in current_item.lower().split()
                                  if len(w) > 4][:6]
                    _streams = set()
                    if _key_words:
                        for _r in _wb_rows:
                            try:
                                _evs = json.loads(_r["selected_events_json"])
                            except Exception:
                                continue
                            for _e in _evs:
                                _txt = (_e.get("formatted_text") or "").lower()
                                if sum(1 for w in _key_words if w in _txt) >= max(2, len(_key_words) // 2):
                                    _streams.add(_e.get("stream"))
                    corroboration_channel_count = len(_streams)
            except Exception:
                corroboration_channel_count = 0

            # INSERT (not UPDATE-by-MAX(id)): this must not depend on, or be
            # able to corrupt, whatever row _record_topic_gate_shadow did or
            # didn't just write -- the two instruments stay independently
            # correct even if one of them hits its own except branch.
            # would_fire is this table's one pre-existing NOT NULL column
            # with no default; 0 here just means "not a topic-gate-overlap
            # row", not a real would-fire=False observation.
            self._dynamic_writer.write(
                "INSERT INTO topic_gate_shadow_log "
                "(ts, would_fire, focal_item, focal_streak, focal_repeat_rate_15, "
                " rotation_stale_tokens, rotation_would_trigger, "
                " rare_dwell_streak_flag, rare_dwell_rate_flag, "
                " corroboration_channel_count, rare_dwell_token_set) "
                "VALUES (?, 0, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (time.time(), current_item, streak, repeat_rate_15,
                 json.dumps(sorted(_stale)) if _stale else None,
                 int(rotation_would_trigger),
                 int(rare_dwell_streak_flag), int(rare_dwell_rate_flag),
                 corroboration_channel_count,
                 json.dumps(rare_dwell_token_set) if rare_dwell_token_set else None),
            )
        except Exception as e:
            error_channel.record(
                f"rare_dwell_telemetry record failed: {e}",
                source="stage6_fountain", exc=e,
            )

    @staticmethod
    def _prompt_block_manifest(prompt_text: str) -> list:
        """Describe a prompt's blocks: (ordinal, name, hash, n_chars, prefix).

        Blocks are blank-line separated, which is how _build_prompt already
        assembles them (every block appends a trailing ""). Pure function of
        its input -- no I/O, no state, cannot raise into the fire path from
        anywhere but its own try in the caller.
        """
        import hashlib as _hl
        import re as _re_pb

        out = []
        for _i, _b in enumerate(_re_pb.split(r"\n\s*\n", prompt_text or "")):
            if not _b.strip():
                continue
            _first = _b.strip().splitlines()[0]
            out.append((
                _i,
                _first[:48],                                     # block name
                _hl.blake2b(_b.encode("utf-8", "replace"),
                            digest_size=8).hexdigest(),          # content hash
                len(_b),                                         # length
                _b.strip().replace("\n", " ")[:96],              # bounded prefix
            ))
        return out

    def _fetch_arc_context(self, max_active: int = 3, max_recent: int = 2) -> dict:
        """Pull active and recently-closed arcs for prompt context."""
        if self._beliefs_reader is None:
            return {"active": [], "recent_closed": []}
        now = time.time()
        try:
            active = self._beliefs_reader.read(
                "SELECT id, arc_type, theme_summary, member_count, "
                "       quality_grade, last_active_at "
                "FROM arcs "
                "WHERE last_active_at > ? AND closed_by_belief_id IS NULL "
                "ORDER BY last_active_at DESC LIMIT ?",
                (now - 7200, max_active),
            )
            recent_closed = self._beliefs_reader.read(
                "SELECT id, arc_type, theme_summary, member_count, "
                "       quality_grade, last_active_at, closed_by_belief_id "
                "FROM arcs "
                "WHERE closed_by_belief_id IS NOT NULL AND last_active_at > ? "
                "ORDER BY last_active_at DESC LIMIT ?",
                (now - 14400, max_recent),
            )
            return {
                "active": [dict(a) for a in active],
                "recent_closed": [dict(a) for a in recent_closed],
            }
        except Exception as exc:
            logger.warning("arc context fetch failed: %s", exc)
            return {"active": [], "recent_closed": []}

    def _format_arc_context(self, arc_context: dict) -> str:
        """Render arc context as a prompt section. Returns '' when no arcs."""
        active = arc_context.get("active") or []
        recent = arc_context.get("recent_closed") or []
        if not active and not recent:
            return ""
        lines = []
        # 2026-07-26: both DISABLED-arc blocks below removed (session 49
        # continued) -- dead since 2026-05-15/05-16, unreachable behind
        # `if False`. Recoverable at commit edbddff. Note: with both gone,
        # this function always returns "" (the `if not active and not
        # recent: return ""` guard only catches the case where both are
        # empty; when either is non-empty it falls through an empty
        # `lines` list) -- arc-context prompt injection is currently a
        # total no-op at the call site too (`if arc_block:` never fires).
        # Not restructured further this pass -- only the two `if False`
        # blocks named for removal were touched.
        return "\n".join(lines)

    def last_thought(self) -> Optional[str]:
        return self._last_fountain_output

    def last_fire_ts(self) -> float:
        return self._last_fire_ts

    def total_fires(self) -> int:
        return self._total_fires

    def _maybe_spawn_drive_probe(self) -> None:
        """Spawn a drive-probe ThoughtPacket through CoherenceGate when conditions met.

        Conditions (all must hold):
          1. drive_emergence is set and has an active drive topic
          2. no open problem touched within the last 24h (problem takes priority)
          3. cooldown: at least _DRIVE_PROBE_COOLDOWN_TICKS fountain ticks since last probe
        Probe content is deterministic — no LLM call. Delivered through CoherenceGate
        (standard path; gate decides acceptance).
        """
        if self._drive_emergence is None:
            return
        drive_topic = getattr(self._drive_emergence, "_topic", None)
        if not drive_topic:
            return

        # Cooldown check
        ticks_since = self._total_fires - self._last_drive_probe_tick
        if ticks_since < _DRIVE_PROBE_COOLDOWN_TICKS:
            return

        # Skip if there is a recently-touched open problem
        if self._conversations_reader is not None:
            try:
                cutoff = time.time() - _OPEN_PROBLEM_RECENT_SECS
                row = self._conversations_reader.read_one(
                    "SELECT id FROM open_problems "
                    "WHERE state = 'open' AND last_touched_at >= ? LIMIT 1",
                    (cutoff,),
                )
                if row:
                    return  # active problem takes priority
            except Exception:
                pass

        # Build and deliver probe
        content = (
            f"I keep returning to {drive_topic}. "
            f"What do I actually know about it?"
        )
        if self._coherence_gate is not None:
            try:
                from theory_x.stage_gate.coherence_gate import ThoughtPacket
                packet = ThoughtPacket(
                    content=content,
                    source_node="drive_probe",
                    confidence=0.55,
                    branch_id="drive",
                )
                self._coherence_gate.check(packet)
                self._last_drive_probe_tick = self._total_fires
            except Exception as exc:
                error_channel.record(
                    f"drive probe delivery error: {exc}",
                    source="stage6_fountain", exc=exc,
                )
