# Design review guide

## How to review the feature

Reconstruct one user operation from the project's requirements, design, code and tests. List the choices that determine how the operation works. Derive candidate findings from these sources before reconciling prior reviews.

1. Work through all 13 groups. Address every applicable question in **Original Questions**. Give a specific reason for exclusions, such as a feature with no user interface. Skip the corresponding probes. Preserve the original English wording whenever quoting a question.
2. Apply each **Review Procedure**. Read the linked framework files relative to this guide when applicable. Reuse the results across groups. Try to disprove each answer. Never attribute examples in **Insufficient Answers** to the team.
3. Compare each claim with the **Required Evidence**. Cite a requirement, contract, symbol, test, observation or interview answer. Say what it establishes. A planned test leaves behavior unverified. Record what is missing and the check that could settle it.
4. Use the **Follow-up Strategy** when an answer could change a decision. In automatic mode record the unresolved question or next check. In interactive mode use the group's interview topic. Use `decisions` for a trade-off spanning several groups.
5. Before saving, check that every applicable group has an assessment or an explicit evidence gap. Check that every material choice appears in the decision analysis. Report concrete findings and their evidence. Omit the question bank, framework instructions and working notes.

## From answers to the report

Use the groups below as starting points. One answer can inform several sections. Explain the evidence once and refer back to it by ID where useful. Write the executive summary last.

| Report section | Question groups | How to use the answers |
|---|---|---|
| 1 | All | Under **Feature Overview**, introduce the user, problem, inputs and result. Under **Key Findings**, explain the most consequential choice, the main concern and what remains outside scope or unimplemented. |
| 2 | 1, 2, 6, 12 | Follow the operation from input to result. Show who does what, data movement, failures and unknown behavior in the diagram. Connect interfaces to code. Add a sequence or state diagram if needed. |
| 3 | 2, 3, 4, 5, 6, 7, 10, 12 | Compare the material choices using the decision procedure below. Include any other group whose answer changes an option or its justification. |
| 4 | 3 | Compare importance and confidence independently. Identify the strongest and weakest components and the consequences of weak evidence. |
| 5 | 2, 6, 12 | Trace triggers, consequences, detection and recovery. Assess contingency plans, threats, remedies and the rationale for residual risk against the spec. |
| 6 | 5, 6, 7, 10 | For each material change from group 7, weigh reuse and simplification against migration costs. Identify the smallest response, when to act and what would prove it works. |
| 7 | 4, 11, 13 | Compare targets and observations for reliability, performance, usability and maintainability. Assess test effort, accessibility, localization and evidence of user success. Explain exclusions. |
| 8 | 1 | Check requirements against decisions, implementation, tasks and verification in both directions. Identify omissions. Defer task coverage when tasks are unavailable. |
| 9 | 8, 9 | Separate concerns about the written spec from concerns about feature behavior. Attribute feedback, identify missing input and justify deferrals. Never invent testimony. |
| 10 | All | Lead with the most consequential outcome. Prioritize findings by user impact. Cite evidence, recommend a remedy and identify who can decide. Include untested assumptions, candidate requirements, open questions, deferrals and the next verification step. |

### How to derive design decisions for section 3

1. Walk the operation again. Which choices about responsibilities, dependencies, data formats, trust or workflow affect user outcomes or the cost of future work? Check each such choice even when a single failure dominates the test results.
2. For each material choice, identify the question groups that challenge it. Apply group 5 to the simplest viable alternative. Use the other relevant answers to show what each option gains, loses or leaves unverified. If the simpler option still works, say what evidence would justify the extra complexity.
3. Give each independent choice a stable identifier such as DD-001. Preserve existing IDs and their meanings. Explain the problem, the current or proposed choice, the team's recorded rationale and the condition that would reverse the choice. If the rationale is missing, say so. Implementation alone cannot establish intent. Where the choice is still open, compare the options and mark it Unresolved.
4. Cite the groups that informed each decision, for example "Groups 2, 5 and 6". Reserve Q IDs for actual interview records. Link relevant answers and deferrals. Use Proposed for new options and keep reviewer recommendations distinct from decisions the team confirmed.

For example, a failed delivery might reveal two choices. Should issuing an invoice depend on email delivery? Can a second provider safely retry a message? The first turns on what the customer must receive before issuance counts as complete (groups 1 and 5). The second turns on what the provider records when its reply is lost (groups 2 and 6). Each needs different evidence.

