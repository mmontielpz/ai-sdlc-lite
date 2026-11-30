<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="website/public/brand/symbol-on-dark.svg">
    <img src="website/public/brand/symbol-on-light.svg" alt="" width="56" height="56">
  </picture>
</p>

# AI-SDLC Lite

**Engineer with agents. Delegate with confidence.**

[![CI](https://github.com/mmontielpz/ai-sdlc-lite/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/mmontielpz/ai-sdlc-lite/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

**[Website](https://mmontielpz.github.io/ai-sdlc-lite/)** · **[Quickstart](docs/QUICKSTART.md)** · **[Roadmap](https://github.com/mmontielpz/ai-sdlc-lite/blob/main/docs/PUBLIC_ROADMAP.md)** · **[Research](https://github.com/mmontielpz/ai-sdlc-lite/blob/main/docs/research/RESEARCH_AGENDA.md)** · **[Contributing](https://github.com/mmontielpz/ai-sdlc-lite/blob/main/CONTRIBUTING.md)**

AI-SDLC Lite is an experimental open-source methodology and lightweight reference framework for efficient, governed and verifiable agentic software engineering. It includes a workflow with two human decisions, an installable agent Skill, and an offline command-line tool for post-execution scope verification.

> **Experimental** (`2.0.0.dev1`). No release or tag has been published, and the package is not on PyPI or npm. The PyPI project named `ai-sdlc` is unrelated.

## Why

AI coding agents can drift out of scope, edit tests or governance files silently, or report success without verifiable evidence. AI-SDLC Lite makes the agreed scope explicit, keeps evidence outside the repository, and leaves acceptance to a person. It needs Python 3.9+ and Git, with no daemon, database, service or model call of its own.

## How it works: Bound, Observe, Verify

Bound, Observe, Verify (BOV) takes one scoped task from plan approval to review of its evidence.

```mermaid
flowchart TD
  B["Bound: task, scope, checks"] --> G1(["Gate 1: you approve the plan"])
  G1 --> O["Observe: agent works in scope"]
  O --> V["Verify: Git state and evidence"]
  V --> G2(["Gate 2: you accept the revision"])
```

The design principle is **Minimum Sufficient Intelligence (MSI)**. Use the least complex and least resource-intensive combination of deterministic tools, models, specialized agents and human judgment sufficient for the outcome. The CLI captures a Git baseline, verifies scope and evidence, supports controlled local Git delivery, and validates experimental experience and measurement records. Verification uses no model. Whether the approach saves time, tokens or cost has not been measured.

## Install

Clone and install the Ubuntu system prerequisites while online. From a fresh checkout of a reviewed commit, build and install the wheel offline. The build needs `setuptools` and also needs `wheel` when `setuptools` is older than 70.1. See the [quickstart](docs/QUICKSTART.md) for the package list and reproducibility notes.

```bash
umask 022
git clone https://github.com/mmontielpz/ai-sdlc-lite.git && cd ai-sdlc-lite
git checkout --detach <reviewed-commit>
SOURCE_DATE_EPOCH=$(git log -1 --format=%ct) python3 -m pip wheel --no-build-isolation --no-deps -w dist .
sha256sum dist/*.whl
```

Install it in a virtual environment:

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install --no-index --no-deps /path/to/ai_sdlc_lite-*.whl
ai-sdlc doctor
```

Add the Skill to a repository: preview, apply, then check.

```bash
ai-sdlc init --repo /path/to/repo --target claude-code
ai-sdlc init --repo /path/to/repo --target claude-code --apply
ai-sdlc init --repo /path/to/repo --target claude-code --check
```

This writes exactly four files under `.claude/skills/ai-sdlc-lite/`:

| File | Purpose |
|---|---|
| `SKILL.md` | instructions the agent reads |
| `framework/README.md` | stable link target for task records |
| `framework/LICENSE` | MIT license |
| `.install-manifest.json` | digests used by `--check`, `--upgrade` and `--uninstall` |

Without `--target claude-code`, the same files go to `.agents/skills/ai-sdlc-lite/`. Contracts, templates and the verifier stay in the installed package; `ai-sdlc doctor` shows where. Installing files does not show that an agent loads or follows them.

## A task, end to end

Records live outside the repository, so they do not appear in the change.

```bash
# Before the work: record the start.
ai-sdlc baseline --repo /path/to/repo --out /safe/place/baseline.json

# Gate 1: approve the plan. The agent works
# and saves check output in /safe/place/out.txt.

# After the work: create the result file,
# then fill in task, scope, checks and status.
ai-sdlc result-template --repo /path/to/repo --out /safe/place/result.json --baseline-record /safe/place/baseline.json

ai-sdlc verify --repo /path/to/repo --result /safe/place/result.json \
  --baseline-record /safe/place/baseline.json --format summary
```

| Verdict | Exit | Meaning |
|---|---|---|
| `PASS` | 0 | no violation found in the supplied contract and evidence |
| `PARTIAL` | 1 | incomplete or unproven, for example no baseline record |
| `BLOCKED` | 2 | out-of-scope, protected, test or governance change, missing evidence or invalid contract |

At Gate 2 you re-run the required checks, read the diff and accept or reject that revision. For a first run, try the disposable [first-five-minutes example](https://github.com/mmontielpz/ai-sdlc-lite/blob/main/examples/first-five-minutes/README.md) to see `PASS` and `BLOCKED` without running an agent.

## What it does not do

- **No confinement.** `verify` detects problems after execution. It is not a sandbox and stops nothing.
- **No check execution.** `verify` never runs the commands in a result file, so a `PASS` does not show that a check ran.
- **No authentication of evidence.** Digests show that files match, not who produced them.
- **Limited visibility.** Contents of already-ignored files and changes outside the repository are not inspected. Untracked contents are read only when you allow it.
- **Human gates stay.** Approval and acceptance are never inferred from commits, status output or permission prompts.

Details are in [SECURITY.md](SECURITY.md) and [RESULT_CONTRACT.md](RESULT_CONTRACT.md).

## Compatibility and qualification

**No agent is qualified.** The [qualification matrix](QUALIFICATION_MATRIX.md) distinguishes an earlier operator-orchestrated smoke from later agent-recorded observations.

| Target | Status | Evidence and limits |
|---|---|---|
| **Claude Code** | **Experimental observations** | Operator-orchestrated smoke passed on Linux with `2.1.329` and an earlier bundle. An agent recorded a synthetic smoke observation with `2.1.332` on `c3a31d8`. Independent-person and deep qualification remain open. |
| **OpenAI Codex** | **Experimental observation** | An agent recorded a synthetic smoke observation with CLI `0.172.0` on `c3a31d8`. This was non-interactive and observational only. |
| **Linux (`ubuntu-24.04`, Python 3.9 and 3.14)** | **Automated Suite PASS** | Deterministic tests in [CI](https://github.com/mmontielpz/ai-sdlc-lite/actions/workflows/ci.yml). These test the tool, not any agent. |
| **macOS and Windows** | **Deferred / NOT TESTED** | Linux only in the current experimental phase. |
| **Copilot CLI, Antigravity** | **Outside the current qualification scope** | See the [adapter declarations](adapters/README.md) for historical evidence and limits. |

The `c3a31d8` observations used one non-interactive synthetic task and did not change any qualification row. OD-51 accepted [`9318309`](https://github.com/mmontielpz/ai-sdlc-lite/commit/9318309c895cfc80cbfeae985b00f9346f835dc4) for bounded internal experimental use. The [acceptance record](https://github.com/mmontielpz/ai-sdlc-lite/blob/e49d4fffeeaf750623d86e4a5df61a9640ab0ac8/tasks/AI-SDLC-LITE-OPERATIONAL-READINESS-001/FREEZE_CHECKLIST.md) records the exact commit, wheel and installed manifest.

No benchmark has been run. Efficiency gains, production readiness and external adoption remain unestablished.

## Documentation

- **Install, verify, upgrade, uninstall:** [Quickstart](docs/QUICKSTART.md)
- **Daily workflow and agent contract:** [WORKFLOW.md](WORKFLOW.md), [AGENTS.md](AGENTS.md), [task template](TASK.md), [CHECKLIST.md](CHECKLIST.md), [result template](templates/RESULT.md)
- **Verification and delivery contracts:** [RESULT_CONTRACT.md](RESULT_CONTRACT.md), [delivery](docs/DELIVERY_CONTRACT.md), [executor](docs/DELIVERY_EXECUTOR.md), [native Git](docs/NATIVE_GIT.md)
- **Experimental records:** [experience journal](docs/EXPERIENCE_CONTRACT.md), [measurement](docs/MEASUREMENT_CONTRACT.md)
- **Architecture and vision:** [ARCHITECTURE.md](https://github.com/mmontielpz/ai-sdlc-lite/blob/main/ARCHITECTURE.md), [VISION.md](https://github.com/mmontielpz/ai-sdlc-lite/blob/main/VISION.md)
- **Research:** [agenda](https://github.com/mmontielpz/ai-sdlc-lite/blob/main/docs/research/RESEARCH_AGENDA.md), [benchmark protocol](https://github.com/mmontielpz/ai-sdlc-lite/blob/main/docs/research/BENCHMARK_PROTOCOL.md) (no runs), [verification study](https://github.com/mmontielpz/ai-sdlc-lite/blob/main/docs/research/VERIFICATION_STUDY.md) (synthetic fixtures), [comparison](https://github.com/mmontielpz/ai-sdlc-lite/blob/main/docs/research/COMPARISON.md) (preliminary)
- **Direction and history:** [ROADMAP.md](https://github.com/mmontielpz/ai-sdlc-lite/blob/main/ROADMAP.md), [CHANGELOG.md](https://github.com/mmontielpz/ai-sdlc-lite/blob/main/CHANGELOG.md), [planning documents](https://github.com/mmontielpz/ai-sdlc-lite/blob/main/docs/product/README.md)

## Contributing, security and citation

Bug reports and small improvements are welcome: read [CONTRIBUTING.md](https://github.com/mmontielpz/ai-sdlc-lite/blob/main/CONTRIBUTING.md) and the [code of conduct](https://github.com/mmontielpz/ai-sdlc-lite/blob/main/CODE_OF_CONDUCT.md). Report vulnerabilities privately as described in [SECURITY.md](SECURITY.md#reporting-a-vulnerability). To cite the software, use [CITATION.cff](https://github.com/mmontielpz/ai-sdlc-lite/blob/main/CITATION.cff). Released under the [MIT License](LICENSE).
