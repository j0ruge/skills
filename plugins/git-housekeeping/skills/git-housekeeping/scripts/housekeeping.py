"""Fatos de um repo git e as regras de limpeza do git-housekeeping.

O analyze.py monta o plano com estas funções, e o apply_plan.py as chama de novo, item a item, antes
de apagar: o plano diz o que pode sair, e a prova é refeita na hora. Fora o `git fetch` do
load_facts, que não apaga ref nenhuma, nada aqui escreve no repo.
"""
from __future__ import annotations

import filecmp
import fnmatch
import json
import os
import re
import shutil
import subprocess
from dataclasses import asdict, dataclass, field, replace
from datetime import datetime
from pathlib import Path

PLAN_VERSION = 1
# Destino de merge ou de deploy: nunca saem, mesmo mergeadas.
LONG_LIVED = ("main", "master", "develop", "staging", "production", "release/*")
# O gh pagina até aqui. PR mergeado além do limite só deixa de provar (a falha segura); PR aberto
# além dele esconderia uma proteção, e por isso o gh passa a contar como indisponível.
PR_LIMIT = 1000
PR_FIELDS = "number,headRefName,headRefOid,baseRefName,isCrossRepository,mergeCommit"
# Ignorado que se recria (cache, saída de build, dependência instalada): o relatório o separa do que
# não tem outra cópia. A pasta com pyvenv.cfg é um venv, qualquer que seja o nome (.venv-gui/).
REGENERAVEIS = {"__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache", ".tox", ".nox",
                ".hypothesis", "node_modules", "build", "dist", "htmlcov", ".coverage", ".next",
                ".turbo", ".parcel-cache"}
# bin/ e obj/ só são saída do build do .NET com o projeto na pasta-mãe. Sem ele, um bin/ ignorado
# pode ser script de quem usa, e fica sem outra cópia. Em 2026-11-15, de 8 a 12 deles por worktree
# enterravam no relatório o único log sem cópia.
PROJETO_DOTNET = (".csproj", ".fsproj", ".vbproj")
# .godot/ só é o cache de importação do Godot 4 com o projeto na pasta-mãe; o Godot a refaz ao abrir
# o projeto. Sem ele, fica sem outra cópia. Em 2026-11-17, 7 de 10 worktrees a listavam ao lado dos
# dois `.sdd/logs/` que só existiam ali.
PROJETO_GODOT = "project.godot"
# A pasta ignorada só é comparada com a do worktree principal até aqui; acima, nada se afirma.
TETO_ARQUIVOS = 2000
TETO_BYTES = 64 * 1024 * 1024
# O worktree de uma branch que fica e que não guarda nada só ali: sai só com o --only do usuário.
A_PEDIDO = "on-request"
KIND_PT = {"worktree": "worktree", "local-branch": "branch local",
           "remote-branch": "branch remota", "remote-tracking": "ref remote-tracking"}


class GitError(RuntimeError):
    """Comando git, ou o remoto, que falhou; as CLIs transformam isso em rc 2."""


def run_git(repo, *args: str) -> subprocess.CompletedProcess:
    """`git -C repo ...` sem optional locks: o `git status` não reescreve o index."""
    return subprocess.run(["git", "--no-optional-locks", "-C", str(repo), *args],
                          capture_output=True, text=True, encoding="utf-8",
                          errors="surrogateescape")


def git(repo, *args: str) -> str:
    """O stdout de run_git; rc ≠ 0 vira GitError com o stderr."""
    proc = run_git(repo, *args)
    if proc.returncode != 0:
        raise GitError(f"git {' '.join(args)}: {proc.stderr.strip()}")
    return proc.stdout


@dataclass
class PullRequest:
    """O que o gh diz de um PR: só os campos que provam merge ou protegem branch."""
    number: int
    head: str
    head_oid: str
    base: str
    cross_repo: bool
    merge_oid: str = ""   # o commit do merge na base; vazio no PR aberto


@dataclass
class LocalBranch:
    """Branch local, com o upstream já resolvido para o remoto e o nome da branch lá."""
    name: str
    sha: str
    upstream_remote: str
    upstream_name: str


@dataclass
class Worktree:
    """Um bloco do `git worktree list --porcelain`; `branch` vazio quando o HEAD está destacado."""
    path: str
    head: str
    branch: str
    main: bool = False
    locked: bool = False
    prunable: bool = False


@dataclass
class Item:
    """Uma linha do plano: o que é, a decisão (delete, keep, unproven), o porquê e a prova."""
    kind: str
    name: str
    sha: str
    decision: str
    reason: str
    evidence: str = ""
    scope: str = "local"
    branch: str = ""
    action: str = ""
    kb: int = 0
    ignored: list = field(default_factory=list)
    links: dict = field(default_factory=dict)
    regen: list = field(default_factory=list)
    copies: list = field(default_factory=list)
    # Pasta sem outra cópia → [arquivos, KiB]: o nome sozinho não diz o que ela guarda.
    lost_dirs: dict = field(default_factory=dict)
    author: str = ""


