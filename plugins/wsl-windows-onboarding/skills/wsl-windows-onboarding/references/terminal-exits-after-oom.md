# WSL terminal exits after an out-of-memory event

Use this when a systemd-enabled WSL 2 distro briefly accepts commands, then drops interactive shells. Windows Terminal may report exit code 1. That code alone does not identify the cause.

## Capture the failure while the distro still responds

Use a separate Windows PowerShell session so the evidence survives a guest exit. Replace `Ubuntu` with the affected distro. Record the time and what the user saw. A quick command can succeed during every restart cycle.

```powershell
wsl --list --verbose
wsl -d Ubuntu --cd / --exec /bin/echo reachable
wsl -d Ubuntu --exec ps -p 1 -o comm=,lstart=
wsl -d Ubuntu --exec systemctl show init.scope -p ActiveState -p SubState -p OOMPolicy -p Result -p TimeoutStopUSec -p DropInPaths
wsl -d Ubuntu -u root --exec journalctl -u init.scope --since "30 minutes ago" --no-pager -o short-iso
```

If only one tab or foreground program exits, compare it with a fresh interactive shell. If the distro is unreachable, or PID 1 is something other than systemd, follow the host, launch or shell failure you can observe. The scope change below applies specifically to the following journal sequence.

* An OOM event is reported for `init.scope` with effective `OOMPolicy=stop`.
* The scope enters `deactivating`. After its stop timeout, systemd logs that it is killing the WSL init process. The unit reports `Result=oom-kill`, and terminals disappear. Compare timestamps across incidents.
* For a cgroup v2 guest, `cat /sys/fs/cgroup/init.scope/memory.events` shows cumulative event counts. Compare samples to identify new kills. A nonzero `oom_kill` alongside ample available RAM can be a past event. Check `free -h` and the kernel journal for the original memory pressure. Measure free space on the Windows volume separately.

## Limit the reaction to this scope

Once the sequence is confirmed, inspect `systemctl cat init.scope` and the effective properties above. If the operator wants the surviving processes to keep running after an OOM kill, add a dedicated drop-in **inside the affected distro**. Preserve existing settings. Choose an unused filename, or review the existing file before editing it.

```sh
sudo install -d -m 0755 /etc/systemd/system/init.scope.d
sudoedit /etc/systemd/system/init.scope.d/70-wsl-oom-policy.conf
```

Enter these two lines and save:

```ini
[Scope]
OOMPolicy=continue
```

```sh
sudo systemctl daemon-reload
systemctl show init.scope -p DropInPaths -p OOMPolicy -p ActiveState -p SubState -p Result
```

This keeps systemd from stopping the entire scope when a member suffers an OOM kill. The kernel can still kill individual processes under memory pressure. A stop already in progress can finish even after the new policy is loaded. Open a fresh session once that cycle finishes. Keep other distros and running work intact. Scheduling a deliberate distro termination requires accounting for its open processes first.

## Verify the same terminal survives

Open an interactive shell as the regular user. Record the shell PID and the start times of PID 1 and the shell:

```sh
echo "$$"
ps -p "1,$$" -o pid,lstart,comm
```

Leave that tab open past two previously observed failure intervals. In the **same tab**, repeat the identity check, run a command and confirm that `init.scope` stays `active/running` with effective `OOMPolicy=continue`. Check persistence and host access if those are part of the user's workflow:

```sh
probe=$(mktemp "$HOME/.wsl-check.XXXXXXXX") &&
  printf '%s\n' ready > "$probe" &&
  sync "$probe" && cat "$probe" && rm -- "$probe"
ls -d /mnt/c/Windows
```

In the observed incident, the journal showed a 90-second stop timeout. The same user shell survived over four minutes after the change and successfully read and wrote a file. Use the interval from the current incident when repeating this test.

**Rollback.** If this procedure created the drop-in, remove only that file, run `sudo systemctl daemon-reload`, and check `DropInPaths` and `OOMPolicy` again. If an existing file was edited, restore its previous contents instead.

The scope policy and event counters are documented in the [systemd scope manual](https://www.freedesktop.org/software/systemd/man/255/systemd.scope.html) and [kernel cgroup v2 memory interface](https://docs.kernel.org/admin-guide/cgroup-v2.html#memory-interface-files).
