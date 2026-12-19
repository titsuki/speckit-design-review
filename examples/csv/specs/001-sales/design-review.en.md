# Design Review

<!-- design-review:begin bcb0e6a4728572ad2c943b83afcc3c42a2b9e13451fefd8852529e91ab642638 -->
## 1. Executive Summary

Accounting staff select a local UTF-8 export to check yen totals by product and calendar month. The planned Python desktop app validates the input before saving a CSV on the device.

A date accepted under the wrong convention can silently move sales into another month. Agree on the export format and error examples before implementing validation. Only the spec, plan and open tasks exist. No behavior has been demonstrated.

## 2. Architecture

The user chooses both files. The reader passes rows to validation, which must prevent output on any invalid date or amount. The plan leaves save failures and cancellation unspecified.

```mermaid
flowchart TD
    A["Accounting selects export · T001"] --> B["Python csv reader → row list"]
    B --> C{"All rows valid? · T002"}
    B -->|Read failure| U["Feedback and recovery unspecified"]
    C -->|No| D["Show line number · no output"]
    C -->|Yes| E["Sum integer yen by product and month · T003"]
    E --> F["User chooses destination"]
    F --> G["Write totals CSV · T003"]
    F -->|Cancel| U
    G -->|Write failure| U
    G -->|Success| H["Local report"]
```

## 3. Design Decisions

The plan records the choices below. Keeping sales on the device is explicit. Other implementation rationales are absent. The comparisons are reviewer assessments.

### DD-001 Desktop workflow

Documented · Python desktop with local file selection. A command line reduces UI work but loses the T001 picker. Revisit for unattended runs if accounting requests them. Groups 5, 6, 11, 12.

### DD-002 CSV interpretation

Documented · standard `csv` reader and validation. Field grammar is Unresolved. Proposed · accept one agreed format. Guessing multiple date orders can change the month. Add explicit variants only for verified exports. Groups 1, 2, 11.

### DD-003 Validation order

Documented · retain all rows and validate before summing. Proposed · validate and accumulate privately in one pass, discard on error. This saves row storage but needs a late-error test. Keep separate passes if memory fits and they simplify diagnosis. Groups 2, 4, 5, 7.

### DD-004 Grouping and arithmetic

Documented · dictionary of integer yen by product and month. A running subtotal needs sorted input, which FR-001 never promises. Include year in the month key and preserve code text unless accounting defines equivalence. Revisit if distinct keys exhaust memory. Groups 1, 5, 10.

### DD-005 File publication

Documented · save CSV after validation. Replacement policy is Unresolved. Proposed · start with new files only. Direct overwrite risks losing prior results. If replacement is needed, stage locally and test safe replacement on supported filesystems. Groups 2, 6, 12.

## 4. Strengths and Weaknesses

The grouping rule is strongest on paper. The weakest interface is the conversion of export text to business values. Correct arithmetic cannot repair a misread date.

| Component | Importance | Confidence | Evidence |
|---|---|---|---|
| Parsing and rejection | High · wrong month or invalid report | Low | FR-003 lacks accepted examples and line semantics. |
| Aggregation | High · incorrect balances | Moderate in design only | FR-002 and DD-004 align. T004 omits year rollover. |
| Saving | High · loss of a previous report | Low | T003 gives no interruption behavior. |
| Picker | Medium · blocked import | Low | T001 has no interaction test. |

## 5. Risks and Failure Modes

- An export containing `03/04/2026` could pass validation under incompatible interpretations. Compare against accounting's expected month. Proposed · reject ambiguous input until DD-002 is settled, show the source line and rerun after correction.
- A final bad amount after a quoted multiline record tests FR-003. Proposed · report the starting physical line counting the header, create nothing and leave existing files unchanged. Test that a corrected retry counts each sale once.
- A full disk can leave a plausible partial CSV. Proposed · write a private temporary file in the destination directory, publish only after successful close, then show the final path. Inject failure before publication and loss of feedback afterwards. Check for leftovers and verify any completed file before retrying.
- A writable shared folder may expose totals to other readers. The plan specifies local storage but no threat model or access checks. Proposed · block source aliases, display the destination and test denied writes and file permissions. Removing export breaks FR-002. The data owner must decide whether other local readers are acceptable.
- If the desktop runtime or local storage fails, accounting can retain the source and resume after support restores the environment. No supported versions, independent fallback, recovery time, capacity or rehearsal are recorded. Test restoration with a known export before relying on this path.