@dataclass
class Facts:
    """Tudo o que as regras leem, juntado uma vez por load_facts."""
    repo: str
    common_dir: str
    remote: str
    default: str
    default_sha: str
    first_parent: set
    remote_heads: dict
    tracking: dict
    local: list
    worktrees: list
    current_path: str
    protect_patterns: list
    workflow_branches: list
    merged_prs: list
    open_prs: list
    gh_available: bool
    gh_reason: str
    offline: bool
    cwd: str = ""
    busy: dict = field(default_factory=dict)
    procs: dict | None = None


_SLUG = re.compile(r"^(?:https://(?:[^@/]+@)?github\.com/|ssh://git@github\.com/|git@github\.com:)"
                   r"([^/]+)/([^/]+?)(?:\.git)?/?$")


def github_slug(url: str) -> str:
    """owner/repo de uma URL do github.com, ou "" para qualquer outro host."""
    m = _SLUG.match(url.strip())
    return f"{m.group(1)}/{m.group(2)}" if m else ""


_BRANCHES = re.compile(r"^(\s*)branches\s*:\s*(.*?)\s*(?:#.*)?$")


def _unquote(s: str) -> str:
    """Tira espaço e aspas de um item de lista YAML."""
    return s.strip().strip("'\"")


def parse_workflow_branches(text: str) -> list:
    """Os padrões de toda lista `branches:` de um workflow, sem parser YAML.

    Heurística de propósito: protege qualquer nome citado em `branches:` (push, pull_request, o que
    for). Proteger demais deixa a branch no lugar; proteger de menos pode derrubar um deploy.
    """
    out = []
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        m = _BRANCHES.match(lines[i])
        i += 1
        if not m:
            continue
        indent, rest = len(m.group(1)), m.group(2)
        if rest.startswith("["):
            out += [_unquote(x) for x in rest.strip("[]").split(",") if x.strip()]
            continue
        if rest:
            out.append(_unquote(rest))
            continue
        while i < len(lines):
            line = lines[i]
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                i += 1
                continue
            if not stripped.startswith("-") or len(line) - len(line.lstrip()) < indent:
                break
            out.append(_unquote(stripped[1:].split(" #")[0]))
            i += 1
    return [p for p in out if p and not p.startswith("!")]


def parse_worktrees(porcelain: str) -> list:
    """Os blocos do `git worktree list --porcelain`; o primeiro é o worktree principal."""
    out = []
    for block in porcelain.strip().split("\n\n"):
        if not block.strip():
            continue
        wt = Worktree(path="", head="", branch="")
        for line in block.splitlines():
            key, _, value = line.partition(" ")
            if key == "worktree":
                wt.path = value
            elif key == "HEAD":
                wt.head = value
            elif key == "branch":
                wt.branch = value.removeprefix("refs/heads/")
            elif key == "locked":
                wt.locked = True
            elif key == "prunable":
                wt.prunable = True
        out.append(wt)
    if out:
        out[0].main = True
    return out


def parse_push_porcelain(stdout: str) -> dict:
    """ref remota → (apagada?, resumo do git), a partir do `git push --porcelain`.

    Apagada: `-\\t:refs/heads/b\\t[deleted]`. Recusada: `!\\t(delete):refs/heads/b\\t[rejected] (stale info)`.
    """
    out = {}
    for line in stdout.splitlines():
        parts = line.split("\t")
        if len(parts) < 3 or ":" not in parts[1]:
            continue
        out[parts[1].split(":", 1)[1]] = (parts[0] == "-", parts[2].strip())
    return out


def same_path(a, b) -> bool:
    """Dois caminhos são o mesmo lugar (o git e o tempfile podem divergir por symlink)."""
    return os.path.realpath(str(a)) == os.path.realpath(str(b))


def _inside(path, folder) -> bool:
    """`path` está dentro de `folder` (ou é ele), comparando por realpath."""
    return Path(os.path.realpath(str(path))).is_relative_to(os.path.realpath(str(folder)))


# Marcadores de operação parada no gitdir do worktree: apagar o worktree perderia a operação.
_BUSY = (("rebase-merge", "rebase"), ("rebase-apply", "rebase"), ("BISECT_LOG", "bisect"),
         ("MERGE_HEAD", "merge"), ("CHERRY_PICK_HEAD", "cherry-pick"), ("REVERT_HEAD", "revert"))


def _busy(path) -> tuple:
    """(operação, branch que ela vai atualizar) parada no worktree, ou ("", "")."""
    try:
        gitdir = Path(git(path, "rev-parse", "--absolute-git-dir").strip())
    except GitError:
        return "", ""
    for marker, op in _BUSY:
        if (gitdir / marker).exists():
            head = gitdir / marker / "head-name"
            branch = head.read_text(encoding="utf-8").strip() if head.is_file() else ""
            return op, branch.removeprefix("refs/heads/")
    return "", ""


