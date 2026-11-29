import os
from pathlib import Path
import select
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest


ROOT = Path(__file__).resolve().parents[2]


class LauncherCancellationTest(unittest.TestCase):
    def setUp(self):
        self.probe = Path(self.enterContext(tempfile.TemporaryDirectory(dir="/dev/shm")))
        self.env = {
            **os.environ,
            "PATH": f"{self.probe}:{os.environ['PATH']}",
            "PROBE": str(self.probe),
            "TMPDIR": "/tmp",
            "GIT_DIR": "/git-privado-sentinela",
            "GIT_WORK_TREE": "/worktree-sentinela",
        }
        self.stub("python3", f"#!{sys.executable}\n" + """
import os, pathlib, signal, subprocess, time

probe = pathlib.Path(os.environ["PROBE"])
tmp = pathlib.Path(os.environ["TMPDIR"])
child = subprocess.Popen(["sleep", "60"])
def stop(signum, frame):
    try:
        child.wait(timeout=1)
        time.sleep(0.15)
        (probe / "stopped").write_text(str(tmp.is_dir()))
    finally:
        if child.poll() is None:
            child.kill()
            child.wait()
    raise SystemExit(0)

signal.signal(signal.SIGTERM, stop)
(probe / "suite.tmp").write_text(f"{os.getpid()}\\n{child.pid}\\n{tmp}\\n")
(probe / "suite.tmp").rename(probe / "suite")
time.sleep(60)
""")
        mktemp = shutil.which("mktemp")
        self.stub("mktemp", f"""#!/usr/bin/env bash
set -eu
path=$({mktemp} "$@")
printf '%s\\n' "$path" >> "$PROBE/paths"
printf '%s\\n' "$path" > "$PROBE/allocated.tmp"
mv "$PROBE/allocated.tmp" "$PROBE/allocated"
while [[ ! -e $PROBE/release ]]; do sleep 0.01; done
printf '%s\\n' "$path"
""")

    def stub(self, name, content):
        path = self.probe / name
        path.write_text(content)
        path.chmod(0o700)

    def start(self):
        proc = subprocess.Popen(
            ["bash", "scripts/test-retrofit-watch.sh"],
            cwd=ROOT, env=self.env, start_new_session=True,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        )
        self.addCleanup(self.cleanup, proc)
        return proc

    def cleanup(self, proc):
        # O lançador sem a correção e os mutantes podem deixar processos e temporários.
        suite = self.probe / "suite"
        paths = self.probe / "paths"
        try:
            if suite.exists():
                pid, child, _ = suite.read_text().splitlines()
                for running in (pid, child):
                    try:
                        os.kill(int(running), signal.SIGKILL)
                    except ProcessLookupError:
                        pass
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            proc.communicate(timeout=3)
        finally:
            if paths.exists():
                for item in paths.read_text().splitlines():
                    path = Path(item)
                    if path.parent == Path("/dev/shm") and path.name.startswith("retrofit-watch."):
                        shutil.rmtree(path, ignore_errors=True)

    def ready(self, name):
        path = self.probe / name
        deadline = time.monotonic() + 3
        while not path.exists() and time.monotonic() < deadline:
            time.sleep(0.01)
        self.assertTrue(path.exists(), f"A sonda não registrou {name}")
        return path.read_text().splitlines()

    def assert_active_cancel(self, sig, target_group=False):
        (self.probe / "release").touch()
        proc = self.start()
        pid, _, tmp = self.ready("suite")
        self.assertTrue(Path(tmp).is_dir())
        if target_group:
            os.killpg(proc.pid, sig)
        else:
            proc.send_signal(sig)
        self.assertEqual(proc.wait(timeout=3), 128 + sig)
        self.assertEqual((self.probe / "stopped").read_text(), "True")
        with self.assertRaises(ProcessLookupError):
            os.kill(int(pid), 0)
        self.assertFalse(Path(tmp).exists())

    def test_sigterm_pid_stops_active_suite(self):
        self.assert_active_cancel(signal.SIGTERM)

    def test_sigterm_kills_resistant_descendant_after_suite_exits(self):
        self.stub("python3", f"#!{sys.executable}\n" + """
import os, pathlib, signal, time

probe = pathlib.Path(os.environ["PROBE"])
leader = os.getpid()
if os.fork():
    time.sleep(60)
    raise SystemExit(0)

def resist(signum, frame):
    while os.getppid() == leader:
        time.sleep(0.01)
    (probe / "term-after-leader-exit").touch()

signal.signal(signal.SIGTERM, resist)
(probe / "suite.tmp").write_text(f"{leader}\\n{os.getpid()}\\n{os.environ['TMPDIR']}\\n")
(probe / "suite.tmp").rename(probe / "suite")
while True:
    signal.pause()
""")
        (self.probe / "release").touch()
        proc = self.start()
        leader, child, tmp = self.ready("suite")
        leader, child = int(leader), int(child)
        self.assertEqual(os.getpgid(leader), leader)
        self.assertEqual(os.getpgid(child), leader)
        self.assertNotEqual(os.getpgid(proc.pid), leader)
        child_fd = os.pidfd_open(child)
        self.addCleanup(os.close, child_fd)
        self.assertTrue(Path(tmp).is_dir())

        proc.terminate()
        self.assertEqual(proc.wait(timeout=3), 143)
        self.assertTrue((self.probe / "term-after-leader-exit").is_file())
        self.assertFalse(Path(tmp).exists())
        proc.communicate(timeout=0.3)
        self.assertEqual(select.select([child_fd], [], [], 0.3)[0], [child_fd])

    def test_sigterm_waits_for_resistant_descendant_before_returning(self):
        self.assert_sigterm_waits_for_resistant_descendant()

    def test_sigterm_waits_with_bsd_ps_personality(self):
        self.env["PS_PERSONALITY"] = "bsd"
        self.assert_sigterm_waits_for_resistant_descendant()

    def test_sigterm_waits_with_legacy_ps_override(self):
        self.env["I_WANT_A_BROKEN_PS"] = "1"
        self.assert_sigterm_waits_for_resistant_descendant()

    def test_sigterm_retries_after_failed_process_scan(self):
        self.env["PS_PERSONALITY"] = "linux"
        ps = shutil.which("ps")
        self.stub("ps", f"""#!/usr/bin/env bash
if [[ ! -e $PROBE/scan-failed ]]; then
    : > "$PROBE/scan-failed"
    exit 2
fi
"{ps}" "$@" || exit $?
: > "$PROBE/scan-retried"
""")
        self.assert_sigterm_waits_for_resistant_descendant(expect_retry=True)

    def test_sigterm_preserves_temp_when_process_scan_stays_unavailable(self):
        self.stub("ps", "#!/usr/bin/env bash\nexit 2\n")
        (self.probe / "release").touch()
        proc = self.start()
        _, _, tmp = self.ready("suite")

        proc.terminate()
        stdout, stderr = proc.communicate(timeout=4)

        self.assertEqual(proc.returncode, 143)
        self.assertEqual(stdout, "")
        self.assertEqual(stderr, f"Confirmação da saída do grupo indisponível. Temporário preservado em {tmp}.\n")
        self.assertTrue(Path(tmp).is_dir())

    def assert_sigterm_waits_for_resistant_descendant(self, *, expect_retry=False):
        self.stub("python3", f"#!{sys.executable}\n" + """
import ctypes, os, pathlib, signal, threading, time

probe = pathlib.Path(os.environ["PROBE"])
leader = os.getpid()
if os.fork():
    time.sleep(60)
    raise SystemExit(0)

# O pai fora do grupo mantém o zumbi observável até o fim da prova.
os.setpgid(0, 0)
keeper = os.getpid()
child = os.fork()
if child:
    os.close(1)
    os.close(2)
    deadline = time.monotonic() + 8
    while not (probe / "reap").exists() and time.monotonic() < deadline:
        time.sleep(0.01)
    try:
        os.kill(child, signal.SIGKILL)
    except ProcessLookupError:
        pass
    os.waitpid(child, 0)
    raise SystemExit(0)

os.setpgid(0, leader)
signal.signal(signal.SIGTERM, signal.SIG_IGN)

def resist():
    # O líder de threads pode aparentar ser zumbi enquanto outra thread ainda vive.
    while pathlib.Path("/proc/self/stat").read_text().rsplit(")", 1)[1].split()[0] != "Z":
        time.sleep(0.01)
    (probe / "keeper").write_text(str(keeper))
    (probe / "suite.tmp").write_text(f"{leader}\\n{os.getpid()}\\n{os.environ['TMPDIR']}\\n")
    (probe / "suite.tmp").rename(probe / "suite")
    time.sleep(60)

threading.Thread(target=resist).start()
ctypes.CDLL(None).pthread_exit(None)
""")
        self.stub("bash-env", """kill() {
    if [[ $1 == -KILL && ${3:-} == -* ]]; then
        : > "$PROBE/kill-accepted"
        return 0
    fi
    builtin kill "$@"
}
sleep() {
    [[ ! -e $PROBE/kill-accepted ]] || : > "$PROBE/poll-yield"
    command sleep "$@"
}
""")
        self.env["BASH_ENV"] = str(self.probe / "bash-env")
        (self.probe / "release").touch()
        proc = self.start()
        leader, child, tmp = self.ready("suite")
        keeper, = self.ready("keeper")
        with os.fdopen(os.pidfd_open(int(child)), "rb") as child_fd, \
             os.fdopen(os.pidfd_open(int(keeper)), "rb") as keeper_fd:
            try:
                proc.terminate()
                # O envio e a saída são eventos separados, sob controle da sonda.
                self.ready("kill-accepted")
                with self.assertRaises(subprocess.TimeoutExpired, msg="Retornou antes de o descendente sair"):
                    proc.wait(timeout=0.3)
                self.assertTrue(Path(tmp).is_dir())
                self.assertTrue((self.probe / "poll-yield").is_file(), "A espera não cedeu a CPU")
                if expect_retry:
                    self.ready("scan-retried")
                os.killpg(int(leader), signal.SIGKILL)
                self.assertEqual(proc.wait(timeout=3), 143)
                streams = [proc.stdout, proc.stderr]
                self.assertEqual(select.select([child_fd, *streams], [], [], 0)[0], [child_fd, *streams])
                for stream in streams:
                    os.set_blocking(stream.fileno(), False)
                    while os.read(stream.fileno(), 4096):
                        pass
                self.assertFalse(Path(tmp).exists())
            finally:
                (self.probe / "reap").touch()
                self.assertEqual(select.select([keeper_fd], [], [], 3)[0], [keeper_fd])

    def test_sighup_pid_stops_active_suite(self):
        self.assert_active_cancel(signal.SIGHUP)

    def test_sigint_group_stops_active_suite(self):
        self.assert_active_cancel(signal.SIGINT, target_group=True)

    def test_sigquit_pid_stops_active_suite(self):
        self.assert_active_cancel(signal.SIGQUIT)

    def assert_allocation_cancel(self, target_group):
        proc = self.start()
        tmp, = self.ready("allocated")
        self.assertTrue(Path(tmp).is_dir())
        if target_group:
            os.killpg(proc.pid, signal.SIGTERM)
        else:
            proc.terminate()
        time.sleep(0.15)
        (self.probe / "release").touch()
        self.assertEqual(proc.wait(timeout=3), 143)
        self.assertFalse((self.probe / "suite").exists())
        self.assertFalse(Path(tmp).exists())

    def test_sigterm_during_mktemp_removes_private_dir(self):
        self.assert_allocation_cancel(target_group=False)

    def test_sigterm_to_group_during_mktemp_removes_private_dir(self):
        self.assert_allocation_cancel(target_group=True)

    def test_sigterm_before_mktemp_preserves_inherited_directory(self):
        inherited = self.probe / "inherited"
        inherited.mkdir()
        canary = inherited / "canary"
        canary.write_text("preservado")
        self.env["tmp_dir"] = str(inherited)
        self.stub("bash-env", r"""trap '[[ $BASH_COMMAND != tmp_dir=\$\(* ]] || {
    : > "$PROBE/before-mktemp"
    kill -TERM "$$"
}' DEBUG
""")
        self.env["BASH_ENV"] = str(self.probe / "bash-env")
        (self.probe / "release").touch()
        proc = self.start()
        self.assertEqual(proc.wait(timeout=3), 143)
        self.assertTrue((self.probe / "before-mktemp").is_file())
        self.assertFalse((self.probe / "paths").exists())
        self.assertFalse((self.probe / "suite").exists())
        self.assertTrue(canary.is_file(), "O lançador apagou o diretório herdado")
        self.assertEqual(canary.read_text(), "preservado")

    def test_sigterm_just_before_suite_start_is_not_lost(self):
        self.stub("bash-env", """trap '[[ $BASH_COMMAND != "python3 -B -m unittest "* ]] || kill -TERM "$$"' DEBUG
""")
        self.env["BASH_ENV"] = str(self.probe / "bash-env")
        (self.probe / "release").touch()
        proc = self.start()
        self.assertEqual(proc.wait(timeout=3), 143)
        tmp, = self.ready("allocated")
        self.assertFalse(Path(tmp).exists())

    def assert_cancel_at_fork(self, setup=""):
        self.stub("bash-env", setup + r"""trap '[[ $BASH_COMMAND != wait\ * || $BASH_SUBSHELL != 0 || ${sent:-} ]] || { sent=1; kill -TERM "$$"; }' DEBUG
""")
        (self.probe / "release").touch()
        self.env["BASH_ENV"] = str(self.probe / "bash-env")
        proc = self.start()
        self.assertEqual(proc.wait(timeout=3), 143)
        tmp, = self.ready("allocated")
        self.assertFalse(Path(tmp).exists())

    def test_sigterm_immediately_after_fork_stops_suite(self):
        self.assert_cancel_at_fork()

    def test_sigterm_immediately_after_fork_without_group_stops_suite(self):
        self.assert_cancel_at_fork("""kill() {
    [[ ${3:-} != -* ]] || return 1
    builtin kill "$@"
}
""")

    def test_cancel_stops_suite_even_if_it_misses_sigterm(self):
        self.stub("python3", f"#!{sys.executable}\n" + """
import os, pathlib, signal, time

signal.signal(signal.SIGTERM, signal.SIG_IGN)
probe = pathlib.Path(os.environ["PROBE"])
(probe / "suite.tmp").write_text(f"{os.getpid()}\\n{os.getpid()}\\n{os.environ['TMPDIR']}\\n")
(probe / "suite.tmp").rename(probe / "suite")
time.sleep(60)
""")
        self.stub("bash-env", """wait() {
    builtin wait "$@"
    local status=$?
    if [[ ${FUNCNAME[1]:-} == cancel && -d $TMPDIR ]]; then
        : > "$PROBE/reaped"
    fi
    return "$status"
}
""")
        self.env["BASH_ENV"] = str(self.probe / "bash-env")
        (self.probe / "release").touch()
        proc = self.start()
        pid, _, tmp = self.ready("suite")
        proc.terminate()
        self.assertEqual(proc.wait(timeout=3), 143)
        self.assertTrue((self.probe / "reaped").is_file())
        with self.assertRaises(ProcessLookupError):
            os.kill(int(pid), 0)
        self.assertFalse(Path(tmp).exists())

    def test_suite_failure_keeps_streams_status_and_cleanup(self):
        self.stub("python3", """#!/usr/bin/env bash
[[ ! -v GIT_DIR && ! -v GIT_WORK_TREE && $(stat -c %a "$TMPDIR") == 700 ]] || exit 81
[[ $* == "-B -m unittest discover -s plugins/retrofit-watch/skills/retrofit-watch/tests -p test_*.py -v" ]] || exit 82
printf 'saida\\n'
printf 'diagnostico\\n' >&2
exit 37
""")
        (self.probe / "release").touch()
        proc = self.start()
        self.assertEqual(proc.communicate(timeout=3), ("saida\n", "diagnostico\n"))
        self.assertEqual(proc.returncode, 37)
        tmp, = self.ready("allocated")
        self.assertEqual(self.ready("paths"), [tmp])
        self.assertFalse(Path(tmp).exists())

    def test_mktemp_failure_keeps_diagnostic(self):
        self.stub("mktemp", "#!/usr/bin/env bash\nexit 71\n")
        proc = self.start()
        out, err = proc.communicate(timeout=3)
        self.assertEqual(proc.returncode, 1)
        self.assertEqual(out, "")
        self.assertIn("Não foi possível criar o temporário privado", err)
