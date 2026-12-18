"""Verifica a receita de releitura de versões pelo conector do Jira."""

import unittest
from pathlib import Path


class FixVersionsReadback(unittest.TestCase):
    def test_connector_readback_and_rest_fallback(self):
        path = Path(__file__).resolve().parents[1] / "references" / "campos.md"
        reference = path.read_text(encoding="utf-8")
        section = reference.split("## fixVersion (rótulo de release)", 1)[1]
        recipe = " ".join(section.split("\n| Operação |", 1)[0].split())
        for expected in (
            '`getJiraIssue` com `view: "full"`',
            '`fields: ["fixVersions", "status"]`',
            '`id` e `name` em `fields.fixVersions`',
            'A omissão do campo na resposta não confirma que ele esteja vazio.',
            'Se o conector estiver indisponível ou a releitura omitir o campo, use o GET REST',
        ):
            with self.subTest(expected=expected):
                self.assertIn(expected, recipe)

    def test_skill_routes_readback_and_keeps_creation_guard(self):
        path = Path(__file__).resolve().parents[1] / "SKILL.md"
        skill = path.read_text(encoding="utf-8")
        gotchas = skill.split("## Armadilhas e tratamento de erros", 1)[1]
        with self.subTest(section="Armadilhas"):
            self.assertIn("Releia o campo pelo procedimento indicado no fluxo.",
                          " ".join(gotchas.split()))

        close = skill.split("7. **Conferir o `fixVersion`**", 1)[1].split("\n8. ", 1)[0]
        with self.subTest(section="close"):
            self.assertIn("Vazio e a versão **não existe** no Jira → **pare e pergunte**",
                          " ".join(close.split()))