def _windows_cwds():
    """Somente diretórios e nomes visíveis ao usuário. Não coleta argumentos."""
    try:
        import psutil
    except (ImportError, OSError):
        return None
    found = {}
    try:
        for proc in psutil.process_iter():
            if proc.pid == os.getpid():
                continue
            try:
                cwd = proc.cwd()
                if cwd and os.path.isabs(cwd):
                    found[proc.pid] = (os.path.realpath(cwd), proc.name())
            except (psutil.Error, OSError):
                continue
    except (psutil.Error, OSError):
        return None
    return found or None


def proc_cwds(proc="/proc") -> dict | None:
    """{pid: (cwd real, comando)} de cada processo visível, sem o próprio; None sem /proc (macOS).

    A sessão aberta num worktree tem o cwd lá dentro; a que só entrou pelo shell, não (o processo
    dela fica onde foi aberto), e o processo do lado Windows do WSL não aparece.
    """
    if os.name == "nt" and proc == "/proc":
        return _windows_cwds()
    root = Path(proc)
    if not (root / "self").is_dir():
        return None
    out = {}
    for entry in os.listdir(root):
        if not entry.isdigit() or int(entry) == os.getpid():
            continue
        try:
            cwd = os.path.realpath(os.readlink(root / entry / "cwd"))
            cmd = (root / entry / "cmdline").read_bytes().replace(b"\0", b" ")
        except OSError:
            continue
        out[int(entry)] = (cwd, cmd.decode("utf-8", "replace").strip())
    return out


def worktrees(repo) -> list:
    """Os worktrees do repo, o principal primeiro."""
    return parse_worktrees(git(repo, "worktree", "list", "--porcelain"))


def is_ancestor(repo, a: str, b: str) -> bool:
    """`a` está contido em `b`."""
    return run_git(repo, "merge-base", "--is-ancestor", a, b).returncode == 0


def has_commit(repo, sha: str) -> bool:
    """O commit existe neste clone (uma ponta remota pode não ter vindo no fetch)."""
    return run_git(repo, "cat-file", "-e", f"{sha}^{{commit}}").returncode == 0


def dir_kb(path) -> int:
    """KiB que apagar a pasta libera, sem seguir symlink: só o arquivo com todos os nomes dentro dela.

    O hardlink para fora (o node_modules ligado ao cache do gerenciador de pacotes) perde um nome, e o
    espaço fica. shortcut: o arquivo ligado só entre dois worktrees que saem juntos não conta em
    nenhum; somar os inodes do plano inteiro se o número sair baixo demais.
    """
    return sum(size for names, links, size in _inodes(path) if names >= links) // 1024


def conta_pasta(path) -> tuple:
    """(arquivos, KiB) do que a pasta guarda, sem seguir symlink; o hardlink para fora também conta."""
    inodes = _inodes(path)
    return sum(names for names, _, _ in inodes), sum(size for _, _, size in inodes) // 1024


def _inodes(path) -> list:
    """[nomes vistos na pasta, links do inode, bytes em disco] de cada arquivo, uma vez por inode."""
    out = {}
    for root, _dirs, files in os.walk(path):
        for name in files:
            full = os.path.join(root, name)
            try:
                st = os.lstat(full)
            except OSError:
                continue
            blocks = getattr(st, "st_blocks", None)
            size = blocks * 512 if blocks is not None else st.st_size
            # Sem hardlink, a chave é o caminho: há sistema de arquivos que não dá um st_ino único.
            key = (st.st_dev, st.st_ino) if st.st_nlink > 1 else full
            out.setdefault(key, [0, st.st_nlink, size])[0] += 1
    return list(out.values())


def regeneravel(path) -> bool:
    """O ignorado se recria: cache ou saída conhecida pelo nome, um venv (tem pyvenv.cfg), o bin/ e
    o obj/ de um projeto .NET ou a .godot/ de um projeto Godot (o projeto está na pasta-mãe)."""
    path = os.path.normpath(path)
    name = os.path.basename(path)
    return (name in REGENERAVEIS or name.endswith(".egg-info")
            or os.path.isfile(os.path.join(path, "pyvenv.cfg"))
            or (name in ("bin", "obj") and _tem_projeto_dotnet(os.path.dirname(path)))
            or (name == ".godot"
                and os.path.isfile(os.path.join(os.path.dirname(path), PROJETO_GODOT))))


def _tem_projeto_dotnet(folder) -> bool:
    """A pasta tem um arquivo de projeto .NET (`PROJETO_DOTNET`)."""
    try:
        names = os.listdir(folder)
    except OSError:
        return False
    return any(n.endswith(PROJETO_DOTNET) and os.path.isfile(os.path.join(folder, n)) for n in names)


def copia_igual(src, dst) -> bool:
    """`dst` guarda tudo o que `src` tem, byte a byte; pasta só até o teto (acima: False).

    O symlink conta pelo destino que ele guarda, não pelo conteúdo para onde aponta."""
    if os.path.islink(src):
        return os.path.islink(dst) and os.readlink(src) == os.readlink(dst)
    if os.path.isfile(src):
        return os.path.isfile(dst) and not os.path.islink(dst) and filecmp.cmp(src, dst, shallow=False)
    if not os.path.isdir(src) or not os.path.isdir(dst):
        return False
    files, total = [], 0
    for root, _dirs, names in os.walk(src):
        for name in names:
            path = os.path.join(root, name)
            files.append(path)
            total += 0 if os.path.islink(path) else os.lstat(path).st_size
            if len(files) > TETO_ARQUIVOS or total > TETO_BYTES:
                return False
    return all(copia_igual(f, os.path.join(dst, os.path.relpath(f, src))) for f in files)


