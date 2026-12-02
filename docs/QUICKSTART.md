# First Five Minutes with AI-SDLC Lite

This guide walks from installation to your first verified `PASS` and `BLOCKED` result. The CLI uses Python 3.9+ and Git. Ubuntu 24.04 is the tested platform. macOS and Windows are untested.

## 1. Install

Acquiring the source and Ubuntu build prerequisites requires network access unless you already have local copies. Building the wheel from that checkout, installing it, initializing the Skill and running the deterministic example can then run offline. The wheel has no runtime dependencies.

**Ubuntu 24.04 prerequisites** (the system packages; installing them needs network access once):

```bash
sudo apt-get install git python3-pip python3-venv python3-setuptools python3-wheel
```

With `setuptools` older than 70.1 (Ubuntu 24.04 ships 68.1.2) the build also needs the `wheel` package; without it the build stops with `invalid command 'bdist_wheel'`.

**Build the wheel once, from a clean checkout of the reviewed commit:**

```bash
umask 022                                   # before cloning: file modes are stored in the wheel
git clone https://github.com/mmontielpz/ai-sdlc-lite.git && cd ai-sdlc-lite
git checkout --detach <reviewed-commit>
SOURCE_DATE_EPOCH=$(git log -1 --format=%ct) python3 -m pip wheel --no-build-isolation --no-deps -w dist .
sha256sum dist/*.whl        # record or compare the digest before distributing the file
```

The same commit, build tool versions, `umask` and `SOURCE_DATE_EPOCH` give the same bytes. A different toolchain can give a different digest. A leftover `build/` directory can change the contents, so build from a fresh clone.

