# Git Delivery Executor (V2-04F)

Reconstructed from V2-04E and mission AI-SDLC-LITE-V2-04F-CODEX-CLI-001;
this is not a recovery of isolated commit 29d98d0.

`ai_sdlc.delivery_executor.Executor(repo, plan, approve, journal, remote=None)`
consumes the unchanged `ai-sdlc-delivery/1` sealed plan. The offline commands
`delivery plan|verify|report` remain read-only. A separate `delivery execute`
command performs a local stage and commit only: the plan's operations must be
exactly `commit`, commit signing must be `forbidden`, remote operations are
refused, and a `YES` approval typed at a trusted terminal is required.
`delivery recover` remains observe-only. The separate `delivery execute --native`
mode described below connects the existing executor to Git and GitHub CLI. It
does not invoke an AI model, merge, or retry ambiguous mutations.

The host invokes `commit()`, `push()` or `pull_request()`. Each mutable operation
(stage, commit, push, PR creation) requires a separate trusted approval callback
returning exactly True for an intent binding operation, plan digest, repository,
HEAD SHA and authorized files. A JSON authorization reference or digest is never
an approval. The digest binds all remote and PR metadata as well as local inputs.

## Trusted host boundary

The host must provide exclusive repository access, a trusted Git executable on
PATH, a human approval callback, and a durable journal. Its `read(key)` returns
None for absent entries; `write(key, value)` must persist atomically before
returning. Store the journal outside the sealed repository inventory, bind its
ownership to the operator, and retain it across process restarts. Do not use an
in-memory journal for actual delivery. Failure to persist must raise and prevent
the mutation. This library does not implement a journal storage service or locks.
Concurrent hostile writers are outside the supported model.

The optional trusted remote backend implements:

- `ref(destination, ref)`: exact SHA or None for verified absence; errors raise.
- `push(destination, ref, sha, expected)`: atomically check expected remote state,
  enforce a normal non-force fast-forward/create, perform at most one attempt.
- `find_pr(identity)`: None for verified absence or the exact identity dictionary;
  reject duplicates, authenticate repository identity, and raise on unknown state.
- `create_pr(identity)`: create the specified draft/title/body/base/head/HEAD SHA
  once, without retries; authenticate the repository and validate the result.

Identity includes repository, head branch, head SHA and all planned PR metadata.
The backend must prevent duplicates on concurrent creation, never merge, never
force push, never log credentials, and expose no raw credential-bearing errors.
This is a trusted capability boundary, not a sandbox for arbitrary backend code.
The default library entry points still refuse plans requiring signing or CI
(`SIGNING_UNSUPPORTED`, `CI_UNSUPPORTED`). The opt-in CLI observes CI separately.
The deterministic tests qualify local and simulated behavior. Live hosted
permissions and enforcement depend on the operator's exact context.

## Verification and recovery

Execution reuses planner configuration, environment, path and full inventory
checks. It rejects active Git operations, shallow repositories, replacement refs,
attributes and hooks. Child Git receives a minimal environment, disabled system
and global config, disabled hooks and prompts, and no inherited credentials.
Only literal authorized paths are staged; the index must initially be empty.
The staged path inventory must equal the authorized list, including deletions,
and staged blob SHA-256 and modes must match. Base must equal planned HEAD.
No unrelated staged changes can enter the commit. Every listed path must actually
change. Unsupported plans stop without relaxing these checks.

A fresh executor recovers a completed commit only after proving its single parent,
message, exact changed paths, authorized bytes/modes and clean working tree.
A pending staging journal permits inspection of an interrupted stage; approval
for the commit is still required. Local operation failures stop for inspection.

Before remote mutation the executor observes exact state, checks approval and
local inputs, and persists pending intent. The backend must check remote state
atomically when pushing. Any ambiguous mutation or failed readback stops without
automatic retries, regardless of the plan retry allowance. On restart, verified
remote HEAD or exact PR identity can reconcile success; otherwise a pending entry
blocks further mutation. Never delete pending evidence merely to retry.

## Native Git adapter integration (V2-04G-02)

`Executor(..., git_adapter=adapter, attempt=1)` routes local staging and committing
through an injected `native_git.GitAdapter` (see [NATIVE_GIT.md](NATIVE_GIT.md)).
Without an adapter the behavior above is unchanged. With one, the executor runs no
mutating Git command itself and adds no second Git implementation.

| Delivery step | Native operation | Operation ID |
| --- | --- | --- |
| stage | `GitAdapter.stage` | `<plan digest>-stage-a<attempt>` |
| commit | `GitAdapter.commit` | `<plan digest>-commit-a<attempt>` |

- **Two independent authorizations.** Each mutation needs the executor's plan-bound
  `approve` and then the adapter's own `authorizer` (and `allow` entry). Neither implies
  the other; the adapter's journal records `denied` events.
