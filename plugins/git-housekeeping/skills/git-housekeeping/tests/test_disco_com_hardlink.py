"""O disco que o worktree libera: o arquivo com outro nome fora da pasta não sai com ela."""
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import housekeeping as hk  # noqa: E402

KIB = 256


class DiscoComHardlinkTest(unittest.TestCase):
    """O gerenciador de pacotes liga o node_modules ao cache dele por hardlink."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.wt = Path(self.tmp.name) / "wt"
        self.wt.mkdir()

    def grava(self, path):
        """Um arquivo de KIB com conteúdo aleatório, para o disco não o comprimir."""
        path.write_bytes(os.urandom(KIB * 1024))
        return path

    def test_link_para_fora_nao_libera(self):
        """Só o arquivo que mora inteiro na pasta conta no que ela libera."""
        self.grava(self.wt / "solto")
        antes = hk.dir_kb(self.wt)
        self.assertGreaterEqual(antes, KIB)
        os.link(self.grava(Path(self.tmp.name) / "cache"), self.wt / "pacote")
        self.assertEqual(hk.dir_kb(self.wt), antes)

    def test_dois_nomes_na_pasta_contam_uma_vez(self):
        """Com todos os nomes dentro, o arquivo sai, e o espaço dele conta uma vez só."""
        a = self.grava(self.wt / "a")
        antes = hk.dir_kb(self.wt)
        (self.wt / "sub").mkdir()
        os.link(a, self.wt / "sub" / "b")
        self.assertEqual(hk.dir_kb(self.wt), antes)
        self.assertEqual(hk.conta_pasta(self.wt), (2, antes))

    def test_o_que_a_pasta_guarda_inclui_o_link_para_fora(self):
        """O `conta_pasta` descreve o conteúdo sem outra cópia, e não o espaço que sai."""
        os.link(self.grava(Path(self.tmp.name) / "fora"), self.wt / "dentro")
        files, kb = hk.conta_pasta(self.wt)
        self.assertEqual(files, 1)
        self.assertGreaterEqual(kb, KIB)


if __name__ == "__main__":
    unittest.main()
