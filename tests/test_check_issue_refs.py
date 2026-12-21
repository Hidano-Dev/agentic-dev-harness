"""check_issue_refs.py(Issue ID を GitHub 側に出さないリポジトリの検査)のテスト。"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / ".claude/skills/linear-worker/scripts/check_issue_refs.py"
sys.path.insert(0, str(SCRIPT.parent))
import check_issue_refs  # noqa: E402


def git(cwd, *args):
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True)


class CheckIssueRefsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = Path(self.tmp.name) / "repo"
        self.d.mkdir()
        git(self.d, "init", "-q", "-b", "develop")
        git(self.d, "config", "user.email", "t@example.invalid")
        git(self.d, "config", "user.name", "t")
        git(self.d, "config", "core.autocrlf", "false")
        self.config = self.d / ".claude/orchestration.json"
        self.write_config({"linear": {"team": "T", "show_issue_id": False}})
        (self.d / "a.txt").write_text("a\n", encoding="utf-8")
        git(self.d, "add", "-A")
        git(self.d, "commit", "-qm", "init")
        git(self.d, "switch", "-qc", "fix/remove-flicker")

    def tearDown(self):
        self.tmp.cleanup()

    def write_config(self, cfg):
        self.config.parent.mkdir(parents=True, exist_ok=True)
        self.config.write_text(json.dumps(cfg), encoding="utf-8")

    def commit(self, message="Remove flicker", text="b\n", name="a.txt"):
        (self.d / name).write_text(text, encoding="utf-8")
        git(self.d, "add", "-A")
        git(self.d, "commit", "-qm", message)

    def run_check(self, *args):
        return subprocess.run(
            [sys.executable, "-I", str(SCRIPT), "--issue", "HID-12", "--base", "develop", *args],
            # -I は PYTHONIOENCODING を無視するので、子プロセスの出力はロケールの文字コードになる
            cwd=self.d, capture_output=True, text=True,
        )

    def test_clean_branch_passes(self):
        self.commit()
        r = self.run_check("--title", "Remove flicker")
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_branch_name(self):
        git(self.d, "switch", "-qc", "fix/hid-12-remove-flicker")
        self.commit()
        r = self.run_check()
        self.assertEqual(r.returncode, 1)
        self.assertIn("ブランチ名: HID-12", r.stdout)

    def test_head_ref_overrides_current_branch(self):
        self.commit()
        self.assertEqual(self.run_check("--head-ref", "claude/hid_12").returncode, 1)

    def test_commit_message(self):
        self.commit("Remove flicker (HID-12)")
        r = self.run_check()
        self.assertEqual(r.returncode, 1)
        self.assertIn("のメッセージ: HID-12", r.stdout)

    def test_added_line_and_file_name(self):
        self.commit(text="// see hid-12\n")
        r = self.run_check()
        self.assertEqual(r.returncode, 1)
        self.assertIn("a.txt に追加した行: HID-12", r.stdout)
        self.commit(text="x\n", name="notes-HID-12.md")
        self.assertIn("ファイル名 notes-HID-12.md: HID-12", self.run_check().stdout)

    def test_existing_line_is_not_reported(self):
        # base に元からある記述は、この PR が持ち込んだものではない
        git(self.d, "switch", "-q", "develop")
        self.commit("Add note", "HID-12 was here\n", "old.txt")
        git(self.d, "switch", "-qc", "fix/other")
        self.commit()
        self.assertEqual(self.run_check().returncode, 0)

    def test_title_and_body(self):
        self.commit()
        self.assertEqual(self.run_check("--title", "[HID-12] Remove flicker").returncode, 1)
        body = Path(self.tmp.name) / "body.md"
        body.write_text("Fixes HID-12\n", encoding="utf-8")
        r = self.run_check("--body-file", str(body))
        self.assertEqual(r.returncode, 1)
        self.assertIn("PR の本文: HID-12", r.stdout)

    def test_linear_url(self):
        self.commit("See https://linear.app/acme/issue/whatever")
        r = self.run_check()
        self.assertEqual(r.returncode, 1)
        self.assertIn("Linear の URL", r.stdout)

    def test_other_ids_do_not_match(self):
        self.commit("Bump to HID-123, keep XHID-12 and UTF-8")
        self.assertEqual(self.run_check().returncode, 0)

    def test_not_applicable_unless_false(self):
        git(self.d, "switch", "-qc", "fix/hid-12-x")
        self.commit("HID-12")
        for cfg in ({"linear": {"team": "T"}}, {"linear": {"team": "T", "show_issue_id": True}}, {}):
            self.write_config(cfg)
            self.assertEqual(self.run_check().returncode, 0, cfg)
        self.config.unlink()
        self.assertEqual(self.run_check().returncode, 0)

    def test_config_outside_the_repository(self):
        # 外部ハーネス: 対象リポジトリに config を置かず、--config で渡す
        self.config.unlink()
        outside = Path(self.tmp.name) / "config.json"
        outside.write_text(json.dumps({"linear": {"team": "T", "show_issue_id": False}}), encoding="utf-8")
        self.commit("HID-12")
        self.assertEqual(self.run_check().returncode, 0)
        self.assertEqual(self.run_check("--config", str(outside)).returncode, 1)

    def test_bad_issue_argument(self):
        self.commit()
        r = self.run_check("--issue", "twelve")
        self.assertEqual(r.returncode, 2)

    def test_issue_pattern(self):
        p = check_issue_refs.issue_pattern("HID-12")
        for text in ("HID-12", "hid-12", "feature/hid-12-x", "HID_12", "HID 12", "HID12", "(HID-12)"):
            self.assertTrue(p.search(text), text)
        for text in ("HID-123", "HID-1", "XHID-12", "hidden-12", "HID-0012"):
            self.assertFalse(p.search(text), text)


if __name__ == "__main__":
    unittest.main()
