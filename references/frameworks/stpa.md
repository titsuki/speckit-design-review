# System-Theoretic Process Analysis (STPA)

> **Scope** — Simplified adaptation for examining a software decision and its feedback. The five prompts below use this project's own numbering.

Use this analysis when one person or component decides whether another may act. Check whether participants following their own rules could still cause harm.

1. **Loss and constraint.** Name who could suffer what loss. Describe the system state that could lead to that loss and the constraint needed to prevent it.
2. **Control and feedback.** Identify the decision maker, the action it directs, the process affected and the feedback it uses. Include human decisions. What must the decision maker believe to choose the right action?
3. **Unsafe control actions.** Under what conditions could harm follow from withholding the action, issuing it, issuing it at the wrong time or in the wrong order, or applying it for the wrong duration? Consider only meaningful cases.
4. **Causal scenario.** Trace how the decision maker could reach the wrong conclusion or how a correct instruction could have the wrong effect. Compare actual state with reported state. Look for missing, ambiguous or delayed feedback and conflicting responsibilities.
5. **Check the constraint.** Locate the rule or safeguard that should prevent the loss. Identify who can enforce it, what feedback would confirm success and how to test the case. If no rule exists, propose one and state what risk remains.

Return the credible loss scenario, affected decision, evidence and enforceable constraint. Distinguish documented behavior from hypotheses. Do not claim a formal safety assessment.

## Sources and adaptation

- **Method.** Nancy G. Leveson and John P. Thomas, [STPA Handbook](https://psas.mit.edu/get_file.php?name=STPA_handbook.pdf#page=14), MIT, MIT-STAMP-001 (2018), chapter 2, pp. 14–53. Figure 2.1 outlines the four steps.
- **Theoretical background.** Nancy G. Leveson, [Engineering a Safer World: Systems Thinking Applied to Safety](https://mitpress.mit.edu/9780262297301/engineering-a-safer-world/), MIT Press (2012).

Prompts 1–4 condense the handbook's four steps around one interaction. Prompt 5 adds a local verification check. This guide omits a full system control diagram and systematic tracing of every control action to hazards, constraints and loss scenarios.
