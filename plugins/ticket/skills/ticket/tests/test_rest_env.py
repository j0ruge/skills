"""A carga das credenciais REST sob `set -u`, com o comando que `references/campos.md` documenta."""
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

CAMPOS = Path(__file__).resolve().parents[1] / "references" / "campos.md"
SIMPLES = "set -a; . ~/.hermes/.env; set +a"
# A primeira linha não é do Jira e cita uma variável que não existe.
ARQUIVO = ('OUTRO_SERVICO="${NAO_DEFINIDA}/pasta"\n'
           "JIRA_BASE_URL=https://jira.example\nJIRA_EMAIL=fixture\nJIRA_API_TOKEN=fixture\n")


class CargaSobNounset(unittest.TestCase):
    """O arquivo compartilhado traz atribuições de outros serviços."""

    def rodar(self, carga):
        """Roda a carga num bash com nounset e um HOME descartável."""
        with tempfile.TemporaryDirectory() as home:
            env = Path(home) / ".hermes" / ".env"
            env.parent.mkdir()
            env.write_text(ARQUIVO, encoding="utf-8")
            return subprocess.run(
                ["bash", "--noprofile", "--norc", "-uc",
                 carga + "\n[[ $- == *u* && $- != *a* ]] && printf %s \"$JIRA_BASE_URL\""],
                env={"HOME": home, "PATH": "/usr/bin:/bin", "LC_ALL": "C"},
                capture_output=True, text=True)

    def test_a_carga_simples_aborta(self):
        """A testemunha: sem o `set +u`, o script para antes do Jira."""
        r = self.rodar(SIMPLES)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("unbound variable", r.stderr)

    def test_a_carga_documentada_passa(self):
        """O comando da referência carrega o Jira e devolve as opções do shell."""
        achado = re.search(r"Sob `set -u`, carregue com `([^`]+)`", CAMPOS.read_text(encoding="utf-8"))
        self.assertIsNotNone(achado, "campos.md não documenta a carga sob `set -u`")
        r = self.rodar(achado.group(1))
        self.assertEqual((r.returncode, r.stdout), (0, "https://jira.example"), r.stderr)


if __name__ == "__main__":
    unittest.main()
