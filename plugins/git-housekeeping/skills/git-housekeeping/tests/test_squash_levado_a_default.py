"""O PR mergeado por squash noutra branch, cujo commit de merge entrou depois na default.

A base do PR diz onde ele foi mergeado, e não onde o código está. Com a default `staging`, um squash
na `main` que a `main` levou à `staging` saía como "não na staging", sem que ninguém o medisse (medido
em 2026-12-21). Quem mede é a ancestralidade do `mergeCommit` que o gh devolve.

A promoção é o caso inverso: a branch nasce num commit da default e o PR dela vai para outra base. O
merge fica fora da default, a ponta não, e o relatório dizia "nunca usada" (medido em 2026-12-29).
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


class SquashLevadoADefaultTest(unittest.TestCase):
    """Default `staging`; quatro PRs na `main`, três deles levados à `staging` por merge da `main`; e promoções."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        fx = cls.fx = Fixture(Path(cls.tmp.name))
        fx.branch("staging", commits=0)
        fx.git(fx.bare, "symbolic-ref", "HEAD", "refs/heads/staging")
        cls.ponta = fx.branch("feat/levado", commits=3)
        fx.merge("feat/levado", how="squash")
        fx.branch("feat/andou")
        fx.merge("feat/andou", how="squash")
        fx.git(fx.clone, "switch", "-q", "feat/andou")
        fx.commit("ajuste depois do merge")
        fx.git(fx.clone, "push", "-q")
        fx.git(fx.clone, "switch", "-q", "main")
        # O gh sem o commit do merge: a prova falta, e a branch fica.
        tip = fx.branch("feat/sem-commit")
        fx.merge("feat/sem-commit", how="squash", pr=False)
        fx.add_pr("merged", "feat/sem-commit", tip)
        fx.git(fx.clone, "switch", "-q", "staging")
        fx.commit("só da staging")
        fx.git(fx.clone, "merge", "-q", "--no-ff", "-m", "main na staging", "main")
        fx.git(fx.clone, "push", "-q", "origin", "staging")
        fx.git(fx.clone, "switch", "-q", "main")
        fx.branch("feat/so-na-main")
        fx.merge("feat/so-na-main", how="squash")
        # Estas nascem na ponta da staging; só as duas primeiras são a cabeça de um PR deste repo.
        cls.promovida = fx.git(fx.clone, "rev-parse", "staging")
        for name in ("feat/por-squash", "feat/por-merge", "feat/nunca-usada", "feat/de-fork", "feat/outra-ponta"):
            fx.git(fx.clone, "branch", "-q", name, "staging")
            fx.git(fx.clone, "push", "-q", "-u", "origin", name)
        fx.merge("feat/por-squash", how="squash")
        fx.merge("feat/por-merge")
        cls.merges = [p["mergeCommit"]["oid"] for p in fx.prs["merged"][-2:]]
        fx.add_pr("merged", "feat/de-fork", cls.promovida, cross=True)
        fx.add_pr("merged", "feat/outra-ponta", cls.ponta)
        with mock.patch.dict(os.environ, fx.env()):
            cls.items = hk.classify(hk.load_facts(fx.clone))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def assertAmbas(self, name, decision, reason):
        """A branch local e a remota têm a mesma decisão, com o trecho no motivo."""
        found = [i for i in self.items if i.name == name and i.kind in ("local-branch", "remote-branch")]
        self.assertEqual(len(found), 2)
        for i in found:
            with self.subTest(kind=i.kind):
                self.assertEqual(i.decision, decision, i.reason)
                self.assertIn(reason, i.reason)

    def test_a_testemunha(self):
        """A ponta não é ancestral da default: só o commit do merge prova."""
        self.assertFalse(hk.is_ancestor(self.fx.clone, self.ponta, "origin/staging"))

    def test_squash_levado_a_default_sai(self):
        """O commit do merge está na default, e a ponta é a do PR."""
        self.assertAmbas("feat/levado", "delete", "está na staging")

    def test_squash_que_nao_chegou_na_default_fica(self):
        """O commit do merge só está na main."""
        self.assertAmbas("feat/so-na-main", "unproven", "mergeado na main, não na staging")

    def test_commit_depois_do_merge_fica(self):
        """O squash chegou à default, mas o commit seguinte da branch não."""
        self.assertAmbas("feat/andou", "unproven", "1 commit(s) depois")

    def test_sem_o_commit_do_merge_nao_afirma_a_ausencia(self):
        """Sem o `mergeCommit`, o relatório diz que não conferiu, e não que falta na default."""
        self.assertAmbas("feat/sem-commit", "unproven", "não conferido")

    def test_a_testemunha_da_promocao(self):
        """O commit do merge não está na default, e a ponta está."""
        for oid in self.merges:
            self.assertFalse(hk.is_ancestor(self.fx.clone, oid, "origin/staging"))
        self.assertTrue(hk.is_ancestor(self.fx.clone, self.promovida, "origin/staging"))

    def test_a_ponta_do_pr_ja_na_default_sai(self):
        """Por squash e por merge commit, o motivo diz o PR e onde a ponta está."""
        for name in ("feat/por-squash", "feat/por-merge"):
            self.assertAmbas(name, "delete", "mergeado na main com esta ponta, que já está na staging")

    def test_na_default_sem_pr_com_esta_ponta_fica(self):
        """A nunca usada, a homônima do PR de um fork e a do PR com outra ponta seguem sem prova."""
        for name in ("feat/nunca-usada", "feat/de-fork", "feat/outra-ponta"):
            self.assertAmbas(name, "unproven", "nunca usada")


if __name__ == "__main__":
    unittest.main()
