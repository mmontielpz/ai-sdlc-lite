# Draft notice for legacy branch retirement

**Draft for owner review.** The 30-calendar-day notice period starts at verified publication of an owner-approved notice. This draft and its review do not start the clock. `main` is the sole permanent active branch. `develop` and `master` remain frozen under [OD-30](product/OWNER_DECISION_AMENDMENTS.md). This work can proceed independently of downstream integration.

| Order | Legacy branch | Recovery commit | Commits unique to the branch at audit |
| --- | --- | --- | ---: |
| 1 | `develop` | [`d1cdf851bac17d84147e7509a63cb0bbe6581cef`](https://github.com/mmontielpz/ai-sdlc-lite/commit/d1cdf851bac17d84147e7509a63cb0bbe6581cef) | 0 |
| 2 | `master` | [`7f925cd0c45b6501d743d09ebd8c9569edced40e`](https://github.com/mmontielpz/ai-sdlc-lite/commit/7f925cd0c45b6501d743d09ebd8c9569edced40e) | 0 |

Hosted tip reads matched these SHAs. Both are ancestors of audited `main` at `e49d4fffeeaf750623d86e4a5df61a9640ab0ac8` and re-confirmed at `b04e3d0c120c1221af7a943eedae3e2a9aae8167` (`git rev-list --left-right --count` returned `174/0` for `master` and `81/0` for `develop`, i.e., `0` unique commits each). The [M-01 recovery record](../ROADMAP.md#m-01-closure-criteria-od-29-od-30-recorded-2026-11-27) reports a clean same-machine restore from remote essential custody. OD-36 restricted-copy and owner key-recovery obligations still apply.

## Replacement installation

For the current framework, follow the [quickstart](QUICKSTART.md) from a reviewed `main` commit. For authorized internal use, use the exact wheel identity in the [freeze checklist](../tasks/AI-SDLC-LITE-OPERATIONAL-READINESS-001/FREEZE_CHECKLIST.md), which records clean offline installation at `9318309`.

For the historical Copilot single-file Skill, migrate from the `master` URL to the commit-qualified reference. Run from the target project:

```bash
copilot --no-auto-update skill add --project https://raw.githubusercontent.com/mmontielpz/ai-sdlc-lite/7f925cd0c45b6501d743d09ebd8c9569edced40e/.agents/skills/ai-sdlc-lite/SKILL.md
copilot --no-auto-update skill list
```

In a disposable Git project with isolated Copilot configuration, Copilot CLI `1.0.117` added and listed this Skill. The installed file, the pinned response and the `master` response matched SHA-256 `b14382345789772649064863cb9089448aac0a569cc00191f48cacff2213d52a`. This check covers acquisition and installation of legacy instructions. The CLI, current four-file Skill bundle, inference and provider qualification are outside that observation.

## Retirement criteria and execution

1. After owner acceptance, publish the notice with replacement links, a verified publication date and removal dates at least 30 calendar days later. Existing branch-based clones and raw URLs can break when their ref is removed. Update scripts and bookmarks while both refs remain available.
2. At expiry, verify each exact hosted tip, ancestry from hosted `main`, recovery SHA and remote custody. Recheck replacement instructions, open PR bases and heads, current documents, workflow references and visible integrations. For `master`, reconfirm the commit-qualified Skill URL and the migration guidance. GitHub traffic is repository-wide and does not identify who used a ref or raw URL. Mirrors, cached links, private integrations and some App usage remain unknown. The owner must accept the residual risk per branch.
3. After separate authorization for each deletion and its protection changes, capture the exact legacy ruleset and classic protection settings. Start with `develop`. Remove only that ref from the legacy freeze rule and change its classic protection only if it blocks deletion. Delete only the named ref via the GitHub refs API. Read back branch absence, SHA recovery and the unchanged protections for `main` and any remaining legacy ref. Repeat separately for `master` after its own criteria are met. Retire an empty legacy ruleset only with owner authorization.
4. If deletion fails, restore the recorded protection settings before further work. If rollback is authorized after deletion, recreate only the removed ref at its recorded SHA, restore its ruleset and classic protection, then verify the exact ref, protections and affected URLs. Stop the next retirement until recovery is confirmed.
