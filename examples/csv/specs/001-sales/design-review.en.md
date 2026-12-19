# Design Review

<!-- design-review:begin 9e5538d41d8987bbd91225600dae46a7f3e508d9d7f743a58feee07c28597830 -->
## 1. Executive Summary

### Feature Overview

Accounting staff select a local UTF-8 CSV of sale dates, product codes and yen amounts to check totals by product and calendar month.

### Key Findings

An ambiguous date could put a sale in the wrong month while the grand total still balances. Agree on the export format before implementing validation. The plan keeps processing local and delays output until validation succeeds. No application or executable tests were present, and all four tasks are open.

## 2. Architecture

The planned Python desktop app passes selected rows through the standard `csv` reader to validation. The UI needs the source line on failure and a reliable save result on success. Neither handoff has been demonstrated.

```mermaid
flowchart TD
    A["Accounting selects local file"] --> B["Read UTF-8 CSV into list"]
    B --> C{"Dates and amounts valid?"}
    B -->|Read error| X["Response unspecified"]
    C -->|No| D["Show line in UI, write nothing"]
    C -->|Yes| E["Sum integer yen by product and year-month"]
    E --> F["User chooses destination"]
    F --> G["Write totals CSV"]
    F -->|Cancel| X
    G -->|Interrupted| X
    G -->|Complete| H["Local file, confirmation unspecified"]
```

## 3. Design Decisions

The plan records choices without explaining the alternatives. The trade-offs below are reviewer assessments. No interview decisions exist.

### DD-001 Local desktop workflow

| Option | Status | Trade-offs | Evidence |
|---|---|---|---|
| Python desktop picker | Documented | Keeps files local but requires desktop packaging and accessible dialogs | plan.md, T001 |
| Local command line | Proposed | Less UI work, requires users to handle paths | No staff trial |

Keep the picker unless staff can complete selection and recovery as reliably with commands. Neither approach controls folder sharing by itself. Groups 5, 6, 11 and 12.

### DD-002 Interpret the export

| Option | Status | Trade-offs | Evidence |
|---|---|---|---|
| Accepted field formats | Unresolved | Locale guessing can silently change the month | FR-001, FR-003 |
| One explicit schema | Proposed | Rejects unfamiliar exports but makes errors reproducible | No producer sample |

Start with one agreed format. Add an explicit variant only when a required producer cannot conform. Groups 1, 2, 5 and 11.

### DD-003 Hold rows until validation finishes

| Option | Status | Trade-offs | Evidence |
|---|---|---|---|
| List then validate | Documented | Separate passes are easy to inspect, memory grows with rows | plan.md |
| Validate and accumulate while reading | Proposed | Retains groups and line context, must discard totals on error | FR-003 only constrains output |

Prefer streaming if the list exceeds device limits. Both must withhold output through the last row. No second use of the list is documented. Groups 2, 4, 5 and 7.

### DD-004 Compute monthly totals

| Option | Status | Trade-offs | Evidence |
|---|---|---|---|
| Dictionary of integer yen by product and month | Documented | Handles interleaved rows, retains each distinct key | plan.md, FR-002 |
| One running subtotal | Proposed | Uses less state but splits repeated groups unless input is sorted | FR-001 gives no ordering guarantee |

Keep the dictionary. Include the year in the key to separate successive Januaries. Reconsider if producers guarantee grouped order and distinct keys exhaust memory. Groups 1, 4, 5 and 10.

### DD-005 Publish the result

| Option | Status | Trade-offs | Evidence |
|---|---|---|---|
| Write directly after validation | Unresolved | Few steps but an interruption could leave a partial file | T003 omits failure semantics |
| Stage locally then replace after consent | Proposed | Protects prior contents but needs space, cleanup and filesystem checks | No replacement contract |

Prefer staging if existing files may be replaced. Exclusive creation simplifies overwrite protection if new names are acceptable, though incomplete files still need handling. Groups 2, 5, 6 and 12.

## 4. Strengths and Weaknesses

The grouping algorithm has the clearest link to its goal. The weakest link is deciding which rows are valid. A correct sum cannot repair a misread month.

| Component | Importance | Confidence | Evidence |
|---|---|---|---|
| Parsing | High, silent misstatement | Low | No grammar or examples |
| Grouping | High, incorrect balances | Moderate in design | Explicit key, T004 unrun |
| Saving | High, prior report loss | Low | No interruption test |
| Picker | Medium, blocked access | Low | T001 pending |

Confidence would rise if an independently calculated file matched every group across years and a late bad amount left the destination unchanged.

## 5. Risks and Failure Modes

### A valid-looking date changes the month

#### Problem and impact

Different readers could interpret `03/04` in the same year as March or April. FR-003 cannot catch a value the parser accepts.

#### Mitigation

Agree with the export owner on date order, headers, quoting, signed yen and code preservation. Reject ambiguous input and retain physical line positions through parsing. Test correction and rerun after a quoted multiline field. Without an agreed line convention, staff may edit the wrong row.

### A failed save looks complete

#### Problem and impact

If storage fills during T003, staff could use truncated totals. If confirmation is lost after success, a retry could overwrite a good file.

