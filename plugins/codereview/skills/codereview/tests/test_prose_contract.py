#!/usr/bin/env python3
"""Testes do contrato de prosa nas references (só biblioteca padrão).

Rodar a partir do diretório da skill:
    python3 tests/test_prose_contract.py

Todo achado de documentação traz um tipo, `behavior` ou `form`, e a linha Documentation sai de uma
tabela escrita, não da leitura livre da escala. O verificador da rodada de verificação e a Fase C
leem esses trechos pelo texto: se um deles some ou muda de redação, este teste fica vermelho.
"""
import re
import shlex
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REF = Path(__file__).resolve().parent.parent / "references"
SKILL = REF.parent / "SKILL.md"
RODADA = REF / "verification-round.md"
TEMPLATE = REF / "report-template.md"
VERIFICADOR = REF / "verify-agent.md"
sys.path.insert(0, str(REF.parent / "scripts"))
import prose_units  # noqa: E402


class TestContratoDeProsa(unittest.TestCase):
    def test_sugestao_sobre_dependencia_confere_o_guia_instalado(self):
        """O agente leu o guia e mesmo assim sugeriu o que ele lista como erro: a regra pede a
        comparação e a citação, não só a leitura."""
        t = (REF / "per-file-agent.md").read_text(encoding="utf-8")
        escopo = t.split("## Scope", 1)[1].split("\n## ", 1)[0]
        regra = [l for l in escopo.splitlines() if l.startswith("- A suggestion that changes how")]
        self.assertEqual(len(regra), 1)
        for trecho in ("a dependency's component is checked against that component's guide, when the installed package ships one",
                       "Hooks, other APIs and packages that ship only a README are outside this rule",
                       "compare the suggestion with its common-mistakes section",
                       "quote in the Description the sentence that allows the use",
                       "listed there as a mistake is never made a suggestion",
                       "With no such sentence, the finding says `needs reproduction`"):
            self.assertIn(trecho, regra[0])

    def test_agente_por_arquivo_pede_o_tipo(self):
        t = (REF / "per-file-agent.md").read_text(encoding="utf-8")
        for trecho in ("Kind: behavior — contradicted by {file}:{line}",
                       "Kind: behavior — missing evidence: {what}",
                       "Kind: form"):
            self.assertIn(trecho, t)

    def test_template_tem_o_criterio_e_o_balde(self):
        t = (REF / "report-template.md").read_text(encoding="utf-8")
        self.assertIn("### Documentation row", t)
        self.assertIn("**Deferred (form)**", t)
        for linha in (
                "| A | no CRITICAL, HIGH or MEDIUM documentation finding, and no `behavior` finding |",
                "| B | a MEDIUM documentation finding, a LOW `behavior` finding, or exactly one HIGH "
                "documentation finding |",
                "| C | two or more HIGH documentation findings |",
                "| D or F | a CRITICAL documentation finding, by the scale above |"):
            self.assertIn(linha, t)


