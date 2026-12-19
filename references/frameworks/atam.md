# Architecture Tradeoff Analysis Method (ATAM)

> **Scope** — Simplified adaptation for comparing software design choices. The five prompts below use this project's own numbering.

Use this comparison when a choice affects several quality goals. Base priorities on user outcomes and stakeholder evidence. Record unknown priorities explicitly.

1. **Select a scenario.** Identify who or what initiates an event, the event itself, operating conditions, the affected part of the design, the expected response and how to measure that response. Identify the source of any threshold. Label proposed criteria.
2. **Prioritize.** Compare the importance of the scenario with the difficulty of meeting it. Examine important scenarios with little evidence first. Include a competing goal that could reverse the preference.
3. **Compare alternatives.** Evaluate the current choice and the simplest viable alternative under the same conditions and criteria. Separate observed results from predictions. If both satisfy the goal, identify the cost that distinguishes them.
4. **Find sensitivity points.** Vary one design property while holding the scenario fixed. Which change most affects the result? Where does the preferred option change? State what measurement is missing if that point is unknown.
5. **Find trade-offs.** Which property helps one goal while hurting another? Identify who benefits, who bears the cost and who can decide whether that cost is acceptable.

Return the comparison, evidence, remaining risk and the condition that would reverse the decision. Avoid inventing stakeholder agreement or numerical scores. This review does not replace a facilitated ATAM evaluation.

## Sources and adaptation

- **Original method.** Rick Kazman et al., [The Architecture Tradeoff Analysis Method](https://sei.cmu.edu/library/the-architecture-tradeoff-analysis-method-2/), Carnegie Mellon University Software Engineering Institute (1998).
- **Evaluation procedure.** Rick Kazman, Mark H. Klein and Paul C. Clements, [ATAM: Method for Architecture Evaluation](https://sei.cmu.edu/library/atam-method-for-architecture-evaluation/), CMU/SEI-2000-TR-004 (2000), sections 7.2 and 8.
- **Six-part scenario in prompt 1.** Felix Bachmann, Len Bass and Mark H. Klein, [Deriving Architectural Tactics: A Step Toward Methodical Architectural Design](https://www.sei.cmu.edu/library/deriving-architectural-tactics-a-step-toward-methodical-architectural-design/), CMU/SEI-2003-TR-004 (2003), section 2.1 and appendix A.

This guide selects scenarios and examines sensitivity and trade-offs. Comparing the simplest viable alternative is a local review rule. The exercise omits the full nine-step evaluation, including stakeholder workshops, construction of a utility tree and collective prioritization.
