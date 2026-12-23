"""Regressão da descoberta de transições no fechamento do ticket."""

import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent


class CloseTransitions(unittest.TestCase):
    def test_indica_rest_quando_falta_a_consulta_do_mcp(self):
        cases = (
            ("SKILL.md", "6. **Transicionar até", "\n7. **Conferir", "Sem consulta MCP, REST por id"),
            ("references/close.md", "6. **Transicionar até", "\n7. **Conferir",
             "Sem a ferramenta de descoberta no MCP — REST por id"),
            ("references/workflow.md", "### Descobrir transições", "### Regras",
             "Sem a ferramenta de descoberta no MCP, use o REST"),
        )
        for file, start, end, fallback in cases:
            with self.subTest(file=file):
                section = (SKILL_DIR / file).read_text(encoding="utf-8").split(start, 1)[1].split(end, 1)[0]
                self.assertIn(fallback, " ".join(section.split()))


if __name__ == "__main__":
    unittest.main()
