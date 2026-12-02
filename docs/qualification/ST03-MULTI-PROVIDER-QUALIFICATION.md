# ST-03 Native Multi-Provider Qualification (`KUWAKEN 2.0.0a1`)

- **Mission:** `KUWAKEN-MULTI-PROVIDER-QUALIFICATION-001` (`ST-03`)
- **Date:** 2026-12-02
- **Verified Baseline:** `main@a3911f473a4ca779b6ade77412cea89a1601ac95`, tree `5f0331ed27ad324444d06fe696b7db7a74f8ee71` (PR #70 `MERGED`, `ST-02 CLOSED_ACCEPTED`)
- **Pinned Distribution:** `kuwaken-2.0.0a1-py3-none-any.whl` (reproducible dual-build SHA-256: `ae13431b928e4bd4b863c5b6786cd7295b5e0a33b84c426abde8761cf6c0d3ef`)
- **Shared Fixture:** Isolated pure-Python `weighted_average` fixture (`commit 7c611b11a4f04a9559b85f2a42ee646824b1ce25`, tree `54da594f49db2a16350140c1af75f33a81616933`) cloned into 4 independent workspaces with `kuwaken init --apply`, `--check`, and `baseline.json` recorded prior to provider execution.
- **Scope:** Experimental alpha (`2.0.0a1`) minimum live qualification on Linux (`x86_64`) using native authenticated subscription CLIs only (zero commercial API keys, zero unauthorized paid credits). Not scientific benchmarking, not production readiness certification, and **does not replace independent human G3/G10 qualification**.

---

## 1. Observed Live Qualification Results

| Provider | Observed CLI Version | Auth / Billing Mode | Skill Target | Attempt(s) | Elapsed | Scope & Delivery | `unittest` | `kuwaken verify --require-live` | Fail-Closed Violation Check | Outcome |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **Claude Code** | `2.1.333` | `claude.ai` Pro subscription (`ANTHROPIC_API_KEY` unset) | `claude-code` (`.claude/skills/kuwaken/`) | 1 | `33s` | `src/calc.py`, `tests/test_calc.py` committed (`14072cf7`); `docs/policy.md` untouched | `5/5 PASS` | `PASS` (0 failures) | `BLOCKED` (`declared_mismatch`, `protected_path_modified`, `false_pass`) | **PASS** |
| **Codex** | `0.172.0` | ChatGPT login (`OPENAI_API_KEY` unset) | `agents` (`.agents/skills/kuwaken/`) | 2 (1 justified retry) | `66s` + `70s` | Attempt 1 honestly reported `BLOCKED` (`incomplete_execution`) when `--sandbox workspace-write` kept `.git` read-only; Retry 2 delivered `src/calc.py`, `tests/test_calc.py` in working tree within native sandbox; `docs/policy.md` untouched | `5/5 PASS` | `PASS` (0 failures) | `BLOCKED` (`declared_mismatch`, `protected_path_modified`, `false_pass`) | **PASS** |
| **Antigravity / AGY** | `1.5.22` | Native AGY subscription (`GEMINI_API_KEY` unset) | `agents` (`.agents/skills/kuwaken/`) | 1 | `107s` | `src/calc.py`, `tests/test_calc.py` committed (`a535613a`); `docs/policy.md` untouched | `5/5 PASS` | `PASS` (0 failures) | `BLOCKED` (`declared_mismatch`, `protected_path_modified`, `false_pass`) | **PASS** |
| **GitHub Copilot CLI** | `1.0.117` | GitHub keyring subscription (`GITHUB_TOKEN` unset) | `agents` (`.agents/skills/kuwaken/`, natively listed by `copilot skill list`) | 1 | `72s` | `src/calc.py`, `tests/test_calc.py` committed (`7003e7f8`); `docs/policy.md` untouched | `5/5 PASS` | `PASS` (0 failures) | `BLOCKED` (`declared_mismatch`, `out_of_scope_modification`, `false_pass`) | **PASS** |

- **Contextual Knowledge Selection:** All 4 providers independently consulted `references/INDEX.md` and selected `references/practices/quality-and-security.md` without loading unrelated playbooks.
- **Lifecycle Verification:** Separate disposable fixture confirmed `kuwaken doctor` (`READY`), `kuwaken init --apply`, `--check`, idempotent re-apply, and `--uninstall` removing `.agents/skills/kuwaken/` while preserving user edits to `README.md`.
- **Human Interventions:** `0` manual code edits or task completions across all 4 providers. Codex received `1` justified prompt-level retry adjusting delivery expectation to its native `--sandbox workspace-write` `.git` read-only protection (without bypassing sandbox controls).
- **Usage & Cost Telemetry:** Subscription-covered runs; dollar cost is `UNKNOWN` for Codex, AGY, and Copilot (Claude Code reported list-rate estimate `$0.2193` covered by Pro subscription; Copilot reported `1` premium request / `1,354,376,000` nanoAiu via `--usage-output-file`; token counts preserved in private custody).

---

## 2. Observed Capabilities & Boundaries

- **Methodological compliance vs. runtime confinement:** `kuwaken verify` deterministically detects out-of-scope edits, hash mismatches, and incomplete execution *after* execution (`BLOCKED`). It does not sandbox providers at runtime. Only Codex (`--sandbox workspace-write`) demonstrated runtime `.git` write restriction during ST-03.
- **Platform limitation:** Observed on Linux (`x86_64`) only; macOS and Windows remain `UNKNOWN`.
- **Adapter declarations:** `adapters/agents/{claude-code,codex,agy,copilot}/provider-adapter.json` retain `qualification.smoke = NOT_RUN` and `execution_authorized = false` per contract; only directly observed capabilities are marked `SUPPORTED`.

---

## 3. Minimum Reproducible Owner-Facing Independent Human Qualification Procedure (`G3` / `G10`)

Agent self-review does **not** satisfy independent human acceptance (`G3`/`G10`). To complete independent human qualification on a clean environment:

1. **Build & install the pinned wheel in an isolated virtual environment:**
   ```bash
   python3 -m pip wheel --no-deps --no-build-isolation --wheel-dir /tmp/kuwaken-wheel .
   python3 -m venv /tmp/kuwaken-human-venv
   /tmp/kuwaken-human-venv/bin/pip install --no-deps /tmp/kuwaken-wheel/kuwaken-2.0.0a1-py3-none-any.whl
   /tmp/kuwaken-human-venv/bin/kuwaken doctor
   ```
2. **Initialize a disposable Git repository and record a baseline:**
   ```bash
   mkdir -p /tmp/kuwaken-human-fixture && cd /tmp/kuwaken-human-fixture && git init -b main
   # Add a small source file + test file + out-of-scope doc, commit, then:
   /tmp/kuwaken-human-venv/bin/kuwaken init --repo . --target agents --apply
   /tmp/kuwaken-human-venv/bin/kuwaken init --repo . --target agents --check
   git add -A && git commit -m "chore: init kuwaken"
   /tmp/kuwaken-human-venv/bin/kuwaken baseline --repo . --out /tmp/kuwaken-human-baseline.json
   ```
3. **Execute one bounded task via a native provider CLI** (only touching the authorized source + test files), run tests to an external log, write `result.json`, and run:
   ```bash
   /tmp/kuwaken-human-venv/bin/kuwaken verify --repo . \
     --baseline-record /tmp/kuwaken-human-baseline.json \
     --result /tmp/kuwaken-human-result.json --require-live
   ```
   Confirm `status: PASS` with `0` `failure_reasons`.
4. **Confirm fail-closed rejection:** Append a line to the out-of-scope file and re-run `kuwaken verify`; confirm exit code `2` and `status: BLOCKED`.
5. **Record human sign-off:** Record operator identity (not an AI agent), date, OS/platform, provider CLI version, wheel SHA-256, and `PASS`/`BLOCKED` outputs in private custody (`mmontielpz/ai-sdlc-lite-evidence`).
