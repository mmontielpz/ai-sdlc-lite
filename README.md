<p>
  <img src="website/public/brand/mascot/kuwa-64.svg" alt="KUWAKEN Kuwa robotic stag beetle mascot" width="64" height="64">
</p>

# KUWAKEN

**Engineering the future of autonomous agents.**

[![CI](https://github.com/mmontielpz/kuwaken/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/mmontielpz/kuwaken/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

> **More engineering. Less overhead.**
>
> Engineering the agentic era. Maximum reliable autonomy. Minimum necessary human intervention. Build with AI agents. Engineer with confidence.

KUWAKEN is an open-source, research-driven Agentic Engineering Framework. It aims to enable reliable, resource-efficient and progressively autonomous engineering across heterogeneous agents, providers and engineering domains, and to maximize verified engineering outcomes while minimizing human intervention, operational complexity, prompt overhead, token consumption and computational cost. Today it wraps the agent you already use — **Claude Code**, **Codex**, **Antigravity**, or **GitHub Copilot CLI** — in explicit task contracts, progressive engineering knowledge, risk-based governance, and offline deterministic verification.

**Experimental Alpha** (`2.0.0a1`) · **MIT License** · **Source distribution only** (no PyPI package or formal GitHub release tag published yet).

**[Website](https://mmontielpz.github.io/kuwaken/)** · **[Quickstart](docs/QUICKSTART.md)** · **[Methodology](WORKFLOW.md)** · **[Qualification](docs/qualification/ST03-MULTI-PROVIDER-QUALIFICATION.md)** · **[Roadmap](https://github.com/mmontielpz/kuwaken/blob/main/docs/PUBLIC_ROADMAP.md)** · **[Contributing](https://github.com/mmontielpz/kuwaken/blob/main/CONTRIBUTING.md)**

## Why KUWAKEN

AI coding agents can drift out of scope, silently edit tests or governance files, or claim completion without verifiable evidence.

KUWAKEN solves this without replacing your agent or introducing heavy infrastructure:

- **Bound → Observe → Verify (BOV):** Agree scope, exclusions, and checks before edits; execute bounded changes with progressive knowledge disclosure; verify Git state and external evidence against the exact candidate SHA before acceptance ([WORKFLOW.md](WORKFLOW.md)).
- **Minimum Sufficient Engineering (MSE):** Deterministic checks first, risk-proportionate governance, bounded corrective loops, and zero unnecessary ceremony.
- **Adaptive Engineering Knowledge:** Ships a canonical Agent Skill (`.agents/skills/kuwaken/`) with progressive `references/` modules loaded only when relevant.
- **Progressive Autonomy & Experience Evolution:** Starts human-supervised by default (`Gate 1` plan approval, `Gate 2` exact-SHA acceptance) with explicit paths toward higher autonomy backed by empirical evidence — never bypassing branch protection or independent review.
- **Zero Runtime Dependencies:** Pure Python 3.9+ standard library and Git. No daemon, database, telemetry, or model API calls.

## Direction

**Target developer experience** (design target, not a demonstrated capability): one initialization, one objective, two ordinary approval gates, autonomous execution within authorized boundaries, and verified, reproducible outcomes. The framework should absorb operational complexity instead of passing it to the user; extra human intervention is reserved for material exceptions in scope, safety, permissions, budget or unresolved blockers.

**Design principles:** simplicity by default (KISS), automation over manual procedures, progressive autonomy, governance proportional to risk, evidence by design, verification over trust, native provider independence, engineering-domain independence, reproducible scientific experimentation, and human authority over consequential decisions.

**Target domains** (none is qualified beyond what the [qualification matrix](QUALIFICATION_MATRIX.md) records): software and web applications, mobile applications, machine learning and AI systems, research software, and robotics and Physical AI.

**Relationship to KARASU.** KUWAKEN is a standalone framework that owns the engineering lifecycle, governance, verification, evidence and engineering measurement. KARASU is a separate, complementary product for adaptive orchestration, model routing, session management and execution resources. KARASU integration is on hold and is not part of this repository's alpha. Persistent agent identity, memory and collective evolution are separate future research concerns, not part of this roadmap.

Strategy, research question and hypotheses: [VISION.md](https://github.com/mmontielpz/kuwaken/blob/main/VISION.md), [Research Agenda](https://github.com/mmontielpz/kuwaken/blob/main/docs/research/RESEARCH_AGENDA.md) and [ROADMAP.md](https://github.com/mmontielpz/kuwaken/blob/main/ROADMAP.md). Repository workflow: [CONTRIBUTING.md](https://github.com/mmontielpz/kuwaken/blob/main/CONTRIBUTING.md#branch--release-governance-d04).

## How KUWAKEN works

```text
1. Bound    → Agree task scope, allowed paths, and checks (Gate 1) + capture `kuwaken baseline`
2. Observe  → Your native agent CLI edits bounded files using `.agents/skills/kuwaken/`
3. Verify   → `kuwaken verify` checks Git state, protected paths, and evidence digests offline (PASS / PARTIAL / BLOCKED)
4. Accept   → Human reviews the exact candidate SHA and verification evidence (Gate 2)
```

## Verified Engineering Evidence

- **913+ automated deterministic tests** passing on Python 3.9 & 3.14 + CodeQL in [CI](https://github.com/mmontielpz/kuwaken/actions/workflows/ci.yml).
- **4 native Linux CLI providers qualified** on the shared fixture (subscription-only, zero API keys): Claude Code `2.1.333`, Codex `0.172.0`, Antigravity `1.5.22`, GitHub Copilot CLI `1.0.117`.
- **Independent human clean-room qualification** accepted on Linux `x86_64` (operator-verified `PASS` exit `0` and controlled out-of-scope `BLOCKED` exit `2`).
- **Reproducible offline wheel builds** verified byte-for-byte with SHA-256 checksums.
- **Zero runtime dependencies** in the core CLI and verifier.

*Research hypotheses (token/cost Pareto efficiency, multi-agent delegation, adaptive routing) are explicitly separated from demonstrated capabilities in [RESEARCH_AGENDA.md](https://github.com/mmontielpz/kuwaken/blob/main/docs/research/RESEARCH_AGENDA.md). No comparative benchmark has been run.*

## Install from source

KUWAKEN is currently available as an experimental source distribution (PyPI publication is deferred). Build and install the reproducible wheel offline from a reviewed commit (see [Quickstart](docs/QUICKSTART.md)):

```bash
umask 022
git clone https://github.com/mmontielpz/kuwaken.git && cd kuwaken
git checkout --detach <reviewed-commit>
SOURCE_DATE_EPOCH=$(git log -1 --format=%ct) python3 -m pip wheel --no-build-isolation --no-deps -w dist .
sha256sum dist/*.whl
```

Install into a virtual environment and check readiness:

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install --no-index --no-deps dist/kuwaken-*.whl
kuwaken doctor
```

From inside your target Git repository, initialize the Skills and their local Git exclusions in one step:

```bash
kuwaken init
```

Setup is offline and detects supported providers on PATH without running them. The [Quickstart](docs/QUICKSTART.md) covers preview, explicit targets, verification, upgrade, and uninstall. The legacy CLI aliases `forgi` and `ai-sdlc` remain available.

## Verify a bounded task

Keep task records outside the repository so they never pollute the diff:

```bash
kuwaken baseline --repo /path/to/repo --out /safe/place/baseline.json
# After bounded edits and test runs:
kuwaken result-template --repo /path/to/repo --out /safe/place/result.json --baseline-record /safe/place/baseline.json
kuwaken verify --repo /path/to/repo --result /safe/place/result.json --baseline-record /safe/place/baseline.json --format summary
```

| Verdict | Exit | Meaning |
|---|---|---|
| `PASS` | `0` | No violation found in the supplied contract and evidence |
| `PARTIAL` | `1` | Incomplete or unproven (e.g., missing baseline record) |
| `BLOCKED` | `2` | Out-of-scope, protected, test or governance edit, hash mismatch, or invalid contract |

Try the disposable [first-five-minutes example](https://github.com/mmontielpz/kuwaken/blob/main/examples/first-five-minutes/README.md) to observe `PASS` and `BLOCKED` without running an agent.

For bounded remote delivery and resumable closure (`kuwaken mission grant | resume | accept`), follow the canonical [Delivery Executor guide](docs/DELIVERY_EXECUTOR.md) after `install`, `init`, and `doctor`. Keep three concerns distinct:

- **Authentication:** native `git` and `gh` credentials already configured on the host (KUWAKEN never stores tokens or calls provider APIs).
- **Scoped authority:** explicit owner Gate 1 delivery grant and Gate 2 exact-SHA acceptance (`POLICY_ONLY` at a trusted terminal; never inferred from authentication or native prompts).
- **Host prerequisites:** native Git/GitHub CLI transport and an interactive TTY outside restricted sandboxes (`kuwaken doctor preflight` reports observed states without granting authority).

## What KUWAKEN is not

- **Not another coding agent or orchestration platform:** KUWAKEN works around your native agent CLI; it makes no model calls.
- **Not an OS sandbox or runtime confinement layer:** `kuwaken verify` detects violations deterministically *after* execution; runtime sandboxing remains the native provider's responsibility.
- **Not a test runner or production certification:** `verify` checks digests and Git state rather than executing commands; human Gate 2 review remains required.
- **Linux `x86_64` only today:** macOS and Windows are untested and deferred.

Details: [SECURITY.md](SECURITY.md) and [RESULT_CONTRACT.md](RESULT_CONTRACT.md).

## Compatibility and qualification

Minimum experimental multi-provider live qualification (`ST-03`) passed across all four mandatory Linux native CLIs on the shared fixture using subscription-only sessions, and independent human clean-room qualification (`G3`/`G10`) is `CLOSED_ACCEPTED` on Linux `x86_64`.

| Target | Observed Status (Linux) | Evidence and limits |
|---|---|---|
| **Claude Code** | **ST-03 PASS + Human G3/G10 ACCEPTED** (`2.1.333`) | Bounded live qualification PASS + independent human sign-off (`e0ef88c1`); earlier synthetic smoke on `2.1.329` / `2.1.332` (`c3a31d8`). Linux only. |
| **Codex** | **ST-03 PASS** (`0.172.0`) | Bounded live qualification PASS within native `--sandbox workspace-write` (`.git` read-only); earlier observation on `0.172.0` (`c3a31d8`). Linux only. |
| **Antigravity / AGY** | **ST-03 PASS** (`1.5.22`) | Bounded live qualification PASS on Linux. |
| **GitHub Copilot CLI** | **ST-03 PASS** (`1.0.117`) | Native `copilot skill list` discovery + bounded live qualification PASS on Linux. |
| **Linux (Python 3.9 & 3.14)** | **Automated CI PASS** | 913 deterministic tests and reproducible wheel build in [CI](https://github.com/mmontielpz/kuwaken/actions/workflows/ci.yml). |
| **macOS and Windows** | **Deferred / NOT TESTED** | Linux only in experimental alpha. |

Full records: [ST-03 Multi-Provider Qualification](docs/qualification/ST03-MULTI-PROVIDER-QUALIFICATION.md), [Qualification Matrix](QUALIFICATION_MATRIX.md), and [Adapter Declarations](adapters/README.md).

## Documentation

- **Quickstart & CLI:** [docs/QUICKSTART.md](docs/QUICKSTART.md), [docs/DELIVERY_EXECUTOR.md](docs/DELIVERY_EXECUTOR.md)
- **Methodology & contracts:** [WORKFLOW.md](WORKFLOW.md), [AGENTS.md](AGENTS.md), [RESULT_CONTRACT.md](RESULT_CONTRACT.md), [TASK.md](TASK.md), [CHECKLIST.md](CHECKLIST.md)
- **Architecture & vision:** [ARCHITECTURE.md](https://github.com/mmontielpz/kuwaken/blob/main/ARCHITECTURE.md), [VISION.md](https://github.com/mmontielpz/kuwaken/blob/main/VISION.md)
- **Qualification & research:** [ST-03 Qualification](docs/qualification/ST03-MULTI-PROVIDER-QUALIFICATION.md), [Research Agenda](https://github.com/mmontielpz/kuwaken/blob/main/docs/research/RESEARCH_AGENDA.md)
- **Roadmap, releases & history:** [ROADMAP.md](https://github.com/mmontielpz/kuwaken/blob/main/ROADMAP.md), [CHANGELOG.md](https://github.com/mmontielpz/kuwaken/blob/main/CHANGELOG.md)

## Contributing, security and license

Contributions are welcome — see [CONTRIBUTING.md](https://github.com/mmontielpz/kuwaken/blob/main/CONTRIBUTING.md) and [CODE_OF_CONDUCT.md](https://github.com/mmontielpz/kuwaken/blob/main/CODE_OF_CONDUCT.md). Report security vulnerabilities privately via [SECURITY.md](SECURITY.md#reporting-a-vulnerability). Cite via [CITATION.cff](https://github.com/mmontielpz/kuwaken/blob/main/CITATION.cff). Released under the [MIT License](LICENSE).
