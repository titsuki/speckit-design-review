# Spec Kit Design Review

Review a feature in English, then use Gemini to translate the final report into Japanese. The extension writes two files beside the feature's `spec.md` and `plan.md`.

| File | Purpose |
|---|---|
| [design-review.en.md](examples/csv/specs/001-sales/design-review.en.md) | Authoritative review, diagrams, decisions, interview history and manual notes |
| [design-review.ja.md](examples/csv/specs/001-sales/design-review.ja.md) | Japanese edition of the ten report sections, with the same IDs and diagrams |

The CSV example uses a fictional interview. The [Spec Kit Memory review](examples/speckit-memory/001-memory-sync/revised/compare.html#s3) pairs decisions with the original review questions. Both examples use illustrative Japanese translations prepared without calling Gemini.

## Installation

Use Spec Kit 1.0.4, Python 3.11 or later, Linux or macOS, and a supported coding agent. No extra Python packages are needed. In the project you want to review, run:

```bash
specify extension add "$HOME/Programs/speckit-design-review" --dev
```

Add `--force` to the same command to update a previous installation. Existing feature files named `design-review.md` remain untouched. On the first English review, the agent consults the legacy file for past decisions and unresolved questions. The original interview log stays there. Resume uses the new English history.

### Configure Gemini

Make [a Gemini API key](https://ai.google.dev/gemini-api/docs/api-key) available to the process running your coding agent. The helper checks `GEMINI_API_KEY` first, then `GOOGLE_API_KEY`. Keep credentials out of the repository, prompts, CLI arguments and reports. For a temporary Bash session, start the agent in the same terminal after:

```bash
read -rsp 'Gemini API key: ' GEMINI_API_KEY
echo
export GEMINI_API_KEY
```

The helper calls Google's [generateContent API](https://ai.google.dev/api/generate-content) directly. The default is [gemini-3.8-flash](https://aistudio.google.com/docs/models/gemini-3.8-flash). Set `SPECKIT_GEMINI_MODEL` to select another Gemini model that supports this endpoint and structured JSON output. Gemini CLI login is independent of this API key.

**Data sent to Google.** The final translation step sends the English text of the ten report sections, including tables and any decisions summarized there. Review only material you are authorized to share with Gemini. The helper excludes fenced code and diagrams, interview history, manual notes and raw project files. The reviewing agent still reads local sources as needed. API usage may incur charges.

## Usage

Run after planning, then repeat after task generation to check for missing work. There are no automatic hooks. In Codex:

```text
$speckit-design-review --auto
$speckit-design-review --interactive --focus risks
$speckit-design-review --interactive --resume
$speckit-design-review --translate-only
```

Use `/speckit-design-review` in Claude Code or `/speckit.design-review` in Gemini CLI. The canonical command is `speckit.design-review.run`.

| Option | Behavior |
|---|---|
| `--auto` | Default. Assess the design and record open issues without an interview. |
| `--interactive` | Ask one question at a time. Accept answers in any language, including unknown, defer or stop. Record short English summaries. |
| `--resume` | In interactive mode, revisit unanswered and deferred questions. |
| `--focus TOPIC` | Prioritize one topic while maintaining the entire report. |
| `--feature specs/001-invoice` | Choose a feature explicitly. |
| `--translate-only` | Finish or retry the translation of the saved English report. Only `--feature` can accompany this option. |

Topics are `architecture`, `decisions`, `confidence`, `risks`, `simplicity`, `quality`, `traceability`, `stakeholders`, `security` and `usability`.

The [review guide](references/questions.md) contains the 32 original English questions in 13 groups, the evidence to look for and the procedure for turning answers into decisions and findings. Its table maps each report section to the relevant groups. The [report template](references/report.md) supplies the Markdown layout. The [interview guide](references/interview.md) covers follow-up conversations.

For a new review, the agent uses the helper's `sources` action to start with current project evidence. It applies the methods linked from the relevant questions, then uses `context` to reconcile findings with earlier decisions, interviews and supplementary Memory material. Resuming an interview starts directly with the saved context. For an independent evaluation, use a fresh session without previous findings in the conversation.

The four guides below are simplified adaptations for software design reviews. Each includes primary references, the parts used and the steps omitted or added here. The links are for reference. The review can use the local guides offline.

| Review method | Purpose |
|---|---|
| [Assumption-Based Planning](references/frameworks/assumption-based-planning.md) | Identify essential assumptions, warning signs and contingency plans. |
| [HAZOP](references/frameworks/hazop.md) | Explore deviations from the intended result of an operation. |
| [STPA](references/frameworks/stpa.md) | Trace losses to decisions, interactions and feedback. |
| [ATAM](references/frameworks/atam.md) | Compare alternatives under competing quality goals. |

Section 3 connects each design decision to the groups that informed it. For example, whether to add a queue may depend on the cost of failed delivery (group 2), the simpler synchronous option (group 5) and expected growth (group 7). Question group numbers refer to the review guide. IDs such as Q001 refer to actual interview questions.

Existing reports headed “Simplicity and Evolution” can still be translated. The next English save uses the new format.

Feature discovery checks `--feature`, `SPECIFY_FEATURE_DIRECTORY`, `.specify/feature.json`'s `feature_directory`, `SPECIFY_FEATURE`, then a single matching `specs/*/spec.md`. Select explicitly when multiple features are present.

## Saving and recovery

- The agent saves questions and answer summaries as it goes. After an interruption, resume to incorporate them into the report. A confirmed answer can be corrected by recording a new one that cites its ID.
- Write notes under **Manual Notes** in the English file. The helper preserves text outside the managed region and refuses to overwrite manual edits to the managed content or the generated Japanese file.
- The agent calls `translate` once after the final English save. The helper copies fenced blocks verbatim, checks the returned line count, headings, identifiers and Markdown structure, then replaces the Japanese file only if the inputs are still current. These checks cannot establish translation accuracy.
- If authentication, generation or validation fails, the English report remains available. An older Japanese file may be stale. Fix the error and use `--translate-only`. The helper skips the API call when the translation already matches the report body. No other model is used as a fallback.

To inspect the sample locally without calling Gemini, run this from the extension root:

```bash
python3 scripts/review.py --feature examples/csv/specs/001-sales --interactive --resume context
```

The JSON includes pending question Q004 and `translation_status` (`missing`, `current`, `stale` or `protected`).

## Optional Spec Kit Memory integration

Install both extensions in the same target project. If Memory is already present, skip the first line.

```bash
specify extension add "$HOME/Programs/speckit-memory" --dev
python3 .specify/extensions/memory/scripts/speckit_memory.py plugins
```

The registered Document Plugin API 2.0 target remains `.specify/memory/design-review.md`. It is a project index maintained by Memory. On `$speckit-memory-sync`, the generator extracts summaries, decision headings and findings from filtered English reviews under `specs/`. It ignores translations and uses a legacy review only when that feature has no English report in the supplied evidence. The index excludes interview logs, handwritten text and spec paths. Memory's collector can still receive full files, so leave sensitive information out of both reports.

The generator only consumes the JSON provided by Memory. It never calls Gemini, reads raw files, starts sync or writes memory directly. Review commands use Memory's public reader when available.

## Tests

```bash
python3 -m unittest discover -s tests -v
```

The suite uses disposable projects and simulated Gemini HTTP responses. Registration tests require `specify`. Memory integration tests also require `../speckit-memory` or `SPECKIT_MEMORY_PATH`. Tests with missing prerequisites are skipped.
