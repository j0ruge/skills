"""Provas locais reais do CLI; não executam modelo nem operações dos workflows."""

import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import queue
import subprocess
import tarfile
import tempfile
import threading
import time
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
CLI = shutil.which('codex')
BWRAP = shutil.which('bwrap')
PERSONAL_HOME = Path.home()


# As variáveis que um hook do git exporta e que passam por cima do cwd (as mesmas do
# `scripts/anonymity-gate.py`): com elas, o git responderia por outro repositório.
GIT_FORA = frozenset({'GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE', 'GIT_OBJECT_DIRECTORY',
                      'GIT_ALTERNATE_OBJECT_DIRECTORIES', 'GIT_COMMON_DIR'})


def _git_env():
    """O ambiente sem as variáveis que escolhem o repositório: o git acha o repositório pelo cwd."""
    return {k: v for k, v in os.environ.items() if k not in GIT_FORA}


def _checkout_git(root):
    """A pasta é a raiz de um checkout git? A prova arquiva o HEAD e lê a revisão dele: na árvore
    exportada sem `.git`, como a que a porta do retrofit-watch monta para rodar a suíte, não há o que
    provar, e o `git rev-parse HEAD` saía 128 (3 erros que seguravam toda publicação autônoma). Sem o
    git no PATH, também não há: a resposta é False, e a importação do módulo não quebra."""
    try:
        result = subprocess.run(['git', 'rev-parse', '--show-toplevel'], cwd=root, capture_output=True,
                                text=True, env=_git_env())
    except OSError:
        return False
    return result.returncode == 0 and Path(result.stdout.strip()).resolve() == Path(root).resolve()


@unittest.skipUnless(_checkout_git(ROOT), 'Prova real arquiva o HEAD: requer a raiz de um checkout git da loja')
@unittest.skipUnless(CLI and BWRAP, 'Prova real requer Codex CLI e Bubblewrap no Linux')
@unittest.skipIf(os.environ.get('SKILLS_SKIP_NATIVE_DISTRIBUTION') == '1',
                 'Rode no host: o sandbox do SDD não permite um segundo namespace Bubblewrap')
class DistributionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.profile = self.base / 'profile'
        self.fixture = self.base / 'fixture'
        self.profile.mkdir(); self.fixture.mkdir()
        self.evidence = dict(client=subprocess.check_output([CLI, '--version'], text=True).strip(),
                             revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
                             commands=[])

    def tearDown(self):
        # Saída estruturada preservada pelo comando de unittest no relatório do executor.
        print('DISTRIBUTION_EVIDENCE ' + json.dumps(self.evidence, ensure_ascii=False))

    def sandbox(self, *args):
        binary_dir = Path(CLI).resolve().parent
        return [BWRAP, '--ro-bind', '/', '/', '--tmpfs', '/tmp',
                '--ro-bind', str(binary_dir), '/tmp/codex-bin',
                '--bind', str(self.fixture), '/tmp/work',
                '--bind', str(self.profile), str(PERSONAL_HOME),
                '--dev', '/dev', '--proc', '/proc', '--clearenv',
                '--setenv', 'HOME', str(PERSONAL_HOME), '--setenv', 'PATH', '/usr/bin:/bin',
                '--chdir', '/tmp/work', '/tmp/codex-bin/codex', *args]

    def cli(self, *args):
        result = subprocess.run(self.sandbox(*args), capture_output=True, text=True, timeout=60)
        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads(result.stdout)
        self.evidence['commands'].append(dict(args=args, result=data))
        return data

    def git(self, cwd, *args):
        result = subprocess.run(['git', *args], cwd=cwd, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout.strip()

    def candidate(self, target):
        archive = subprocess.check_output(['git', 'archive', 'HEAD'], cwd=ROOT)
        target.mkdir(parents=True, exist_ok=True)
        with tarfile.open(fileobj=io.BytesIO(archive)) as bundle:
            bundle.extractall(target, filter='data')

    def installed(self, data):
        return self.profile / Path(data['installedPath']).relative_to(PERSONAL_HOME)

    def assert_payload(self, source, installed):
        hashes = {}
        for path in sorted(source.rglob('*')):
            if path.is_file():
                relative = path.relative_to(source)
                copied = installed / relative
                self.assertTrue(copied.is_file(), str(relative))
                self.assertEqual(copied.read_bytes(), path.read_bytes(), str(relative))
                hashes[str(relative)] = dict(sha256=hashlib.sha256(copied.read_bytes()).hexdigest())
        return hashes

    def discovered_skills(self):
        process = subprocess.Popen(self.sandbox('app-server', '--stdio'), stdin=subprocess.PIPE,
                                   stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        lines = queue.Queue()

        def read_responses():
            try:
                with process.stdout:
                    for line in process.stdout:
                        lines.put(line)
            finally:
                lines.put(None)

        reader = threading.Thread(target=read_responses, daemon=True)
        reader.start()
        try:
            for message in [dict(id=1, method='initialize',
                                 params=dict(clientInfo=dict(name='distribution-test', version='1'))),
                            dict(method='initialized'),
                            dict(id=2, method='skills/list', params=dict(cwds=['/tmp/work'], forceReload=True))]:
                process.stdin.write((json.dumps(message)+'\n').encode('utf-8'))
                process.stdin.flush()
            deadline = time.monotonic() + 10
            while (remaining := deadline - time.monotonic()) > 0:
                try:
                    line = lines.get(timeout=remaining)
                except queue.Empty:
                    break
                if line is None:
                    break
                message = json.loads(line)
                if message.get('id') == 2:
                    rows = message['result']['data']
                    self.assertFalse(any(row['errors'] for row in rows), rows)
                    return sorted(s['name'] for row in rows for s in row['skills'] if s.get('pluginId'))
            self.fail('skills/list não respondeu')
        finally:
            if process.poll() is None:
                process.terminate()
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
            process.stdin.close()
            reader.join(timeout=2)

    def test_candidate_exact_catalog_individual_install_and_payloads(self):
        self.candidate(self.fixture)
        expected = json.loads((self.fixture / '.agents/plugins/marketplace.json').read_text())
        names = [p['name'] for p in expected['plugins']]
        self.cli('plugin', 'marketplace', 'add', '/tmp/work', '--json')
        listed = self.cli('plugin', 'list', '--marketplace', 'chewiesoft-marketplace', '--available', '--json')
        self.assertEqual(sorted(p['name'] for p in listed['available']), names)
        self.assertEqual(listed['installed'], [])
        added = self.cli('plugin', 'add', 'skill-quality-audit@chewiesoft-marketplace', '--json')
        listed = self.cli('plugin', 'list', '--marketplace', 'chewiesoft-marketplace', '--json')
        self.assertEqual([p['name'] for p in listed['installed']], ['skill-quality-audit'])
        copied = self.installed(added)
        self.assertEqual(sorted(p.parent.name for p in (copied / 'skills').glob('*/SKILL.md')),
                         ['skill-claim-check', 'skill-quality-audit', 'skill-refactoring', 'skill-self-containment'])
        discovered = self.discovered_skills()
        self.assertEqual(discovered, ['skill-quality-audit:skill-claim-check',
                                     'skill-quality-audit:skill-quality-audit',
                                     'skill-quality-audit:skill-refactoring',
                                     'skill-quality-audit:skill-self-containment'])
        self.evidence['individual_skills'] = discovered
        audit_command = self.sandbox()[:-1] + [
            '/usr/bin/python3', added['installedPath'] +
            '/skills/skill-quality-audit/scripts/audit_skill_quality.py',
            '--family', '--external', 'off', '--no-changelog-required',
            '--desc-budget', '0', '--format', 'json']
        audit = subprocess.run(audit_command, capture_output=True, text=True, timeout=45)
        self.assertEqual(audit.returncode, 0, audit.stderr)
        family = json.loads(audit.stdout)
        self.assertFalse(family['skipped_family'], family['skipped_family'])
        self.assertEqual(sorted(s['name'] for s in family['skills']),
                         ['skill-claim-check', 'skill-quality-audit', 'skill-refactoring', 'skill-self-containment'])
        self.evidence['family_audit'] = family['summary']
        payloads = {}
        for name in names:
            added = self.cli('plugin', 'add', name + '@chewiesoft-marketplace', '--json')
            payloads[name] = dict(version=added['version'],
                                 hashes=self.assert_payload(self.fixture / 'plugins' / name, self.installed(added)))
        self.evidence['payloads'] = payloads

    def test_missing_resource_is_detected_in_fresh_installed_package(self):
        self.candidate(self.fixture)
        (self.fixture / 'plugins/criar-prd/codex-skills/criar-prd/assets/prd-template.md').unlink()
        self.cli('plugin', 'marketplace', 'add', '/tmp/work', '--json')
        added = self.cli('plugin', 'add', 'criar-prd@chewiesoft-marketplace', '--json')
        copied = self.installed(added)
        with self.assertRaises(AssertionError):
            self.assert_payload(ROOT / 'plugins/criar-prd', copied)
        self.assertFalse((copied / 'codex-skills/criar-prd/assets/prd-template.md').exists())
        self.evidence['sabotage'] = 'template ausente detectado na cópia instalada em perfil novo'

    def test_git_refresh_reinstall_and_removal(self):
        origin = self.fixture / 'origin'
        self.candidate(origin)
        self.git(origin, 'init', '-q', '-b', 'main')
        self.git(origin, 'config', 'user.name', 'Teste de distribuição')
        self.git(origin, 'config', 'user.email', 'test@example.test')
        self.git(origin, 'add', '.')
        self.git(origin, 'commit', '-qm', 'Primeiro candidato')
        first_revision = self.git(origin, 'rev-parse', 'HEAD')
        # O CLI trata esta origem como Git; apenas o transporte é redirecionado localmente.
        (self.profile / '.gitconfig').write_text(
            '[url "file:///tmp/work/origin"]\n'
            '    insteadOf = https://example.invalid/codex-marketplace.git\n')
        registered = self.cli('plugin', 'marketplace', 'add',
                              'https://example.invalid/codex-marketplace.git', '--ref', 'main', '--json')
        added = self.cli('plugin', 'add', 'cors@chewiesoft-marketplace', '--json')
        old_cache = self.installed(added)
        old_skill = (old_cache / 'skills/cors/SKILL.md').read_bytes()
        old_version = added['version']
        for path in [origin / 'plugins/cors/.claude-plugin/plugin.json',
                     origin / '.claude-plugin/marketplace.json']:
            data = json.loads(path.read_text())
            if 'plugins' in data:
                next(p for p in data['plugins'] if p['name'] == 'cors')['version'] = '99.0.0'
            else:
                data['version'] = '99.0.0'
            path.write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n')
        skill = origin / 'plugins/cors/skills/cors/SKILL.md'
        skill.write_text(skill.read_text()+'\nMarcador da segunda revisão de teste.\n')
        self.git(origin, 'add', '.')
        self.git(origin, 'commit', '-qm', 'Segunda revisão para provar refresh')
        second_revision = self.git(origin, 'rev-parse', 'HEAD')
        refreshed = self.cli('plugin', 'marketplace', 'upgrade', 'chewiesoft-marketplace', '--json')
        self.assertFalse(refreshed.get('errors'), refreshed)
        after_refresh = self.cli('plugin', 'list', '--marketplace', 'chewiesoft-marketplace', '--json')
        self.assertEqual([p['version'] for p in after_refresh['installed']], ['99.0.0'])
        refreshed_cache = old_cache.parent / '99.0.0'
        self.assertIn(b'Marcador da segunda revis', (refreshed_cache / 'skills/cors/SKILL.md').read_bytes())
        self.assertFalse(old_cache.exists())
        self.evidence['git'] = dict(first=first_revision, second=second_revision,
                                    old_version=old_version, version_after_refresh='99.0.0',
                                    old_cache_removed=True,
                                    updated_skill_sha256=hashlib.sha256(
                                        (refreshed_cache / 'skills/cors/SKILL.md').read_bytes()).hexdigest())
        readded = self.cli('plugin', 'add', 'cors@chewiesoft-marketplace', '--json')
        self.evidence['git']['version_after_add'] = readded['version']
        self.cli('plugin', 'remove', 'cors@chewiesoft-marketplace', '--json')
        added = self.cli('plugin', 'add', 'cors@chewiesoft-marketplace', '--json')
        self.assertEqual(added['version'], '99.0.0')
        self.assertIn(b'Marcador da segunda revis', (self.installed(added) / 'skills/cors/SKILL.md').read_bytes())
        new_cache = self.installed(added)
        self.cli('plugin', 'remove', 'cors@chewiesoft-marketplace', '--json')
        listed = self.cli('plugin', 'list', '--marketplace', 'chewiesoft-marketplace', '--json')
        self.assertEqual(listed['installed'], [])
        self.assertFalse(new_cache.exists())
        self.cli('plugin', 'marketplace', 'remove', 'chewiesoft-marketplace', '--json')
        marketplaces = self.cli('plugin', 'marketplace', 'list', '--json')
        self.assertNotIn('chewiesoft-marketplace', [m['name'] for m in marketplaces['marketplaces']])


@unittest.skipUnless(shutil.which('git'), 'Os casos criam repositórios: requerem o git')
class CheckoutGitTests(unittest.TestCase):
    """A prova real arquiva o HEAD e lê a revisão: só roda na raiz de um checkout git da loja."""

    def test_pasta_sem_git_nao_e_checkout(self):
        """A árvore que a porta do retrofit-watch exporta não tem `.git`: a prova é pulada, e não quebra."""
        with tempfile.TemporaryDirectory() as d:
            self.assertFalse(_checkout_git(Path(d)))

    def test_raiz_de_um_repo_git_e_checkout(self):
        """Na raiz de um repositório (o clone ou um worktree), a prova roda."""
        with tempfile.TemporaryDirectory() as d:
            subprocess.run(['git', 'init', '-q', d], check=True, env=_git_env())
            self.assertTrue(_checkout_git(Path(d)))

    def test_subpasta_de_um_repo_nao_e_a_raiz(self):
        """Uma pasta exportada dentro de outro repositório não é a loja: o HEAD arquivado seria o do outro."""
        with tempfile.TemporaryDirectory() as d:
            subprocess.run(['git', 'init', '-q', d], check=True, env=_git_env())
            (Path(d) / 'arvore').mkdir()
            self.assertFalse(_checkout_git(Path(d) / 'arvore'))

    def test_git_dir_herdado_nao_desvia_a_raiz(self):
        """Um hook do git exporta `GIT_DIR`: herdado, ele faria o `rev-parse` responder pelo outro
        repositório, e a prova pularia num checkout válido."""
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            for d in (a, b):
                subprocess.run(['git', 'init', '-q', d], check=True, env=_git_env())
            with mock.patch.dict(os.environ, {'GIT_DIR': str(Path(b) / '.git'), 'GIT_WORK_TREE': b}):
                self.assertTrue(_checkout_git(Path(a)))

    def test_sem_git_no_path_nao_e_checkout(self):
        """Sem o binário do git, o critério diz que não há checkout: a importação do módulo não quebra, e a
        prova pula com o motivo dela."""
        with tempfile.TemporaryDirectory() as d, mock.patch.dict(os.environ, {'PATH': d}):
            self.assertFalse(_checkout_git(Path(d)))


if __name__ == '__main__':
    unittest.main()