class TestRodadaDeVerificacao(unittest.TestCase):
    def test_contrato_do_verificador_existe_e_fecha_com_a_sentinela(self):
        t = (REF / "verify-agent.md").read_text(encoding="utf-8")
        for trecho in ("END_OF_VERIFICATION", "Outside scope (every behavior, then forms up to 5 items in all):",
                       "Kind:"):
            self.assertIn(trecho, t)

    def test_verificador_nunca_corta_behavior_e_diz_quantos_cortou(self):
        t = VERIFICADOR.read_text(encoding="utf-8")
        for trecho in ("Never cut a `behavior`", "Cut: {n}"):
            self.assertIn(trecho, t)

    def test_linha_que_nao_e_prosa_vai_para_o_fluxo_de_hoje(self):
        self.assertIn("[HIGH] not prose — {file}:{line}", VERIFICADOR.read_text(encoding="utf-8"))
        t = RODADA.read_text(encoding="utf-8")
        for trecho in ("`[HIGH] not prose`", "its file then takes today's flow in this round"):
            self.assertIn(trecho, t)

    def test_rodada_lista_as_diretivas_do_script(self):
        # o texto diz exatamente o que o script pega; uma forma nova no script sem a frase deixa vermelho
        t = RODADA.read_text(encoding="utf-8")
        for forma in prose_units._DIRETIVAS_NO_INICIO + prose_units._DIRETIVAS_EM_QUALQUER_PONTO:
            self.assertIn(f"`{forma}`", t)
        self.assertIn("only the verifier's backstop covers them", t)

    def test_so_arquivos_da_lista_files_vao_a_verificador(self):
        self.assertIn("is on Phase A's FILES list", RODADA.read_text(encoding="utf-8"))

    def test_achado_tocado_sem_verificador_nunca_some(self):
        t = RODADA.read_text(encoding="utf-8")
        secao = t[t.index("## Closing the earlier round's findings"):]
        self.assertIn("it is never dropped", secao)

    def test_verificador_nao_carrega_os_passes_de_codigo(self):
        t = (REF / "verify-agent.md").read_text(encoding="utf-8")
        self.assertNotIn("Read {SKILL_DIR}/references/detection-passes.md", t)

    def test_skill_roteia_e_diz_quando_ler(self):
        onde = {
            SKILL: ("scripts/prose_units.py", "references/verify-agent.md",
                    "references/verification-round.md",
                    "read it when a re-review range (`base=` from an earlier round) has"),
            RODADA: ("verify=off", "without that list, the re-review runs as a full round"),
        }
        for arquivo, trechos in onde.items():
            t = arquivo.read_text(encoding="utf-8")
            for trecho in trechos:
                self.assertIn(trecho, t, arquivo.name)

    def test_skill_fica_abaixo_do_teto(self):
        self.assertLess(len(SKILL.read_text(encoding="utf-8").splitlines()), 280)

    def test_prompt_do_verificador_nao_leva_achado_anterior(self):
        t = RODADA.read_text(encoding="utf-8")
        ini = t.index("Read {SKILL_DIR}/references/verify-agent.md")
        bloco = t[ini: t.index('")', ini)]
        self.assertNotIn("finding", bloco.lower())

    def test_fechamento_exige_verificador_com_a_sentinela(self):
        t = RODADA.read_text(encoding="utf-8")
        self.assertIn("closes only when its unit was read by a verifier whose message ended in "
                      "`END_OF_VERIFICATION`", t)

    def test_achado_que_o_conserto_nao_tocou_fica_aberto_em_qualquer_arquivo(self):
        t = RODADA.read_text(encoding="utf-8")
        secao = t[t.index("## Closing the earlier round's findings"):]
        self.assertLess(secao.index("stays open and counts in the grade"),
                        secao.index("\n- On a file"))

    def test_verificador_nunca_roda_inline(self):
        self.assertIn("never inline", RODADA.read_text(encoding="utf-8"))

    def test_roteamento_aceita_a_sentinela_do_verificador(self):
        self.assertIn("END_OF_VERIFICATION", (REF / "runtime-routing.md").read_text(encoding="utf-8"))

    def test_skill_tem_no_maximo_263_linhas(self):
        self.assertLessEqual(len(SKILL.read_text(encoding="utf-8").splitlines()), 263)

    def test_rodada_de_verificacao_tem_no_maximo_60_linhas(self):
        self.assertLessEqual(len(RODADA.read_text(encoding="utf-8").splitlines()), 60)


class TestRelatorioDaRodada(unittest.TestCase):
    """O relatório mostra o que a rodada fez: sem esses espaços, um A da Documentation numa rodada de
    verificação se lê como arquivo limpo, e a economia não se mede de novo."""

    def test_findings_table_tem_a_coluna_kind(self):
        self.assertIn("| # | Severity | Category | Kind | File | Line(s) | Finding | Suggested Action |",
                      TEMPLATE.read_text(encoding="utf-8"))

    def test_cabecalho_diz_a_rodada_e_o_alcance_da_nota(self):
        t = TEMPLATE.read_text(encoding="utf-8")
        for trecho in ("**Round**: Verification round: {n} files, {u} units — the Documentation grade "
                       "covers only these units", "**Round**: ran in full: {reason}"):
            self.assertIn(trecho, t)
        self.assertIn("`ran in full: {reason}`", RODADA.read_text(encoding="utf-8"))

    def test_arquivo_devolvido_ao_fluxo_de_hoje_fica_fora_da_conta_e_da_nota(self):
        texto = TEMPLATE.read_text(encoding="utf-8")
        for trecho in ("is not counted in `{n}` or `{u}`", "never a row of the Findings Table"):
            self.assertIn(trecho, texto)

    def test_achado_que_segue_aberto_vira_linha_da_tabela(self):
        self.assertIn("carried over from #{n}", TEMPLATE.read_text(encoding="utf-8"))
        self.assertIn("carried over", RODADA.read_text(encoding="utf-8"))

    def test_relatorio_tem_o_balde_fora_do_escopo(self):
        self.assertIn("**Outside scope (tracker)**", TEMPLATE.read_text(encoding="utf-8"))
        self.assertIn("*Outside scope (tracker)* bucket", RODADA.read_text(encoding="utf-8"))

    def test_cost_footprint_conta_os_verificadores(self):
        self.assertIn("{v} verifiers ({model})", TEMPLATE.read_text(encoding="utf-8"))
        self.assertIn("{v} verifiers", (REF / "runtime-routing.md").read_text(encoding="utf-8"))