def git_kb(repo) -> int:
    """KiB dos objetos do repo (soltos e empacotados), pelo `git count-objects -v`."""
    values = dict(line.split(": ", 1) for line in git(repo, "count-objects", "-v").splitlines())
    return int(values.get("size", 0)) + int(values.get("size-pack", 0))


def _refs(repo, prefix: str) -> dict:
    """nome (sem o prefixo) → sha das refs sob `prefix`."""
    out = {}
    for line in git(repo, "for-each-ref", "--format=%(refname)%00%(objectname)", prefix).splitlines():
        ref, sha = line.split("\0")
        out[ref.removeprefix(prefix)] = sha
    return out


def _local_branches(repo) -> list:
    """As branches locais com o upstream (remoto e nome lá), lidos da configuração."""
    fmt = "%(refname)%00%(objectname)%00%(upstream:remotename)%00%(upstream:remoteref)"
    out = []
    for line in git(repo, "for-each-ref", f"--format={fmt}", "refs/heads/").splitlines():
        ref, sha, up_remote, up_ref = line.split("\0")
        out.append(LocalBranch(ref.removeprefix("refs/heads/"), sha, up_remote,
                               up_ref.removeprefix("refs/heads/")))
    return out


def _remote_default(repo, remote: str) -> str:
    """A branch default que o remoto anuncia no HEAD."""
    for line in git(repo, "ls-remote", "--symref", remote, "HEAD").splitlines():
        if line.startswith("ref: "):
            return line[5:].split("\t")[0].removeprefix("refs/heads/")
    raise GitError(f"o remoto {remote} não diz qual é a branch default (HEAD)")


def _ls_remote_heads(repo, remote: str) -> dict:
    """nome → sha das branches que existem agora no remoto (a fonte fresca)."""
    out = {}
    for line in git(repo, "ls-remote", "--heads", remote).splitlines():
        sha, ref = line.split("\t")
        out[ref.removeprefix("refs/heads/")] = sha
    return out


def _workflow_branches(repo, ref: str) -> list:
    """Os padrões de `branches:` dos workflows da default (lidos do commit, e não da árvore)."""
    proc = run_git(repo, "ls-tree", "--name-only", f"{ref}:.github/workflows")
    out = []
    for name in proc.stdout.split() if proc.returncode == 0 else []:
        if name.endswith((".yml", ".yaml")):
            out += parse_workflow_branches(git(repo, "show", f"{ref}:.github/workflows/{name}"))
    return out


def load_prs(repo, remote: str) -> tuple:
    """(mergeados, abertos, gh_available, motivo) do repo no GitHub, pelo gh."""
    if shutil.which("gh") is None:
        return [], [], False, "gh não instalado"
    # A URL crua: o `git remote get-url` aplicaria o insteadOf (medido no git 2.43).
    url = run_git(repo, "config", "--get", f"remote.{remote}.url").stdout.strip()
    slug = github_slug(url)
    if not slug:
        return [], [], False, "o remoto não está no github.com"
    lists = {}
    for state in ("merged", "open"):
        proc = subprocess.run(["gh", "pr", "list", "-R", slug, "--state", state,
                               "--limit", str(PR_LIMIT), "--json", PR_FIELDS],
                              capture_output=True, text=True, encoding="utf-8")
        if proc.returncode != 0:
            return [], [], False, f"gh falhou: {proc.stderr.strip()[:200]}"
        lists[state] = [PullRequest(p["number"], p["headRefName"], p["headRefOid"],
                                    p["baseRefName"], bool(p["isCrossRepository"]),
                                    (p["mergeCommit"] or {}).get("oid", ""))
                        for p in json.loads(proc.stdout or "[]")]
    if len(lists["open"]) >= PR_LIMIT:
        return [], [], False, f"{PR_LIMIT}+ PRs abertos: a proteção por PR aberto ficaria incompleta"
    return lists["merged"], lists["open"], True, ""


