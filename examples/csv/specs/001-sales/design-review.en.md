# Design Review — Monthly Sales

> Fictional example.

<!-- design-review:begin 87a0348948b64aadb030344a7da89c609a3eb23bb7a5172aad4f078497b48aba -->
## 1. Executive Summary

An accountant selects a sales CSV and saves monthly totals by product as a local CSV. Validating all rows first keeps invalid records out of the final figures. The plan leaves the maximum input size open.

## 2. Architecture

Documented (plan.md, FR-001–003). The design is planned. Implementation and measured performance are unverified.

```mermaid
flowchart LR
    A["Accountant"] --> B["File picker"]
    B --> C["Read all CSV rows"]
    C --> D{"Validate dates and amounts"}
    D -->|Invalid| E["Show line number and stop"]
    D -->|Valid| F["Sum by product and month"]
    F --> G["Save totals as CSV"]
```

The UI accepts file selections, the validator identifies invalid rows and the aggregator adds integer yen amounts. Transaction details stay on the device.

## 3. Design Decisions

### DD-001 Load all rows before aggregating

Documented (plan.md). The rationale is missing. Confirmed (Q001, Q002). Current files are a few MB. Several GB is a hypothetical future size.

| Option | Simplicity | Memory use | Invalid row |
|---|---|---|---|
| Keep every row as planned | Validation and aggregation stay separate | All rows plus totals | Skip aggregation |
| Stream rows (Proposed) | Validate while accumulating | One row plus totals | Discard partial results |

Inferred. Keeping every row is simpler today. Revisit this if the largest real file exceeds available memory. Even with streaming, a large number of product and month combinations can exhaust memory.

## 4. Strengths and Weaknesses

| Component | Importance | Confidence | Evidence |
|---|---|---|---|
| Addition | High | High | Integer yen amounts avoid fractional rounding |
| CSV reader | High | Low | Nobody has measured peak memory while retaining every row |
| Error reporting | Medium | Medium | Users get a line number, but their ability to fix the error is untested |

## 5. Risks and Failure Modes

Selecting an unusually large file could freeze the UI before validation. Proposed (Q003). Check size before reading and offer to choose another file above the limit. File size alone cannot bound memory use after parsing.

If the disk fills up, the accountant could mistake a partially written report for final totals. Proposed. Write a temporary file in the destination directory and replace the report only after success. On failure, preserve the old report and offer another destination.

## 6. What Would We Have to Rewrite if Our Assumptions Changed?

### If sales grow to several GB, will reading one row at a time be enough?

Accounting uses files of a few MB today and has no commitment to larger exports (Q001, Q002). Keep the standard CSV reader and let the aggregation function accept an iterator. This keeps the integer addition rules reusable if retaining all rows exceeds the device’s memory budget.

Compare two files of equal size, one with repeated products and one with a different product on every row. Streaming can release old rows, but the totals dictionary still needs one entry per product and month. If that dictionary alone exceeds the budget, test a local database for the totals. In both cases, an invalid last row must leave no new report (FR-003).

## 7. Quality Assessment

Vary row count and product count independently on a representative device. Measure peak memory and elapsed time. Targets and test estimates are missing. Check whether users can find and fix a bad row with the keyboard alone. Regional date formats and screen readers remain untested.

## 8. Traceability

| Requirement | Design | Tasks | Verification |
|---|---|---|---|
| FR-001 | File picker, DD-001 | T001 | Japanese product codes |
| FR-002 | Integer totals and export | T003, T004 | One product across two months |
| FR-003 | Validator | T002, T004 | Invalid dates are planned for testing. Missing test for no output on invalid amounts |

Every task has a requirement. The size warning is a proposed addition.

## 9. Stakeholder Concerns

Accounting and testing staff have yet to comment. Inferred. Ask accounting how they would identify the final report if a save failed during month-end close.

## 10. Review Findings

Try loading all rows at current volumes. The most serious risk is treating a partial report as final after a failed save.

- High. Simulate a full disk and verify that the old report survives. Review the save procedure in T003.
- Medium. An arbitrary limit could reject an ordinary monthly file. Q004 is deferred.

| ID | Issue | Recommendation | Human decision |
|---|---|---|---|
| DR-001 | Warning threshold | Measure on representative hardware first | Unresolved (Q004) |
| DR-002 | Failed save | Replace only after successful completion | Unresolved |

## Interview History

- Q001 [risks] The reader keeps all rows in memory. How large are the biggest files you actually use?
  - Confirmed — A few MB now, possibly several GB in future.
- Q002 [simplicity] Is the forecast of several GB based on a specific commitment?
  - Confirmed — It is only a possibility. There is no current plan.
- Q003 [usability] What should happen when someone accidentally selects a large file?
  - Proposed — Check its size before reading and warn the user.
- Q004 [risks] Do we have memory measurements from a representative device to set the warning threshold?
  - Deferred — Decide after measuring on representative hardware.
<!-- design-review:end -->

## Manual Notes