class TestBucketANoneComProva(unittest.TestCase):
    """Um 'none' no Bucket A sustentado por justificativa em bloco ('public entry points, reached
    through <módulo>.*') deixou passar uma função que o próprio PR criou sem chamador, e o relatório
    saiu 'clean'. O 'none' precisa trazer um chamador arquivo:linha por símbolo novo, e o
    orquestrador confere com grep -w o que vier sem ele, antes de escrever o 'clean'."""

    def test_sweep_devolve_o_chamador_de_cada_simbolo_novo(self):
        t = (REF / "sweep-agent.md").read_text(encoding="utf-8")
        for trecho in ("ADDED_SYMBOLS_CHECKED:", "caller: <path>:<line>", "guardrail: <which one>",
                       "never a blanket reason"):
            self.assertIn(trecho, t)

    def test_clean_so_depois_de_conferir_o_none(self):
        t = TEMPLATE.read_text(encoding="utf-8")
        for trecho in ("`ADDED_SYMBOLS_CHECKED`", "grep -rnw",
                       "neither a caller `path:line` nor a named guardrail with its evidence",
                       "exempted by a named guardrail with its evidence stays as the sweep returned it"):
            self.assertIn(trecho, t)
        # O grep vale só para a justificativa em bloco: o símbolo isento por guardrail com evidência
        # (API pública, wiring dinâmico) é "Do NOT flag" e daria zero no grep estático.
        self.assertNotIn("a symbol it lists without a caller `path:line`, or the list missing", t)


class TestMutanteNoCodigoMovido(unittest.TestCase):
    """Uma correção que só moveu um ramo SQL para outro arquivo (o teto de tamanho) não acrescentou
    guarda, e por isso não ganhou mutante; um mutante no ramo movido passou na suíte de integração
    inteira. A regra do mutante cobre também o código que a correção move ou extrai."""

    def test_mutante_tambem_no_ramo_movido(self):
        t = (REF / "configuration.md").read_text(encoding="utf-8")
        for trecho in ("one mutant per guard the fix added, and per branch of code it moved or extracted",
                       "A move adds no guard, so nothing else asks"):
            self.assertIn(trecho, t)


