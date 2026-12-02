# Use Case: Repository Audit (Read-Only)

*Select alongside [quality-and-security.md](../practices/quality-and-security.md) when auditing architecture, governance, security, or consolidation readiness.*

## Scope & Authorization

- **Read-only invariant:** Zero repository mutations, zero checkouts/fetches/resets, zero test-suite side effects unless explicitly authorized.
- **Autonomy:** Bounded read-only audits inside verified read-only mounts/sandboxes are eligible for `delegated` authorization; unconfined host audits or sensitive IP require `supervised` review.
- **Evidence location:** Write all audit reports, matrices, and logs strictly outside the audited repositories in a private (`chmod 700`) directory.

## Execution Checklist

1. **Inventory first:** Record exact `HEAD` SHA, active branch, dirty/untracked counts, and `git status --porcelain` SHA-256 for every repository before inspection.
2. **Credential & secret hygiene:** Screen `.git/config` remote URLs and sensitive filenames (`.env*`, `*.pem`, `*.key`, credentials) without ever printing secret values; mask local secret files (e.g. `--ro-bind /dev/null`) inside read-only sandboxes.
3. **Preserve unmerged/dirty work:** Inspect unmerged branches (e.g., `origin/develop`) via read-only Git commands (`git show-ref`, `git log`, `git ls-tree`) before recommending archival or retirement.
4. **Epistemic discipline:** Explicitly separate *Observed facts*, *Documented historical claims*, *Derived conclusions*, *Recommendations*, and *Unknowns / NOT_CHECKED*. Never infer availability or safety from an inaccessible endpoint.
5. **Post-audit integrity check:** Re-verify every repository's `HEAD` SHA and `git status --porcelain` SHA-256 are byte-for-byte identical after the audit.

## Common Failure Modes

- Treating stale README/roadmap claims as live runtime facts.
- Recommending retirement of a repository without inspecting unmerged branches or dirty worktrees.
- Echoing `.env` or credential contents into logs or summaries.

## Minimum Sufficient Evidence

- Pre- and post-audit `HEAD` + working-tree integrity pass across all audited repositories.
- Exact file/line/SHA citations for every material finding and explicit `LIMITATIONS` / `UNVERIFIED` section.
- *Historical dogfooding reference (not a qualified experiment):* `GLOBAL-T-STRATEGIC-AUDIT-001` (17 read-only repos, `0` mutations).
