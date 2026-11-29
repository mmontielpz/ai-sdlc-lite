# Measurement contract (EXPERIMENTAL)

> **Status: experimental; not part of any release gate; no qualification, benchmark or optimization claim.** This is the data interface for later evaluation. It runs no experiment, calls no provider and changes nothing in the verifier, the Skill, the Experience schema or existing exit codes.

A **measurement record** (`ai-sdlc-measurement/1`) describes **one attempt at one task**: who ran it, under which conditions, what it consumed, how it ended and which evidence says so. Records are inert JSON. Validation checks structure and consistency only. **It does not authenticate a source, re-run a check or show that a value is true.**

Related contracts are reused, not replaced: the [result contract](../RESULT_CONTRACT.md) and verifier report remain the scope evidence, and the [Experience journal](EXPERIENCE_CONTRACT.md) remains the event capture. A record cites such files by digest. The benchmark protocol (`docs/research/BENCHMARK_PROTOCOL.md` in the source repository) still defines arms, controls, `M1` to `M5` and quality-adjusted cost.

## Commands

```bash
ai-sdlc measure new --task-id ID --attempt-id ID --classification internal --out record.json
ai-sdlc measure import --record record.json --fragment fragment.json --out merged.json
ai-sdlc measure validate RECORD...
ai-sdlc measure aggregate [--out summary.json] RECORD...
ai-sdlc measure export [--out table.csv] RECORD...
```

Exit 0 is success. Exit 2 is a refusal: `MEASUREMENT-INVALID: <code> (<field, file name or attempt id>)` or `BLOCKED: usage`. Files are named explicitly; no directory or session is searched. Outputs are new files and are never overwritten. An output that holds `internal` or `private` records is refused inside a Git work tree (`confidential_output_in_repository`); writing to standard output is not restricted, so redirect with the same care.

## Record rules

- **Closed schema.** Every field is required unless marked optional below; an unrecognised field is refused. The code in `ai_sdlc/measurement.py` is the validator.
- **No content.** Strings are enums, digests, timestamps or identifiers matching `[A-Za-z0-9][A-Za-z0-9._+-]{0,95}`. There is no free-text field and an identifier cannot hold a path, a sentence or an email address. An identifier can still hold a sensitive name or a token-like string: choose non-sensitive values.
- **Integers only.** Money is an integer number of millionths of a US dollar. Durations are milliseconds.
- **Timestamps** are UTC, `YYYY-MM-DDTHH:MM:SS[.ffffff]Z`, or `unknown` where allowed.

### Quantities: unknown is not zero

Every quantity is present in every record, in one of two forms:

```json
{"value": 0, "source": "s1", "coverage": "complete"}
{"unknown": "not_exposed"}
```

Reasons: `not_exposed`, `not_recorded`, `not_collected`, `ambiguous`, `withheld`. `coverage: partial` means a lower bound (a snapshot or an incomplete tally). A value, including zero, always names a source. The validator cannot tell that a sourced zero was really observed.

### Fields

| Section | Fields |
| --- | --- |
| `classification` | `synthetic`, `public-oss`, `internal`, `private`. A `public-oss` record may cite only `PUBLIC` evidence; a `synthetic` record cannot be `live` |
| `task` | `task_id`, `spec_sha256` (identical specification), `category`, `expected_outcome`, `scope`, `risk`, `complexity` (`level` and `method`: operator or agent judgment, **never calibrated**), `familiarity`, `dependencies`, `uncertainty`, `acceptance_criteria` (identifiers) |
| `attempt` | `attempt_id`, `parent_attempt_id` (or `null`), `included_in_parent_usage`, `start_revision`, `baseline_state`, `framework_revision` (`none` for a native arm), `provider`, `agent`, `agent_version`, `models`, `platform`, `configuration_sha256` (reasoning, permission and network settings), `session` (`fresh` or `persistent`), `session_ref`, `execution_mode` (`live`, `replay`, `mock`, `simulated`, `unknown`), `started_at`, `ended_at`, `termination` |
| `conditions` | `study_id`, `study_kind` (`observational`, `exploratory`, `confirmatory`; the last two need a study id), `framework` (for example `native` or `ai-sdlc-lite`), `governance` (`current`, `optimized`, `none`), `topology` (`single-agent`, `multi-agent`), `experience` (`enabled`, `disabled`) |
| `usage` | `uncached_input_tokens`, `cache_read_tokens`, `cache_write_tokens`, `output_tokens`, `reported_input_total_tokens`, `billed_units`, `model_responses`, `tool_calls`, `subagents`, `human_messages`, `corrective_interventions`, `governance_interventions`, `human_active_seconds`, `permission_prompts`, `manual_terminal_operations` |
| `cost` | `{"unknown": reason}`, or `basis` (`billed` or `list_price_estimate`), `amount_micro_usd`, `source`, `coverage`, and for an estimate `price_reference` (an evidence id) |
| `timeline` | intervals of `phase`, `started_at`, `ended_at`, `source`. Phases: `context`, `planning`, `implementation`, `verification`, `governance`, `rework`, `integration`, `external_wait`, `human_wait` |
| `outcome` | `disposition` (`accepted`, `rejected`, `failed`, `interrupted`, `abandoned`, `pending`), `decision` (or `null`: `by`, `at`, `revision`, `evidence`), `evaluator`, `evidence_integrity`, `checks` (`check_id`, `stage`, `result`, `mode`, `independence`, `revision`, `evidence`), `scope_violations`, `retries`, `recoveries`, `rework_cycles` |
| `provenance` | `capture` (`concurrent` or `retrospective`), `recorded_by`, `recorded_at`, `limitations` (identifiers) |
| `sources` | `id`, `kind`, `convention` (how the source counts), `collected_by`, `evidence` (at least one id) |
| `evidence` | `id`, `kind`, `sha256` or `unknown`, `classification` (`PUBLIC`, `INTERNAL`, `CONFIDENTIAL`, `RESTRICTED`), `index_ref` (an evidence index id, or `none`) |

