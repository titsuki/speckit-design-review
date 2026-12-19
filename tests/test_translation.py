"""Exercise the agent-supplied Japanese report through the local helper."""

from contextlib import chdir
from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from test_review import BODY, REPO, SCRIPT

import review
import translation


def japanese_fixture(body):
    """Simulate an agent response while retaining the source's Markdown layout."""
    return "\n".join(
        line.split(". ", 1)[0] + ". 見出し" if line.startswith("## ") else
        line.replace("Issue an invoice and email it.", "請求書を発行し、メールで送付する。")
        for line in body.strip().split("\n")
    )


class TranslationTests(unittest.TestCase):
    def setUp(self):
        project = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(chdir(project))
        self.folder = Path("specs/001-invoice")
        self.folder.mkdir(parents=True)
        (self.folder / "spec.md").write_text("private spec")
        (self.folder / "plan.md").write_text("private plan")
        self.en = self.folder / "design-review.en.md"
        self.ja = self.folder / "design-review.ja.md"
        self.args = SimpleNamespace(feature=str(self.folder), action="context", focus=None,
                                    resume=False, interactive=False)
        self.refresh()
        self.save(BODY)

    def refresh(self):
        self.args.action = "context"
        state = review.execute(self.args)
        self.args.revision = state["revision"]
        return state

    def save(self, body):
        self.args.action = "save"
        with patch("sys.stdin.read", return_value=body):
            self.args.revision = review.execute(self.args)["revision"]

    def translate(self, text):
        self.args.action = "translate"
        with patch("sys.stdin.read", return_value=text):
            return review.execute(self.args)

    def test_cli_stdin_and_cached(self):
        self.assertFalse(self.ja.exists())
        self.args.interactive = True
        self.args.action = "ask"
        self.args.topic = "risks"
        with patch("sys.stdin.read", return_value="private question"):
            review.execute(self.args)
        with self.en.open("a") as f:
            f.write("private notes")
        self.refresh()
        english = self.en.read_bytes()
        result = subprocess.run(
            [sys.executable, SCRIPT, "--feature", self.folder, "translate", "--revision", self.args.revision],
            input=japanese_fixture(BODY) + "\n", text=True, capture_output=True, check=True,
            env={"PYTHONUTF8": "1", "PYTHONDONTWRITEBYTECODE": "1"},
        )
        self.assertEqual(json.loads(result.stdout)["translation_status"], "current")
        self.assertNotIn("private", self.ja.read_text())
        self.assertIn("請求書を発行し、メールで送付する。", self.ja.read_text())
        self.assertIn("flowchart TD", self.ja.read_text())
        self.assertEqual(english, self.en.read_bytes())
        self.args.action = "translate"
        with patch("sys.stdin.read", side_effect=AssertionError("unexpected stdin")):
            self.assertEqual(review.execute(self.args)["translation_status"], "current")
        self.assertFalse((self.folder / "design-review.md").exists())

    def test_missing_translation_and_protected_output(self):
        with self.assertRaisesRegex(ValueError, "standard input"):
            self.translate("")
        self.assertTrue(self.en.exists())
        self.assertFalse(self.ja.exists())
        self.ja.write_text("human translation")
        with self.assertRaisesRegex(ValueError, "edited or unmanaged"):
            self.translate(japanese_fixture(BODY))
        self.assertEqual(self.ja.read_text(), "human translation")

    def test_csv_translation_matches_fresh_render(self):
        sample = REPO / "examples/csv/specs/001-sales"
        body = review.unpack((sample / self.en.name).read_text())[1]
        existing = (sample / self.ja.name).read_bytes()
        report = existing.decode()
        japanese = report[report.index("## 1. "):].strip()
        self.assertEqual(translation.render(body, japanese), existing)

    def test_reuse_existing_csv_translation(self):
        sample = REPO / "examples/csv/specs/001-sales"
        self.en.write_bytes((sample / self.en.name).read_bytes())
        existing = (sample / self.ja.name).read_bytes()
        self.ja.write_bytes(existing)
        self.assertEqual(self.refresh()["translation_status"], "current")
        self.assertEqual(self.translate("")["translation_status"], "current")
        self.assertEqual(self.ja.read_bytes(), existing)

    def test_translate_old_section_six_without_rewriting_english(self):
        old = REPO / "examples/speckit-memory/001-memory-sync/design-review.en.md"
        self.en.write_bytes(old.read_bytes())
        self.refresh()
        body = review.unpack(self.en.read_text())[1]
        with self.assertRaisesRegex(ValueError, "ten English headings"):
            self.save(body)
        self.assertEqual(self.translate(japanese_fixture(body))["translation_status"], "current")
        self.assertEqual(self.en.read_bytes(), old.read_bytes())

    def test_legacy_file_is_preserved(self):
        self.en.unlink()
        legacy = self.folder / "design-review.md"
        legacy.write_text("Earlier notes")
        self.assertEqual(self.refresh()["legacy_review"], str(legacy))
        self.save(BODY)
        self.translate(japanese_fixture(BODY))
        self.assertEqual(legacy.read_text(), "Earlier notes")
        self.assertIsNone(self.refresh()["legacy_review"])

    def test_preserve_tables_and_fenced_code(self):
        body = ("## 2. Architecture\n\n| ID | Risk |\n|---|---|\n| DR-001 | Disk full |\n"
                "~~~text\nprivate code\n~~~\n````md\n```\n````")
        ja = body.replace("Architecture", "全体設計").replace("Risk", "リスク").replace("Disk full", "容量不足")
        translation.validate(body, ja)
        for text in (ja.replace("容量不足", "容量不足 | 対応済み"), ja.replace("private code", "other"),
                     ja.replace("---", ":---"), ja.replace("\n\n", "\n追加\n")):
            with self.subTest(text=text), self.assertRaises(ValueError):
                translation.validate(body, text)

    def test_rejected_translation_preserves_old_file_and_allows_retry(self):
        old = japanese_fixture(BODY)
        self.translate(old)
        original = self.ja.read_bytes()
        self.save(BODY.replace("DD-001", "DD-002"))
        self.assertEqual(self.refresh()["translation_status"], "stale")
        with self.assertRaisesRegex(ValueError, "Invalid Japanese translation"):
            self.translate(old)
        self.assertEqual(self.ja.read_bytes(), original)
        self.assertEqual(self.translate(old.replace("DD-001", "DD-002"))["translation_status"], "current")
        self.assertIn("DD-002", self.ja.read_text())
        with self.ja.open("a") as f:
            f.write("a human correction")
        self.assertEqual(self.refresh()["translation_status"], "protected")
        with self.assertRaisesRegex(ValueError, "edited or unmanaged"):
            self.translate(old)

    def test_changed_english_during_translation(self):
        def concurrent_edit():
            with self.en.open("a") as f:
                f.write("concurrent edit")
            return japanese_fixture(BODY)

        self.args.action = "translate"
        with patch("sys.stdin.read", side_effect=concurrent_edit):
            with self.assertRaisesRegex(ValueError, "changed during translation"):
                review.execute(self.args)
        self.assertFalse(self.ja.exists())

    def test_never_follow_translation_symlink(self):
        original = self.en.read_bytes()
        self.ja.symlink_to(self.en.name)
        with self.assertRaisesRegex(ValueError, "Symbolic links"):
            self.translate(japanese_fixture(BODY))
        self.assertEqual(self.en.read_bytes(), original)

    def test_malformed_translations(self):
        for result in ("", "## 1. Summary", "## 2. 概要", "## 1. 概要\n## 2. 追加",
                       "## 1. 概要<!-- hidden -->", "## 1. 概要<script>"):
            with self.subTest(result=result), self.assertRaises(ValueError):
                translation.validate("## 1. Summary", result)
