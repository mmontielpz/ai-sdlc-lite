# Plumb — Brand Name & SVG Identity Proposal

**Status:** Proposal / Handoff (no live website assets, package names, or CLI commands have been modified yet)
**Baseline SHA:** `b04e3d0c120c1221af7a943eedae3e2a9aae8167`
**Date:** 2026-12-01

---

## Why this proposal exists (Handoff Context)

The current working name **AI-SDLC Lite** creates unnecessary friction for adoption and communication:

1. **Acronym fatigue:** Seven syllables (`A-I-S-D-L-C Lite`) reads like a corporate compliance standard rather than a crisp developer methodology and offline CLI.
2. **"Lite" undersells the engineering:** The project's actual philosophy—**Bound → Observe → Verify (BOV)**, **Minimum Sufficient Intelligence (MSI)**, two human gates, hardened zero-dependency Git verification, and fail-closed evidence contracts—is *lean and rigorous*, not a cut-down edition of something larger.
3. **PyPI collision:** As noted in [README.md](../../../../README.md), `ai-sdlc` is already occupied on PyPI by an unrelated project.

### Why **Plumb**
A **plumb line** is the simplest deterministic verification tool in engineering—zero magic, zero inference, just objective vertical truth about whether real work stayed inside the line. It aligns naturally with:
- **MSI (`L0` first):** deterministic tools before LLM reasoning.
- **Honest security boundaries:** an inspection/measurement instrument rather than a claimed sandbox ([SECURITY.md](../../../../SECURITY.md)).
- **Short CLI ergonomics:** `plumb baseline`, `plumb verify`, `plumb init`, `plumb seal`.

*(Note: A trademark search and live PyPI / npm / GitHub org / domain availability check have NOT been performed yet and remain an open prerequisite before public publication.)*

---

## 1. Visual Preview

![Plumb SVG Brand Proposals](./plumb-preview-board.svg)

| Option | Concept | Best Fit |
| :--- | :--- | :--- |
| **Option 1 (Recommended)** | **Bounded Plumb** — Scope brackets `[ ]` + top Gate 1 pin + taut plumb cord + faceted teal bob | Preserves continuity with the existing `[✓]` mark and `.bl`/`.br` entrance animation while visually encoding **Bound · Observe · Verify**. |
| **Option 2** | **Two-Gate Plumb** — Horizontal Gate 1 datum bar + split Gate 2 acceptance plane with bob apex dropping into the notch | Highlights the **two-gate exact-SHA** mental model if horizontal gate framing is preferred over side brackets. |
| **Option 3** | **Split-Facet Plumb** — Standalone faceted bob bisected along the vertical true line (ink left / teal right) | Boldest unframed silhouette for an app icon or CLI badge if brackets are retired altogether. |

---

## 2. Design Reasoning (Option 1: Bounded Plumb)

Every element in the `32×32` integer grid maps directly to a core concept in the framework:

1. **Left & Right Scope Brackets (`.bl`, `.br`) → Bound**
   - Preserves the `4px` structural stroke weight of the existing `[✓]` brackets on a `32×32` grid, snapping cleanly to `2px` pixels at `16×16` favicon size and balancing visually beside `Inter` SemiBold wordmark lettering.
   - Communicates explicit file and authority scope (`allowed_paths`, `protected_paths`) without falsely implying a closed cage or OS sandbox.
2. **Top Anchor Pin (`.pin`, `4×4` centered at `x=14..18, y=2..6`) → Gate 1 & Baseline**
   - Aligned flush with the top edge of both brackets (`7px arm · 5px gap · 4px pin · 5px gap · 7px arm`).
   - Represents the owner pinning the immutable baseline SHA before agent work begins.
3. **Taut Vertical Cord (`.line`, `stroke-width="2"`) → Observe / MSI**
   - Drops straight from `(16, 6)` to `(16, 12)` with `pathLength="1"` for single-pass CSS draw animation in [motion.css](../../../../website/src/styles/motion.css).
4. **Faceted Teal Plumb Bob (`.bob`, `M13 12h6l3 4-6 14-6-14z`) → Verify & Gate 2**
   - Uses the repository's verification teal (`#14B8A6` dark / `#0F766E` light), matching `--tone-verify` in [theme.css](../../../../website/src/styles/theme.css).
   - Its apex lands flush on `y=30` (the bottom datum of the brackets), symbolizing convergence onto one **exact candidate SHA** for Gate 2 human acceptance.
   - Maintains `4px` horizontal clearance from the bracket walls and `5px+` clearance from the bottom arms for clean legibility at `16×16` and in 1-color monochrome.

### Proposed Motion Choreography (`website/src/styles/motion.css`)
Single-pass entrance (`prefers-reduced-motion: no-preference`, no looping):
1. **Bound (`0–550ms`):** `.bl` and `.br` slide inward; `.pin` fades in at the top datum.
2. **Observe (`350–650ms`):** `.line` draws downward (`stroke-dashoffset: 1 → 0`).
3. **Verify (`550–900ms`):** `.bob` settles cleanly `3px` downward into static rest.

