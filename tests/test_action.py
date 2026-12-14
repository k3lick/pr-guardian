import os
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import action_entrypoint as entry  # noqa: E402


class ActionEntrypointTests(unittest.TestCase):
    def base_env(self, **over):
        env = {"INPUT_PR_NUMBER": "7", "GITHUB_REPOSITORY": "o/r",
               "INPUT_GITHUB_TOKEN": "secret-token-value"}
        env.update(over)
        return env

    def test_github_mode_command(self):
        cmd, github_mode, pr, _ = entry.build_command(self.base_env())
        self.assertTrue(github_mode)
        self.assertEqual(pr, "7")
        self.assertIn("--github-repo", cmd)
        self.assertNotIn("secret-token-value", " ".join(cmd))

    def test_comment_false_is_report_only(self):
        cmd, github_mode, _, _ = entry.build_command(
            self.base_env(INPUT_COMMENT="false"))
        self.assertFalse(github_mode)
        self.assertNotIn("--github-repo", cmd)

    def test_no_token_is_report_only(self):
        cmd, github_mode, _, _ = entry.build_command(
            self.base_env(INPUT_GITHUB_TOKEN=""))
        self.assertFalse(github_mode)

    def test_bad_pr_number_rejected(self):
        for bad in ("", "0", "-1", "1; rm -rf /", "abc"):
            with self.assertRaises(ValueError):
                entry.build_command(self.base_env(INPUT_PR_NUMBER=bad))

    def test_bad_comment_value_rejected(self):
        with self.assertRaises(ValueError):
            entry.build_command(self.base_env(INPUT_COMMENT="yes"))

    def test_dry_run_subprocess(self):
        env = dict(os.environ, **self.base_env())
        proc = subprocess.run(
            [sys.executable, str(ROOT / "action_entrypoint.py"), "--dry-run"],
            capture_output=True, text=True, env=env, timeout=30)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Dry run", proc.stdout)
        self.assertNotIn("secret-token-value", proc.stdout)

    def test_action_yaml_shape(self):
        text = (ROOT / "action.yml").read_text(encoding="utf-8")
        for needle in ("using: composite", "github-token:", "pr-number:",
                       "test-command:", "comment:", "outcome:",
                       "action_entrypoint.py"):
            self.assertIn(needle, text)
        self.assertNotIn("merge", text.split("description:")[0].lower()
                         .replace("never merges", ""))

    def test_example_workflow_least_privilege(self):
        text = (ROOT / "examples" / "pr-guardian-workflow.yml").read_text(
            encoding="utf-8")
        for needle in ("contents: write", "pull-requests: write",
                       "issues: write", "k3lick/pr-guardian@"):
            self.assertIn(needle, text)
        self.assertNotIn("write-all", text)
        self.assertNotIn("pull_request_target:\n", text)


if __name__ == "__main__":
    unittest.main()
