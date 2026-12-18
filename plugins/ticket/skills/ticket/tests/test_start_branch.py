"""Exercita a receita de renomeação do ticket num repositório descartável."""

import os
import subprocess
import tempfile
import unittest
from pathlib import Path


class StartBranch(unittest.TestCase):
    def test_rename_clears_only_base_upstream(self):
        start = Path(__file__).resolve().parents[1] / "references" / "start.md"
        section = start.read_text(encoding="utf-8").split("**Branch que já existe", 1)[1]
        recipe = section.split("```bash\n", 1)[1].split("```", 1)[0]

        ticket_branch = "TASK-XXX_descricao_curta"
        cases = (
            ("origin/develop", ""),
            ("develop", ""),
            (f"origin/{ticket_branch}", f"refs/remotes/origin/{ticket_branch}"),
            (None, ""),
        )
        env = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1",
               "BASE_BRANCH": "develop", "BRANCH_PREFIX": "TASK"}
        for upstream, expected in cases:
            with self.subTest(upstream=upstream), tempfile.TemporaryDirectory() as repo:
                def git(*args):
                    return subprocess.check_output(["git", *args], cwd=repo, env=env,
                                                   text=True, stderr=subprocess.PIPE).strip()

                git("init", "-q", "-b", "develop")
                git("config", "user.name", "Test")
                git("config", "user.email", "test")
                git("commit", "-q", "--allow-empty", "-m", "Base")
                git("remote", "add", "origin", ".")
                git("update-ref", "refs/remotes/origin/develop", "HEAD")
                git("update-ref", f"refs/remotes/origin/{ticket_branch}", "HEAD")
                git("switch", "-q", "-c", "planning")
                if upstream:
                    git("branch", f"--set-upstream-to={upstream}")
                git("commit", "-q", "--allow-empty", "-m", "Planejamento")
                head_before = git("rev-parse", "HEAD")
                commits_before = git("rev-list", "origin/develop..HEAD")

                run = subprocess.run(["bash", "-e", "-c", recipe], cwd=repo, env=env,
                                     text=True, capture_output=True, check=True)

                self.assertEqual(git("branch", "--show-current"), ticket_branch)
                self.assertEqual(git("for-each-ref", "--format=%(upstream)",
                                     f"refs/heads/{ticket_branch}"), expected)
                self.assertEqual(git("rev-parse", "HEAD"), head_before)
                self.assertEqual(git("rev-list", "origin/develop..HEAD"), commits_before)
                self.assertEqual(run.stdout.splitlines(), [head_before, expected, head_before])