---

## 3. Industry Differentiation

| Industry Trope | Typical Signal | Why Plumb Rejects It |
| :--- | :--- | :--- |
| **4-point sparkles / starbursts** | Generative AI magic | Plumb's verifier makes **zero model calls**; a plumb line signals deterministic physics rather than prompt unpredictability. |
| **Brains / neural graphs / mascots** | Black-box autonomous AI | Conflicts with **Minimum Sufficient Intelligence (MSI)** and explicit human ownership at Gate 1 and Gate 2. |
| **Shields / padlocks / fortresses** | Runtime sandboxing / WAF | [SECURITY.md](../../../../SECURITY.md) explicitly states `verify` is post-execution detection, not confinement. A measuring instrument is honest; a shield overpromises. |
| **Infinity loops / circular DevOps arrows** | Endless automated pipelines | Plumb operates on **bounded, discrete increments** with explicit start (Gate 1) and stop (Gate 2) points. |

---

## 4. Included Drop-In SVG Assets (Option 1)

All files in this directory are verified to comply with [brand.mjs](../../../../website/src/lib/brand.mjs) (strict uppercase hex `#F1F5F9` and `#14B8A6` in `symbol-on-dark.svg` so inline theme-variable replacement works automatically) and [brand-png.mjs](../../../../website/scripts/brand-png.mjs) (`viewBox="0 0 32 32"`):

- [`symbol-on-dark.svg`](./symbol-on-dark.svg)
- [`symbol-on-light.svg`](./symbol-on-light.svg)
- [`symbol-white.svg`](./symbol-white.svg)
- [`symbol-black.svg`](./symbol-black.svg)
- [`favicon.svg`](./favicon.svg)
- [`plumb-preview-board.svg`](./plumb-preview-board.svg)

### Alternate Symbols (if Option 2 or Option 3 is selected)

**Option 2 — Two-Gate Plumb (`symbol-on-dark.svg`):**
```xml
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="32" height="32" role="img" aria-label="Plumb"><path class="g1" d="M4 3h24v3H4z" fill="#F1F5F9"/><path class="g2" d="M4 26h8v3H4zM20 26h8v3h-8z" fill="#F1F5F9"/><path class="line" pathLength="1" d="M16 6v5" fill="none" stroke="#14B8A6" stroke-width="2"/><path class="bob" d="M12 11h8l3 4-7 13-7-13z" fill="#14B8A6"/></svg>
```

**Option 3 — Split-Facet Plumb (`symbol-on-dark.svg`):**
```xml
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="32" height="32" role="img" aria-label="Plumb"><rect class="pin" x="11" y="2" width="10" height="3" fill="#F1F5F9"/><rect class="line" x="15" y="5" width="2" height="5" fill="#F1F5F9"/><path class="bob-l" d="M16 10h-5l-4 5 9 15z" fill="#F1F5F9"/><path class="bob-r" d="M16 10h5l4 5-9 15z" fill="#14B8A6"/></svg>
```

---

## 5. Open Decisions & Next Steps (Continuation Checklist)

Before implementing the brand swap in a follow-up PR:

1. **Owner decisions to record** (see [OWNER_DECISION_AMENDMENTS.md](../../OWNER_DECISION_AMENDMENTS.md)):
   - Confirm final name (**Plumb**) after checking PyPI, npm, GitHub org/repo, domain, and trademark availability.
   - Select SVG direction: **Option 1 (Bounded Plumb — recommended)**, **Option 2 (Two-Gate Plumb)**, or **Option 3 (Split-Facet Plumb)**.
   - Decide wordmark lockup: standalone `Plumb` (`Inter` SemiBold `600`, outlined paths) vs. `Plumb` + muted secondary tag.
   - Decide migration phasing: **PR A** = website brand assets only vs. **PR B** = CLI/package/repo rename (`ai-sdlc-lite` → `plumb`).
2. **Implementation steps for Website Brand PR (run in an environment with Node 24 + Playwright):**
   - Copy chosen SVGs into `website/public/brand/` (`symbol-{on-dark,on-light,white,black}.svg`, `favicon.svg`).
   - Generate outlined `wordmark-{on-dark,on-light,white,black}.svg` from `@fontsource-variable/inter` keeping `viewBox="0 0 W 32"` (required by [brand-png.mjs](../../../../website/scripts/brand-png.mjs)).
   - Update logo entrance selectors in [motion.css](../../../../website/src/styles/motion.css) (`.logo .line`, `.logo .pin`, `.logo .bob`).
   - Run `cd website && node scripts/brand-png.mjs` to regenerate all PNG downloads, favicons (`16`, `32`, `180`), and `website/public/social-card.png`.
   - Update brand documentation in [website/README.md](../../../../website/README.md) and the brand assets page.
   - Verify with `cd website && npm run check`.
