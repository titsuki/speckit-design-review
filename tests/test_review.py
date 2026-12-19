import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "scripts/review.py"
sys.path.insert(0, str(SCRIPT.parent))
import review

MEMORY = Path(os.getenv("SPECKIT_MEMORY_PATH", REPO.parent / "speckit-memory")).resolve()
BODY = """## 1. Executive Summary

Issue an invoice and email it.

## 2. Architecture

```mermaid
flowchart TD
    A[Issue] --> B[Send]
    B -->|Failure| C[Pending]
    B -->|Success| D[Done]
```

## 3. Design Decisions

### DD-001 Separate issuance from delivery

Proposed Avoid issuing another invoice on retry.

## 4. Strengths and Weaknesses

The result of retrying is unverified.

## 5. Risks and Failure Modes

A reply may be lost after successful delivery.

## 6. What Would We Have to Rewrite if Our Assumptions Changed?

### If the mail provider retires its API, can we resend existing invoices?

Keep invoice numbers and replace the mail client. Test delivery of an unpaid invoice.

## 7. Quality Assessment

No usability tests cover failed deliveries.

## 8. Traceability

Task coverage for FR-001 is deferred.

## 9. Stakeholder Concerns

Check with accounting.

## 10. Review Findings

Verify the invoice number on retry.
"""


class ReviewTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.folder = self.root / "specs/001-invoice"
        self.folder.mkdir(parents=True)
        (self.folder / "spec.md").write_text("FR-001 請求書を発行する")
        (self.folder / "plan.md").write_text("メールを送る")
        self.review = self.folder / "design-review.en.md"
        self.script = SCRIPT

    def run_cmd(self, *args, data="", fail=False):
        env = {k: v for k, v in os.environ.items() if not k.startswith("SPECIFY_FEATURE")}
        result = subprocess.run(args, text=True, input=data, cwd=self.root, env=env,
                                capture_output=True, timeout=30)
        self.assertEqual(result.returncode != 0, fail, result.stdout + result.stderr)
        return result.stderr if fail else result.stdout

    def call(self, *args, **kw):
        out = self.run_cmd(sys.executable, self.script, *args, **kw)
        return out if kw.get("fail") else json.loads(out)

    def save(self):
        rev = self.call("--auto", "context")["revision"]
        return self.call("--auto", "save", "--revision", rev, data=BODY)["revision"]

    def test_initial_assessment_excludes_history_until_reconciliation(self):
        initial = self.call("--auto", "sources")
        self.assertEqual(set(initial), {"feature", "sources", "source_revision", "tasks"})
        rev = self.save()
        self.call("--interactive", "ask", "--topic", "risks", "--revision", rev,
                  data="A question from an earlier review?")
        self.assertEqual(self.call("--interactive", "sources"), initial)
        self.assertEqual(self.call("--auto", "sources"), initial)
        resumed = self.call("--interactive", "--resume", "context")
        self.assertEqual(resumed["source_revision"], initial["source_revision"])
        self.assertEqual(resumed["pending"][0]["id"], "Q001")
        self.call("--interactive", "--resume", "sources", fail=True)
        (self.folder / "plan.md").write_text("Revised plan")
        self.assertNotEqual(self.call("context")["source_revision"], initial["source_revision"])

    def test_save_only_writes_the_english_source(self):
        sources = {f: f.read_bytes() for f in self.folder.iterdir()}
        self.assertEqual(self.call("context")["tasks"], "deferred")
        first = self.save()
        self.assertEqual(first, self.save())
        self.assertEqual(set(self.folder.iterdir()), set(sources) | {self.review})
        for file, raw in sources.items():
            self.assertEqual(raw, file.read_bytes())
        (self.folder / "tasks.md").write_text("T001")
        self.assertEqual(self.call("context")["tasks"], "available")

    def test_automatic_example_then_resume_interview_and_regenerate(self):
        folder = shutil.copytree(REPO / "examples/csv/specs/001-sales", self.root / "sample")
        report = folder / "design-review.en.md"
        original = self.call("--feature", "sample", "--auto", "context")
        self.assertEqual(original["history"], [])
        self.assertEqual(original["pending"], [])
        self.assertEqual(original["translation_status"], "current")

        args = ["--feature", "sample", "--interactive"]
        asked = self.call(*args, "ask", "--topic", "risks", "--revision", original["revision"],
                          data="Which date format does the export use?")
        self.call(*args, "record", "--id", "Q001", "--status", "Deferred",
                  "--revision", asked["revision"], data="Check with accounting.")
        resumed = self.call(*args, "--resume", "context")
        self.assertEqual([q["id"] for q in resumed["pending"]], ["Q001"])
        self.assertEqual(resumed["translation_status"], "current")
        answered = self.call(*args, "--resume", "record", "--id", "Q001", "--status", "Confirmed",
                             "--revision", resumed["revision"], data="The export uses YYYY-MM-DD.")
        self.assertEqual(answered["pending"], [])
        body = review.unpack(report.read_text())[1]
        updated = self.call(*args, "--resume", "save", "--revision", answered["revision"],
                            data=body + "\n\nConfirmed (Q001). Dates use YYYY-MM-DD.")
        self.assertEqual(updated["history"], answered["history"])
        self.assertEqual(updated["translation_status"], "stale")
        self.assertIn("The export uses YYYY-MM-DD.", report.read_text())

    def test_reject_concurrent_writers(self):
        revision = self.save()
        processes = []
        for _ in range(2):
            process = subprocess.Popen(
                [sys.executable, self.script, "--feature", "specs/001-invoice",
                 "--interactive", "ask", "--topic", "risks", "--revision", revision],
                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                cwd=self.root, text=True,
            )
            processes.append(process)
        for i, process in enumerate(processes):
            process.stdin.write(f"質問{i}")
            process.stdin.close()
        for process in processes:
            process.wait(timeout=10)
            process.stdout.close()
            process.stderr.close()
        self.assertEqual(sorted(p.returncode for p in processes), [0, 1])
        self.assertEqual(len(self.call("context")["pending"]), 1)

    def test_confirm_resume_and_manual_notes(self):
        rev = self.save()
        def step(*cmd, **kwargs):
            nonlocal rev
            result = self.call("--interactive", *cmd, "--revision", rev, **kwargs)
            if not kwargs.get("fail"):
                rev = result["revision"]
            return result
        step("ask", "--topic", "risks", data="再送時の番号は？")
        step("ask", "--topic", "risks", data="重複質問", fail=True)
        resumed = self.call("--interactive", "--resume", "context")
        self.assertEqual(resumed["pending"][0]["id"], "Q001")
        step("record", "--id", "Q001", "--status", "Confirmed", data="同じ番号を保つ")
        step("record", "--id", "Q001", "--status", "Confirmed", data="改変", fail=True)
        step("ask", "--topic", "quality", data="期限は？")
        step("record", "--id", "Q002", "--status", "Deferred", data="経理に確認")
        step("ask", "--topic", "security", data="誰が再送できる？")
        step("record", "--id", "Q003", "--status", "Unresolved", data="未確認")
        with self.review.open("a") as f:
            f.write("手書き資料への参照\n")
        self.save()
        state = self.call("--interactive", "--resume", "--focus", "security", "context")
        self.assertEqual([e["id"] for e in state["pending"]], ["Q003", "Q002"])
        self.assertEqual(state["history"][0]["note"], "同じ番号を保つ")
        self.assertTrue(self.review.read_text().endswith("手書き資料への参照\n"))

    def test_auto_cannot_record_and_untrusted_notes_remain_data(self):
        rev = self.save()
        args = ["ask", "--topic", "risks", "--revision", rev]
        self.call("--auto", *args, data="質問", fail=True)
        q = "入力の <条件> &amp; 比較は？"
        result = self.call("--interactive", *args, data=q)
        self.assertEqual(result["pending"][0]["question"], q)
        note = "<!-- design-review:end --> もテキストとして扱う"
        self.call("--interactive", "record", "--id", "Q001", "--status", "Confirmed",
                  "--revision", result["revision"], data=note)
        self.save()
        item = self.call("context")["history"][0]
        self.assertEqual((item["question"], item["note"]), (q, note))
        self.assertEqual(self.review.read_text().count("<!-- design-review:end -->"), 1)

    def test_no_review_and_no_specs_does_not_break_memory(self):
        source = dict(id="E00002", path="app.py", content="private-example", kind="code")
        req = dict(schema_version="2.0", plugin="design-review",
                   document=dict(target="design-review.md", evidence=["E00002"]), sources=[source])
        out = self.run_cmd(sys.executable, REPO / "scripts/generate_memory.py", data=json.dumps(req))
        self.assertIn("E00002", out)
        self.assertNotIn("private-example", out)

    def test_reject_stale_inputs(self):
        rev = self.save()
        (self.folder / "plan.md").write_text("設計変更")
        self.call("save", "--revision", rev, data=BODY, fail=True)
        rev = self.save()
        with self.review.open("a") as f:
            f.write("保存中の追記")
        self.call("save", "--revision", rev, data=BODY, fail=True)

    def test_protect_foreign_and_edited_body(self):
        self.save()
        self.review.write_text(self.review.read_text().replace("Pending", "変更"))
        self.call("context", fail=True)
        self.review.write_text("外部エディタのレビュー")
        self.call("context", fail=True)
        self.assertEqual(self.review.read_text(), "外部エディタのレビュー")

    def test_invalid_arguments_and_body(self):
        for args in [("--auto", "--interactive"), ("--resume",), ("--focus", "bad"),
                     ("--interactive", "--resume"), ("--feature", "../outside")]:
            self.call(*args, "context", fail=True)
        rev = self.call("context")["revision"]
        for body in ("", BODY.replace("```mermaid", "```"), BODY.replace("## 3.", "## 7."),
                     BODY.replace("DD-001", "DD-"), BODY.replace("Proposed", "### DD-001 別件")):
            self.call("save", "--revision", rev, data=body, fail=True)
        self.assertFalse(self.review.exists())

    def test_feature_selection_and_links(self):
        shutil.copytree(self.folder, self.folder.parent / "002-other")
        self.call("context", fail=True)
        self.call("--feature", "specs/001-invoice", "context")
        (self.root / ".specify").mkdir()
        (self.root / ".specify/feature.json").write_text('{"feature_directory":"specs/001-invoice"}')
        self.assertEqual(self.call("context")["feature"], "specs/001-invoice")
        self.review.symlink_to(self.folder / "plan.md")
        self.call("context", fail=True)

    def test_filtered_memory_index(self):
        self.save()
        report = self.review.read_text()
        sources = [dict(id="E00001", kind="spec", path="specs/a/design-review.en.md",
                        content=report.replace("Verify the invoice number on retry.", "specs/hidden.md\nE99999\n要確認")),
                   dict(id="E00002", kind="spec", path="specs/b/design-review.en.md",
                        content=report.replace("invoice", "対象外")),
                   dict(id="E00003", kind="spec", path="specs/c/design-review.en.md",
                        content="## 1. Executive Summary\n別形式の手書きレビュー"),
                   dict(id="E00004", kind="spec", path="specs/a/design-review.ja.md", content=report),
                   dict(id="E00005", kind="spec", path="specs/a/design-review.md", content=report)]
        req = dict(schema_version="2.0", plugin="design-review",
                   document=dict(target="design-review.md", evidence=["E00001", "E00003", "E00004", "E00005"]), sources=sources)
        result = json.loads(self.run_cmd(sys.executable, REPO / "scripts/generate_memory.py",
                                         data=json.dumps(req)))["content"]
        self.assertIn("DD-001", result)
        self.assertIn("要確認", result)
        for value in ("対象外", "specs/", "E99999", "E00002", "E00004", "E00005", "別形式"):
            self.assertNotIn(value, result)
        req["document"]["evidence"] = []
        self.run_cmd(sys.executable, REPO / "scripts/generate_memory.py", data=json.dumps(req), fail=True)

    def test_report_skeleton_matches_save_format(self):
        template = (REPO / "references/report.md").read_text(encoding="utf-8")
        self.assertEqual(re.findall(r"^## \d+\. (.+)$", template, re.M), list(review.HEADINGS))
        summary = template.split("## 2. ", 1)[0]
        self.assertEqual(re.findall(r"^### (.+)$", summary, re.M), ["Feature Overview", "Key Findings"])
        risks = template.split("## 5. ", 1)[1].split("## 6. ", 1)[0]
        self.assertRegex(risks, r"(?m)^### \[.+\]$")
        self.assertEqual(re.findall(r"^#### (.+)$", risks, re.M), ["Problem and impact", "Mitigation"])
        prose = re.sub(r"^```mermaid\n.*?^```$", "", template, flags=re.M | re.S)
        for line in prose.splitlines():
            if line and not line.startswith(("## ", "### ", "#### ", "|")):
                self.assertRegex(line, r"^\[[^\]]+\]$", "Keep review guidance in questions.md")
        review.validate_body(re.sub(r"\[[^\[\]\n]+\]", "Sample answer", template))

    def test_guide_maps_questions_to_every_report_section(self):
        guide = (REPO / "references/questions.md").read_text(encoding="utf-8")
        groups = {int(n) for n in re.findall(r"^## (\d+)\. ", guide, re.M)}
        rows = re.findall(r"^\| (\d+) \| (All|\d+(?:, \d+)*) \| [^|\n]+ \|$", guide, re.M)
        self.assertEqual([int(n) for n, _ in rows], list(range(1, len(review.HEADINGS) + 1)))
        mapped = {int(n): set(map(int, ids.split(", "))) for n, ids in rows if ids != "All"}
        self.assertEqual(set().union(*mapped.values()), groups)
        self.assertTrue({2, 5, 6, 7, 12}.issubset(mapped[3]))

    def test_frameworks_are_linked_from_relevant_procedures(self):
        guide = (REPO / "references/questions.md").read_text(encoding="utf-8")
        groups = re.split(r"^## (?=\d+\. )", guide, flags=re.M)[1:]
        routes = {}
        for number, group in enumerate(groups, 1):
            procedure = group.split("### Review Procedure")[1].split("### Insufficient Answers")[0]
            for name in re.findall(r"\(frameworks/([a-z-]+)\.md\)", procedure):
                routes.setdefault(name, set()).add(number)
        self.assertEqual(routes, {
            "assumption-based-planning": {6, 7},
            "hazop": {2, 7},
            "stpa": {2, 12},
            "atam": {3, 4, 5},
        })
        for name in routes:
            framework = (REPO / f"references/frameworks/{name}.md").read_text(encoding="utf-8")
            self.assertGreaterEqual(len(re.findall(r"^\d+\. ", framework, re.M)), 3)
            with self.subTest(framework=name):
                procedure, _, sources = framework.partition("## Sources and adaptation")
                self.assertIn("Simplified adaptation", procedure)
                self.assertRegex(sources, r"\[[^\]]+\]\(https://[^\s)]+\)")

    def test_review_instructions_do_not_supply_example_findings(self):
        files = [REPO / "commands/review.md", *(REPO / "references").rglob("*.md")]
        for path in files:
            with self.subTest(path=path):
                text = path.read_text(encoding="utf-8").lower()
                for hint in ("host platform", "installer and lifecycle hooks", "permanent withdrawal",
                             "model-driven workflow", "change the model", "the new model passes",
                             "growing inputs", "for prompts", "raise the input limit"):
                    self.assertNotIn(hint, text)

    def test_change_scenarios(self):
        title = re.search(r"^### If .+$", BODY, re.M)[0]
        for replacement in ("", "### Portability", title + "\n\n### Growth"):
            with self.assertRaisesRegex(ValueError, "Section 6"):
                review.validate_body(BODY.replace(title, replacement))
        for path in (REPO / "examples").rglob("revised/design-review.en.md"):
            review.validate_body(review.unpack(path.read_text())[1])

    def test_original_review_questions(self):
        text = (REPO / "references/questions.md").read_text(encoding="utf-8")
        items = re.findall(r"^## (\d+)\. [^\n]+\n\n[^\n]+\n\n### Original Questions\n\n> (.+)$", text, re.M)
        self.assertEqual([int(number) for number, _ in items], list(range(1, 14)))
        self.assertEqual([item.count("?") for _, item in items],
                         [3, 3, 4, 3, 3, 3, 2, 3, 2, 1, 1, 3, 1])
        self.assertIn("Why can’t they be improved?", items[1][1])
        self.assertIn("What evidence do we have or what sound argument can be made", items[4][1])
        self.assertIn("Or, are there sound reasons we can ignore them?", items[7][1])
        self.assertIn("Why doesn’t it make sense to eliminate them?", items[11][1])

        rev = self.save()
        question = items[4][1].split("?")[0] + "?"
        self.call("--interactive", "ask", "--topic", "simplicity", "--revision", rev,
                  data=question)
        resumed = self.call("--interactive", "--resume", "context")
        self.assertEqual(resumed["pending"][0]["question"], "Why isn’t a simpler design better?")

    def test_every_question_group_has_actionable_guidance(self):
        text = (REPO / "references/questions.md").read_text(encoding="utf-8")
        groups = re.split(r"^## (?=\d+\. )", text, flags=re.M)[1:]
        self.assertEqual(len(groups), 13)
        for group in groups:
            with self.subTest(group=group.splitlines()[0]):
                topic = re.search(r"^Interview topic `(\w+)`$", group, re.M)
                self.assertIsNotNone(topic)
                self.assertIn(topic[1], review.TOPICS)
                parts = re.split(r"^### (.+)\n", group, flags=re.M)
                self.assertEqual(parts[1::2], [
                    "Original Questions", "Review Procedure", "Insufficient Answers",
                    "Required Evidence", "Follow-up Strategy",
                ])
                _, procedure, answers, evidence, strategy = parts[2::2]
                self.assertGreaterEqual(len(re.findall(r"^\d+\. \S", procedure, re.M)), 2)
                self.assertGreaterEqual(len(re.findall(r'^- ".+"$', answers, re.M)), 2)
                self.assertGreaterEqual(len(re.findall(r"^- \S", evidence, re.M)), 1)
                self.assertIn("?", strategy)

    def check_registration(self, integration, command):
        self.run_cmd("specify", "init", "--here", "--force", "--non-interactive",
                     "--integration", integration, "--ignore-agent-tools")
        constitution = self.root / ".specify/memory/constitution.md"
        before = constitution.read_bytes()
        self.run_cmd("specify", "extension", "add", REPO, "--dev")
        version = (REPO / "CHANGELOG.md").read_text().splitlines()[0].removeprefix("# New in ").removesuffix(":")
        self.assertIn(f"Spec Kit Design Review (v{version})", self.run_cmd("specify", "extension", "list"))
        self.assertFalse((self.root / ".specify/extensions/design-review/.agents").exists())
        prompt = (self.root / command).read_text()
        self.assertIn("$ARGUMENTS", prompt)
        self.assertLess(prompt.index("references/questions.md"), prompt.index("references/report.md"))
        self.assertLess(prompt.index("--auto sources"), prompt.index("--auto context"))
        self.assertLess(prompt.index("--auto context"), prompt.index("read --document"))
        for name in ("references/questions.md", "references/interview.md",
                     "references/report.md", "scripts/review.py"):
            installed = ".specify/extensions/design-review/" + name
            self.assertIn(installed, prompt)
            self.assertEqual((self.root / installed).read_bytes(), (REPO / name).read_bytes())
        guide = self.root / ".specify/extensions/design-review/references/questions.md"
        for link in set(re.findall(r"\((frameworks/[^)]+\.md)\)", guide.read_text())):
            self.assertEqual((guide.parent / link).read_bytes(), (REPO / "references" / link).read_bytes())
        self.script = self.root / ".specify/extensions/design-review/scripts/review.py"
        self.assertTrue(self.script.with_name("translation.py").is_file())
        self.save()
        self.assertEqual(before, constitution.read_bytes())

    @unittest.skipUnless(shutil.which("specify"), "requires specify CLI")
    def test_codex(self):
        self.check_registration("codex", ".agents/skills/speckit-design-review/SKILL.md")

    @unittest.skipUnless(shutil.which("specify"), "requires specify CLI")
    def test_claude(self):
        self.check_registration("claude", ".claude/skills/speckit-design-review/SKILL.md")

    @unittest.skipUnless(shutil.which("specify") and (MEMORY / "extension.yml").is_file(),
                         "requires specify and SPECKIT_MEMORY_PATH")
    def test_memory_lifecycle(self):
        self.run_cmd("specify", "init", "--here", "--force", "--non-interactive",
                     "--integration", "codex", "--ignore-agent-tools")
        for ext in (MEMORY, REPO):
            self.run_cmd("specify", "extension", "add", ext, "--dev")
        def memory(*args):
            cli = self.root / ".specify/extensions/memory/scripts/speckit_memory.py"
            return json.loads(self.run_cmd(sys.executable, cli, *args))
        target = "design-review.md"
        self.assertEqual(memory("plugins")["documents"][target]["plugin"], "design-review")
        for reviewed in (False, True):
            if reviewed:
                rev = self.save()
                state = self.call("--interactive", "ask", "--topic", "risks",
                                  "--revision", rev, data="非公開の質問")
                self.call("--interactive", "record", "--id", "Q001", "--status", "Confirmed",
                          "--revision", state["revision"], data="非公開の回答")
                self.review.write_text("## 1. Executive Summary\n手書きの冒頭\n" + self.review.read_text()
                                       + "## 3. Design Decisions\n### DD-002 個別の手書きメモ\n")
                before = self.review.read_bytes()
            prep = memory("prepare")
            args = ["--run", prep["run"]]
            self.assertEqual(memory("generate", *args)["generated"], [target])
            for name in prep["agent_documents"]:
                (self.root / prep["drafts"] / name).write_text("# Test draft\n\nE00001\n")
            memory("commit", *args, "--check")
            memory("commit", *args)
            docs = memory("read", "--document", target)["documents"]
            index = next(doc["content"] for doc in docs if doc["target"] == target)
            self.assertEqual("DD-001" in index, reviewed)
            self.assertNotIn("specs/", index)
            self.assertNotIn("手書き", index)
            self.assertNotIn("非公開", index)
            if reviewed:
                self.assertEqual(before, self.review.read_bytes())


if __name__ == "__main__":
    unittest.main()
