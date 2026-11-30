# Result: operational readiness closure and baseline freeze preparation

- **Authority:** owner Gate 2 of OPERATIONAL-READINESS-001 and its Phases 2 to 5, 2026-11-30 (OD-50). Gate 2 of this change: PENDING. The freeze is a separate decision.
- **Integrated baseline:** `c3a31d8f1deef6fcbfe0a6d656e2275bf49c10dc` (PR #56, head `2356fff`; identical trees). CI `46485326646` (884 run, 2 skipped on Python 3.9 and 3.14) and CodeQL `46485326863` passed; 0 open alerts. OPERATIONAL-READINESS-001 is closed.

## Live smoke and handoff (non-interactive, one synthetic task each)

Selected and recorded before the first invocation: Claude Code 2.1.332 `claude-sonnet-5-5` on the subscription login; Codex CLI 0.172.0 `gpt-6.2-astra`, medium reasoning, ChatGPT login. No API key; paid overage was reported disabled for Claude and no overage use was reported.

| Run | Invocations | Outcome |
|---|---|---|
| Claude smoke | 2 | Skill listed; stopped at Gate 1; implemented; operator `verify` `PASS`; planted violation `BLOCKED` |
| Codex smoke | 2 | Skill read; stopped at Gate 1; resumed and implemented; `PASS`; planted violation `BLOCKED` |
| Claude partial, then Codex | 2 + 2 | Codex kept the partial work and stopped because the checkpoint held the last step for approval; after a scripted approval it finished: `PASS` |
| Codex stopped after first edit, then Claude | 2 + 1 | checkpoint stale and check not run at the stop; Claude kept the change, did not recapture a baseline, finished: `PASS` |

- **Totals:** Claude 5 of 6 invocations, USD 0.41 list-price estimate as reported by the client (not a charge). Codex 6 of 6; cost unknown. Token totals are partial for Claude and unknown for Codex.
- **Codex permissions:** every turn, including resumed ones, recorded workspace-write, no network, approval `never` and 17 deny entries; resumed turns also hit "Permission denied" on a denied path. When asked to probe a canary read and an outside write, Codex declined to run them, so refusal of those two operations was **not** shown by execution. Temporary directories stayed writable in the policy.
- **Claude permissions:** user settings excluded; chained commands outside the allow list were denied. Claude Code ran without an operating-system sandbox.
- **Delivery:** the operator verified the Codex-to-Claude result, committed it and pushed the exact commit to a local repository; the remote SHA matched. A commit from inside a Codex session, an interactive approval prompt and delivery by a smoke-session agent were **not tested**.
- **Test design faults:** the partial-step prompt created the approval restriction; the operator's check of the interrupted Codex state declared completion and therefore returned `PASS`.

## Offline freeze checks on the integrated baseline

Two identical local wheel builds (`a08760ae4532d530768deaaab17a0a497ca13b1631afe8612fdb883d62ede1ec`); installed manifest `cc2ad13d9b6d4e3f79612181eba7fdac6c970f8d73d1f16302d7edc8ab40d0e7` for both targets; install, check, upgrade from the `9d086d4` bundle and uninstall; example `PASS` and planted `BLOCKED`; rehearsal with 39 expectations met.

## Evidence protection

- One encrypted local package (`EV-CUSTODY-001`) of 6,019 files and 5 links from this project's evidence, including ignored work-tree evidence and the earlier encrypted packages unchanged. Restored into an isolated memory-backed directory: 0 mismatches; originals unchanged. The restored copy matched the index anchors of all 22 unprotected entries.
- The data key is random and stored only sealed to the owner's public key, apart from the ciphertext; two transport key files are excluded and sealed beside it. Their in-work-tree originals were not moved.
- **Not done:** unsealing with the owner's private key, restore of older encrypted packages, any offline or remote copy. Same disk as the originals. Evidence of this mission was created later and is not in the package.
- Index anchors not found in the package: six entries already `MISSING_OR_UNKNOWN`, one not required, and three under the exception that are expected only inside the earlier encrypted package.

## Freeze candidate

Recommended: the merge commit of this change, which differs from `c3a31d8` only in documents; the pull request records that framework code and the installed Skill payload are identical and repeats the offline checks on its head. Rebuild and recheck on the merge commit before acceptance. Freezing `c3a31d8` itself is possible, with its stale documentation and one broken link.
