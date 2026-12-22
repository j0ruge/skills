#!/usr/bin/env python3
"""Projeto sem board: a criação pode não oferecer sprint, pontos nem fixVersion.

O fluxo manda ler os campos antes de perguntar por eles, e o filtro documentado
lista o que o createmeta devolve.
"""
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
SECAO = "Campos que a criação oferece"


def trecho(arquivo: str, inicio: str, fim: str) -> str:
    texto = (SKILL_DIR / arquivo).read_text(encoding="utf-8")
    achado = re.search(re.escape(inicio) + r"(.*?)" + re.escape(fim), texto, re.S)
    if achado is None:
        raise AssertionError(f"{arquivo}: {inicio!r} não encontrado")
    return achado.group(1)


class CamposDaCriacao(unittest.TestCase):

    def test_fluxo_aponta_a_secao_antes_de_perguntar(self):
        casos = (("SKILL.md", "**Bootstrap se", "## Roteamento"),
                 ("SKILL.md", "### Sub-fluxo B", "2. **Descobrir a sprint"),
                 ("references/start.md", "## Sub-fluxo B", "2. **Descobrir a sprint"),
                 ("references/campos.md", "#### Quando não aparece sprint ativa", "2. **Descobrir pela issue"))
        for caso in casos:
            with self.subTest(caso=caso[:2]):
                self.assertIn(f"§{SECAO}", re.sub(r"\s+", " ", trecho(*caso)))

    def test_secao_le_os_campos_e_os_boards(self):
        secao = trecho("references/campos.md", f"### {SECAO}", "\n### ")
        self.assertRegex(secao, r"/issue/createmeta/\$PROJECT/issuetypes/<ID>\?maxResults=100")
        self.assertIn("/rest/agile/1.0/board?projectKeyOrId=$PROJECT", secao)

    def test_filtro_documentado_lista_os_campos(self):
        secao = trecho("references/campos.md", f"### {SECAO}", "\n### ")
        filtro = re.search(r"python3 -c '([^']+)'", secao).group(1)
        resposta = {"fields": [{"fieldId": "duedate", "name": "Data de entrega"}]}
        proc = subprocess.run([sys.executable, "-c", filtro], input=json.dumps(resposta),
                              capture_output=True, text=True)
        self.assertEqual((proc.returncode, proc.stdout), (0, "duedate Data de entrega\n"), proc.stderr)


if __name__ == "__main__":
    unittest.main()
