#!/usr/bin/env python3
"""GitHub Action entrypoint for PR Guardian.

Reads inputs from the environment (set by action.yml), validates them,
and runs pr_guardian.py as a subprocess with an argv list (no shell).
Never merges, approves, or pushes to main: pr_guardian.py has no such
tools, and this wrapper adds none.

Dry run: PR_GUARDIAN_DRY_RUN=1 (or --dry-run) prints the exact command
that would run and exits 0 without executing it. The token is never
printed.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def build_command(env):
    pr_raw = (env.get("INPUT_PR_NUMBER") or "").strip()
    if not pr_raw.isdigit() or int(pr_raw) <= 0:
        raise ValueError(
            "pr-number input must be a positive integer "
            f"(got {pr_raw!r}); on pull_request events it defaults to "
            "the PR number"
        )
    repo_path = (env.get("INPUT_REPO_PATH") or ".").strip() or "."
    test_cmd = (env.get("INPUT_TEST_COMMAND") or "").strip() \
        or "python3 -m unittest -v"
    github_repo = (env.get("GITHUB_REPOSITORY") or "").strip()
    comment = (env.get("INPUT_COMMENT") or "true").strip().lower()
    if comment not in ("true", "false"):
        raise ValueError(f"comment input must be true/false (got {comment!r})")

    cmd = [sys.executable, str(HERE / "pr_guardian.py"),
           "--repo-path", repo_path,
           "--pr", pr_raw,
           "--test-cmd", test_cmd,
           "--run-dir", str(Path(repo_path) / "pr-guardian-traces")]
    # GitHub mode (comments + pr-guardian/* fix branch) only when the
    # caller asked for comments, a token exists, and we know the repo.
    # Otherwise local/report-only mode: nothing is posted.
    token = env.get("INPUT_GITHUB_TOKEN") or env.get("GITHUB_TOKEN") or ""
    github_mode = bool(comment == "true" and token and github_repo)
    if github_mode:
        cmd += ["--github-repo", github_repo]
    return cmd, github_mode, pr_raw, repo_path


def write_output(env, key, value):
    out = env.get("GITHUB_OUTPUT")
    if out:
        with open(out, "a", encoding="utf-8") as fh:
            fh.write(f"{key}={value}\n")


def main(argv=None, env=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    env = dict(os.environ if env is None else env)
    dry_run = "--dry-run" in argv or env.get("PR_GUARDIAN_DRY_RUN") == "1"
    try:
        cmd, github_mode, pr, repo_path = build_command(env)
    except ValueError as e:
        print(f"::error::{e}")
        return 2
    mode = "github" if github_mode else "local (report only, nothing posted)"
    print(f"PR Guardian mode: {mode}")
    print("Command:", " ".join(cmd))
    if dry_run:
        print("Dry run: not executing.")
        write_output(env, "outcome", "DRY_RUN")
        return 0
    child_env = dict(env)
    token = env.get("INPUT_GITHUB_TOKEN") or env.get("GITHUB_TOKEN") or ""
    if github_mode:
        child_env["GITHUB_TOKEN"] = token
    else:
        child_env.pop("GITHUB_TOKEN", None)
    proc = subprocess.run(cmd, env=child_env)
    summary = Path(repo_path) / "pr-guardian-traces" / f"run-pr{pr}.summary.json"
    outcome = "UNKNOWN"
    if summary.is_file():
        try:
            data = json.loads(summary.read_text(encoding="utf-8"))
            outcome = str(data.get("outcome", {}).get("state", "UNKNOWN"))
        except (OSError, ValueError):
            outcome = "UNKNOWN"
    write_output(env, "outcome", outcome)
    write_output(env, "summary-path", str(summary))
    print(f"PR Guardian outcome: {outcome} (summary: {summary})")
    return proc.returncode


if __name__ == "__main__":
    sys.exit(main())