def load_facts(repo, remote: str = "origin", offline: bool = False) -> Facts:
    """Junta os fatos de um repo. Online: fetch (sem prune), ls-remote e gh. Offline: só o local."""
    top = git(repo, "rev-parse", "--show-toplevel").strip()
    common = git(repo, "rev-parse", "--path-format=absolute", "--git-common-dir").strip()
    if remote not in git(repo, "remote").split():
        raise GitError(f"o repo não tem o remoto {remote!r}")
    if not offline:
        # Sem estes flags, o fetch obedece fetch.prune / fetch.pruneTags da config do usuário e
        # apaga em silêncio a ref órfã (o único ponteiro) e as tags locais.
        fetch = run_git(repo, "fetch", "--no-prune", "--no-prune-tags", "--no-auto-maintenance",
                        "--quiet", remote)
        if fetch.returncode != 0:
            raise GitError(f"o remoto {remote} não respondeu ao fetch: {fetch.stderr.strip()}")
    tracking = _refs(repo, f"refs/remotes/{remote}/")
    tracking.pop("HEAD", None)
    if offline:
        head = run_git(repo, "symbolic-ref", "--quiet", f"refs/remotes/{remote}/HEAD").stdout.strip()
        default = head.removeprefix(f"refs/remotes/{remote}/")
        if not default:
            raise GitError(f"sem refs/remotes/{remote}/HEAD: rode git remote set-head {remote} --auto")
        remote_heads = dict(tracking)
        merged, opened, gh_ok, gh_reason = [], [], False, "varredura sem rede"
    else:
        default = _remote_default(repo, remote)
        remote_heads = _ls_remote_heads(repo, remote)
        merged, opened, gh_ok, gh_reason = load_prs(repo, remote)
    if default not in remote_heads:
        raise GitError(f"a branch default {default!r} não está no remoto {remote}")
    default_sha = remote_heads[default]
    patterns = run_git(repo, "config", "--get-all", "housekeeping.protect").stdout.split()
    wts = worktrees(repo)
    busy = {}
    for wt in wts:
        if not wt.prunable and os.path.isdir(wt.path):
            op, branch = _busy(wt.path)
            if op:
                busy[wt.path] = (op, branch)
    return Facts(
        repo=top, common_dir=common, remote=remote, default=default, default_sha=default_sha,
        first_parent=set(git(repo, "rev-list", "--first-parent", default_sha).split()),
        remote_heads=remote_heads, tracking=tracking, local=_local_branches(repo),
        worktrees=wts, current_path=top, protect_patterns=patterns,
        workflow_branches=_workflow_branches(repo, default_sha), merged_prs=merged,
        open_prs=opened, gh_available=gh_ok, gh_reason=gh_reason, offline=offline,
        cwd=os.path.realpath(os.getcwd()), busy=busy, procs=proc_cwds(),
    )


def _ahead(repo, base: str, tip: str) -> str:
    """Quantos commits a ponta tem além da ponta do PR."""
    if has_commit(repo, base) and is_ancestor(repo, base, tip):
        return f"{git(repo, 'rev-list', '--count', f'{base}..{tip}').strip()} commit(s) depois"
    return "a ponta não descende da do PR"


def _landed(facts: Facts, p: PullRequest) -> bool:
    """O merge do PR está na default: pela base, ou porque o commit do merge noutra branch chegou nela."""
    return p.base == facts.default or bool(
        p.merge_oid and is_ancestor(facts.repo, p.merge_oid, facts.default_sha))


def merge_proof(facts: Facts, remote_name: str, tip: str) -> tuple:
    """(decisão, motivo, evidência) da prova de que a ponta já está na default (spec § 2.2)."""
    d, repo = facts.default, facts.repo
    if not has_commit(repo, tip):
        return "unproven", "o commit da ponta não está neste clone", ""
    in_default = is_ancestor(repo, tip, facts.default_sha)
    if in_default and tip not in facts.first_parent:
        return "delete", f"mergeada na {d} por merge commit", "merge-commit"
    prs = [p for p in facts.merged_prs if p.head == remote_name and not p.cross_repo]
    landed = [p for p in prs if _landed(facts, p)]
    for p in landed:
        if p.head_oid == tip:
            via = "" if p.base == d else f", e o commit do merge ({p.merge_oid[:7]}) está na {d}"
            return "delete", f"PR #{p.number} mergeado na {p.base} com esta ponta{via}", f"pr#{p.number}"
    if in_default:
        # O merge ficou noutra branch, mas a ponta já está na default: apagar não perde commit.
        for p in prs:
            if p.head_oid == tip:
                return ("delete", f"PR #{p.number} mergeado na {p.base} com esta ponta, que já está na {d}",
                        f"pr#{p.number}")
        return "unproven", f"a ponta é um commit da {d}: branch nunca usada, ou fast-forward sem PR", ""
    if landed:
        p = landed[0]
        return ("unproven", f"PR #{p.number} mergeado, mas a ponta andou depois do merge: "
                f"{_ahead(repo, p.head_oid, tip)}", "")
    if prs:
        p = prs[0]
        why = (f"não na {d} (o commit do merge, {p.merge_oid[:7]}, não está nela)" if p.merge_oid
               else f"e não conferido na {d}: o gh não deu o commit do merge")
        return "unproven", f"PR #{p.number} mergeado na {p.base}, {why}", ""
    if not facts.gh_available:
        return "unproven", f"sem prova por PR ({facts.gh_reason}): um squash merge não pode ser provado", ""
    return "keep", "não mergeada", ""