**Install it, in a Python 3.9+ virtual environment, wherever you work** (no checkout is needed from here on):

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install --no-index --no-deps /path/to/ai_sdlc_lite-*.whl
ai-sdlc --version
ai-sdlc doctor
```

The wheel carries the CLI and the reviewed Skill bundle, so `ai-sdlc init --repo /path/to/repo --target claude-code --apply` (section 2) installs the matching Skill, and `ai-sdlc init --repo /path/to/repo --target claude-code --check` later confirms the installed Skill still matches the installed CLI. An agent that finds no `ai-sdlc` command must stop and ask you to install it; it never installs packages itself.

From a checkout you can still install in place with `pip install --no-build-isolation --no-deps .`, or run without installing:

```bash
python3 -B -m ai_sdlc --help
```

### Native `uv` tool lifecycle (optional)

Where `uv` is installed, you can install, upgrade, or remove `ai-sdlc` directly from an exact reviewed Git commit (or local wheel) without custom wrapper scripts:

```bash
uv tool install "git+https://github.com/mmontielpz/ai-sdlc-lite.git@<reviewed-commit>"
ai-sdlc --version && ai-sdlc doctor
uv tool install --reinstall "git+https://github.com/mmontielpz/ai-sdlc-lite.git@<next-reviewed-commit>"
uv tool uninstall ai-sdlc-lite
```

## 2. Initialize a Target Repository

Preview what `init` will install (no files are written):

```bash
ai-sdlc init --repo /path/to/repo
```

Apply the Skill bundle (`.agents/skills/kuwaken/SKILL.md` and `framework/`, or `--target claude-code` for `.claude/skills/kuwaken/`), verify integrity, upgrade an intact older bundle (including migrating a legacy `ai-sdlc-lite` Skill bundle without creating duplicate active Skills), or uninstall cleanly (standard repositories and linked Git worktrees supported). When migrating from the legacy `ai-sdlc-lite` Python distribution to `forgi-sdlc` in an existing virtual environment, uninstall `ai-sdlc-lite` before installing `forgi-sdlc` (or use a fresh virtual environment) so both distributions do not share file ownership of `ai_sdlc/` and `bin/ai-sdlc`:

```bash
ai-sdlc init --repo /path/to/repo --target claude-code --apply
ai-sdlc init --repo /path/to/repo --target claude-code --check
ai-sdlc init --repo /path/to/repo --target claude-code --upgrade --dry-run
ai-sdlc init --repo /path/to/repo --target claude-code --upgrade
ai-sdlc init --repo /path/to/repo --target claude-code --uninstall
```

### Existing installations

A v2 target contains exactly `SKILL.md`, `framework/LICENSE`, `.install-manifest.json` and `framework/README.md`. The last file preserves existing task-record links. For detailed contracts, templates, adapter evidence and the standalone verifier, run `ai-sdlc doctor` and use its offline framework root.

The v1 project-local `framework/scripts/verify_scope.py` path is deprecated. It remains available throughout the migration period while you keep the v1 installation and matching wheel. Ordinary install never converts v1. Update scripts to call `ai-sdlc verify` (or Python on `<framework root>/scripts/verify_scope.py`) before explicitly upgrading each target. Source checkouts and single-file native Skills have no managed receipt. A native provider smoke observation has its recorded platform/version and qualification limits.

Keep the previous offline wheel. The preview lists removed paths. Edited files, extra entries or mismatched hashes stop conversion. On a clean upgrade the new CLI validates both inventories. To roll back, uninstall the intact v2 with its matching CLI and reapply v1 using the previous wheel. Active task records live outside the bundle.

An interrupted upgrade can leave a sibling `.ai-sdlc-lite-upgrade` directory. Further managed operations on that target stop. With other writers stopped, preserve the recovery directory and current target together outside the project. Inspect `previous` (the original bundle), `next` (the staged replacement) and the current target with their matching offline tools. Restore an intact v1 under the original target name or reinstall from your retained wheel into an empty destination, verify with `--check`, then retry. Keep ambiguous files for owner inspection.

> **Runtime boundaries & limitations:** Post-execution verification is not runtime confinement, independent command execution is not automatic (re-run required checks at Gate 2), human approval remains required, macOS and Windows qualification is deferred (Linux only), and Experience schema `/1` refuses dotted/leading-symbol `task_id`s or `BLOCKED`/`PARTIAL` reports with empty `failure_reasons`.

## 3. Diagnose Environment and Repository State

```bash
ai-sdlc doctor
ai-sdlc status --repo /path/to/repo
```

`doctor` and `status` are read-only and never execute repository Git hooks or filters.

## 4. Run the Bounded Example

See [examples/first-five-minutes/README.md](https://github.com/mmontielpz/ai-sdlc-lite/blob/9d086d439af29f05a140f0dc69e59b2c35a1a37c/examples/first-five-minutes/README.md) for a self-contained disposable example that:

1. Initializes a temporary Git repository.
2. Makes one permitted change in `src/greeter.py`.
3. Runs `unittest` and records output to `out.txt`.
4. Verifies `result.pass.json` (`PASS`, exit `0`).
5. Verifies `result.blocked.json` (`BLOCKED`, exit `2`).

## 5. Deterministic Verification

Autonomous E2E lifecycle: `Intent -> Plan -> Implement -> Test -> Analyze -> Correct -> Verify -> Commit -> Push -> PR -> CI -> Guarded Merge -> Closure`, operating under the default `supervised` tier (human Gate 1 and Gate 2) or an explicit owner-authorized `delegated`/`standing` tier (see [WORKFLOW.md](../WORKFLOW.md) and [RESULT_CONTRACT.md](../RESULT_CONTRACT.md)).

Store `baseline.json`, `result.json`, and test output (`out.txt`) outside the repository so they do not pollute workspace diffs:

```bash
ai-sdlc baseline --repo /path/to/repo --out /safe/place/baseline.json   # prints a short summary
ai-sdlc result-template --repo /path/to/repo --out /safe/place/result.json --baseline-record /safe/place/baseline.json
ai-sdlc verify --repo /path/to/repo --result /safe/place/result.json --baseline-record /safe/place/baseline.json
ai-sdlc verify --repo /path/to/repo --result /safe/place/result.json --baseline-record /safe/place/baseline.json --format summary
```

`result-template` populates repository-derived fields (`schema`, `baseline_sha`, `baseline_dirty_paths`, `modified_paths`, and `baseline_ignored_paths` when no `--baseline-record` is given; with a record the verifier reads the ignored list from the record, so the template stays small and prints a short summary of the ignored directories instead) and sets fail-closed defaults (`verification: []`, `claimed_status: "BLOCKED"`, `execution_state: "in_progress"`). Before running `verify`, the developer or agent must fill in `task_id`, `allowed_paths`, `modified_paths` (if further changes occurred), observed `verification` entries (`command`, `exit_code`, `evidence`), `claimed_status`, and `execution_state: "complete"`.

By default `verify` prints machine-readable JSON (`--format json`). Add `--format summary` for a concise human-readable terminal view (for example, `Status: PASS (computed: PASS, claimed: PASS)` with modified paths, evidence completeness, failure codes, and guidance) while preserving the exact same exit codes (`0`/`1`/`2`). The summary separates `Scope verification`, `Agent-reported checks` and `Independently executed checks` (`none` when the report states that independent execution is not verified, as in any completed `verify` run, since `verify` never runs commands; `unknown` when the report carries no trust information, for example when verification stopped early), so a `PASS` means no violation was detected in the supplied contract and evidence, not that the recorded checks ran or passed. Re-run the required checks yourself before accepting a result. The JSON output is unchanged.

**Untracked files are not read by default.** `baseline` and `verify` list their names only, so an untracked file that already existed cannot be shown unchanged: outside `allowed_paths` it is `BLOCKED`, inside it the result stays `PARTIAL`. To compare such files by content, pass `--hash-untracked` to both `baseline` and `verify`; that authorizes reading them. Evidence files inside the repository that Git does not track are also refused without that flag.

If the repository is already dirty, capture `ai-sdlc baseline` before the task and pass it with `--baseline-record`. Pre-existing dirty files that stay exactly as recorded (content, index entry, executable bit, symlink target) keep the result at `PARTIAL` instead of `BLOCKED`; any change to them, an older baseline record without `baseline_dirty_state`, or no record at all is treated as before (`BLOCKED` unless the path is allowed). Re-take the baseline with the current tool if you want this behavior.

`result.json` (`ai-sdlc-lite-result/1`) is the machine-verifiable artifact (`schema`, `task_id`, `baseline_sha`, `baseline_dirty_paths`, `allowed_paths`, `modified_paths`, `verification`, `claimed_status` mandatory; `modified_paths` and `verification[].exit_code` must come from observed evidence). `RESULT.md` is optional human-readable documentation. Commands recorded in `result.json` are **never** executed by `verify`, and unverified claims never produce `PASS`.

## 6. Interpreting Outcomes

| Status | Exit Code | Meaning |
| --- | --- | --- |
| `PASS` | `0` | Operator baseline record supplied, clean baseline, all changes within `allowed_paths`, required checks recorded, no violation detected. It does not show that a check ran. |
| `PARTIAL` | `1` | Incomplete or unproven: no baseline record, dirty baseline, content Git does not list, a check declared non-live, or unsealed evidence when `--require-sealed` is set. |
| `BLOCKED` | `2` | Out-of-scope, protected, test, or governance modification, missing evidence, hash mismatch, or invalid contract. |
| `UNKNOWN` | `3` | Unreadable or invalid input (used by `delivery` preflight; `verify` fails closed as `BLOCKED` exit `2`). |

## 7. Controlled Local Delivery

After verification passes, create a sealed delivery plan (`operations: ["commit"]`), verify it, and execute a local-only commit with an external journal and interactive terminal confirmation:

```bash
ai-sdlc delivery plan --repo /path/to/repo --input /safe/place/delivery-request.json > /safe/place/delivery-plan.json
ai-sdlc delivery verify --repo /path/to/repo --input /safe/place/delivery-plan.json
ai-sdlc delivery execute --repo /path/to/repo --input /safe/place/delivery-plan.json \
  --journal /safe/place/delivery-journal.jsonl --author-name "Owner" --author-email "owner@example.com"
```

`delivery execute` only performs the bounded local commit (no push, pull request, or remote mutation), stores the hash-chained journal outside the repository, and requires typing `YES` in an interactive terminal. Non-interactive runs and JSON-only approvals fail closed with no repository mutation.

Interactive TTY confirmation is an operational safeguard, not cryptographic human authentication. A process with the same OS-user privileges may allocate a PTY and simulate interactive input.

To reconcile an interrupted local delivery from its external journal without re-running Git mutations or rolling back automatically:

```bash
ai-sdlc delivery recover --repo /path/to/repo --journal /safe/place/delivery-journal.jsonl \
  --repository https://example.invalid/owner/repo --branch feature/branch
```

`delivery recover` is observe-only with respect to Git (never commits, retries, or rolls back), may append reconciliation events to the external journal, and exits `0` (`RECONCILED`), `1` (`PARTIAL` when ambiguous/unresolved operations remain), `2` (`BLOCKED` on tampered, missing, or mismatched journal), or `3` (`UNKNOWN`).
