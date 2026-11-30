# Acceptance checklist for EXPERIMENTAL-BASELINE-FREEZE-001

The owner accepted the following baseline on 2026-11-30 for bounded internal experimental use only (OD-51).

- Git commit `9318309c895cfc80cbfeae985b00f9346f835dc4` (PR #57).
- Wheel SHA-256 `0a1dfb2953b535a81b0072199ca7f77cb5244638836416ff75cd98f5509720f9`.
- Installed Skill manifest SHA-256 `cc2ad13d9b6d4e3f79612181eba7fdac6c970f8d73d1f16302d7edc8ab40d0e7` for both targets.

The applicable tier is V1 Experimental in [Release Gates](../../docs/product/RELEASE_GATES_RECONCILED.md#31-release-tiers-and-what-each-claims). Both human gates and public release requirements remain in force. No tag, publication, release, or deployment is authorized.

| # | Criterion | State for the accepted baseline |
|---|---|---|
| F1 | Exact integrated revision and green hosted checks | **PASS**. [CI 46490974081](https://github.com/mmontielpz/ai-sdlc-lite/actions/runs/46490974081) and [CodeQL 46490972735](https://github.com/mmontielpz/ai-sdlc-lite/actions/runs/46490972735) passed on the accepted SHA. |
| F2 | Reproducible wheel | **PASS**. Two offline builds under the same pinned toolchain produced identical bytes. The verified wheel is retained. |
| F3 | Installed Skill manifest | **PASS**. Clean apply and check succeeded for both targets and yielded the same manifest hash. |
| F4 | Clean-project installation and verification | **PASS**. Offline install, legacy upgrade, and uninstall succeeded. The example returned `PASS` and the planted path returned `BLOCKED`. |
| F5 | Agent smoke for the agents in scope | **Observed** for Claude Code and Codex, once each on a synthetic task. Claude Code is primary and Codex is observational. AGY remains unverified and is excluded. |
| F6 | Handoff rehearsal in both directions | **PASS within observed scope**. The simulated rehearsal met 39 expectations. Each live synthetic handoff ran once. Claude-to-Codex required a second approval. |
| F7 | Capabilities and limits | **Accepted** within the limits below. |
| F8 | Evidence custody | **PARTIAL**. Temporary internal-use exception expires **2026-12-27**. Verified offline and remote encrypted copies and owner private-key recovery are outstanding. Complete evidence protection is unclaimed. |
| F9 | Internal-use restrictions | **Accepted** as stated below. |
| F10 | Controlled patch policy | **Accepted** as stated below. |
| F11 | Exact revision and distribution accepted | **Accepted** by the final owner decision (OD-51) for the commit and both hashes above. |

Historical agent and handoff evidence is in the [freeze preparation result](../AI-SDLC-LITE-FREEZE-PREPARATION-001/RESULT.md). Final validation and custody records are retained privately outside Git.

**Capabilities (F7)**, highest step with evidence for `c3a31d8`. No capability is rated `Qualified` or `Pilot-used`.

| Capability | Step | Basis |
|---|---|---|
| `baseline`, `verify` | Observed | deterministic suite; operator use on live smoke output |
| `seal`, `delivery` (local commit and recovery) | Tested | deterministic suite only |
| Skill install, check, upgrade, uninstall | Tested | deterministic suite and offline F4 |
| Claude Code with the Skill | Observed | 2.1.332, non-interactive, one synthetic task |
| Codex with the Skill (observational) | Observed | 0.172.0, non-interactive, one synthetic task |
| Handoff between the two agents | Observed | once in each direction |
| Interactive Codex permissions and host approval | Documented | not exercised |
| Experience journal, measurement records (experimental) | Tested | deterministic suite; rehearsal and smoke capture |

**Limits to state (F7):** Linux only; verification is after execution and does not confine an agent; the verifier runs no checks; records are unauthenticated; untracked contents are not read by default; journal and measurement are experimental; Codex observational and unqualified; no benchmark, efficiency or independent-person evidence.

**Internal-use restrictions (F9):** only projects the owner authorizes by name; both human gates; no public, support or qualification claim; no confidential or third-party data in framework records; observations kept private and outside Git; each task records the frozen identity (commit and wheel SHA-256).

**Controlled patch policy (F10):** patch only a false `PASS` or missed protected or scope violation; loss or unrequested change of data; exposure of secrets or confidential data; an install or upgrade failure with no workaround; or a provider change that breaks the gates. Each patch has its own two gates, the smallest change, a regression test and a new recorded identity; observations stay separated by identity. Everything else goes to the findings register for the next version.

The F8 exception leaves custody PARTIAL. AGY remains outside the accepted baseline.