### How to present the answers

Use the ten report headings verbatim and in order. Replace all placeholders, adapt the Mermaid diagram to the actual operation and repeat decision and scenario blocks as needed. Use level-three headings inside sections. Aim for a five-minute read.

In section 5, give each risk or failure mode its own level-three heading with two short subsections, **Problem and impact** and **Mitigation**. Distinguish existing safeguards from proposed measures. Where relevant, include detection, recovery and residual risk under **Mitigation**.

Make the first sentence of each paragraph useful on its own. Name the operation, person or decision and the consequence. Explain the cause with a concrete event. Express uncertainty in the sentence containing the claim. Reserve standalone status labels for tables and interview records.

| Weak opening | Opening that gives the reader context |
|---|---|
| The main risk is easy to miss. | If a clerk retries after a lost delivery receipt, the customer may get a second invoice. |
| Documented. | The mail contract allows the sender to retry a delivery after a timeout. |
| Inferred. | A clerk might retry because the screen shows no receipt for the first attempt. |

Keep earlier confirmations when new evidence conflicts and explain the discrepancy. For findings use Critical, High, Medium or Low. Give each decision requiring human input a stable identifier such as DR-001. Cite relevant design decisions and interview answers. Record the explicit decision or mark it Unresolved. Never grant approval on anyone's behalf.

## The list of questions

