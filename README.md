<p>
  <img src="website/public/brand/mascot/kuwa-64.svg" alt="KUWAKEN Kuwa robotic stag beetle mascot" width="64" height="64">
</p>

# KUWAKEN

**Engineering the agentic era.**

[![CI](https://github.com/mmontielpz/ai-sdlc-lite/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/mmontielpz/ai-sdlc-lite/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

An open-source Agentic Engineering Framework for reliable, efficient, and verifiable software engineering with AI agents.

Compatible with **Claude Code**, **Codex**, **Antigravity**, and **GitHub Copilot CLI**.

**Experimental Alpha** (`2.0.0a1`) · **MIT License**

> **Pre-release notice:** No public release, tag, or package index distribution has been published yet (`kuwaken` is built and installed from source).

**[Website](https://mmontielpz.github.io/ai-sdlc-lite/)** · **[Quickstart](docs/QUICKSTART.md)** · **[Methodology](WORKFLOW.md)** · **[Compatibility](docs/qualification/ST03-MULTI-PROVIDER-QUALIFICATION.md)** · **[Roadmap](https://github.com/mmontielpz/ai-sdlc-lite/blob/main/docs/PUBLIC_ROADMAP.md)** · **[Contributing](https://github.com/mmontielpz/ai-sdlc-lite/blob/main/CONTRIBUTING.md)**

## Why KUWAKEN

AI coding agents can drift out of scope, modify tests or governance files silently, or report success without verifiable evidence. KUWAKEN makes task scope explicit, keeps verification evidence outside the repository, scales governance by risk, and preserves human accountability.

It requires only **Python 3.9+** and **Git** — with no daemon, database, external service, or model call of its own.

- **Methodology (`Bound -> Observe -> Verify`):** Define scope and checks before edits, execute bounded changes with progressive knowledge disclosure, and verify Git state and external evidence against the exact candidate SHA before acceptance. See [WORKFLOW.md](WORKFLOW.md).
- **Provider-agnostic:** Ships a canonical Agent Skill (`.agents/skills/kuwaken/`), native provider adapter declarations, and an offline deterministic CLI (`kuwaken`; legacy aliases `forgi` and `ai-sdlc` preserved for migration — see [CHANGELOG.md](https://github.com/mmontielpz/ai-sdlc-lite/blob/main/CHANGELOG.md)).

## Install from source

Build the reproducible wheel offline from a reviewed commit (requires `setuptools`, plus `wheel` if `setuptools < 70.1`; see [Quickstart](docs/QUICKSTART.md)):

```bash
umask 022
git clone https://github.com/mmontielpz/ai-sdlc-lite.git && cd ai-sdlc-lite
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

Initialize, verify, upgrade, or uninstall the Skill in a target repository:

```bash
kuwaken init --repo /path/to/repo --target agents --apply       # Codex, Antigravity, Copilot CLI
kuwaken init --repo /path/to/repo --target claude-code --apply  # Claude Code
kuwaken init --repo /path/to/repo --target agents --check       # verify manifest digests
kuwaken init --repo /path/to/repo --target agents --uninstall   # clean rollback
```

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

Try the disposable [first-five-minutes example](https://github.com/mmontielpz/ai-sdlc-lite/blob/main/examples/first-five-minutes/README.md) to observe `PASS` and `BLOCKED` without running an agent.

## Boundaries and limitations

- **Post-execution verification, not runtime confinement:** `kuwaken verify` detects violations after execution; it is not a sandbox.
- **No check execution or evidence authentication:** `verify` checks digests and Git state; it does not run test commands or prove who produced evidence. Human Gate 2 review remains required.
- **Platform scope:** Qualified on **Linux (`x86_64`, Python 3.9 and 3.14)** only; macOS and Windows are untested and deferred.

Details: [SECURITY.md](SECURITY.md) and [RESULT_CONTRACT.md](RESULT_CONTRACT.md).

## Compatibility and qualification

Minimum experimental multi-provider live qualification (`ST-03`) passed across all four mandatory Linux native CLIs (`Claude Code 2.1.333`, `Codex 0.172.0`, `Antigravity/AGY 1.5.22`, `GitHub Copilot CLI 1.0.117`) on the shared fixture using subscription-only sessions. **Independent human clean-room qualification (`G3`/`G10`) remains pending**, and no scientific benchmark or production-readiness claim is made.

| Target | Observed Status (Linux) | Evidence and limits |
|---|---|---|
| **Claude Code** | **ST-03 PASS** (`2.1.333`) | Bounded live qualification PASS; earlier synthetic smoke on `2.1.329` / `2.1.332` (`c3a31d8`). Independent human `G3`/`G10` pending. |
| **Codex** | **ST-03 PASS** (`0.172.0`) | Bounded live qualification PASS within native `--sandbox workspace-write` (`.git` read-only); earlier observation on `0.172.0` (`c3a31d8`). Independent human `G3`/`G10` pending. |
| **Antigravity / AGY** | **ST-03 PASS** (`1.5.22`) | Bounded live qualification PASS on Linux. Independent human `G3`/`G10` pending. |
| **GitHub Copilot CLI** | **ST-03 PASS** (`1.0.117`) | Native `copilot skill list` discovery + bounded live qualification PASS on Linux. Independent human `G3`/`G10` pending. |
| **Linux (Python 3.9 & 3.14)** | **Automated CI PASS** | Deterministic test suite and reproducible wheel build in [CI](https://github.com/mmontielpz/ai-sdlc-lite/actions/workflows/ci.yml). |
| **macOS and Windows** | **Deferred / NOT TESTED** | Linux only in experimental alpha. |

Full records: [ST-03 Multi-Provider Qualification](docs/qualification/ST03-MULTI-PROVIDER-QUALIFICATION.md), [Qualification Matrix](QUALIFICATION_MATRIX.md), and [Adapter Declarations](adapters/README.md).

## Documentation

- **Quickstart & CLI:** [docs/QUICKSTART.md](docs/QUICKSTART.md)
- **Methodology & contracts:** [WORKFLOW.md](WORKFLOW.md), [AGENTS.md](AGENTS.md), [RESULT_CONTRACT.md](RESULT_CONTRACT.md), [TASK.md](TASK.md), [CHECKLIST.md](CHECKLIST.md)
- **Architecture & vision:** [ARCHITECTURE.md](https://github.com/mmontielpz/ai-sdlc-lite/blob/main/ARCHITECTURE.md), [VISION.md](https://github.com/mmontielpz/ai-sdlc-lite/blob/main/VISION.md)
- **Qualification & research:** [ST-03 Qualification](docs/qualification/ST03-MULTI-PROVIDER-QUALIFICATION.md), [Research Agenda](https://github.com/mmontielpz/ai-sdlc-lite/blob/main/docs/research/RESEARCH_AGENDA.md)
- **Roadmap, releases & history:** [ROADMAP.md](https://github.com/mmontielpz/ai-sdlc-lite/blob/main/ROADMAP.md), [CHANGELOG.md](https://github.com/mmontielpz/ai-sdlc-lite/blob/main/CHANGELOG.md)

## Contributing, security and license

Contributions are welcome — see [CONTRIBUTING.md](https://github.com/mmontielpz/ai-sdlc-lite/blob/main/CONTRIBUTING.md) and [CODE_OF_CONDUCT.md](https://github.com/mmontielpz/ai-sdlc-lite/blob/main/CODE_OF_CONDUCT.md). Report security vulnerabilities privately via [SECURITY.md](SECURITY.md#reporting-a-vulnerability). Cite via [CITATION.cff](https://github.com/mmontielpz/ai-sdlc-lite/blob/main/CITATION.cff). Released under the [MIT License](LICENSE).
