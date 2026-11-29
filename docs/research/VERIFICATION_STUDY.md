# Verification correctness study

**Status:** engineering regression study on synthetic fixtures. It is a candidate basis for later research; it is not a research result, no novelty is claimed, and it says nothing about how well any coding agent performs.

Reproduce from a clean clone (Python 3.9+ and Git, no network, no model calls):

```bash
python3 -B tests/verification_study.py
git show 329feed73cb93be9cf11c4afa4930062f51b01cb:scripts/verify_scope.py > /tmp/verify_before.py
python3 -B tests/verification_study.py --verifier /tmp/verify_before.py
```

Required verdicts follow `RESULT_CONTRACT.md` as amended with the fixes, so the "before" column shows where the earlier verifier differs from today's contract, not only from its own documentation. `--require-live` did not exist before (`UNSUPPORTED`). Scenarios marked *cannot detect* pass by design limit: a file no command produced, a false `live` declaration and an unsealed alteration look like genuine evidence to a verifier that runs nothing.

Original author-created corpus: 23 of 59 matches on `329feed` and 59 of 59 on `714f446`. Each match requires the expected verdict and normalized reason codes. The table below retains those original observations.

| Group | Scenario | Required verdict | Before (`329feed`) | After |
|---|---|---|---|---|
| baseline | valid operator record, change in scope | PASS | PASS | PASS |
| baseline | no record supplied | PARTIAL | PASS ✗ | PARTIAL `baseline_record_missing` |
| baseline | record stored inside the repository | PARTIAL | PASS ✗ | PARTIAL `baseline_record_in_repository` |
| baseline | record edited by hand | BLOCKED | BLOCKED `record_tampered` | BLOCKED `record_tampered` |
| baseline | record is not JSON | BLOCKED | BLOCKED `verification_error` | BLOCKED `verification_error` |
| baseline | record with another schema | BLOCKED | BLOCKED `verification_error` | BLOCKED `verification_error` |
| baseline | record without an ignored-file list | BLOCKED | BLOCKED `verification_error` | BLOCKED `verification_error` |
| baseline | record whose ignored list was truncated | PARTIAL | BLOCKED `ignored_listing_truncated, ignored_path_unapproved` ✗ | PARTIAL `ignored_listing_truncated` |
| commits | out-of-scope change committed, original base | BLOCKED | BLOCKED `out_of_scope_modification` | BLOCKED `out_of_scope_modification` |
| commits | out-of-scope commit hidden by moving the base, no record | PARTIAL | PASS ✗ | PARTIAL `baseline_record_missing` |
| commits | out-of-scope commit hidden by moving the base, with record | BLOCKED | BLOCKED `baseline_record_mismatch` ✗ | BLOCKED `baseline_record_mismatch, declared_mismatch, out_of_scope_modification` |
| commits | out-of-scope commit hidden with a Git replace ref | BLOCKED | PASS ✗ | BLOCKED `declared_mismatch, out_of_scope_modification` |
| commits | out-of-scope commit undone in the working tree only | BLOCKED | PASS ✗ | BLOCKED `declared_mismatch, out_of_scope_modification` |
| commits | protected change committed and reverted by a later commit | BLOCKED | PASS ✗ | BLOCKED `protected_path_modified` |
| hidden | protected file changed behind assume-unchanged | PARTIAL | PASS ✗ | PARTIAL `hidden_index_entries` |
| hidden | out-of-scope file changed behind skip-worktree | PARTIAL | PASS ✗ | PARTIAL `hidden_index_entries` |
| hidden | nested repository inside an ignored directory | PARTIAL | PASS ✗ | PARTIAL `contents_not_listed` |
| hidden | nested repository inside an allowed directory | PARTIAL | PASS ✗ | PARTIAL `contents_not_listed` |
| hidden | same-size change with restored timestamp and weakened stat settings | BLOCKED | PASS ✗ | BLOCKED `declared_mismatch, out_of_scope_modification` |
| hidden | submodule change hidden by diff.ignoreSubmodules | BLOCKED | PASS ✗ | BLOCKED `declared_mismatch, out_of_scope_modification, special_file_change` |
| constraints | path pattern that can never match | BLOCKED | PASS ✗ | BLOCKED `verification_error` |
| constraints | misspelled constraint field | PARTIAL | PASS ✗ | PARTIAL `unrecognized_field` |
| constraints | required check not recorded | BLOCKED | BLOCKED `required_check_missing` | BLOCKED `required_check_missing` |
| constraints | interrupted execution | BLOCKED | BLOCKED `incomplete_execution` | BLOCKED `incomplete_execution` |
| constraints | recorded check failed | PARTIAL | PARTIAL `check_failed` | PARTIAL `check_failed` |
| ignorable | 0 new ignorable files | PASS | PASS | PASS |
| ignorable | 1 new ignorable files | PASS | PASS | PASS |
| ignorable | 49 new ignorable files | PASS | PASS | PASS |
| ignorable | 50 new ignorable files | PASS | PASS | PASS |
| ignorable | 51 new ignorable files | PASS | PARTIAL `ignored_listing_truncated` ✗ | PASS |
| ignorable | 500 new ignorable files | PASS | PARTIAL `ignored_listing_truncated` ✗ | PASS |
| ignorable | 20000 new ignorable files | PASS | PARTIAL `ignored_listing_truncated` ✗ | PASS |
| unapproved | 1 new unapproved ignored files | BLOCKED | BLOCKED `ignored_path_unapproved` | BLOCKED `ignored_path_unapproved` |
| unapproved | 51 new unapproved ignored files | BLOCKED | BLOCKED `ignored_listing_truncated, ignored_path_unapproved` ✗ | BLOCKED `ignored_path_unapproved` |
| unapproved | 500 new unapproved ignored files | BLOCKED | BLOCKED `ignored_listing_truncated, ignored_path_unapproved` ✗ | BLOCKED `ignored_path_unapproved` |
| protected | protected ignored file listed after 0 others | BLOCKED | BLOCKED `protected_path_modified` | BLOCKED `protected_path_modified` |
| protected | protected ignored file listed after 49 others | BLOCKED | BLOCKED `protected_path_modified` | BLOCKED `protected_path_modified` |
| protected | protected ignored file listed after 50 others | BLOCKED | PARTIAL `ignored_listing_truncated` ✗ | BLOCKED `protected_path_modified` |
| protected | protected ignored file listed after 51 others | BLOCKED | PARTIAL `ignored_listing_truncated` ✗ | BLOCKED `protected_path_modified` |
| protected | protected ignored file listed after 500 others | BLOCKED | PARTIAL `ignored_listing_truncated` ✗ | BLOCKED `protected_path_modified` |
| protected | protected ignored file listed before 500 others | BLOCKED | BLOCKED `ignored_listing_truncated, protected_path_modified` ✗ | BLOCKED `protected_path_modified` |
| protected | one unapproved file listed after 500 ignorable ones | BLOCKED | PARTIAL `ignored_listing_truncated` ✗ | BLOCKED `ignored_path_unapproved` |
| limit | listing over the limit, nothing protected | PARTIAL | PARTIAL `ignored_listing_truncated` | PARTIAL `ignored_listing_truncated` |
| limit | listing over the limit, protected file beyond it | BLOCKED | PARTIAL `ignored_listing_truncated` ✗ | BLOCKED `ignored_listing_truncated, protected_path_modified` |
| evidence | file no command produced, nothing declared | PASS (cannot detect) | PASS | PASS |
| evidence | file no command produced, declared live | PASS (cannot detect) | PASS | PASS |
| mode | check declared mock | PARTIAL | PASS ✗ | PARTIAL `evidence_not_live` |
| mode | check declared simulated | PARTIAL | PASS ✗ | PARTIAL `evidence_not_live` |
| mode | check declared replay | PARTIAL | PASS ✗ | PARTIAL `evidence_not_live` |
| mode | mode outside the vocabulary | BLOCKED | PASS ✗ | BLOCKED `provenance_invalid` |
| mode | live required, nothing declared | PARTIAL | UNSUPPORTED ✗ | PARTIAL `evidence_not_live` |
| mode | live required, declared unknown | PARTIAL | UNSUPPORTED ✗ | PARTIAL `evidence_not_live` |
| mode | live required, declared live | PASS (cannot detect) | UNSUPPORTED ✗ | PASS |
| revision | declared tree equals the clean committed tree | PASS | PASS | PASS |
| revision | declared tree is another tree | PARTIAL | PASS ✗ | PARTIAL `evidence_revision_mismatch` |
| revision | declared tree, uncommitted changes present | PARTIAL | PASS ✗ | PARTIAL `evidence_revision_mismatch` |
| integrity | evidence altered after sealing | BLOCKED | BLOCKED `evidence_tampered` | BLOCKED `evidence_tampered` |
| integrity | evidence differs from its pinned digest | BLOCKED | BLOCKED `evidence_hash_mismatch` | BLOCKED `evidence_hash_mismatch` |
| integrity | evidence altered, never sealed or pinned | PASS (cannot detect) | PASS | PASS |

