# Hazard and Operability Study (HAZOP)

> **Scope** — Simplified adaptation for reviewing software operations and handoffs. This exercise does not establish conformance to IEC 61882.

Use guide words to challenge a specific design intent.

1. Choose an operation or handoff from the actual design. State who expects what result, under which conditions, and how they recognize success.
2. Identify the properties that matter to that expectation. Apply plausible guide words to one property at a time. Skip combinations that have no meaningful interpretation.

| Guide words | Question about the intended result |
|---|---|
| No | What if it never occurs? |
| More / Less | What if the amount or degree differs from what is needed? |
| As well as / Part of | What extra effect occurs, or which necessary part is missing? |
| Reverse / Other than | What if the direction, recipient or meaning differs? |
| Early / Late | What if the effect falls outside the useful time interval? |
| Before / After | What if the order of two actions changes? |

3. For each credible deviation, trace a possible cause, the first observable effect and the eventual consequence for the user. Check what the next participant would believe happened.
4. Identify the safeguard and the conditions under which it works. Challenge it with a case where an apparent success conceals the deviation. Cite an observation or give a reproducible test and its expected outcome.

Keep only deviations that affect a decision, reveal a missing requirement or expose an evidence gap. Combine scenarios with the same cause and remedy. A guide word alone provides no evidence that a failure is likely.

## Sources and adaptation

- **Early publication.** H. G. Lawley, “Operability Studies and Hazard Analysis,” *Chemical Engineering Progress* 70(4), 45–56 (1974). [ICI Safety Newsletter 71, item 71/8](https://www.icheme.org/media/10778/ici071.pdf#page=5) identifies the article.
- **Guide words and study procedure.** International Electrotechnical Commission, [IEC 61882:2016, Hazard and operability studies (HAZOP studies) – Application guide](https://webstore.iec.ch/en/publication/24321), second edition, tables 1 and 2. The full standard requires purchase.

The table groups related guide words and pairs them with software review questions written for this project. This exercise samples relevant deviations. It omits formal team preparation, systematic examination of every study part and action tracking.