The introduction below and the **Original Questions** in groups 1–13 are quoted from Scott Berkun’s [*Making Things Happen*](https://www.oreilly.com/library/view/making-things-happen/9780596517717/) (O’Reilly Media, 2008), pp. 151–152. The passage appears in chapter 7, “Writing good specifications,” under “Reviews and feedback,” in the subsection “The list of questions.”

This extension adds the group headings, interview topics and review guidance.

### Editorial Guidelines

Please respect the original author's work when modifying or redistributing this document.

- Preserve the attribution and clearly distinguish quoted material from original contributions.
- Keep quotations limited to what is necessary for the purpose of the review guidance.
- Preserve the original wording of quoted questions. Do not paraphrase them to circumvent copyright restrictions.
- When modifying the document, reassess whether the extent and purpose of the quotations remain appropriate.

These guidelines express the project's editorial principles and do not impose additional restrictions on the Apache License, Version 2.0.

### Introduction by Scott Berkun

> There are some questions that need to be asked in every spec review based on the common things people have seen go wrong over the years. Even if asking tough questions doesn’t find specific issues, they do force the team to think more critically about what they are doing. Remember, this isn’t a final exam—it’s OK for everyone to know what the questions will be before they show up. It’s in your interest to make sure everyone walks into the review prepared.
>
> Because designing and spec writing are optimistic processes, it’s up to the people in the review to be skeptical and probe for things that might have been overlooked. (Be careful not to be mean. Being critical does not require going out of your way to be cruel or to make people feel bad. If a team is woefully under prepared for spec reviews, the responsibility is often as much on the team leaders as the individuals.) Even if the team knows the right questions, someone has to push and dig to make sure real answers come out.
>
> Here’s my list, although I encourage you to revise these questions and add your own:

## 1. Work coverage

Interview topic `traceability`

### Original Questions

> Does the programmer’s list of work items match the spec? How does each major component in the spec relate to each work item? Where in the design is it most likely that we’ll find overlooked work items?

### Review Procedure

1. Trace each acceptance scenario from the user's first action to the observable result. Map each component and handoff to implementation and verification tasks.
2. Walk backward from every task to the requirement or operational need it serves. Inspect what happens between tasks, especially migration, cancellation and recovery.
3. Identify the omission most likely to survive a happy-path demo. If tasks are unavailable, name the work to check later and defer the coverage verdict.

### Insufficient Answers

- "Every requirement has a ticket."
- "Integration is part of implementation."

### Required Evidence

- Requirement and task references that describe the same behavior, including the expected outcome on failure.
- A named verification step for each critical handoff, or the exact gap in the plan.

### Follow-up Strategy

If the answer cites a broad task, ask "Which acceptance check would fail if the team skipped this step?" If no check exists, identify the user-visible consequence and propose one.

## 2. Failure and recovery

Interview topic `risks`

### Original Questions

> How is this design most likely to break? What are the weakest components or interfaces? Why can’t they be improved?

### Review Procedure

1. Apply [HAZOP](frameworks/hazop.md) to critical operations and handoffs. Identify the most plausible failure and the weakest interface.
2. Where one participant directs another, use [STPA](frameworks/stpa.md) to check how feedback guides the next action. Trace persisted state, detection, recovery and the effect of repeating the operation.
3. Compare a concrete improvement with the current behavior. Identify the constraint that prevents it and whether that constraint can change.

### Insufficient Answers

- "The framework handles errors."
- "We retry three times."

### Required Evidence

- An interface contract or implementation showing what happens before success is acknowledged and what survives an interruption.
- A recovery test, incident record or proposed fault scenario with a specific expected end state. Distinguish predictions from observations.

### Follow-up Strategy

If retries are the remedy, ask "If the operation succeeded but its reply was lost, what would happen on the next attempt?" If a fix is called too expensive, ask which cost dominates.

## 3. Strengths, weaknesses and confidence

Interview topic `confidence`

### Original Questions

> What is the strongest aspect of this design? What is the weakest? What are we most and least confident about? Are our strength and confidence centered around the most important components?

### Review Procedure

1. Rank components by the harm users would suffer if each failed. Independently rank confidence in each component's behavior.
2. Identify the strongest and weakest design choices and the best and least supported claims. Check whether those rankings agree.
3. Challenge the most consequential claim with weak support using [ATAM](frameworks/atam.md). Check any loss scenarios from group 2. Describe one result that would change the assessment.

### Insufficient Answers

- "The team knows this stack well."
- "Coverage is high across the project."

### Required Evidence

- A concrete user outcome explaining each high importance rating.
- Component-specific measurements, representative tests, operational history or a stated gap explaining confidence. Identify the limits of that evidence.

### Follow-up Strategy

If confidence rests on past success, ask "Which conditions in this feature differ from the cases that worked before?" Prioritize a difference that could invalidate the strongest claim.

## 4. Quality targets and test effort

Interview topic `quality`

### Original Questions

> Do we have the right level of quality? Will this be as reliable, performant, and usable as our project vision demands? Are the test estimates realistic?

### Review Procedure

1. Use [ATAM](frameworks/atam.md) to turn reliability, performance and usability goals into measurable scenarios. Record missing targets explicitly.
2. Compare the targets with results under representative load, devices, data and failure conditions. Identify where additional quality would add little user value.
3. Reconstruct the test estimate from setup, data preparation, execution, diagnosis, fixes and reruns. Check available people and environments against that estimate.

### Insufficient Answers

- "It feels fast on my laptop."
- "Two days of QA should be enough."

### Required Evidence

- A user task, operating conditions and an acceptance threshold for each material quality claim, with matching measurements where available.
- Test scope and effort assumptions supported by a comparable run or a breakdown of the work.

### Follow-up Strategy

If an estimate covers only execution, ask "Which part of the schedule pays for reproducing a failure and rerunning the affected cases?" If the target is vague, ask when delay or failure first disrupts the user's work.

## 5. Simplicity

Interview topic `simplicity`

### Original Questions

> Why isn’t a simpler design better? Do we really need this much complexity or functionality? What evidence do we have or what sound argument can be made not to make this simpler?

### Review Procedure

1. Construct the simplest viable alternative that serves the same users. Remove one feature, service or abstraction at a time.
2. Identify the first requirement the simpler design fails to satisfy. Check the evidence for that requirement and whether it applies today.
3. Use the same scenarios from [ATAM](frameworks/atam.md) for both options. Compare implementation, testing, operation, maintenance and the cost of changing course later. If both designs meet current needs, say what justifies paying more now.

### Insufficient Answers

- "We might need it someday."
- "This is an industry best practice."
- "It improves scalability."

### Required Evidence

- A specific requirement, measured constraint or failure scenario that distinguishes the options.
- A reasoned cost comparison with assumptions, trade-offs and the condition that would reverse the choice.

### Follow-up Strategy

If the argument depends on growth, ask "What observation would tell us that the simpler design has stopped being sufficient?" If growth is speculative, ask what would make waiting costly or irreversible.

## 6. Dependencies and contingency plans

Interview topic `risks`

### Original Questions

> What dependencies does this design have? Are there technologies, corporations, projects, or other specifications that might fail in a way that damages or prohibits this work? Do we have any contingency plans?

### Review Procedure

1. Trace the feature through the commitments it relies on. Identify who controls each commitment and which user outcome depends on it.
2. Apply [Assumption-Based Planning](frameworks/assumption-based-planning.md) to these commitments. Which assumptions are both vulnerable and essential to the outcome?
3. Walk through the contingency plan from the first warning to restoration. Check whether the fallback depends on the same assumption and whether there is time to act.

### Insufficient Answers

- "The vendor guarantees availability."
- "We can switch providers."

### Required Evidence

- A versioned contract, support commitment, project milestone or responsible party for the assumption.
- A fallback with an activation condition, owner, capacity, recovery time and a rehearsal result or explicit verification gap.

### Follow-up Strategy

If a substitute exists, ask "What would prevent us from switching today?" If there is no substitute, ask which user tasks can continue and how pending work will be recovered.

## 7. Likely changes and their impact

Interview topic `architecture`

### Original Questions

> Which elements of the design are most likely to change? Why?

### Review Procedure

1. Assume every current defect has been fixed. Apply [Assumption-Based Planning](frameworks/assumption-based-planning.md) to the design choices, including internal ones. Reuse the commitments identified in group 6. Cite the project evidence behind each premise.
2. Use [HAZOP](frameworks/hazop.md) to vary properties of the operations that rely on those premises. Which variations would force a different design even if every participant followed the current rules?
3. Rank credible changes by likelihood, impact and warning time. Separate observed trends from hypotheses. State why each selected change matters to this project.
4. Give each independent scenario a question heading naming what changes and who is affected. Trace the first consequence, what survives, the smallest necessary rewrite, the signal to act and a test that would establish recovery. Compare acting now with waiting.

### Insufficient Answers

- "Everything is configurable."
- "The API is future-proof."

### Required Evidence

- A change history, roadmap item, policy deadline or explicitly labeled hypothesis explaining the forecast.
- A concrete change example with affected consumers, compatibility constraints and the cost of migration.
- A baseline and a check that distinguishes success from silent degradation, or a precise account of the missing measurement.

### Follow-up Strategy

If configuration is the answer, ask "Which existing records or clients would still need to change after we update that setting?" If a test passes, ask "What result could pass this test and still lead the user to make the wrong decision?"

## 8. Readiness of specialist teams

Interview topic `stakeholders`

### Original Questions

> Do test, documentation, marketing, and all other specialized roles assigned to this project have all the information they need to do their best work? What are their top concerns, and how will they be addressed? Or, are there sound reasons we can ignore them?

### Review Procedure

1. Identify the people responsible for testing, documentation, marketing, operations, support and other work this release needs. Use the actual project roles.
2. For each role, name the deliverable, the information needed to produce it and the latest useful delivery date. Check whether those inputs exist and are accessible.
3. Trace each leading concern to an action and owner. For a proposed deferral, identify who bears the impact and what makes it acceptable.

### Insufficient Answers

- "Everyone has access to the spec."
- "Support can figure it out after launch."

### Required Evidence

- A role-specific deliverable and its inputs, such as reproducible test data, error messages, product limits or a recovery procedure.
- Direct feedback or an explicit gap, plus the reason, consequence and decision owner for any deferral.

### Follow-up Strategy

If a team is described as ready, ask "Which part of its deliverable can it complete with the information available today?" If a concern is dismissed, ask who assessed the impact on that team's work.

## 9. Product, engineering and testing concerns

Interview topic `stakeholders`

### Original Questions

> What are the PM’s, programmer’s, and tester’s major concerns with this specification? With this feature?

### Review Procedure

1. Examine the product manager's, developer's and tester's perspectives separately. Distinguish ambiguity in the written specification from a risk that remains even if the feature works exactly as written.
2. Identify the most consequential concern for each role on both dimensions. Separate reported concerns from reviewer hypotheses and missing input.
3. Compare their release criteria. When they conflict, describe a case in which the roles would make different decisions and identify who can resolve it.

### Insufficient Answers

- "Nobody objected in planning."
- "The PM signed off, so the team agrees."

### Required Evidence

- Attributed review comments, acceptance examples or confirmed interview answers for reported concerns.
- A decision, unresolved disagreement or missing perspective with its consequence for implementation or release.

### Follow-up Strategy

If the answer focuses on unclear wording, ask "If the team implemented the clarified specification perfectly, what would still worry you about shipping this feature?" If someone speaks for another role, check the source of that claim.

## 10. Reuse across features

Interview topic `architecture`

### Original Questions

> Are there opportunities to share or borrow code with other features being built for this project?

### Review Procedure

1. Look for similar behavior in existing and planned features. Compare inputs, outputs, error handling, permissions and business rules.
2. Try a specific reuse option, such as calling an existing service or sharing a pure calculation. Identify the smallest part whose meaning is genuinely shared.
3. Compare duplicated maintenance with the coupling, coordination and compatibility costs of sharing. Consider what happens when one feature changes independently.

### Insufficient Answers

- "The code looks the same."
- "We'll put it in a shared library."

### Required Evidence

- Named implementations or designs and examples demonstrating equivalent behavior, including at least one edge case.
- Ownership, release constraints and a case showing how either consumer could evolve without breaking the other.

### Follow-up Strategy

If two features look identical, ask "Which rule could change for one feature while staying fixed for the other?" If reuse is rejected, ask which concrete incompatibility makes the existing code unsuitable.

## 11. Accessibility and localization

Interview topic `usability`

### Original Questions

> Have we met our accessibility and localization requirements for the UI?

### Review Procedure

1. Identify the supported interaction methods, assistive technologies, locales and applicable acceptance criteria for the UI.
2. Walk a critical task and its error recovery using keyboard navigation, focus order and accessible names. Check how users perceive status changes without relying on color alone.
3. Repeat with relevant translated strings, text expansion, writing directions and date, number or currency conventions. Check what users enter, what gets stored and what they see again.

### Insufficient Answers

- "We use accessible components."
- "All the strings are in translation files."

### Required Evidence

- Applicable requirements tied to screens, controls and supported locales, or a specific reason the feature has no relevant UI.
- Task results with the relevant input methods, assistive technologies and locale data. Identify untested combinations and their user impact.

### Follow-up Strategy

If the answer cites a component or scanner, ask "How does a keyboard user find and correct the first invalid field after submission?" For locale support, ask how the same ambiguous date is interpreted in two supported locales.

## 12. Security risks and residual exposure

Interview topic `security`

### Original Questions

> What are the security risks of this design? Why doesn’t it make sense to eliminate them? Are they documented in the specification, including potential remedies (i.e., threat models)?

### Review Procedure

1. Identify the assets, authorized actors and operations that read, change or disclose them. Trace where the design makes each access decision.
2. Apply [STPA](frameworks/stpa.md) to decisions that control access. Describe a credible misuse or failure scenario and the resulting harm. Check whether removing the risky operation or reducing the data retained would eliminate it.
3. Compare elimination with mitigation. Locate the risk and remedies in the specification or threat model. Identify the residual exposure, why it remains and who can accept it.

### Insufficient Answers

- "Users have to log in."
- "The risk is acceptable."

### Required Evidence

- A documented threat scenario, affected asset, control location and corresponding requirement or explicit documentation gap.
- A verification result or planned check for the control and a recorded rationale for retaining the exposure. Distinguish proposed remedies from verified protection.

### Follow-up Strategy

If the answer cites a control, ask "What harm is still possible when that control works as intended?" If the risk is being accepted, ask which user need would be lost by eliminating it.

## 13. Evidence of user success

Interview topic `usability`

### Original Questions

> Do we have credible evidence indicating that specified users can use this UI design to successfully do what they need to do?

### Review Procedure

1. Identify the intended users, their starting conditions and the outcome that counts as success. Include a realistic mistake or interruption.
2. Examine who performed the task, what help they received and how success was measured. Check whether users recognized a correct result and recovered from errors.
3. Compare the observations with real use. Identify missing user groups, unrealistic conditions or evidence that would change the conclusion.

### Insufficient Answers

- "The designer completed the demo."
- "Users said they liked the screen."

### Required Evidence

- A task scenario, participant profile and observable success criterion tied to the specified users.
- Completion, errors, assistance and recovery observations with study limitations. Without observations, propose a test and leave successful use unverified.

### Follow-up Strategy

If the evidence is a demo or satisfaction score, ask "What happened when a representative user attempted the task without coaching?" If the study covered only experts, ask what evidence supports the same claim for first-time users.