def protection(facts: Facts, *names: str) -> str:
    """Por que a branch fica mesmo mergeada (spec § 2.3), ou "" quando nada a protege."""
    for name in dict.fromkeys(n for n in names if n):
        if name == facts.default:
            return f"branch default do {facts.remote}"
        for pat in LONG_LIVED:
            if fnmatch.fnmatchcase(name, pat):
                return f"branch de vida longa ({pat})"
        for pat in facts.protect_patterns:
            if fnmatch.fnmatchcase(name, pat):
                return f"protegida por housekeeping.protect ({pat})"
        for pat in facts.workflow_branches:
            if fnmatch.fnmatchcase(name, pat):
                return f"citada em branches: de um workflow ({pat})"
        for p in facts.open_prs:
            if p.head == name and not p.cross_repo:
                return f"head do PR aberto #{p.number}"
            if p.base == name:
                return f"base do PR aberto #{p.number}"
    return ""


def _same_patch_in_default(facts: Facts, sha: str) -> bool:
    """Cada commit de `sha` fora da default tem um igual nela por patch-id (`git cherry` só com `-`).

    É o que sobra de um rebase: o commit de antes fica no reflog, fora da default, e o patch dele está
    lá com outro sha. Um amend muda o patch, e então o `git cherry` dá `+`.
    """
    proc = run_git(facts.repo, "cherry", facts.default_sha, sha)
    lines = [line for line in proc.stdout.splitlines() if line.strip()]
    return proc.returncode == 0 and bool(lines) and all(line.startswith("- ") for line in lines)


def _reflog_proof(facts: Facts, name: str) -> tuple:
    """(commits feitos, evidência, motivo) do que o reflog diz da branch cuja ponta está na default.

    Os commits feitos contam só se tudo por onde a branch passou está na default, ou tem nela um igual
    por patch-id (o rebase antes do push). Sem prova, devolve 0 e o motivo: vazio quando o reflog não
    tem commit feito (a branch nunca usada, ou o reflog expirado), e o commit fora da default quando um
    amend, reset ou rebase o deixou para trás.
    """
    proc = run_git(facts.repo, "reflog", "show", "--format=%H %gs", f"refs/heads/{name}", "--")
    entries = [line.split(" ", 1) for line in proc.stdout.splitlines() if line.strip()]
    if proc.returncode != 0 or not entries:
        return 0, "", ""
    made = sum(1 for e in entries if len(e) == 2 and e[1].startswith("commit"))
    if not made:
        return 0, "", ""
    outside = [sha for sha in dict.fromkeys(e[0] for e in entries)
               if not is_ancestor(facts.repo, sha, facts.default_sha)]
    if not outside:
        return made, "reflog", ""
    unmatched = [sha for sha in outside if not _same_patch_in_default(facts, sha)]
    if not unmatched:
        return made, "reflog+patch-id", ""
    d = facts.default
    how = ("o reflog tem commit (amend)" if any(len(e) == 2 and e[1].startswith("commit (amend)")
                                                for e in entries)
           else "um reset ou rebase o deixou para trás")
    shas = ", ".join(sha[:7] for sha in unmatched[:3]) + (" …" if len(unmatched) > 3 else "")
    return 0, "", (f"a ponta é um commit da {d}, mas o reflog guarda {len(unmatched)} commit(s) fora da "
                   f"{d} sem igual por patch-id ({how}): {shas}")


def _classify_local_base(facts: Facts, b: LocalBranch) -> Item:
    """A decisão de uma branch local sem contar os worktrees ligados (eles entram em classify)."""
    on_remote = b.upstream_name if b.upstream_remote == facts.remote else ""
    tracks_default = on_remote == facts.default and b.name != facts.default
    if tracks_default:
        on_remote = ""  # `worktree add -b X <wt> origin/main` rastreia a default: não faz de X a default
    remote_name = on_remote or b.name

    def item(decision, reason, evidence=""):
        return Item("local-branch", b.name, b.sha, decision, reason, evidence)

    for wt in facts.worktrees:
        if wt.branch == b.name and (wt.main or same_path(wt.path, facts.current_path)):
            where = "principal" if wt.main else "atual"
            return item("keep", f"em uso no worktree {where} ({wt.path})")
    for path, (op, branch) in facts.busy.items():
        if branch == b.name:
            return item("keep", f"um {op} em andamento no worktree {path} usa esta branch")
    reason = protection(facts, b.name, remote_name)
    if reason:
        return item("keep", reason)
    decision, reason, evidence = merge_proof(facts, remote_name, b.sha)
    if decision == "unproven" and is_ancestor(facts.repo, b.sha, facts.default_sha):
        made, proof, why = _reflog_proof(facts, b.name)
        if made:
            decision, evidence = "delete", proof
            reason = (f"fast-forward na {facts.default}: os {made} commit(s) feitos nesta branch "
                      f"(reflog) estão nela")
            if proof == "reflog+patch-id":
                reason += ", e os que o reflog guarda fora dela têm igual nela por patch-id"
        elif why:
            reason = why
    if (decision != "delete" and (not b.upstream_remote or tracks_default)
            and not is_ancestor(facts.repo, b.sha, facts.default_sha)
            and _same_patch_in_default(facts, b.sha)):
        # O cherry-pick leva o conteúdo para a default com outro sha: a ancestralidade não o vê.
        decision, evidence = "delete", "patch-id"
        reason = (f"os commits fora da {facts.default} têm igual nela por patch-id "
                  f"(cherry-pick, ou outra branch os levou)")
    if decision == "keep" and not b.upstream_remote:
        reason = "não mergeada: trabalho só local"
    if decision != "delete" and on_remote and on_remote not in facts.remote_heads:
        reason += "; a branch sumiu do remoto"
        if decision == "keep":
            reason += ", e os commits só existem aqui"
    return item(decision, reason, evidence)


