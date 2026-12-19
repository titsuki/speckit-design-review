# Assumption-Based Planning

> **Scope** — Simplified adaptation for reviewing a software design. The five prompts below use this project's own numbering.

Use this procedure to find which premises could force a different design. Start with the user's intended outcome and the choices that make it possible.

1. **Extract assumptions.** For each important choice, complete “This works only while …”. Cite the requirement, implementation or agreement that led you to each premise. Mark inferred premises and identify who can influence them.
2. **Identify load-bearing assumptions.** Suppose one premise is false while the others hold. Trace the consequences to the first user task or obligation affected. Set aside premises whose loss would leave the design and outcome intact.
3. **Assess vulnerability.** What could make each remaining premise false within the relevant planning period? Look for evidence in past changes, current constraints and commitments. Separate the likelihood of change from its impact. Leave likelihood unknown if evidence is missing.
4. **Look for signposts.** Identify an observable signal that the assumption is weakening. Compare the warning time with the time required to respond. If the first signal comes too late, explain what must be ready earlier.
5. **Compare actions.** What could the team do now to help the premise remain true? What could it prepare in case it becomes false? Compare both with waiting, including the cost of an unnecessary precaution.

Return the most consequential premises to the calling question group. For each, identify the affected decision, evidence, warning signal, response and a check that would change the recommendation. If a premise already fails, report the current failure separately from possible future changes.

## Sources and adaptation

- **Original method.** James A. Dewar, Carl H. Builder, William M. Hix and Morlie Hammer Levin, [Assumption-Based Planning: A Planning Tool for Very Uncertain Times](https://www.rand.org/pubs/monograph_reports/MR114.html), RAND, MR-114-A (1993).
- **Procedure.** James A. Dewar, *Assumption-Based Planning: A Tool for Reducing Avoidable Surprises*, Cambridge University Press (2002), chapters 3–7. The [publisher's contents](https://assets.cambridge.org/97805218/06534/frontmatter/9780521806534_frontmatter.pdf#page=6) list the five steps.

This guide applies the method to individual design decisions. It separates importance and vulnerability into prompts 2 and 3, then combines actions to influence events and actions to prepare for them in prompt 5. It omits the planning workshop and integration of responses into an organizational plan.
