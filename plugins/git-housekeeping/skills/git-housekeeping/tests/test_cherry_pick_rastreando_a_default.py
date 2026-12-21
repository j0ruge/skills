"""A branch que rastreia a própria default e cujo commit entrou nela por cherry-pick.

`git worktree add -b X <wt> origin/main` deixa X rastreando a `main`. Os ramos de lote e de retrofit
nascem assim. Quando o commit de X entra na `main` por cherry-pick (o lote segurado que o dono
resolve à mão), a ponta de X não é ancestral da `main`, e a prova por patch-id da 0.11.0 só valia
para a branch sem upstream: X ficava em FICA como "não mergeada" para sempre (medido em 2026-12-18).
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


class CherryPickRastreandoADefaultTest(unittest.TestCase):
    """Dois ramos criados por `worktree add -b X <wt> origin/main`: um levado à main, outro não."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        fx = cls.fx = Fixture(Path(cls.tmp.name))
        cls.wt_levado = fx.base / "wt-levado"
        cls.wt_solto = fx.base / "wt-solto"
        fx.git(fx.clone, "worktree", "add", "-q", "-b", "lote/levado", str(cls.wt_levado), "origin/main")
        fx.git(fx.clone, "worktree", "add", "-q", "-b", "lote/solto", str(cls.wt_solto), "origin/main")
        cls.ponta_levado = fx.commit("lote/levado: commit 1", cwd=cls.wt_levado)
        fx.commit("lote/solto: commit 1", cwd=cls.wt_solto)
        fx.commit("main anda antes do cherry-pick")
        fx.git(fx.clone, "cherry-pick", "lote/levado")
        fx.git(fx.clone, "push", "-q", "origin", "main")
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

    def test_a_testemunha(self):
        self.assertEqual(self.fx.git(self.fx.clone, "rev-parse", "--abbrev-ref", "lote/levado@{upstream}"),
                         "origin/main")
        self.assertFalse(hk.is_ancestor(self.fx.clone, self.ponta_levado, "origin/main"))

    def test_levado_por_cherry_pick_sai_por_patch_id(self):
        i = self.item("local-branch", "lote/levado")
        self.assertEqual(i.decision, "delete", i.reason)
        self.assertEqual(i.evidence, "patch-id")

    def test_o_worktree_do_levado_sai_junto(self):
        i = self.item("worktree", str(self.wt_levado))
        self.assertEqual(i.decision, "delete", i.reason)

    def test_o_que_nao_entrou_na_main_fica(self):
        i = self.item("local-branch", "lote/solto")
        self.assertEqual(i.decision, "keep", i.reason)
        i = self.item("worktree", str(self.wt_solto))
        self.assertEqual(i.decision, "keep", i.reason)


if __name__ == "__main__":
    unittest.main()
