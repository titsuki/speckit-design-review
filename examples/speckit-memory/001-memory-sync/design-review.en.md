# Design Review

<!-- design-review:begin 221e4ff466f0c113898d9ba0a73823b9a6f221081bf72235caf06d4017ec6a8a -->
## 1. Executive Summary

Spec Kit Memory 2.0.3 lets a coding agent carry project knowledge from one session to the next. It turns source code and optional specifications into documents that the next session can read before planning or implementing a change.

The main risk is easy to miss. If a developer interrupts a save, the next session can load a new plan alongside old requirements. Both files look complete. The reader gives no indication that they came from different runs.

This review covers commit `098a5a8` and the local feature documents for `001-memory-sync`.

## 2. Architecture

During synchronization, the core selects and masks source material. The agent writes the required drafts. API 2.0 plugins produce their own drafts from the material selected for each document. All drafts pass through the same writer.

```mermaid
flowchart TD
    A["Code and optional specs"] --> B["prepare: filter and mask"]
    B --> C["Agent drafts"]
    B --> D["Plugin drafts"]
    C --> E["Validate all drafts"]
    D --> E
    E -->|Rejected| F["Keep existing documents"]
    E -->|Accepted| G["Replace plan.md"]
    G -->|Interrupted| H["New plan, old requirements"]
    G -->|Continue| I["Replace spec.md"]
```

The diagram shows the two required files when both change. The writer processes targets in sorted order. Optional documents can add more steps.

## 3. Design Decisions

### DD-001 Replace each document separately

Documented. The writer validates every draft before changing any document. It then replaces files one at a time and tries to restore earlier files if a write raises `OSError` (`core.py`, lines 450–496). The README describes this limitation. It does not explain why the team chose this trade-off.

| Option | What the next reader sees after an interruption | Cost |
|---|---|---|
| Current implementation | A complete file for each target, possibly from different runs | No extra state after a successful save |
| Proposed completion marker | A warning until a fresh sync completes | Readers and writers must agree on when to clear the warning |
| Proposed versioned directories | The last complete set, if every reader follows the same pointer | Migration of existing paths and cleanup of old versions |

A marker is the smallest change worth testing if readers can wait for another sync. If they must keep working with the last complete set, a warning alone will not meet that need.

## 4. Strengths and Weaknesses

| Behavior | Importance | Confidence | Basis |
|---|---|---|---|
| Rejecting stale drafts | High | High | The retry in this review failed as expected after one file changed. |
| Restoring earlier writes after a disk error | High | Moderate | A test simulates a failed second write. Recovery itself can also fail. |
| Helping a developer recognize an interrupted save | High | Low | The reader returned both versions without a warning. No user study was available. |

## 5. Risks and Failure Modes

In a temporary project, I saved a first set of documents, prepared a second set and ran `commit --check`. The check passed. I then simulated `KeyboardInterrupt` just before the writer replaced `spec.md`.

| Operation | Observed result |
|---|---|
| Read immediately | `plan.md` came from the second run. `spec.md` came from the first. |
| Retry the same commit | The saved snapshot no longer matched the files on disk. The writer rejected the retry. |
| Prepare and commit a fresh run | Both documents came from the third run. |

The lock prevents a read while synchronization is in progress. Once the interrupted command releases the lock, the reader checks whether the files change during the read. Two files that have already stopped changing can still disagree.

A separate risk concerns plugin trust. The core masks the text it passes to a generator, but a Python child process still runs with the user's permissions. The plan documents this assumption. Project maintainers should decide who may install executable plugins.

## 6. Simplicity and Evolution

The existing lock and the proposed marker answer different questions. Is a writer active now? Did the last writer finish? Keeping those questions separate would let the UI explain why a new sync is needed without asking the user to remove a lock that no longer exists.

## 7. Quality Assessment

All 50 tests passed. The suite includes a run with 100 plugins and a rollback test for an ordinary write error. Neither establishes how quickly a developer can recover from an interruption. A useful next test is to give someone the two mismatched files and ask which version they would trust.

The extension has no graphical interface of its own. Its recovery instructions still need to make sense in the coding agent's text interface. I found no acceptance criteria for localization or accessibility.

## 8. Traceability

| Requirements | Implementation | Verification or gap |
|---|---|---|
| R1–R4, R8 | Commands, hooks and source selection | Installation tests verify registration. Actual agent behavior remains unverified. |
| R5, R9–R11 | Filtering, validation and document replacement | Tests cover masking and ordinary write failures. No requirement specifies what readers should see after an interruption. |
| R6–R7, R14–R15 | Plugin discovery and generation | Tests cover mixed providers, timeouts and changes to declared dependencies. |
| R12–R13 | Read-only access to memory | Tests cover changes during a read. The experiment above covers changes that occurred earlier. |

Task coverage is deferred because this feature has no `tasks.md`.

## 9. Stakeholder Concerns

Inferred. The person planning the next change needs to know whether the documents agree. The maintainer needs a recovery procedure that preserves handwritten notes. The tester needs a precise rule for when reading can resume. These are questions for the team to confirm.

## 10. Review Findings

The writer correctly rejects a stale retry. The reader can still accept the very combination of files that caused the rejection.

- High. Before relying on automatic reads, decide whether a reader may use documents from different runs. Add an interruption test for the chosen behavior.
- Medium. The feature plan assigns read hooks to consuming extensions. The current `extension.yml` already registers both hooks. Update the plan so an integrator does not register them twice.

| ID | Decision | Recommendation | Status |
|---|---|---|---|
| DR-001 | What should a reader do after an interrupted save? | Warn and request a fresh sync unless continued access is required. | Unresolved |
| DR-002 | Who registers the read hooks? | Keep registration in Memory and correct the feature plan. | Unresolved |

## Interview History

No entries.
<!-- design-review:end -->

## Manual Notes