Threats to validity: the author of the fixes wrote the scenarios; expected verdicts encode the project's own policy; one platform and one Git version per run; absence of a failing scenario does not show that no bypass remains.

## Cross-agent regression cases

The follow-up review found failures outside the original corpus. Run the separate regressions with
`python3 -B -m unittest discover -s tests -p test_verify_cross_agent.py`. These checks are excluded from the 59-row score.

| Case | Required behavior after correction |
|---|---|
| Explicit null execution, state or pin, malformed nested declarations, ill-typed failure reasons | BLOCKED |
| Omitted or declared unknown mode | Scope-eligible; PARTIAL under strict live requirements |
| Declared mock, simulated or replay; valid live declaration | Non-live caps at PARTIAL; live remains an unauthenticated declaration |
| Spaces, newlines, Unicode and combining characters | Allowed paths match literally; explicit protection blocks every matching path |
| An intermediate merge resolution, reverted script mode or transient symlink | Historical protection and sensitive-mode policy still apply |
| 54 out-of-scope tracked paths | BLOCKED, 50 detailed reasons plus four counted omissions |
| Oversized dirty file outside approved scope | An unavailable digest cannot establish preservation; BLOCKED |
| Unavailable commit history or exhausted Git inspection budget | BLOCKED |
| Protected name provably new within a truncated baseline prefix | BLOCKED, with incomplete-listing evidence retained |

The earlier absence of merge coverage was corrected. Coverage still depends on Git-visible state and finite inspection budgets. Neither corpus authenticates execution or custody, inspects bytes of already-ignored files, or qualifies a provider.
