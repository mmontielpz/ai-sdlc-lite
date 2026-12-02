# Practice: Architecture & Design

*Original synthesis informed by IEEE SWEBOK v4 (Architecture & Design), ISO/IEC 25010:2023 (Maintainability, Compatibility, Flexibility), AWS Well-Architected, and Microsoft ISE Engineering Playbook.*

## Core Principles

- **Separate policy from mechanism:** Keep contracts, rules, and verification logic independent of execution orchestration, UI, or vendor-specific runtimes.
- **Acyclic, explicit boundaries:** Dependencies flow in one direction. Reject circular imports, hidden global state, and implicit cross-repository coupling.
- **Minimum Sufficient Engineering (MSE):** Prefer stdlib/native tooling and existing contracts (`/1` schemas) over new abstractions, databases, daemons, or speculative shared libraries.
- **Pure core, thin I/O shell:** Keep validation and domain logic deterministic and easily unit-tested; isolate filesystem, Git, and network side effects at the boundary.

## Trade-Offs & Decision Criteria

| Decision | Prefer | Only Expand When |
| :--- | :--- | :--- |
| **Contract evolution** | Additive, backward-compatible fields on existing `/1` contracts | Breaking semantics are demonstrably unavoidable and owner-approved |
| **Reuse vs. abstraction** | Copy small localized helpers until 3+ concrete call sites stabilize | Shared helper removes real divergence without coupling unrelated modules |
| **Compatibility vs. cleanup** | Preserve CLI aliases, import namespaces, and data formats during transitions | Explicit deprecation notice and migration path are verified |
| **Architecture records** | Concise ADR / design note for irreversible boundaries | Never write speculative architecture docs for unapproved future stages |

## Common Failure Modes

- Introducing a new schema version, package, or service where an additive change suffices.
- Breaking downstream consumers by renaming internal import namespaces or frozen schema IDs alongside a brand change.
- Leaving dead code, duplicate sources of truth (`AGENTS.md` vs. `SKILL.md`), or undocumented assumptions in place.

## Minimum Sufficient Evidence

- Diff review confirming scope containment and zero unintended cross-module coupling.
- Unit/contract tests verifying backward compatibility and boundary invariants.
- Explicit documentation of any trade-off, non-goal, or deferred item.