`models: []` means unknown. `M2` maps to `corrective_interventions` (governance interventions are separate), `M3` to `rework_cycles`, `M4` to the four token fields and `cost`, `M1` to `started_at` of a record opened at approval and `decision.at`.

### Consistency checks

| Code | Refuses |
| --- | --- |
| `missing_field`, `unknown_field`, `schema_invalid` | structure |
| `duplicate_id`, `unresolved_reference`, `missing_evidence` | broken provenance: every source and every `pass`/`partial`/`fail`/`blocked` check cites evidence |
| `token_accounting` | the three input categories are **disjoint**; a complete provider input total smaller than the known parts, or different from three complete parts. A source that reports an input total including cache must be split before it is recorded |
| `zero_placeholder` | model responses without output tokens, or the reverse |
| `unsupported_cost` | `billed` without a `billing` or `provider-report` source or outside a `live` attempt; an estimate without a `derived` source and a price reference. Cost is never computed from tokens by this tool |
| `mode_conflict` | a synthetic live record; a live check inside a replay, mock or simulated attempt; delegated records that differ from their parent in mode or synthetic status |
| `invalid_timestamp`, `interval_outside_attempt` | bad or reversed times, a recording time before the attempt or decision times, a decision before the start, an interval outside the attempt (or after the recording time while the end is unknown) |
| `outcome_conflict` | a disposition that disagrees with termination; accepted or rejected without a human or independent-evaluator decision |
| `integrity_conflict` | `verified` evidence without digests. `verified` means the recorder re-checked digests, not authenticity |
| `delegation_conflict`, `unresolved_parent` | cycles, or a delegated record whose parent is not in the same command |
| `classification_conflict` | a public record citing non-public evidence |

Across records: `duplicate_record`, `conflicting_record` (same `attempt_id`), `task_profile_conflict` (same task described differently), `task_baseline_conflict` (a study task started from different revisions), `overlapping_attempts` (two counted attempts of one session in overlapping windows would count usage twice; an unknown start counts as overlapping, and an unknown end extends to the recording time).

## Aggregation

`aggregate` groups root attempts only when study, framework and revision, governance, topology, experience, mode, session, provider, agent, version, models, platform, configuration, capture method and synthetic status all match. A group with any unknown condition is `comparability: unverified`. `benchmark_eligible` is true only for live, non-synthetic, non-observational groups with no unknown condition, in which every record (delegated ones included) was captured concurrently and none has failed evidence integrity; eligibility is necessary and **not** sufficient: the protocol's pre-registration, independent acceptance and repetition rules still apply.

- **All attempts count**, including rejected, failed, interrupted, abandoned and pending ones. A group with pending attempts is `provisional`.
- Each quantity reports `known`, `unknown`, `partial` and a `status`: `complete` (with `total`), `lower_bound` (with `known_sum`), `unknown`, or `incompatible_sources` (different counting conventions are never added, and no number is given).
- Billed cost and list-price estimates are separate and never added.
- `per_accepted_task` gives numerator and denominator over all attempts, only when the total is complete; otherwise `unknown`, or `no_task_accepted`.
- Delegated records add usage and cost unless `included_in_parent_usage` is true. Their outcome counts are always added, so record each event once, on the attempt where it happened.
- Elapsed time sums root attempt windows. Timeline time is the union of intervals per attempt (and its delegated records), then summed over attempts. Phases may overlap, so **phase times are not additive**; time without an interval is unattributed, not idle.

`export` writes one CSV row per record with `UNKNOWN` for missing values, the coverage and counting convention of each quantity and the record digest.

## Importing provider data

`measure import` merges a fragment (`ai-sdlc-measurement-fragment/1`: `schema`, `recorded_at`, `attempt`, `usage`, `limitations`, `sources`, `evidence`) into a record. It fills unknown facts only; a differing known fact is `import_conflict`. Adding evidence lowers `verified` integrity to `partial`.

Provider extraction is kept outside this contract. For Claude Code, the source repository holds `adapters/agents/claude-code/extract_usage.py` (not part of the wheel): it reads **one explicitly named transcript**, counts usage once per response id, writes no message or tool content and marks coverage `partial` unless the operator passes `--final`. Subagent usage is not read, so delegation also makes totals partial. The transcript layout is not a stable interface.

## Benchmark comparisons

| Comparison | Distinguishing field |
| --- | --- |
| Native agent vs AI-SDLC Lite | `conditions.framework` |
| Fresh vs persistent sessions | `attempt.session` |
| Current vs optimized governance | `conditions.governance` |
| Single-agent vs multi-agent | `conditions.topology`, with delegated records |
| Experience enabled vs disabled | `conditions.experience` |

These fields only label records. No optimized governance, routing, orchestration or Experience reuse is implemented, and no comparison has been run.

## Limits

Records are recorder declarations; digests show byte identity only. Evidence files are not opened. A forged or selectively omitted record is not detected, including an omitted failed attempt. A copy of a record under a new attempt id is detected only through an overlapping `session_ref` window. Complexity labels are judgments. The tool has no calibrated estimates, statistics, significance tests or Pareto analysis.
