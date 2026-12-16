"""Dois casos em que a prova olhava só a ancestralidade ou só o `prunable` do git.

1. A branch local sem upstream cujos commits entraram na default por cherry-pick: a ponta não é
   ancestral da default, e ela saía em FICA como "trabalho só local". O `git cherry` só com `-` prova
   o conteúdo na default.
2. O worktree criado pelo git do Windows num repo em /mnt/<letra>: o gitdir guarda `J:/...`, o git do
   Linux no WSL não resolve o caminho e o lista como `prunable`. O prune tiraria o registro de uma
   pasta viva, e a branch dela sairia junto.
"""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
sys.path.insert(0, str(HERE))
import housekeeping as hk  # noqa: E402
from fixture import Fixture  # noqa: E402


class CherryPickECaminhoWindowsTest(unittest.TestCase):
    """As branches e os worktrees dos dois casos, classificados uma vez."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        fx = cls.fx = Fixture(Path(cls.tmp.name))
        cls.ponta_cherry = fx.branch("wip/cherry", commits=2, push=False)
        fx.branch("wip/meio-cherry", commits=2, push=False)
        fx.commit("main anda antes do cherry-pick")
        fx.git(fx.clone, "cherry-pick", "main..wip/cherry")
        fx.git(fx.clone, "cherry-pick", "wip/meio-cherry~1")
        fx.git(fx.clone, "push", "-q", "origin", "main")
        fx.branch("feat/win"); fx.merge("feat/win", pr=False)
        fx.worktree("wt-win", "feat/win")
        gitdir = Path(fx.git(fx.clone, "rev-parse", "--git-common-dir"))
        gitdir = gitdir if gitdir.is_absolute() else fx.clone / gitdir
        (gitdir / "worktrees" / "wt-win" / "gitdir").write_text("J:/Repos/demo-wt-win/.git\n",
                                                               encoding="utf-8")
        with mock.patch.dict(os.environ, fx.env()):
            cls.items = hk.classify(hk.load_facts(fx.clone))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def item(self, kind, name):
        for i in self.items:
            if i.kind == kind and i.name == name:
                return i
        self.fail(f"sem item {kind} {name}: {[(i.kind, i.name) for i in self.items]}")

    def test_cherry_pick_na_main_sai_por_patch_id(self):
        self.assertFalse(hk.is_ancestor(self.fx.clone, self.ponta_cherry, "origin/main"),
                         "a testemunha: a ponta não é ancestral da main")
        i = self.item("local-branch", "wip/cherry")
        self.assertEqual(i.decision, "delete", i.reason)
        self.assertEqual(i.evidence, "patch-id")
        self.assertIn("patch-id", i.reason)

    def test_cherry_pick_parcial_fica(self):
        i = self.item("local-branch", "wip/meio-cherry")
        self.assertEqual(i.decision, "keep", i.reason)
        self.assertIn("trabalho só local", i.reason)

    def test_worktree_com_caminho_do_windows_fica(self):
        i = self.item("worktree", "J:/Repos/demo-wt-win")
        self.assertEqual(i.decision, "keep", i.reason)
        self.assertEqual(i.action, "")
        self.assertIn("caminho do Windows", i.reason)

    def test_a_branch_do_worktree_do_windows_fica(self):
        i = self.item("local-branch", "feat/win")
        self.assertEqual(i.decision, "keep", i.reason)
        self.assertIn("em uso no worktree", i.reason)


if __name__ == "__main__":
    unittest.main()
