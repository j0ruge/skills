#!/usr/bin/env python3
"""Testes do scripts/prose_units.py (só biblioteca padrão).

Rodar a partir do diretório da skill:
    python3 tests/test_prose_units.py

A rodada de verificação lê, em volta de cada linha mudada, a unidade de prosa inteira (o
parágrafo, o item de lista com as continuações, a linha da tabela, o bloco de comentário), e não
o arquivo todo. Os testes de unidade usam um documento fixo; os de linhas mudadas, de tipo do
arquivo e do CLI, um repositório git descartável com um commit base e um commit head.
"""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
SCRIPT = SKILL_DIR / "scripts" / "prose_units.py"
sys.path.insert(0, str(SCRIPT.parent))
import prose_units  # noqa: E402


def git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(repo), *args], check=True,
                          capture_output=True, text=True).stdout


class RepoTemporario(unittest.TestCase):
    """Repo descartável; cada teste grava o commit base e o commit head e lê o diff entre eles."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="test-prose-units-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.repo = self.tmp / "repo"
        self.repo.mkdir()
        git(self.repo, "init", "-q", "-b", "main")
        git(self.repo, "config", "user.email", "teste@example.com")
        git(self.repo, "config", "user.name", "teste")
        self.base = self.head = None

    def gravar(self, arquivos: dict[str, str]) -> str:
        """Escreve os arquivos, faz o commit de tudo o que está na árvore e devolve o sha."""
        for nome, texto in arquivos.items():
            caminho = self.repo / nome
            caminho.parent.mkdir(parents=True, exist_ok=True)
            caminho.write_text(texto, encoding="utf-8")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "commit")
        return git(self.repo, "rev-parse", "HEAD").strip()

    def mudadas(self) -> dict:
        return prose_units.changed_lines(self.repo, self.base, self.head)

    def tipo(self, caminho: str) -> str:
        return prose_units.file_kind(self.repo, self.base, self.head, caminho)

    def rodar_cli_rc(self, *opcoes: str) -> int:
        """rc do CLI com o --repo, o --base e o --head do teste; `opcoes` troca algum deles.

        Guarda a saída em self.saida e o stderr em self.erro.
        """
        argumentos = {"--repo": str(self.repo), "--base": self.base, "--head": self.head}
        argumentos.update(zip(opcoes[::2], opcoes[1::2]))
        comando = [sys.executable, str(SCRIPT)]
        for nome, valor in argumentos.items():
            comando += [nome, valor]
        out = subprocess.run(comando, capture_output=True, text=True, encoding="utf-8")
        self.saida, self.erro = out.stdout, out.stderr
        return out.returncode

    def rodar_cli(self) -> dict:
        self.assertEqual(self.rodar_cli_rc(), 0, self.erro)
        return json.loads(self.saida)


class TestUnidadesMarkdown(unittest.TestCase):
    DOC = [
        "# Título",                      # 1
        "",                              # 2
        "Primeira frase do parágrafo",   # 3
        "segunda linha do parágrafo.",   # 4
        "",                              # 5
        "- item um, começo",             # 6
        "  continuação do item um",      # 7
        "  - sub-item",                  # 8
        "- item dois",                   # 9
        "",                              # 10
        "| a | b |",                     # 11
        "| c | d |",                     # 12
        "",                              # 13
        "```",                           # 14
        "codigo",                        # 15
        "```",                           # 16
    ]

    def test_paragrafo_inteiro(self):
        self.assertEqual(prose_units.markdown_units(self.DOC, [4]), [(3, 4)])

    def test_continuacao_devolve_o_item_desde_o_marcador_com_o_sub_item(self):
        self.assertEqual(prose_units.markdown_units(self.DOC, [7]), [(6, 8)])

    def test_alvo_no_sub_item_devolve_so_o_sub_item(self):
        self.assertEqual(prose_units.markdown_units(self.DOC, [8]), [(8, 8)])

    def test_linha_de_tabela_e_a_propria_linha(self):
        self.assertEqual(prose_units.markdown_units(self.DOC, [12]), [(12, 12)])

    def test_bloco_cercado_inteiro(self):
        self.assertEqual(prose_units.markdown_units(self.DOC, [15]), [(14, 16)])

    def test_titulo_sozinho(self):
        self.assertEqual(prose_units.markdown_units(self.DOC, [1]), [(1, 1)])

    def test_dois_alvos_na_mesma_unidade_saem_uma_vez(self):
        self.assertEqual(prose_units.markdown_units(self.DOC, [3, 4]), [(3, 4)])

    def test_linha_em_branco_cai_na_unidade_anterior(self):
        self.assertEqual(prose_units.markdown_units(self.DOC, [5]), [(3, 4)])


class TestLinhasMudadas(RepoTemporario):
    def test_linha_acrescentada(self):
        # base: 3 linhas; head: troca a linha 2
        self.base = self.gravar({"doc.md": "um\ndois\ntrês\n"})
        self.head = self.gravar({"doc.md": "um\nDOIS\ntrês\n"})
        self.assertEqual(self.mudadas()["doc.md"]["added"], [2])

    def test_hunk_que_so_apaga_registra_onde_cortou(self):
        # base: linhas 1..5; head: sem a linha 3
        self.base = self.gravar({"doc.md": "1\n2\n3\n4\n5\n"})
        self.head = self.gravar({"doc.md": "1\n2\n4\n5\n"})
        m = self.mudadas()["doc.md"]
        self.assertEqual((m["added"], m["removed_at"]), ([], [3]))

    def test_cr_solto_numa_linha_nao_abre_arquivo_fantasma(self):
        # base: linhas 1..10; head: troca a linha 2 por uma com CR solto antes de um `diff --git`, e a 10.
        # Lido em modo texto, o CR virava quebra de linha e o hunk da linha 10 ia para o arquivo fantasma.
        linhas = [str(n) for n in range(1, 11)]
        self.base = self.gravar({"doc.md": "\n".join(linhas) + "\n"})
        linhas[1] = "DOIS\rdiff --git a/fantasma.md b/fantasma.md"
        linhas[9] = "DEZ"
        self.head = self.gravar({"doc.md": "\n".join(linhas) + "\n"})
        self.assertEqual(self.mudadas(), {"doc.md": {"added": [2, 10], "removed_at": [], "status": "M"}})


CS = "class A {\n    /// <summary>\n    /// texto\n    /// </summary>\n    void M() {}\n}\n"
PY = 'def f():\n    """\n    texto antigo\n    """\n    return 1\n'
MD = "# Título\n\nPrimeira frase do parágrafo\nsegunda linha do parágrafo.\n\nOutro parágrafo.\n"


class TestComentarioETipo(RepoTemporario):
    def test_bloco_de_comentario_inteiro(self):
        linhas = ["class A {", "    /// <summary>", "    /// texto", "    /// </summary>", "    void M() {}", "}"]
        self.assertEqual(prose_units.comment_units(linhas, [3], "A.cs"), [(2, 4)])

    def test_diff_so_de_comentario_e_doc_only(self):
        # head troca só a linha "/// texto"
        self.base = self.gravar({"A.cs": CS})
        self.head = self.gravar({"A.cs": CS.replace("/// texto", "/// outro texto")})
        self.assertEqual(self.tipo("A.cs"), "DOC_ONLY")

    def test_diff_com_uma_linha_de_codigo_e_code(self):
        # head troca o comentário e também "void M() {}"
        self.base = self.gravar({"A.cs": CS})
        self.head = self.gravar({"A.cs": CS.replace("/// texto", "/// outro texto")
                                 .replace("void M() {}", "void M() { N(); }")})
        self.assertEqual(self.tipo("A.cs"), "CODE")

    def test_docstring_de_python_cai_em_code(self):
        # head troca só o texto dentro de aspas triplas
        self.base = self.gravar({"m.py": PY})
        self.head = self.gravar({"m.py": PY.replace("texto antigo", "texto novo")})
        self.assertEqual(self.tipo("m.py"), "CODE")

    def test_markdown_e_docs(self):
        self.base = self.gravar({"doc.md": MD})
        self.head = self.gravar({"doc.md": MD.replace("Outro", "Mais um")})
        self.assertEqual(self.tipo("doc.md"), "DOCS")

    def test_identificadores_das_linhas_novas(self):
        linhas = ["o `Foo.Bar` chama o `X` e o `Foo.Bar` de novo", "velha `Baz.Qux`"]
        self.assertEqual(prose_units.identifiers(linhas, [1]), ["Foo.Bar"])

    def test_identificadores_sem_endereco_de_email(self):
        """O endereço entre crases ia para o prompt do verificador, e uma guarda de privacidade recusou
        o passo que monta as unidades: a rodada parou antes dos verificadores. Pacote com escopo e
        versão de pacote seguem, porque não são endereço."""
        # Montados por partes, para nenhum endereço inteiro ficar no fonte.
        arroba = "@"
        endereco = "pessoa.teste" + arroba + "example.com"
        versao = "pkg" + arroba + "1.2.3"
        linhas = [f"a conta `{endereco}` tem o papel `app.requester`, o `@types/node` e o "
                  f"`{versao}`, e `<pessoa{arroba}example.org>`"]
        self.assertEqual(prose_units.identifiers(linhas, [1]), ["app.requester", "@types/node", versao])

    # Na dúvida, CODE: um arquivo dado como DOC_ONLY por engano esconde código do revisor.

    def test_renomeado_com_comentario_trocado_e_code(self):
        # head: git mv foo.py bar.py e troca só o comentário
        codigo = "".join(f"x{n} = {n}\n" for n in range(20))
        self.base = self.gravar({"foo.py": "# comentário\n" + codigo})
        git(self.repo, "mv", "foo.py", "bar.py")
        self.head = self.gravar({"bar.py": "# outro comentário\n" + codigo})
        self.assertEqual(self.mudadas()["bar.py"]["status"], "R")
        self.assertEqual(self.tipo("bar.py"), "CODE")

    def test_mudanca_de_modo_com_comentario_e_code(self):
        # head: chmod +x em s.sh e troca só o comentário
        self.base = self.gravar({"s.sh": "# comentário\necho oi\n"})
        (self.repo / "s.sh").chmod(0o755)
        self.head = self.gravar({"s.sh": "# outro comentário\necho oi\n"})
        self.assertEqual(self.tipo("s.sh"), "CODE")

    def test_arquivo_de_codigo_novo_so_de_comentario_e_code(self):
        # head: acrescenta n.go, que só tem comentário
        self.base = self.gravar({"doc.md": MD})
        self.head = self.gravar({"n.go": "// só comentário\n// mais um\n"})
        self.assertEqual(self.tipo("n.go"), "CODE")

    def test_desreferencia_em_c_e_code(self):
        # head troca "*p = 1;" por "*p = 0;"
        self.base = self.gravar({"p.c": "void f(int *p) {\n    *p = 1;\n}\n"})
        self.head = self.gravar({"p.c": "void f(int *p) {\n    *p = 0;\n}\n"})
        self.assertEqual(self.tipo("p.c"), "CODE")

    def test_codigo_embrulhado_em_bloco_de_comentario_e_code(self):
        # head põe uma linha "/*" antes da função e uma "*/" depois
        self.base = self.gravar({"u.c": "int f(void) {\n    return 1;\n}\n"})
        self.head = self.gravar({"u.c": "/*\nint f(void) {\n    return 1;\n}\n*/\n"})
        self.assertEqual(self.tipo("u.c"), "CODE")

    def test_diretiva_go_build_e_code(self):
        # head troca "//go:build linux" por "//go:build windows"
        self.base = self.gravar({"x.go": "//go:build linux\n\npackage x\n"})
        self.head = self.gravar({"x.go": "//go:build windows\n\npackage x\n"})
        self.assertEqual(self.tipo("x.go"), "CODE")

    def test_shebang_trocado_e_code(self):
        # head troca "#!/bin/sh" por "#!/bin/bash"
        self.base = self.gravar({"m.sh": "#!/bin/sh\necho oi\n"})
        self.head = self.gravar({"m.sh": "#!/bin/bash\necho oi\n"})
        self.assertEqual(self.tipo("m.sh"), "CODE")

    def test_requirements_txt_e_code(self):
        # head sobe a versão de uma dependência
        self.base = self.gravar({"requirements.txt": "requests==2.0\n"})
        self.head = self.gravar({"requirements.txt": "requests==2.1\n"})
        self.assertEqual(self.tipo("requirements.txt"), "CODE")

    def test_comentario_em_yml_e_code(self):
        # head troca só a linha de comentário: num bloco escalar, um "#" é conteúdo
        self.base = self.gravar({"c.yml": "# comentário\nchave: 1\n"})
        self.head = self.gravar({"c.yml": "# outro comentário\nchave: 1\n"})
        self.assertEqual(self.tipo("c.yml"), "CODE")

    # Só comentário de linha conta: sem analisar o arquivo, linha de comentário de bloco não se
    # distingue de código.

    def test_codigo_depois_de_comentario_fechado_na_linha_e_code(self):
        # head troca "/* a */ int x = 1;" por "/* a */ int x = 2;"
        self.base = self.gravar({"v.c": "/* a */ int x = 1;\n"})
        self.head = self.gravar({"v.c": "/* a */ int x = 2;\n"})
        self.assertEqual(self.tipo("v.c"), "CODE")

    def test_linha_dentro_de_bloco_javadoc_e_code(self):
        # head troca só a linha " * Texto antigo." de dentro do bloco /** ... */
        java = "class J {\n    /**\n     * Texto antigo.\n     */\n    void m() {}\n}\n"
        self.base = self.gravar({"J.java": java})
        self.head = self.gravar({"J.java": java.replace("Texto antigo.", "Texto novo.")})
        self.assertEqual(self.tipo("J.java"), "CODE")

    def test_arquivo_so_de_comentario_apagado_e_code(self):
        # head apaga Doc.cs, que só tinha comentário
        self.base = self.gravar({"Doc.cs": "/// só comentário\n/// mais um\n"})
        git(self.repo, "rm", "-q", "Doc.cs")
        self.head = self.gravar({})
        self.assertEqual(self.tipo("Doc.cs"), "CODE")

    def test_cmakelists_txt_e_code(self):
        # head troca o nome do executável
        self.base = self.gravar({"CMakeLists.txt": "add_executable(a a.c)\n"})
        self.head = self.gravar({"CMakeLists.txt": "add_executable(b a.c)\n"})
        self.assertEqual(self.tipo("CMakeLists.txt"), "CODE")

    def test_codigo_embrulhado_em_colchete_longo_de_lua_e_code(self):
        # head põe "--[==[" antes do código e "--]==]" depois
        self.base = self.gravar({"l.lua": "local x = 1\nreturn x\n"})
        self.head = self.gravar({"l.lua": "--[==[\nlocal x = 1\n--]==]\nreturn x\n"})
        self.assertEqual(self.tipo("l.lua"), "CODE")

    def test_comentario_de_c_terminado_em_barra_e_code(self):
        # head põe uma barra invertida no fim do comentário: em C, ela emenda a linha de baixo ao comentário
        self.base = self.gravar({"e.c": "// texto\nint x = 1;\n"})
        self.head = self.gravar({"e.c": "// texto \\\nint x = 1;\n"})
        self.assertEqual(self.tipo("e.c"), "CODE")

    def test_bloco_de_comentario_apagado_inteiro_e_code(self):
        # head apaga as três linhas "///": o diff é só comentário, mas não sobra unidade para ler
        self.base = self.gravar({"A.cs": CS})
        self.head = self.gravar({"A.cs": "class A {\n    void M() {}\n}\n"})
        self.assertEqual(self.tipo("A.cs"), "CODE")

    def test_linha_de_barras_com_fecho_de_bloco_e_code(self):
        # head põe um "*/" no comentário: dentro de um /* ... */, ele fecha o bloco e o resto é código
        self.base = self.gravar({"f.c": "// texto\nint x = 1;\n"})
        self.head = self.gravar({"f.c": "// texto */ int y = 2;\nint x = 1;\n"})
        self.assertEqual(self.tipo("f.c"), "CODE")

    def test_fecho_de_colchete_longo_no_meio_da_linha_de_lua_e_code(self):
        # head põe "]]" e "]==]" no meio de um comentário "--": dentro de um bloco longo, fecham o bloco
        self.base = self.gravar({"a.lua": "-- texto\nlocal x = 1\n", "b.lua": "-- texto\nlocal x = 1\n"})
        self.head = self.gravar({"a.lua": "-- texto ]] local y = 2\nlocal x = 1\n",
                                 "b.lua": "-- texto ]==] local y = 2\nlocal x = 1\n"})
        self.assertEqual((self.tipo("a.lua"), self.tipo("b.lua")), ("CODE", "CODE"))

    # Comentário que uma ferramenta lê não é prosa: a diretiva, o pragma e o comentário mágico mudam o
    # que o compilador, o verificador de tipos, o linter ou o teste fazem.

    DIRETIVAS = [  # (arquivo, a linha que o head põe no lugar de um comentário de prosa)
        ("a.ts", "// @ts-ignore"),
        ("b.ts", "// @ts-expect-error: o tipo vem errado"),
        ("c.ts", "// @ts-nocheck"),
        ("d.js", "// eslint-disable-next-line no-console"),
        ("e.js", "// prettier-ignore"),
        ("f.py", "# noqa: E501"),
        ("g.py", "# ruff: noqa"),
        ("h.py", "# type: ignore[attr-defined]"),
        ("i.py", "# pylint: disable=invalid-name"),
        ("j.go", "//nolint:errcheck"),
        ("k.go", "// nolint"),
        ("l.cpp", "// NOLINTNEXTLINE(bugprone-branch-clone)"),
        ("m.rb", "# frozen_string_literal: true"),
        ("n.py", "# coding: utf-8"),
        ("o.py", "# vim: set fileencoding=utf-8 :"),
        ("Package.swift", "// swift-tools-version:5.9"),
        ("p.go", "// +kubebuilder:validation:Minimum=1"),
        ("q.sql", "-- +goose Up"),
        ("r.lua", "---@type integer"),
        ("s.js", "//# sourceMappingURL=s.js.map"),
        ("t.go", "//lint:ignore SA1019 motivo"),
    ]

    @staticmethod
    def _prefixo(caminho: str) -> str:
        return {".py": "#", ".rb": "#", ".sql": "--", ".lua": "--"}.get(Path(caminho).suffix, "//")

    def test_diretiva_lida_por_ferramenta_e_code(self):
        # head troca, em cada arquivo, a linha de prosa pela diretiva; num controle de cada extensão,
        # por outra linha de prosa, e o controle fica DOC_ONLY
        controles = {f"controle{Path(c).suffix}" for c, _ in self.DIRETIVAS}
        base = {c: f"{self._prefixo(c)} texto de prosa\ncodigo()\n" for c, _ in self.DIRETIVAS}
        base |= {c: f"{self._prefixo(c)} texto de prosa\ncodigo()\n" for c in controles}
        self.base = self.gravar(base)
        head = {c: f"{linha}\ncodigo()\n" for c, linha in self.DIRETIVAS}
        head |= {c: f"{self._prefixo(c)} outro texto de prosa\ncodigo()\n" for c in controles}
        self.head = self.gravar(head)
        for caminho in sorted(controles):
            with self.subTest(caminho=caminho):
                self.assertEqual(self.tipo(caminho), "DOC_ONLY")
        for caminho, linha in self.DIRETIVAS:
            with self.subTest(linha=linha):
                self.assertEqual(self.tipo(caminho), "CODE")

    def test_toda_forma_da_lista_de_diretivas_e_code(self):
        # head troca o comentário de prosa por um com a forma: no começo do texto ou no meio dele
        inicio, qualquer = prose_units._DIRETIVAS_NO_INICIO, prose_units._DIRETIVAS_EM_QUALQUER_PONTO
        linhas = [f"# {forma} x" for forma in inicio] + [f"# texto {forma.upper()} x" for forma in qualquer]
        self.base = self.gravar({f"f{i}.py": "# texto\nx = 1\n" for i in range(len(linhas))})
        self.head = self.gravar({f"f{i}.py": f"{linha}\nx = 1\n" for i, linha in enumerate(linhas)})
        for i, linha in enumerate(linhas):
            with self.subTest(linha=linha):
                self.assertEqual(self.tipo(f"f{i}.py"), "CODE")

    def test_saida_esperada_de_exemplo_go_e_code(self):
        # head troca a linha de saída esperada de um exemplo, abaixo do "// Output:"; num controle, o
        # comentário de doc acima da função, e o controle fica DOC_ONLY
        exemplo = ('package x\n\nimport "fmt"\n\n// ExampleF mostra o F.\nfunc ExampleF() {\n'
                   '\tfmt.Println("um")\n\t// Output:\n\t// um\n}\n')
        self.base = self.gravar({"x_test.go": exemplo, "y_test.go": exemplo})
        self.head = self.gravar({"x_test.go": exemplo.replace("// um", "// dois"),
                                 "y_test.go": exemplo.replace("mostra o F.", "mostra a função F.")})
        self.assertEqual((self.tipo("x_test.go"), self.tipo("y_test.go")), ("CODE", "DOC_ONLY"))

    def test_preambulo_do_cgo_e_code(self):
        # head troca o C do comentário logo acima do import "C"; num controle sem o import, fica DOC_ONLY
        preambulo = 'package x\n\n// #include <stdio.h>\n// int um(void) { return 1; }\nimport "C"\n'
        self.base = self.gravar({"c.go": preambulo, "d.go": preambulo.replace('import "C"', "var v = 1")})
        self.head = self.gravar({"c.go": preambulo.replace("return 1", "return 2"),
                                 "d.go": preambulo.replace('import "C"', "var v = 1")
                                 .replace("return 1", "return 2")})
        self.assertEqual((self.tipo("c.go"), self.tipo("d.go")), ("CODE", "DOC_ONLY"))

    def test_doctest_do_rust_e_code(self):
        # head troca o assert de um bloco cercado no comentário de doc; num controle sem cerca, fica DOC_ONLY
        doc = ("/// Soma.\n///\n/// ```\n/// assert_eq!(soma(1, 1), 2);\n/// ```\n"
               "pub fn soma(a: i32, b: i32) -> i32 { a + b }\n")
        sem_cerca = "/// Soma os dois.\npub fn soma(a: i32, b: i32) -> i32 { a + b }\n"
        self.base = self.gravar({"a.rs": doc, "b.rs": sem_cerca})
        self.head = self.gravar({"a.rs": doc.replace("), 2)", "), 3)"),
                                 "b.rs": sem_cerca.replace("os dois", "os dois números")})
        self.assertEqual((self.tipo("a.rs"), self.tipo("b.rs")), ("CODE", "DOC_ONLY"))

    def test_apagar_a_marca_de_um_bloco_lido_por_ferramenta_e_code(self):
        # head apaga o "// Output:" de um exemplo do Go (o teste deixa de rodar), as duas cercas de um
        # doctest do Rust e, noutro arquivo, o doctest cercado inteiro; num controle, apaga uma linha
        # de prosa do comentário, e o controle fica DOC_ONLY
        exemplo = ('package x\n\nimport "fmt"\n\n// ExampleF mostra o F.\nfunc ExampleF() {\n'
                   '\tfmt.Println("um")\n\t// Output:\n\t// um\n}\n')
        doc = ("/// Soma.\n/// Dois números.\n///\n/// ```\n/// assert_eq!(soma(1, 1), 2);\n/// ```\n"
               "pub fn soma(a: i32, b: i32) -> i32 { a + b }\n")
        sem_cerca = "/// Soma.\n/// Dois números.\npub fn soma(a: i32, b: i32) -> i32 { a + b }\n"
        self.base = self.gravar({"x_test.go": exemplo, "a.rs": doc, "b.rs": doc, "c.rs": sem_cerca})
        self.head = self.gravar({
            "x_test.go": exemplo.replace("\t// Output:\n", ""),
            "a.rs": doc.replace("/// ```\n", ""),
            "b.rs": doc.replace("///\n/// ```\n/// assert_eq!(soma(1, 1), 2);\n/// ```\n", ""),
            "c.rs": sem_cerca.replace("/// Dois números.\n", "")})
        self.assertEqual([self.tipo(nome) for nome in ("x_test.go", "a.rs", "b.rs", "c.rs")],
                         ["CODE", "CODE", "CODE", "DOC_ONLY"])


class TestSaida(RepoTemporario):
    def test_json_de_um_intervalo_misto(self):
        # head: doc.md com a linha 4 trocada, A.cs com código trocado, velho.md apagado
        self.base = self.gravar({"doc.md": MD, "A.cs": CS, "velho.md": "texto velho\n"})
        git(self.repo, "rm", "-q", "velho.md")
        self.head = self.gravar({"doc.md": MD.replace("segunda linha", "outra linha"),
                                 "A.cs": CS.replace("void M() {}", "void M() { N(); }")})
        saida = self.rodar_cli()
        por = {f["path"]: f for f in saida["files"]}
        self.assertEqual(por["doc.md"]["units"], [{"start": 3, "end": 4, "changed": [4]}])
        self.assertEqual((por["A.cs"]["kind"], por["A.cs"]["units"]), ("CODE", []))
        self.assertEqual((por["velho.md"]["status"], por["velho.md"]["units"]), ("D", []))
        self.assertEqual(saida["totals"], {"prose_files": 1, "code_files": 1, "units": 1, "unit_lines": 2})

    def test_arquivo_renomeado_sai_pelo_caminho_novo(self):
        # head: git mv a.md b.md e troca uma linha
        self.base = self.gravar({"a.md": MD})
        git(self.repo, "mv", "a.md", "b.md")
        self.head = self.gravar({"b.md": MD.replace("Outro", "Mais um")})
        por = {f["path"]: f for f in self.rodar_cli()["files"]}
        self.assertIn("b.md", por)
        self.assertEqual(por["b.md"]["status"], "R")
        self.assertNotIn("a.md", por)

    def test_corte_no_fim_do_md_cai_na_ultima_unidade(self):
        # base: 4 linhas; head: sem a linha 4, e o corte passa da última linha do head
        self.base = self.gravar({"doc.md": "# Título\n\nUm parágrafo\nque continua.\n"})
        self.head = self.gravar({"doc.md": "# Título\n\nUm parágrafo\n"})
        por = {f["path"]: f for f in self.rodar_cli()["files"]}
        self.assertEqual(por["doc.md"]["units"], [{"start": 3, "end": 3, "changed": [3]}])

    def test_sha_inexistente_sai_com_rc_2(self):
        self.base = self.gravar({"doc.md": MD})
        self.head = self.gravar({"doc.md": MD.replace("Outro", "Mais um")})
        self.assertEqual(self.rodar_cli_rc("--base", "0" * 40), 2)
        self.assertIn("0" * 40, self.erro)


if __name__ == "__main__":
    unittest.main()
