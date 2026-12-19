# Spec Kit Design Review

The coding agent reviews the feature in English and translates its final report into Japanese. The Python helper validates and saves both files locally. It needs no translation API key and makes no network requests. The extension writes two files beside the feature's `spec.md` and `plan.md`.

| File | Purpose |
|---|---|
| [design-review.en.md](examples/csv/specs/001-sales/design-review.en.md) | Authoritative review, diagrams, decisions, interview history and manual notes |
| [design-review.ja.md](examples/csv/specs/001-sales/design-review.ja.md) | Japanese edition of the ten report sections, with the same IDs and diagrams |

The linked reports are unedited output from **Spec Kit Design Review v0.2.1** (development checkout at `0dd9d2f`) with Spec Kit 1.0.4 and Codex CLI 0.171.0. A fresh Codex session ran `$speckit-design-review` in the default automatic mode using only the CSV example's [specification](examples/csv/specs/001-sales/spec.md), [plan](examples/csv/specs/001-sales/plan.md) and [tasks](examples/csv/specs/001-sales/tasks.md).

## Installation

Use Spec Kit 1.0.4, Python 3.11 or later, Linux or macOS, and a supported coding agent. No extra Python packages are needed.

Run the following command from the project you want to review. Replace `/path/to/speckit-design-review` with the path to your local clone of this repository.

```bash
specify extension add "/path/to/speckit-design-review" --dev
```

Add `--force` to the same command to update a previous installation. Existing feature files named `design-review.md` remain untouched. On the first English review, the agent consults the legacy file for past decisions and unresolved questions. The original interview log stays there. Resume uses the new English history.

## Usage

Run after planning, then repeat after task generation to check for missing work. There are no automatic hooks. In Codex:

```text
$speckit-design-review --auto
$speckit-design-review --interactive --focus risks
$speckit-design-review --interactive --resume
$speckit-design-review --translate-only
```

Use `/speckit-design-review` in Claude Code. The canonical command is `speckit.design-review.run`.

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
- After the final English save, the same agent translates only the ten report sections and sends Japanese Markdown to `translate --revision REV` on standard input. The helper checks the line count, headings, IDs, numbers, tables and fenced blocks before saving. These checks cannot establish translation accuracy.
- If validation fails, the English report and any previous translation remain intact. Use `--translate-only` to retry. A current translation is reused. The helper refuses to overwrite manually edited or unmanaged files.

Run this command from the extension root to inspect the CSV example.

```bash
python3 scripts/review.py --feature examples/csv/specs/001-sales --auto context
```

The sample returns `"translation_status": "current"`. Automatic mode skips the interview, so `history` and `pending` are empty. Section 10 lists the four unresolved findings.

## Optional Spec Kit Memory integration

Run both commands from the same target project. Replace `/path/to/speckit-memory` with the path to your local clone of Spec Kit Memory. If Memory is already installed, skip the first command.

```bash
specify extension add "/path/to/speckit-memory" --dev
python3 .specify/extensions/memory/scripts/speckit_memory.py plugins
```

The registered Document Plugin API 2.0 target remains `.specify/memory/design-review.md`. It is a project index maintained by Memory. On `$speckit-memory-sync`, the generator extracts summaries, decision headings and findings from filtered English reviews under `specs/`. It ignores translations and uses a legacy review only when that feature has no English report in the supplied evidence. The index excludes interview logs, handwritten text and spec paths. Memory's collector can still receive full files, so leave sensitive information out of both reports.

The generator only consumes the JSON provided by Memory. It never reads raw files, starts sync or writes memory directly. Review commands use Memory's public reader when available.

## Releases

See [CHANGELOG.md](CHANGELOG.md) for the changes in each version. The newest entry tracks `extension.version` in [extension.yml](extension.yml). Until the first release is tagged, its entry is a draft.

Maintainers can use the repository's [`$bump-version` skill](.agents/skills/bump-version/SKILL.md) in Codex. For example, `$bump-version prepare 0.2.1` starts a `bump-0.2.1` branch and updates the manifest and changelog together. After review and merge, the skill tags the merged commit as `0.2.1` and uses that entry for the GitHub Release when publication is requested.

Local preparation needs no credentials. For remote writes, follow the [release credential instructions](.agents/skills/bump-version/SKILL.md#release-credentials). Use a short-lived [fine-grained personal access token](https://github.com/settings/personal-access-tokens/new) restricted to this repository. Grant **Contents** and **Pull requests** read and write access for the full release process. Leave **Workflows** disabled. The skill stops remote writes if the token is unavailable or denied.

Run `python3 .agents/skills/bump-version/scripts/release.py check` from the repository root to verify the version locally. GitHub Actions also checks bump branch names and release tags against the manifest. The maintainer skill is excluded from extension installations.

## Tests

```bash
python3 -m unittest discover -s tests -v
```

The suite uses disposable projects and local translation fixtures. Registration tests require `specify`. Memory integration tests also require `../speckit-memory` or `SPECKIT_MEMORY_PATH`. Tests with missing prerequisites are skipped.

## License

This project's original code and documentation are licensed under the [Apache License, Version 2.0](LICENSE).

The project does not license the [excerpts from Scott Berkun’s *Making Things Happen*](references/questions.md#the-list-of-questions) under Apache 2.0. Please follow the [editorial guidelines](references/questions.md#editorial-guidelines) when modifying or redistributing the review guide.