- **Durable evidence.** The adapter journal records expected state and authorization
  before the Git call and observed state after it. The executor verifies the journal
  chain before every commit attempt.
- **Interruptions.** Pending operations are reconciled by observation (applied, not
  applied, ambiguous) before any further step; ambiguity stops with `RECOVERY_AMBIGUOUS`.
  A staged-and-applied stage resumes at commit without a second stage approval.
- **No automatic retry.** A failed, not-applied or ambiguous operation ID is retired and
  refused before any approval is requested. Only an explicit owner decision to raise
  `attempt` (1-9) creates new IDs and requires fresh approvals.
- **Binding checks.** The adapter must be a `GitAdapter` for the same path, repository
  identity and branch as the plan. Planned file deletions are refused
  (`ADAPTER_UNSUPPORTED_DELETION`). Commit messages must also satisfy the adapter
  (printable ASCII, no leading or trailing space).
- Branch creation is a host step before planning. The Git adapter remains local.
  An injected backend supplies remote operations.

## Native execution and recovery

From a trusted native terminal, use an ordinary, dedicated mission checkout.
Prepare and review a sealed delivery plan there using
[delivery plan](DELIVERY_CONTRACT.md). Provide a private, owner-only journal
directory outside all Git worktrees and retain the source plan and journal.
Git and authenticated GitHub CLI must be available. Repository write capability
and the remote HEAD are checked before staging. The mutation itself is still
subject to native permissions and server policies.

```sh
kuwaken delivery execute --native --repo /path/to/mission-checkout --input /path/to/plan.json --journal /path/to/private/journal.jsonl --author-name "Your Name" --author-email "you@example.com"
```

The plan must bind a canonical HTTPS GitHub repository and a single non-default
destination branch. Bind the observed old remote SHA for a correction, or
planned absence for a new branch. Use an authorized draft in the same repository
and name the required CI checks when applicable. The PR base must be reachable
from the candidate before a new push or draft creation. The planned local base
must be the candidate's single parent. Before each mutation the CLI shows the
plan digest, exact operation, destination and expected state. Confirm on the
trusted terminal only when authorized. A previously screened conventional
commit can be supplied with `--candidate SHA` as the final option. Its exact
parent, planned message, file set, bytes and modes must pass the same proof.
The runtime plan must have been sealed against the pre-commit inputs.

To resume, run the same invocation in the same checkout with the same plan and
journal. Reuse the same `--attempt` if specified. The tool proves an already
applied commit, push or draft without replaying it. Unknown outcomes with no
positive readback block. Preserve the journal and inspect the operation before
considering another attempt. A new candidate for an existing PR needs its own
reviewed plan and journal with the previous remote head pinned.

Git sends a normal single-ref push guarded by the old SHA from the server's
actual push advertisement. This uses an executable hook in private temporary
space. Git's ref update also checks the advertised SHA. An existing local hook
or configured hook path blocks this mode. The guard's disposable files are
removed after completion or a handled interruption. A hard termination can
leave a temporary directory. No candidate or recovery record depends on it.
Git uses the existing GitHub CLI authentication through its credential helper,
with redirects disabled. The tool neither reads nor prints credential values.

Draft creation uses an explicit head to prevent implicit pushes. The tool
checks exact branch, repository, draft metadata and head SHA before reuse and
after creation. Use one trusted writer for the checkout, journal and remote
branch. GitHub cannot make draft creation atomic with a concurrent ref move.
The tool checks the postconditions and stops on drift.

The adjacent `.remote.json` sidecar atomically preserves pending intents and the
last completed observation. A receipt binds the observed remote SHA and exact
draft. Receipts are worker observations and Gate 2 stays pending.

| Outcome | Exit | Meaning |
| --- | ---: | --- |
| DELIVERED | 0 | Exact delivery was observed. Required CI passed if requested. |
| CI_PENDING | 1 | Exact delivery was observed. Required checks are incomplete or have yet to appear. |
| BLOCKED | 2 | A validation, authorization or reconciliation check failed. Earlier mutations may have applied. |
| CI_UNKNOWN or UNKNOWN | 3 | CI observation or execution could not be confirmed. A CI_UNKNOWN receipt still records exact delivery. |
| CI_FAILED | 4 | Exact delivery was observed and a required check failed or was cancelled. |

Resume uses identical command arguments from any shell. The caller supplies the
dedicated checkout and the plan. This mode manages only its temporary guard and
durable journals.

## Repeatable checks

```sh
python3 -B -m unittest discover -s tests -p 'test_delivery*.py'
python3 -B -m unittest discover -s tests
python3.14 -B -m unittest discover -s tests
# Run the same suite with python3.9 when installed.
git diff --check
```

Tests use disposable local Git repositories and remote doubles. They establish
local behavior and interface orchestration, not live server behavior or authority
of a host-provided approval, journal or backend. CI retains the Python 3.9/3.14
matrix with an updated exact test inventory and existing skip policy.