_DRIVE = re.compile(r"^[A-Za-z]:[/\\]")


def _caminho_windows(path: str) -> bool:
    """O caminho `J:/...` que o git do Windows gravou, lido por um git que não é o do Windows.

    No WSL, o git do Linux não resolve esse caminho e lista o worktree como `prunable`, com a pasta viva
    no drive. O prune tiraria o registro dela, e a branch dela sairia junto.
    """
    return os.name != "nt" and bool(_DRIVE.match(path))


def _classify_worktree(facts: Facts, wt: Worktree, base: dict) -> Item:
    """A decisão de um worktree ligado (spec § 2.6); o principal nunca chega aqui."""
    def item(decision, reason, action=""):
        return Item("worktree", wt.path, wt.head, decision, reason, branch=wt.branch, action=action)

    if same_path(wt.path, facts.current_path):
        return item("keep", "é o worktree onde a análise roda")
    if wt.prunable and os.name == "nt" and wt.path.startswith("/") and not wt.path.startswith("//"):
        return item("keep", "caminho Linux: confira a pasta na distribuição de origem")
    if wt.prunable and _caminho_windows(wt.path):
        return item("keep", "caminho do Windows: rode a limpeza pelo git do Windows")
    if wt.prunable:
        return item("delete", "a pasta do worktree não existe mais", "prune")
    if wt.locked:
        return item("keep", "travado (git worktree lock)")
    if facts.cwd and _inside(facts.cwd, wt.path):
        return item("keep", "é o worktree onde a sessão está (o diretório atual)")
    if os.name == "nt" and facts.procs is None:
        return item("keep", "processos não conferidos no Windows. Confira psutil e as permissões")
    inside = sorted(pid for pid, (cwd, _) in (facts.procs or {}).items() if _inside(cwd, wt.path))
    if inside:
        more = f" e mais {len(inside) - 1}" if len(inside) > 1 else ""
        return item("keep", f"um processo está com o diretório atual neste worktree "
                            f"(pid {inside[0]}: {facts.procs[inside[0]][1][:60]}{more})")
    op, rebasing = facts.busy.get(wt.path, ("", ""))
    if op:
        out = item("keep", f"{op} em andamento neste worktree")
        out.branch = rebasing or wt.branch
        return out
    try:
        # Flags explícitos: status.showUntrackedFiles=no esconderia o arquivo não rastreado.
        dirty = git(wt.path, "status", "--porcelain", "--untracked-files=normal",
                    "--ignore-submodules=none").strip()
    except GitError as e:
        return item("keep", f"não deu para ler o estado do worktree: {e}")
    if dirty:
        return item("keep", "tem alteração ou arquivo não rastreado")
    if wt.branch:
        b = base.get(wt.branch)
        if b is None or b.decision != "delete":
            return _a_pedido(facts, wt, item,
                             f"está na branch {wt.branch}, que fica" + (f": {b.reason}" if b else ""))
        out = item("delete", f"a branch {wt.branch} sai: {b.reason}", "remove")
    elif is_ancestor(facts.repo, wt.head, facts.default_sha):
        out = item("delete", f"HEAD destacado, já contido na {facts.default}", "remove")
    else:
        return item("keep", f"HEAD destacado fora da {facts.default}")
    return _ignorados(facts, wt, out)


def _publicado(facts: Facts, wt: Worktree) -> str:
    """A branch do remoto que já contém a ponta do worktree (`origin/x`), ou "" se há commit só aqui.

    Vale a do upstream, e sem upstream a de mesmo nome. A ponta atrás da remota também conta: o que
    falta nela está no remoto, e não no worktree.
    """
    local = next((b for b in facts.local if b.name == wt.branch), None)
    name = (local.upstream_name if local and local.upstream_remote == facts.remote and local.upstream_name
            else wt.branch)
    sha = facts.remote_heads.get(name, "")
    if sha and has_commit(facts.repo, sha) and is_ancestor(facts.repo, wt.head, sha):
        return f"{facts.remote}/{name}"
    return ""