class TestCommitsComPendente(unittest.TestCase):
    """Numa branch com commit e trabalho pendente, `{MERGE_BASE}...HEAD` tirava o pendente da
    revisão e do pré-scan sem avisar: o modo `worktree` só ligava com o diff commitado vazio."""

    def test_fase_a_confere_o_status_tambem_com_commits(self):
        fase_a = SKILL.read_text(encoding="utf-8").split("### Phase A:", 1)[1].split("\n### ", 1)[0]
        self.assertIn("Run `git status --porcelain` on every review", fase_a)
        self.assertIn("*Commits plus pending work*", fase_a)

    def test_comandos_da_regra_cobrem_commit_pendente_e_nao_rastreado(self):
        t = (REF / "configuration.md").read_text(encoding="utf-8")
        regra = t.split("**Commits plus pending work**", 1)[1].split("Measured", 1)[0]
        self.assertIn("names the pending files left out", regra)
        rastreados, novos = re.findall(r"`(git (?:diff \{MERGE_BASE\} --name-only|ls-files [^`]+))`", regra)
        with tempfile.TemporaryDirectory() as repo:
            def git(*args):
                return subprocess.check_output(["git", "-C", repo, *args], text=True)

            def commit(msg):
                git("add", ".")
                git("-c", "user.name=Fixture", "-c", "user.email=fixture", "-c", "commit.gpgsign=false",
                    "commit", "-qm", msg)

            git("init", "-q")
            for nome in ("commitado", "pendente"):
                (Path(repo) / nome).write_text("a\n")
            commit("base")
            base = git("rev-parse", "HEAD").strip()
            (Path(repo) / "commitado").write_text("b\n")
            commit("mudança")
            (Path(repo) / "pendente").write_text("b\n")
            (Path(repo) / "novo").write_text("b\n")
            vistos = [git(*shlex.split(c.replace("{MERGE_BASE}", base))[1:]).split()
                      for c in (rastreados, novos)]
        self.assertEqual(vistos, [["commitado", "pendente"], ["novo"]])

    def test_sonda_de_docstring_parte_do_merge_base(self):
        t = (REF / "report-template.md").read_text(encoding="utf-8")
        self.assertIn("`git diff -U0 {MERGE_BASE} -- <file>` when commits and pending work are reviewed "
                      "together", t)


class TestCodexInstalledCopy(unittest.TestCase):
    def test_phase_a_routes_source_checks_by_harness(self):
        text = SKILL.read_text(encoding="utf-8")
        phase_a = text.split("### Phase A:", 1)[1].split("\n### ", 1)[0]
        self.assertIn("source checks for this harness run in separate calls "
                      "(configuration.md, *Stale copy*)", phase_a)
        self.assertNotIn("`installPath`", phase_a)

    def test_symlink_target_differs_from_published_version(self):
        text = (REF / "configuration.md").read_text(encoding="utf-8")
        stale_copy = text.split("## Stale copy", 1)[1].split("\n## ", 1)[0]
        self.assertIn("**Codex.**", stale_copy)
        codex = stale_copy.split("**Codex.**", 1)[1].split("**Claude Code.**", 1)[0]
        resolve, show = codex.split("```bash\n", 1)[1].split("```", 1)[0].strip().splitlines()

        with tempfile.TemporaryDirectory() as directory:
            temp = Path(directory)
            repo = temp / "marketplace repo"
            install = temp / "installed skill"
            actual = temp / "old checkout"
            published_file = repo / "plugins/codereview/skills/codereview/SKILL.md"
            published_file.parent.mkdir(parents=True)
            actual.mkdir()
            install.symlink_to(actual, target_is_directory=True)
            prefix = "---\nmetadata:\n  version: "

            def git(*args):
                return subprocess.check_output(["git", "-C", str(repo), *args], text=True)

            published_file.write_text(prefix + "2.0.0\n---\n")
            git("init", "-q")
            git("config", "user.name", "Fixture")
            git("config", "user.email", "fixture")
            git("config", "commit.gpgsign", "false")
            git("add", ".")
            git("commit", "-qm", "Publicação da fixture")
            published = git("rev-parse", "HEAD").strip()
            published_file.write_text(prefix + "3.0.0\n---\n")
            git("add", ".")
            git("commit", "-qm", "Mudança local da fixture")
            (actual / "SKILL.md").write_text(prefix + "1.0.0\n---\n")

            resolved = subprocess.check_output(
                shlex.split(resolve.replace("{SKILL_DIR}", str(install))), text=True
            ).strip()
            release_text = subprocess.check_output(
                shlex.split(show.replace("<marketplace repo>", str(repo))
                                .replace("<published ref>", published)), text=True
            )
            self.assertEqual(Path(resolved), actual / "SKILL.md")
            self.assertEqual(Path(resolved).read_text(), prefix + "1.0.0\n---\n")
            self.assertEqual(release_text, prefix + "2.0.0\n---\n")

    def test_repair_preserves_shared_checkout(self):
        text = (REF / "configuration.md").read_text(encoding="utf-8")
        stale_copy = text.split("## Stale copy", 1)[1].split("\n## ", 1)[0]
        self.assertIn("point the installation at a versioned copy of that published tree", stale_copy)
        self.assertIn("leave the shared checkout untouched", stale_copy)


if __name__ == "__main__":
    unittest.main()