#### Mitigation

The plan validates first. Also propose closing a temporary sibling before replacement, reporting success only after publication and keeping cancellation harmless. On error, identify the destination, inspect any existing result and retry from the source in a writable local folder. Inject failure before and after replacement and check for exactly the old or complete new contents. Storage capacity, recovery time and rehearsal results are unknown.

### A destination exposes or destroys sales data

#### Problem and impact

The picker could let staff replace the source or save to a shared folder. Local processing alone leaves other folder readers able to see product totals.

#### Mitigation

Propose rejecting source aliases, displaying the resolved destination and testing restricted and shared folders. Remove temporary copies on failure. FR-002 requires a file, so authorized readers can still copy it. The spec has no threat model or residual risk acceptance. The data owner should define permitted locations.

## 6. What Would We Have to Rewrite if Our Assumptions Changed?

These hypotheses have no history to establish likelihood. Format drift ranks first because it can silently change balances. Volume growth usually becomes visible through resource use.

### What if the exporter changes dates for accounting staff?

A new export layout may first appear at import. Obtain a sample before rollout, isolate parsing now and wait for a real variant before adding adapters. Preserve the grouping logic and output columns. Compare old and new fixtures for identical keys, including leading zeros, and reject unknown layouts. No other consumer was found to justify a shared package or coordinated releases.

### What if staff receive larger files?

Monitor row and group counts against peak memory on the smallest supported desktop. If rows outgrow memory, replace the list with streaming and keep the writer. If groups alone exceed capacity, evaluate disk storage then. Benchmark before peak use and compare exact totals and late rejection with the original fixtures. No baseline or advance warning is guaranteed.

## 7. Quality Assessment

FR-003 requires the offending line and no output for every invalid date or amount. Test the last row with both absent and existing destinations. Proposed checks include unchanged prior bytes and no success message. Measure elapsed time and peak memory on typical and largest exports. File sizes, device limits, acceptable delay and results are missing.

Observe first-time and experienced staff without coaching. Using keyboard and screen reader, check dialog names, focus, non-color error announcements, correction and reopening the right file. Record assistance, errors and successful recovery. Try long translations, supported writing directions and locale-specific date and yen displays against stored values. Supported locales, accessibility criteria and user results are unknown.

No estimate or staffing is recorded. Budget for desktop setup, synthetic fixtures with independent totals, fault injection, user sessions, diagnosis, fixes and reruns. Time a pilot before estimating. Keep parser and grouping tests independent of dialogs to reduce rerun costs.

## 8. Traceability

| Requirement | Decision or component | Task | Verification |
|---|---|---|---|
| FR-001 | DD-001, DD-002 | T001 | Add picker, UTF-8 and read-error checks |
| FR-002 | DD-003, DD-004, DD-005 | T003, T004 | T004 plans multiple months. Add interleaved products, year boundaries and output readback |
| FR-003 | DD-002, DD-003, DD-005 | T002, T004 | T004 names invalid dates only. Add bad amounts, exact displayed lines and no writes |

All tasks map to requirements. None explicitly verifies cancellation, destination conflicts or interruption recovery. T002 returning a line to the UI does not establish that staff see it.

## 9. Stakeholder Concerns

No role assignments, deadlines or direct feedback were found. These are proposed responsibilities and reviewer concerns.

| Role | Missing specification input | Feature concern and action |
|---|---|---|
| Product and accounting | Accepted export examples | Before implementation, agree on expected monthly balances even when grand totals match |
| Engineering | Save and overwrite rules | Before T003, demonstrate recovery on supported storage |
| Testing | Line numbering and expected files | Before acceptance, check late errors even if T004 passes |
| Documentation and support | Error wording and recovery steps | Before rollout, rehearse correction and retry with staff |
| Operations and data owner | Desktop and folder policy | Before deployment, verify permissions and available space |

Product should resolve whether a successful demo suffices when recovery remains untested. No marketing deliverable is identified for this local workflow. Revisit with product if external distribution is planned.

## 10. Review Findings

Accounting could receive plausible but incorrect totals. Resolve the input contract first, then demonstrate rejection and safe saving before relying on the report.

| ID | Severity | Decision and recommendation | Owner | Status |
|---|---|---|---|---|
| DR-001 | High | DD-002, DD-004. Which dates, amounts and codes are valid? Specify examples and compare each group under FR-002 | Accounting and export owner | Unresolved |
| DR-002 | High | DD-003, DD-005. How are lines counted? Extend T004 to prove FR-003 for late invalid amounts | Product and testing | Unresolved |
| DR-003 | High | DD-001, DD-005. Which paths may be replaced? Define safe cancellation, access and retry behavior for T003 | Data owner and engineering | Unresolved |
| DR-004 | Medium | DD-001, DD-003. Which devices, volumes and locales matter? Run the performance and recovery trials in section 7 | Product and testing | Unresolved |

No decisions were formally deferred. Additional parsers and disk-backed aggregation can wait for the triggers in section 6. The next check is a synthetic export with independently calculated monthly totals and a second copy containing a final invalid amount. This review grants no approval.

## Interview History

No entries.
<!-- design-review:end -->

## Manual Notes
