# Use Case: Website Engineering (Static Docs, Brand Assets & Accessibility)

*Select alongside [quality-and-security.md](../practices/quality-and-security.md) and [reliability-and-devops.md](../practices/reliability-and-devops.md) when modifying static sites, documentation, brand assets, or UI.*

## Core Principles

- **Reuse existing structure & components:** Prefer updating existing Astro/Starlight pages, canonical readers (`src/lib/canonical.mjs`), and CSS tokens over redesigning layouts or adding npm dependencies.
- **Single source of truth for claims:** Read versions, commands, and compatibility records from repository files at build time; never publish unmeasured performance, cost, or qualification claims.
- **Accessible & self-contained by default:** Respect `prefers-reduced-motion`, dark/light contrast (WCAG 2.2 AA), semantic HTML, zero external analytics/origins, and explicit third-party logo attributions.
- **Preserve approved visual assets:** Keep name-independent mascots, symbols, and favicons untouched unless explicitly authorized; regenerate only affected wordmarks or social previews from deterministic scripts (`scripts/brand-png.mjs`).

## Verification & CI Triage (Lessons from PR #65 & PR #66)

1. **Local deterministic checks:** Run `npm run build`, `npm run check:static` (base paths, links, canonical excerpts, claims, colors), and `npm run check:html` (`html-validate "dist/**/*.html"`).
2. **Multi-engine browser checks:** Verify accessibility (`@axe-core/playwright`), downloads, and responsive rendering across Chromium, Firefox, and WebKit (`npm run check:browser` / CI `website` job).
3. **CI infrastructure vs. product triage:** Uncached `playwright install --with-deps` in CI can stall on upstream Ubuntu APT mirrors before tests run. Confirm from job logs whether failure occurred during APT install vs. test execution; perform **one bounded rerun of failed jobs only** before proposing any workflow change. Never skip browser tests or add `continue-on-error`.

## Common Failure Modes

- Hardcoded root paths breaking GitHub Pages base-path routing.
- Updating download filenames or hero copy without updating matching Playwright selectors (`tests/site.spec.mjs`).
- Deploying or publishing the website without separate explicit authorization.

## Minimum Sufficient Evidence

- Clean static build (`dist/`), `check:static` PASS, `html-validate` exit `0`, and full CI Playwright suite PASS (`ci-gate` green).
- *Historical dogfooding reference (not a qualified experiment):* PR #65 (pixel-art mascot & `brand.mjs` fix) and PR #66 (FORGI wordmarks/social card; 179 Playwright browser tests passed).