def _a_pedido(facts: Facts, wt: Worktree, item, fica: str) -> Item:
    """O worktree limpo de uma branch que fica: sai só a pedido, se nada dele existe só ali.

    A pasta de um PR aberto é onde ele recebe os ajustes, e por isso não sai sem o usuário pedir. Mas
    pode sair: em 2026-11-18 uma assim, já publicada, só saiu à mão, sem a reconferência do apply.
    """
    onde = _publicado(facts, wt)
    if not onde:
        return item("keep", f"{fica}; a ponta tem commit que não está no {facts.remote}")
    out = _ignorados(facts, wt, item(A_PEDIDO, f"{fica}; a pasta não guarda nada só ali (árvore limpa, "
                                               f"ponta no {onde}): sai só com --only", "remove"))
    sem_copia = [x for x in out.ignored if x not in out.regen and x not in out.copies]
    if sem_copia:
        return item("keep", f"{fica}; ignorados sem outra cópia no worktree: {', '.join(sem_copia)}")
    return out


def _ignorados(facts: Facts, wt: Worktree, out: Item) -> Item:
    """Preenche o tamanho e os ignorados do worktree que pode sair, em três grupos."""
    out.kb = dir_kb(wt.path)
    listing = git(wt.path, "status", "--porcelain", "-z", "--ignored",
                  "--untracked-files=normal").split("\0")
    out.ignored = [entry[3:] for entry in listing if entry.startswith("!! ")]
    # O symlink ignorado (o .venv que aponta para o do checkout) sai sem levar o destino.
    out.links = {x: os.readlink(os.path.join(wt.path, x.rstrip("/"))) for x in out.ignored
                 if os.path.islink(os.path.join(wt.path, x.rstrip("/")))}
    # O que se recria e o que o worktree principal guarda igual: o resto é o que se perde de fato.
    main = next((w.path for w in facts.worktrees if w.main), "")
    for x in out.ignored:
        path = os.path.join(wt.path, x.rstrip("/"))
        if x in out.links or regeneravel(path):
            out.regen.append(x)
        elif main and copia_igual(path, os.path.join(main, x.rstrip("/"))):
            out.copies.append(x)
        elif os.path.isdir(path):
            out.lost_dirs[x] = list(conta_pasta(path))
    return out


def _classify_tracking(facts: Facts, name: str, sha: str) -> Item:
    """Ref remote-tracking cuja branch sumiu do remoto (spec § 2.5)."""
    saved = is_ancestor(facts.repo, sha, facts.default_sha) or bool(
        git(facts.repo, "for-each-ref", "--contains", sha, "--format=%(refname)", "refs/heads/").strip())
    if saved:
        return Item("remote-tracking", name, sha, "delete", "a branch não existe mais no remoto")
    return Item("remote-tracking", name, sha, "unproven",
                "o remoto apagou a branch, e esta ref é o único ponteiro local para esses commits")


def _classify_remote(facts: Facts, name: str, sha: str) -> Item:
    """A decisão de uma branch do remoto, com o autor do último commit para a 2ª confirmação."""
    author = git(facts.repo, "log", "-1", "--format=%an", sha).strip() if has_commit(facts.repo, sha) else ""
    reason = protection(facts, name)
    decision, evidence = "keep", ""
    if not reason:
        decision, reason, evidence = merge_proof(facts, name, sha)
    if decision == "delete" and not facts.gh_available and not facts.offline:
        # Sem gh não há como saber de PR aberto, e apagar a remota fecharia o PR.
        decision, evidence = "unproven", ""
        reason = (f"{reason}, mas o PR aberto não pode ser conferido ({facts.gh_reason}): "
                  "apagar a remota fecharia um PR que esteja aberto")
    return Item("remote-branch", name, sha, decision, reason, evidence, scope="remote", author=author)


def classify(facts: Facts) -> list:
    """O plano inteiro: worktrees ligados, branches locais, refs remote-tracking e branches remotas."""
    base = {b.name: _classify_local_base(facts, b) for b in facts.local}
    linked = [wt for wt in facts.worktrees if not wt.main]
    wt_items = [_classify_worktree(facts, wt, base) for wt in linked]
    items = list(wt_items)
    for b in facts.local:
        item = base[b.name]
        holder = next((i for i in wt_items if i.branch == b.name), None)
        if item.decision == "delete" and holder is not None and holder.decision != "delete":
            item = replace(item, decision="keep", reason=f"em uso no worktree {holder.name}, que fica",
                           evidence="")
        items.append(item)
    for name, sha in sorted(facts.tracking.items()):
        if name not in facts.remote_heads:
            items.append(_classify_tracking(facts, name, sha))
    for name, sha in sorted(facts.remote_heads.items()):
        items.append(_classify_remote(facts, name, sha))
    return items


def build_plan(facts: Facts) -> dict:
    """O plano JSON (spec § 3.2): os fatos de identidade do repo e todos os itens classificados."""
    items = classify(facts)
    return {
        "version": PLAN_VERSION, "repo": facts.repo, "git_common_dir": facts.common_dir,
        "remote": facts.remote, "default_branch": facts.default,
        "generated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "gh_available": facts.gh_available, "gh_reason": facts.gh_reason,
        "procs_checked": facts.procs is not None,
        "windows_visible": len(facts.procs or {}) if os.name == "nt" else None,
        "items": [asdict(i) for i in items],
        "disk": {"git_kb": git_kb(facts.repo),
                 "worktrees_kb": sum(i.kb for i in items if i.decision == "delete")},
    }
