"""Exercise the real helper with an in-memory Gemini HTTP response."""

from contextlib import chdir
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from test_review import BODY, REPO

sys.path.insert(0, str(REPO / "scripts"))
import gemini
import review


class TranslationTests(unittest.TestCase):
    def setUp(self):
        project = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(chdir(project))
        self.enterContext(patch.dict(os.environ, {"GEMINI_API_KEY": "test-value"}, clear=True))
        self.http = self.enterContext(patch.object(gemini.http.client, "HTTPSConnection"))
        self.connection = self.http.return_value
        self.response = self.connection.getresponse.return_value
        self.response.status = 200
        self.response.read.side_effect = self.respond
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

    def respond(self):
        payload = json.loads(self.connection.request.call_args.args[2])
        lines = json.loads(payload["contents"][0]["parts"][0]["text"])
        self.sent = lines
        translated = [line.replace("Issue an invoice and email it.", "請求書を発行し、メールで送付する。")
                      if not line.startswith("## ") else line.split(". ")[0] + ". 見出し"
                      for line in lines]
        return json.dumps({"candidates": [{"finishReason": "STOP", "content": {
            "parts": [{"text": json.dumps(translated)}]}}]}).encode()

    def translate(self):
        self.args.action = "translate"
        return review.execute(self.args)

    def test_final_only_and_cached(self):
        self.assertFalse(self.http.called)
        self.args.interactive = True
        self.args.action = "ask"
        self.args.topic = "risks"
        with patch("sys.stdin.read", return_value="private question"):
            review.execute(self.args)
        with self.en.open("a") as f:
            f.write("private notes")
        self.refresh()
        english = self.en.read_bytes()
        self.assertEqual(self.translate()["translation_status"], "current")
        self.http.assert_called_once_with("generativelanguage.googleapis.com", timeout=120)
        method, url, data, headers = self.connection.request.call_args.args
        self.assertEqual(method, "POST")
        self.assertEqual(url, f"/v1beta/models/{gemini.DEFAULT_MODEL}:generateContent")
        self.assertEqual(headers["x-goog-api-key"], "test-value")
        for term in (b"private", b"test-value", b"Interview History", b"flowchart TD"):
            self.assertNotIn(term, data)
        self.assertIn("請求書を発行し、メールで送付する。", self.ja.read_text())
        self.assertIn("flowchart TD", self.ja.read_text())
        self.assertEqual(english, self.en.read_bytes())
        self.assertEqual(self.translate()["translation_status"], "current")
        self.assertEqual(self.http.call_count, 1)
        self.assertFalse((self.folder / "design-review.md").exists())

    def test_missing_credentials_and_protected_output(self):
        del os.environ["GEMINI_API_KEY"]
        with self.assertRaisesRegex(ValueError, "GEMINI_API_KEY"):
            self.translate()
        self.assertTrue(self.en.exists())
        self.assertFalse(self.ja.exists())
        self.ja.write_text("human translation")
        with self.assertRaisesRegex(ValueError, "edited or unmanaged"):
            self.translate()
        self.assertEqual(self.ja.read_text(), "human translation")
        self.assertFalse(self.http.called)

    def test_api_key_never_in_errors(self):
        os.environ["GEMINI_API_KEY"] = "private-key\n"
        with self.assertRaisesRegex(ValueError, "key format") as error:
            self.translate()
        self.assertNotIn("private-key", str(error.exception))
        self.assertFalse(self.http.called)

    def test_translate_old_section_six_without_rewriting_english(self):
        old = REPO / "examples/speckit-memory/001-memory-sync/design-review.en.md"
        self.en.write_bytes(old.read_bytes())
        self.refresh()
        with self.assertRaisesRegex(ValueError, "ten English headings"):
            self.save(review.unpack(self.en.read_text())[1])
        self.assertEqual(self.translate()["translation_status"], "current")
        self.assertEqual(self.en.read_bytes(), old.read_bytes())

    def test_legacy_file_is_preserved(self):
        self.en.unlink()
        legacy = self.folder / "design-review.md"
        legacy.write_text("Earlier notes")
        self.assertEqual(self.refresh()["legacy_review"], str(legacy))
        self.save(BODY)
        self.translate()
        self.assertEqual(legacy.read_text(), "Earlier notes")
        self.assertIsNone(self.refresh()["legacy_review"])

    def test_preserve_tables_and_fenced_code(self):
        body = ("## 2. Architecture\n\n| ID | Risk |\n|---|---|\n| DR-001 | Disk full |\n"
                "~~~text\nprivate code\n~~~\n````md\n```\n````")
        rows = ["## 2. 全体設計", "| ID | リスク |", "| DR-001 | 容量不足 |"]
        with patch.object(gemini, "request", return_value=rows) as request:
            out = gemini.translate(body)
        request.assert_called_once_with(["## 2. Architecture", "| ID | Risk |", "| DR-001 | Disk full |"])
        self.assertEqual(out.split("~~~", 1)[1], body.split("~~~", 1)[1])
        self.assertIn("|---|---|\n| DR-001 | 容量不足 |", out)
        rows[-1] = "| DR-001 | 容量不足 | 対応済み |"
        with patch.object(gemini, "request", return_value=rows), self.assertRaises(ValueError):
            gemini.translate(body)

    def test_rejected_translation_preserves_old_file_and_allows_retry(self):
        self.translate()
        original = self.ja.read_bytes()
        self.save(BODY.replace("DD-001", "DD-002"))
        self.assertEqual(self.refresh()["translation_status"], "stale")
        self.response.status = 429
        with self.assertRaisesRegex(ValueError, "429"):
            self.translate()
        self.response.status = 200
        self.response.read.side_effect = lambda: self.respond().replace(b"DD-002", b"DD-999")
        with self.assertRaisesRegex(ValueError, "Invalid Japanese translation"):
            self.translate()
        self.response.read.side_effect = lambda: self.respond().replace(b"STOP", b"MAX_TOKENS")
        with self.assertRaisesRegex(ValueError, "incomplete"):
            self.translate()
        self.assertEqual(self.ja.read_bytes(), original)
        self.response.read.side_effect = self.respond
        self.assertEqual(self.translate()["translation_status"], "current")
        self.assertIn("DD-002", self.ja.read_text())
        with self.ja.open("a") as f:
            f.write("a human correction")
        self.assertEqual(self.refresh()["translation_status"], "protected")

    def test_changed_english_during_request(self):
        def concurrent_edit():
            with self.en.open("a") as f:
                f.write("concurrent edit")
            return self.respond()

        self.response.read.side_effect = concurrent_edit
        with self.assertRaisesRegex(ValueError, "changed during translation"):
            self.translate()
        self.assertFalse(self.ja.exists())

    def test_never_follow_translation_symlink(self):
        self.ja.symlink_to(self.en.name)
        with self.assertRaisesRegex(ValueError, "Symbolic links"):
            self.translate()
        self.assertFalse(self.http.called)

    def test_malformed_translations(self):
        for result in ([], ["## 1. Summary"], ["## 2. 概要"], ["## 1. 概要\n## 2. 追加"]):
            with self.subTest(result=result), patch.object(gemini, "request", return_value=result):
                with self.assertRaises(ValueError):
                    gemini.translate("## 1. Summary")