## 6. What Would We Have to Rewrite if Our Assumptions Changed?

### What if the exporter changes date formats for accounting?

This is the first compatibility risk to check because FR-001 depends on an external file. A changed sample may be the first warning. Isolate parsing now, retain the sum and writer, and add a format only when the producer supplies examples. Compare old and new exports against identical expected totals and rejected lines.

### What if larger exports exceed staff workstation memory?

This second hypothesis could block the entire run. No trend or warning interval is known for either change. Measure peak memory as rows and distinct keys grow. Switch to DD-003 streaming if rows dominate. If keys dominate, evaluate disk aggregation then, including local cleanup costs. Recheck exact totals and late rejection at peak load.

No second feature establishes a shared contract. Keep the sum independent of file handling so a future importer can reuse nonadjacent product grouping while applying its own date rules. A shared package would add release coordination without a known consumer.

## 7. Quality Assessment

FR-002 and FR-003 require correct totals and no output on invalid dates or amounts. Compare both DD-003 options on the same workstation with repeated codes, year boundaries and a final invalid row. Record elapsed time and peak memory. File sizes, limits, timing targets and results are missing.

Proposed · observe first-time and experienced accounting staff without coaching. Use keyboard and screen reader to select a UTF-8 file, hear the error and line, correct the export, retry and identify the saved totals. Check focus return, labels, noncolor status, long translated text, product codes and yen display. Record completion, errors and help. Supported locales, assistive tools and user results are unknown.

T004 has no effort estimate. Budget for fixture preparation, desktop and permission setup, execution, diagnosis, fixes and reruns. Staffing and environments are unknown. Prioritize failure cases over tuning without a measured delay.

## 8. Traceability

| Requirement | Decision or component | Task | Verification |
|---|---|---|---|
| FR-001 | DD-001, DD-002 | T001 | Check UTF-8 selection, unreadable input and cancellation. No test listed. |
| FR-002 | DD-003, DD-004, DD-005 | T003, T004 | Cross-month test planned. Check repeated and distinct codes, same month across years and saved CSV contents. |
| FR-003 | DD-002, DD-003, DD-005 | T002, T004 | Invalid date planned. Missing invalid amount, displayed line and absence of output for both cases. |

All tasks map to requirements and remain open. No task explicitly covers destination selection, interrupted saves or local access controls. No implementation or executable tests were available.

## 9. Stakeholder Concerns

No direct feedback, assignments or dates are recorded. These are proposed responsibilities and concerns.

| Role | Written gap | Feature risk and needed input |
|---|---|---|
| Product and accounting | Accepted formats undefined | A plausible total may be wrong. Supply expected exports and totals before T002. |
| Engineering | Overwrite rules absent | Even valid data can be lost during save. Set publication rules before T003. |
| Testing | Line numbering ambiguous | T004 could pass despite a partial file. Obtain expected lines and before/after file states before test design. |
| Documentation and support | No recovery instructions | Users may reopen stale results. Prepare error examples and a retry guide before rollout. |

No marketing deliverable is identified for this local accounting workflow. Product should revisit that gap if distribution expands.

## 10. Review Findings

Accounting could accept incorrect monthly totals even if the planned tests pass. Resolve input meaning first, then prove rejection and recovery.

| ID | Severity | Decision and recommendation | Owner | Status |
|---|---|---|---|---|
| DR-001 | High | Which headers, dates, signed yen values and code distinctions are valid? Approve examples with expected year and month under DD-002 and DD-004. | Accounting and product | Unresolved |
| DR-002 | High | Which line should FR-003 display? Extend T004 with both late failures and unchanged destinations under DD-003. | Product and testing | Unresolved |
| DR-003 | High | May users replace reports and which folders are allowed? Test interruption, permissions and retry under DD-005. | Data owner and engineering | Unresolved |
| DR-004 | Medium | What workload and desktop must be supported? Measure DD-003 alternatives and observe unaided recovery. | Accounting and engineering | Unresolved |

Start with a synthetic export and independently calculated totals, then change its last amount to invalid. No interview decisions or formal deferrals exist. Proposed · postpone disk aggregation until measurements show a need. This review grants no approval.

## Interview History

No entries.
<!-- design-review:end -->

## Manual Notes
