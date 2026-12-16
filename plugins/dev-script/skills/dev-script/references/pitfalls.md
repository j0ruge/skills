# Pitfalls — the recurring traps to encode in every script

These are the recurring traps in real stacks. The dev script must protect against them — either by setting things up correctly the first time, or by surfacing the failure mode loudly when conditions change.

## Sumário

- [P1 — Vite ≥ 5 blocks non-localhost hosts](#p1--vite--5-blocks-non-localhost-hosts)
- [P2 — Backend Node can't validate JWKS over HTTPS with a self-signed cert](#p2--backend-node-cant-validate-jwks-over-https-with-a-self-signed-cert)
- [P3 — Stale `AUTH_AUDIENCE` after IdP volume reset](#p3--stale-auth_audience-after-idp-volume-reset)
- [P4 — Zitadel persists `externalDomain` on init](#p4--zitadel-persists-externaldomain-on-init)
- [P5 — Bootstrap idempotency: `400 COMMAND-1m88i "No changes"`](#p5--bootstrap-idempotency-400-command-1m88i-no-changes)
- [P6 — `--tlsMode external` flag missing on Zitadel start](#p6----tlsmode-external-flag-missing-on-zitadel-start)
- [P7 — `crypto.subtle` unavailable outside secure contexts](#p7--cryptosubtle-unavailable-outside-secure-contexts)
- [P8 — Backend rate limiter too tight for dev](#p8--backend-rate-limiter-too-tight-for-dev)
- [P9 — Multiple stale dev servers holding ports](#p9--multiple-stale-dev-servers-holding-ports)
  - [P9a — `pkill -f <pattern>` can match the command line of the shell running it](#p9a--pkill--f-pattern-can-match-the-command-line-of-the-shell-running-it)
  - [P9b — a background wrapper reporting "finished" says nothing about a `nohup`'d child](#p9b--a-background-wrapper-reporting-finished-says-nothing-about-a-nohupd-child)
- [P10 — Background processes orphaned after Ctrl+C](#p10--background-processes-orphaned-after-ctrlc)
- [P11 — Bootstrap script writes to stdout but not the expected file](#p11--bootstrap-script-writes-to-stdout-but-not-the-expected-file)
- [P12 — Compose `network_mode: host` on macOS/Windows](#p12--compose-network_mode-host-on-macoswindows)
- [P13 — `.env` patcher uses `/` as sed delimiter and breaks on URLs](#p13--env-patcher-uses--as-sed-delimiter-and-breaks-on-urls)
- [P14 — `sed -i` portability between GNU and BSD](#p14--sed--i-portability-between-gnu-and-bsd)
- [P15 — Hot reload restart while bootstrap running](#p15--hot-reload-restart-while-bootstrap-running)
- [P16 — Long-lived dev sessions accumulate zombie watchers (silent)](#p16--long-lived-dev-sessions-accumulate-zombie-watchers-silent)
- [P17 — Foreign port owner + `strictPort` = silent "script hang"](#p17--foreign-port-owner--strictport--silent-script-hang)
- [P18 — CRLF line endings in `.env` silently corrupt values read with `grep | cut`](#p18--crlf-line-endings-in-env-silently-corrupt-values-read-with-grep--cut)
- [P19 — `node_modules` built on another platform: "Failed to load native binding"](#p19--node_modules-built-on-another-platform-failed-to-load-native-binding)
- [P20 — `yarn` name collision: the launcher invokes the wrong binary (Debian `cmdtest`)](#p20--yarn-name-collision-the-launcher-invokes-the-wrong-binary-debian-cmdtest)
- [P21 — Ctrl+C tested with the launcher in the background: the trap never runs](#p21--ctrlc-tested-with-the-launcher-in-the-background-the-trap-never-runs)

## P1 — Vite ≥ 5 blocks non-localhost hosts

**Symptom**: Site works on `http://localhost:5173` but `https://<lan-ip>.sslip.io:5443` returns

```text
Blocked request. This host ("...") is not allowed.
To allow this host, add "..." to `server.allowedHosts` in vite.config.js.
```

**Cause**: Vite 5 added a host-allowlist defense. The default is localhost-only.

**Fix in the dev script**: do **not** edit `vite.config.ts` (that's in source control). Generate a wrapper next to it:

```typescript
// .vite.config.lan.ts — gitignored
import base from "./vite.config";
import { mergeConfig } from "vite";
export default mergeConfig(base, {
  server: { allowedHosts: true, hmr: { /* see tls-https-recipe */ } },
});
```

Run with `--config .vite.config.lan.ts`. See `tls-https-recipe.md §"Step 3a"`.

## P2 — Backend Node can't validate JWKS over HTTPS with a self-signed cert

**Symptom**: 100% of authenticated `/api` requests return 401. JWT decoded by hand looks perfect (`iss`, `aud`, `exp` all good). Frontend silent-renew goes into a loop. Backend rate limit (e.g., 120/min) eventually returns 429.

**Cause**: `createRemoteJWKSet(new URL(jwksUrl))` (jose) does a regular Node `fetch`. Node uses the OS trust store, which doesn't know the mkcert root CA. TLS handshake fails before signature check; jose surfaces it as a generic `JWKSNoMatchingKey` / `JWSSignatureVerificationFailed` — **not** a TLS error.

**Fix in the dev script**:

```bash
NODE_EXTRA_CA_CERTS="$(mkcert -CAROOT)/rootCA.pem" npm run dev
```

Inject the env on the backend launch and the bootstrap script invocation. See `tls-https-recipe.md §"Step 4"`.

## P3 — Stale `AUTH_AUDIENCE` after IdP volume reset

**Symptom**: Same 401 storm as P2, but no TLS issue — JWKS fetches fine. JWT's `aud` is `370883…` and the backend expects `370503…`.

**Cause**: The IdP regenerated `projectId` on volume reset. Backend `.env` still has the previous one.

**Fix in the dev script**: re-derive on every boot from the bootstrap output JSON:

```bash
PROJECT_ID="$(jq -r .projectId infra/.../bootstrap.json)"
patch_env_kv packages/backend/.env AUTH_AUDIENCE "$PROJECT_ID"
```

Never hardcode the audience in the committed `.env`. See `idempotency-and-state.md §"Re-derive volatile IDs every boot"`.

## P4 — Zitadel persists `externalDomain` on init

**Symptom**: User moves laptop between networks; LAN IP changes. Re-running the dev script: certs and Caddyfile regenerate fine, but Zitadel-issued tokens have `iss = http://<old-ip>.sslip.io:8443`. Every JWT validation fails with `iss` mismatch.

**Cause**: `ZITADEL_EXTERNALDOMAIN`, `ZITADEL_EXTERNALPORT`, `ZITADEL_EXTERNALSECURE` are persisted in the Zitadel database on first init. Restarting the container with new env vars **does not** update them.

**Fix in the dev script**: state-file drift detection (see `idempotency-and-state.md §"State file"`). Refuse to start if the IdP volume exists and the persisted external URL doesn't match the current one. Require `--reset` to acknowledge the destructive step.

## P5 — Bootstrap idempotency: `400 COMMAND-1m88i "No changes"`

**Symptom**: First `./dev.sh` works. Second `./dev.sh` halts at the bootstrap step with

```text
Zitadel 400 PUT /management/v1/projects/{p}/apps/{a}/oidc_config:
{"code":9,"message":"No changes (COMMAND-1m88i)"}
```

**Cause**: Zitadel rejects PUTs whose body matches the current state. An idempotent bootstrap that always PUTs the OIDC config trips on this.

**Fix in the bootstrap script** (the dev script invokes it but doesn't fix it; the bootstrap itself needs the guard):

```typescript
try {
  await api(`/management/v1/projects/${pid}/apps/${aid}/oidc_config`, {
    method: 'PUT', body: JSON.stringify(payload),
  });
} catch (err) {
  if (err instanceof Error && err.message.includes('COMMAND-1m88i')) {
    // No changes — already in sync. Idempotent no-op.
  } else {
    throw err;
  }
}
```

Same idiom for login policy, password policy, SMTP — any "update" endpoint in Zitadel can return this code.

## P6 — `--tlsMode external` flag missing on Zitadel start

**Symptom**: Zitadel container restart-loops with TLS bind errors, even though `ZITADEL_TLS_ENABLED=false` and `ZITADEL_EXTERNALSECURE=true`.

**Cause**: The two env vars are necessary but not sufficient. The start command also needs `--tlsMode external`. Without it the binary still tries to bind a TLS listener.

**Fix in the dev script** (when generating the compose override):

```yaml
services:
  zitadel:
    command: >-
      start-from-init
      --masterkey ${ZITADEL_MASTERKEY}
      --tlsMode external
```

## P7 — `crypto.subtle` unavailable outside secure contexts

**Symptom**: SPA login button does nothing — no console error, no network request, no navigation. Clicking again: still nothing.

**Cause**: `oidc-client-ts` PKCE calls `crypto.subtle.digest()` to compute the code challenge. Browsers expose `crypto.subtle` only in secure contexts. `localhost`/`127.0.0.1` are exceptions; any other HTTP origin is not. Worse: `react-oidc-context` callers typically `void auth.signinRedirect(...)`, swallowing the rejection.

**Fix in the dev script**: serve everything over HTTPS even for LAN dev. See `tls-https-recipe.md`.

**Diagnostic the dev script can ship in its README**: tell the user to run `typeof crypto.subtle` in the SPA's DevTools console — `"undefined"` means insecure context. Pair it with `await auth.signinRedirect(...).catch(e => console.error(e))` to surface the silent rejection.

## P8 — Backend rate limiter too tight for dev

**Symptom**: Dashboard "flashes" / re-renders rapidly; eventually shows `HTTP 429` toasts everywhere.

**Cause**: Express + `express-rate-limit` defaults to 120 req/min. React StrictMode (mounts twice in dev) + React Query refetches + one of the JWT/audience pitfalls above + silent-renew loop = blow past 120/min in seconds.

**Fix in the dev script**: temporarily disable the rate limiter for dev:

```bash
patch_env_kv packages/backend/.env RATE_LIMIT_PER_MINUTE 0
```

Document this in the boot summary so it's not a surprise to anyone who reads the env.

## P9 — Multiple stale dev servers holding ports

**Symptom**: Backend startup fails with `Error: listen EADDRINUSE: address already in use :::3000`. Vite logs `Port 5173 is already in use`. The dev script's own `kill_port` "succeeded" but the port stayed held.

**Cause**: Two paths:

1. `ss -tlnp` doesn't show PIDs for processes you don't own (or without root). The script's port-clearing fell back to a method that returned no PIDs.
2. A stale `npm run dev` from a previous shell session still has the port. A `pkill -f vite` killed only one of several `tsx watch` orphans.

**Fix in the dev script**: chain three port-clear methods (`fuser` → `lsof` → `ss`) so something works on every distro. After clearing, **verify** the port is free before spawning the dev server. See `bash-patterns.md §"Port reclaim with a fallback chain"`.

### P9a — `pkill -f <pattern>` can match the command line of the shell running it

P9 warns that `pkill -f vite` kills *too few* processes. The mirror failure is that it can
kill **too many — starting with you.**

**Symptom**: a script or an agent-issued command that contains a `pkill -f "<something>"`
dies with **exit 144** (or 143, or no output at all), leaving the remaining commands in the
same invocation unexecuted. Nothing in the output explains it.

**Cause**: `pkill -f` matches against the **full command line of every process**, and the
shell that is executing your `pkill` has that pattern *in its own command line* — because
your script text is the argument to `sh -c` / `zsh -c`, or the pattern appears in a
heredoc, a wrapper, or an `eval`. `pkill` happily matches the shell, signals it, and the
script commits suicide mid-run. Exit 144 is `128 + 16` (SIGSTOP-family on some shells);
the exact code varies, which is why it reads as a mystery rather than as a signal.

This is far likelier under an automation harness than in an interactive terminal, since
harnesses wrap commands in `<shell> -c '<your entire script>'`.

**Fix**: never let the pattern be the only filter. Resolve to PIDs first and exclude your
own process and its parent:

```bash
# Instead of:  pkill -f "vite"
for p in $(pgrep -f "vite"); do
  [ "$p" = "$$" ] && continue          # not me
  [ "$p" = "$PPID" ] && continue       # not my parent shell
  kill "$p" 2>/dev/null
done
```

Two cheap habits that also help: match on the **executable** with `pkill -x vite` (no
`-f`, so the shell's command line can't match), and when you must use `-f`, verify with
`pgrep -af <pattern>` first — reading the list before signalling it shows you immediately
whether your own wrapper is in it.

**Corollary — counting matches lies too.** `pgrep -c -f <pattern>` from inside that same
shell counts the shell itself, so a "1 remaining" reading after a successful cleanup is
usually your own process. Filter the wrapper out (`pgrep -af <pattern> | grep -v ' -c '`)
before believing the count.

### P9b — a background wrapper reporting "finished" says nothing about a `nohup`'d child

**Symptom**: you launch a long-running capture in the background
(`nohup <cmd> | grep … >> file &`), the harness or shell reports the command **completed
with exit 0** seconds later, and you conclude the capture died.

**Cause**: what completed was the **wrapper** — the script that *started* the background
job and then ran its last foreground statement (an `echo`, a short `sleep`). The `nohup`'d
child was deliberately detached and is still running. Exit 0 describes the launcher, not
the launched.

**Fix**: don't infer either way — ask. And note that the naive check is itself subject to
P9a:

```bash
pgrep -af "<distinctive part of the child's command>" | grep -v "$$"
```

If the child *is* alive and its output file is empty, that is a separate claim needing its
own proof — see the "prove the sensor" reasoning: fire a deliberate positive and confirm it
lands before reading an empty capture as "nothing happened".

## P10 — Background processes orphaned after Ctrl+C

**Symptom**: User hits Ctrl+C; the script prints "Stopped." but `ps -ef | grep tsx` shows the backend still running. Re-running the script then fails on EADDRINUSE — or it doesn't, because the next run's `kill_port` reclaims the port and hides the orphan.

**Cause**: `kill $!` reaches the shell of `npm run dev`, not its children (`tsx`, `node`). The npm shell exits but tsx keeps running until it loses its parent and inherits init.

`setsid` alone does not fix it. In `( cd packages/backend; setsid npm run dev 2>&1 | sed -u "..." ) &`, `$!` is the **subshell**, which stays in the launcher's process group, while `setsid` gives the new session to `npm`, another PID. `kill -- "-$!"` fails (there is no group `$!`), the fallback `kill $!` hits only the subshell, and `npm` with its children lives on in its own session, out of reach of the terminal's Ctrl+C too. Measured on 16/12/2026 (bash 5.2.21) with `sleep` in place of `npm`: `$!` had the script's pgid, `kill -- -$!` failed, and the `sleep` was alive after the cleanup.

**Fix in the dev script**:

- The subshell must **become** the service: `exec setsid <cmd>` inside it. In a non-interactive bash the background subshell is not a group leader, so `setsid` runs the command in the same process instead of forking (`man setsid`): subshell, `setsid` and command share one PID, and `$!` = pgid = sid.
- Prefix the output through a process substitution, not a pipe, so nothing sits between `$!` and the service. The prefixer ignores SIGINT, so the service's last lines still print after Ctrl+C.
- Check that the pgid of `$!` is `$!`, and fail loud if it is not.
- Kill the **group**, not the leader: `kill -- "-$pid"`, then wait for the group to vanish (`kill -0 -- "-$pid"`) before a `kill -KILL`.

```bash
PIDS=(); NAMES=()
start_group() {   # start_group <name> <prefix> <dir> <cmd…>
  local name="$1" prefix="$2" dir="$3" pid pgid=''
  shift 3
  ( cd "$dir" && exec setsid "$@" ) > >(trap '' INT; sed -u "s/^/$prefix /") 2>&1 < /dev/null &
  pid=$!
  for _ in $(seq 1 20); do   # setsid() runs right after the fork: 20 × 0.05 s = up to 1 s
    pgid="$(ps -o pgid= -p "$pid" 2>/dev/null | tr -d ' ')" || true
    [[ "$pgid" == "$pid" ]] && break
    sleep 0.05
  done
  [[ "$pgid" == "$pid" ]] || { log_error "$name did not get a process group of its own (PID $pid)"; exit 1; }
  PIDS+=("$pid"); NAMES+=("$name")
}
start_group Backend "[BACKEND]" packages/backend npm run dev
```

The cleanup and the traps that go with it are in `bash-patterns.md` §"Trap-based cleanup".

**Detection**: `ps -o pid,pgid,sid,args -p "$pid"` for each tracked `$!`. The pgid must equal the pid; if it equals the launcher's own (`ps -o pgid= -p $$`), the group kill misses.

## P11 — Bootstrap script writes to stdout but not the expected file

**Symptom**: Dev script's `if [[ -f bootstrap.json ]]` check fails; the script proceeds without re-deriving IDs; subsequent JWT validation breaks.

**Cause**: Bootstrap script logs the JSON to stdout but doesn't write to disk. The dev script's check passed semantics ("script exited 0") but missed that the side effect didn't happen.

**Fix in the dev script**: verify the **expected output** is present, not just the exit code:

```bash
npx tsx packages/idp/scripts/bootstrap.ts   # the project's own script, not part of this skill
test -s infra/.../bootstrap.json || { log_error "Bootstrap did not produce bootstrap.json"; exit 1; }
```

## P12 — Compose `network_mode: host` on macOS/Windows

**Symptom**: Caddy proxies via `localhost:5173` work fine on Linux, fail on macOS/Windows because Docker Desktop's "host network" mode is limited (or disabled).

**Cause**: `network_mode: host` is a Linux primitive. Docker Desktop has a partial implementation behind a feature flag.

**Fix in the dev script**: detect the OS and emit a different compose snippet:

```bash
case "$(uname -s)" in
  Linux*)
    echo 'network_mode: host'
    ;;
  Darwin*|MINGW*|CYGWIN*)
    echo 'extra_hosts: ["host.docker.internal:host-gateway"]'
    echo 'ports: ["5443:5443", "3443:3443", "8443:8443"]'
    ;;
esac
```

…and make the Caddyfile reverse-proxy to `host.docker.internal:5173` instead of `localhost:5173` on non-Linux.

## P13 — `.env` patcher uses `/` as sed delimiter and breaks on URLs

**Symptom**: After running the dev script, the backend `.env` has corrupt values like `AUTH_ISSUER=https://...` mangled into something like `AUTH_ISSUER=httpsX//...`.

**Cause**: The classic `sed -i "s/^${KEY}=.*/${KEY}=${VALUE}/"` uses `/` as the delimiter, but the value contains `https://...` with slashes. sed gets confused.

**Fix**: use `|` (or any rare character) as the delimiter:

```bash
sed -i "s|^${KEY}=.*|${KEY}=${VALUE}|" "$FILE"
```

## P14 — `sed -i` portability between GNU and BSD

**Symptom**: Dev script works on Linux CI, fails on a contributor's macOS with `sed: -i: No such file or directory`.

**Cause**: BSD sed (macOS) requires an explicit empty argument: `sed -i '' "..."`. GNU sed (Linux) treats that empty string as a script.

**Fix**: choose a portable approach (use awk / use a temp file + mv) or branch on `uname -s`:

```bash
if [[ "$(uname -s)" == "Darwin" ]]; then
  sed -i '' "$EXPR" "$FILE"
else
  sed -i "$EXPR" "$FILE"
fi
```

Linux-only scripts can ignore this; cross-platform scripts must handle it.

## P15 — Hot reload restart while bootstrap running

**Symptom**: tsx watch (or similar) restarts the backend mid-bootstrap because a file changed; the bootstrap step crashes with "ECONNREFUSED" against the still-restarting backend.

**Cause**: Bootstrap calls `localhost:3000` while the backend is in the middle of its own startup sequence. Race condition.

**Fix in the dev script**: make the bootstrap a **one-shot script that runs before** any dev servers start, **not** an in-process step of the backend. The dev script orchestrates the order: containers up → bootstrap → dev servers up.

## P16 — Long-lived dev sessions accumulate zombie watchers (silent)

**Symptom**: Months into a project, `pgrep -af tsx` (or equivalent) returns 5–10 instances of the dev runner, all bound to the same port, with stale env from previous bootstraps in their heap. Next `--reset-zitadel` (or any source-of-truth change) produces a 401-storm because *one* of those zombies wins the race for an incoming request and validates JWT against ancient JWKS.

**Cause** (compound, all real):
- Closing a terminal without Ctrl+C on the dev launcher leaves the spawned `tsx watch`/`vite`/`dotnet watch` orphaned. `setsid` decouples them from the shell session, so the OS doesn't reap them.
- The launcher's `kill_known_dev_servers` regex is wrong (the gotcha in `bash-patterns.md`), so reclamation is a silent no-op.
- The runner process doesn't watch `.env`, so even when the launcher patches the env on the next boot, in-memory state stays old.

**Fix in 3 layers** (defense in depth — none alone is sufficient):

1. **Disk in sync**: launcher patches `.env` every boot from the source-of-truth file (covered in §"Skip work that's already done — carefully").
2. **Processes in sync**: `kill_known_dev_servers` with a regex that actually matches your stack's cmdline (see `bash-patterns.md` §"Fourth fallback" + the monorepo gotcha).
3. **Heap in sync**: app boot-time sanity check that compares runtime env to source-of-truth file and warns LOUD on divergence (see `idempotency-and-state.md` §"Boot-time sanity check inside the app").

All three layers are needed: any single one keeps failing because the other two leak state across runs, and each recurrence gets blamed on a different layer (mkcert cert? `.env`? bootstrap?).

**How to detect the trap**: if your project hits the same 401-storm symptom twice across separate sessions, stop debugging the symptom and run `pgrep -af '<your-runner-pattern>' | wc -l`. Anything > 1 is the smoking gun.

## P17 — Foreign port owner + `strictPort` = silent "script hang"

**Symptom**: User reports `./dev.sh` "hangs forever" on first run. Terminal shows the Vite line ending in `Port 8080 is in use by another process` followed by nothing. Ctrl+C does eventually quit. `ps -ef` shows the backend is happily running on its port — only the frontend never came up. The script is not actually stuck on any operation; it's stuck on `wait`.

**Cause** (3-step cascade):

1. The launcher's `kill_port`/`kill_stale_ports` runs against 8080. The port is held by **someone else's** legitimate process — a coworker's dev server, a Docker container the user wants to keep, a system service. `kill` either silently fails (different UID, missing capability) or the holder ignores `SIGTERM`. The port-clear function logs success or stays quiet and returns.
2. Vite spawns with `strictPort: true` (correct setting for prod-like dev, see `bash-patterns.md` §"Synergy with `strictPort: true`"), tries to bind 8080, fails fast, exits with an error. The Vite subshell terminates.
3. The launcher's `wait` is still tracking the backend PID, which is alive and well. From the parent's perspective nothing has changed — it just sits at `wait` indefinitely. Visually identical to a hang.

The cascade is invisible because each step looks like it "worked": kill returned (silently), Vite reported the error to its own stdout but the parent didn't propagate the failure, `wait` is doing exactly what it was asked.

**Fix in the dev script**: don't try to reclaim service ports owned by foreign processes — discover an alternative instead. See `bash-patterns.md` §"Port discovery — find-next-free with peer coordination". The rubric: reclaim is for orphans the script itself spawned (pgrep-matchable to your stack); discovery is for service ports where the owner is unknown. With pre-flight discovery, step 1 above is replaced by "port busy → use 8081 instead", peers are notified via subshell env vars (so the Vite proxy / backend CORS land on the right port), and step 2 never triggers.

Two more layers, both measured on a launcher on 16/12/2026 (bash 5.2.21):

- **Check the launcher's own ports before anything slow.** Containers, healthchecks, migrations and a backend build take seconds before the first bind reveals a busy port. Moving the port check to just before the first container took the stop on a busy frontend port from 9 s to 0.16 s, with nothing started.
- **End in a loop over the leader PIDs, not in `wait` or `wait -n`.** A bare `wait` waits for *every* child, so the launcher stays up with one service dead: the "hang" above, whatever killed the service. `wait -n` misses the service that died first, the case above: Vite fails on the busy port while the launcher still sleeps before its summary, bash reaps it, and `wait -n -p` answers `no such job` and waits for the backend (measured with the 0.7.0 template's own end). Ask `kill -0 <pid>` about each leader once a second, and `wait <pid>` for its code; the EXIT trap cleans up. Not `kill -0 -- "-$pgid"`: the group that just lost its leader still had processes on their way out, and the check said "alive" in 4 of 5 runs. Recipe: `bash-patterns.md` §"Final summary block".

**Detecting the trap without fixing it first**: run the launcher under `bash -x` and look for the gap between the last "service started" log line and the `wait` call. If there's no error in between but one of the services never appears in `ss -tlnp`, the cascade is in flight. Also: if your launcher prints a summary banner with port numbers, but `ss -tlnp` shows one of those ports bound by a PID that isn't a child of the launcher, the corresponding service silently lost the bind race.

## P18 — CRLF line endings in `.env` silently corrupt values read with `grep | cut`

**Symptom**: The Postgres healthcheck loops the full 30 attempts and aborts with "PostgreSQL did not become ready", even though `docker exec <container> pg_isready -U <user>` run by hand returns `accepting connections` and `docker ps` shows the container `Up`. Sometimes the smoking gun is `docker exec` itself: `Error: No such container: louvorflow_db` for a container that is demonstrably running.

**Cause**: The launcher reads config out of `.env` with `grep -E "^KEY=" .env | cut -d'=' -f2`. On Windows/WSL the `.env` was saved with **CRLF** line endings — extremely common: the file was created or edited by a Windows editor, or the repo was cloned with `core.autocrlf=true`. `cut` keeps everything up to the `\n`, so the value carries a trailing `\r`: `container_name` becomes `louvorflow_db\r`, `db_user` becomes `admin\r`. Then `docker exec "louvorflow_db\r" pg_isready` fails with `No such container` on **every** attempt. The `\r` is invisible in normal terminal output (it just returns the cursor to column 0), so the values *look* perfectly correct in every log line — that invisibility is the single most time-consuming part of the diagnosis.

**Detection**:

```bash
cat -A "$ENV_FILE" | head        # CRLF shows as ^M$ at each line end; LF shows as $
file "$ENV_FILE"                 # → "ASCII text, with CRLF line terminators"
printf '[%q]\n' "$container_name"  # → [$'louvorflow_db\r']  (the \r is now visible)
```

**Fix in the dev script**: strip `\r` on every value read out of a `.env` (or any file that might be CRLF). See `bash-patterns.md` §"Reading values out of `.env` (CRLF-safe)" for the `read_env` helper; the one-line form is `... | cut -d'=' -f2- | tr -d '\r'`.

**Why it stays hidden**: `docker compose --env-file .env` and most `dotenv` libraries tolerate CRLF, so the container starts fine and the app boots — only the **shell-side** `grep|cut` reads break. That asymmetry (compose works, the script's own healthcheck doesn't) is itself a tell. If you own the repo, also normalize defensively (`*.env text eol=lf` in `.gitattributes`, plus `sed -i 's/\r$//' .env`), but the script must **not** assume that was done — strip `\r` at read time regardless, because the next contributor on Windows will reintroduce it.

**Quotes are the same trap.** `KEY='value'` and `KEY="value"` are common in a `.env` written by hand, and `cut` keeps the quotes. The app reading the same file gets the bare value (Vite 7.3.6's `loadEnv` strips both kinds, measured on 16/12/2026), so again the app works and only the launcher's reads break: an issuer URL that starts with `'`, a `NODE_EXTRA_CA_CERTS` that Node ignores with `Ignoring extra certs from '…'`. The `read_env` helper strips one matching pair of single or double quotes.

## P19 — `node_modules` built on another platform: "Failed to load native binding"

**Symptom**: Postgres and the backend come up fine; the frontend dev server crashes immediately:

```text
failed to load config from /repo/packages/frontend/vite.config.ts
error when starting dev server:
Error: Failed to load native binding
    at Object.<anonymous> (/repo/node_modules/@swc/core/binding.js:333:11)
```

The same class of failure comes from any package with a compiled `.node` addon: esbuild (`Cannot start service: ... invalid ELF header`), `better-sqlite3`, `sharp`, `bcrypt`, `@rollup/rollup-*` — messages like `was compiled against a different Node.js version`, `wrong ELF class`, `cannot open shared object file`.

**Cause**: `node_modules` was populated on a **different OS/arch** than the one now running the script — almost always a repo carried across the **Windows↔WSL boundary** (installed under Windows `nvm`, now run under WSL Linux), or copied between machines, or installed once with `--ignore-optional`. Native packages ship their platform binary as an *optional* dependency (`@swc/core-linux-x64-gnu`, `@esbuild/linux-x64`, …); when the install ran on a different platform, only the *other* platform's optional package landed (or none did). `node_modules/@swc/` then contains `core/` but no `core-linux-*` sibling, and the loader's "find my native binding" walk comes up empty. The error names the binding, never the *platform mismatch*, which is what makes it slow to place.

**Detection**:

```bash
ls -1d node_modules/@swc/core-*    # present platform pkgs; empty/ENOENT = the bug
node -e "console.log(process.platform, process.arch)"   # what the binary SHOULD be (e.g. linux x64)
```

**Fix**: re-run the install **on the target platform** so the correct native binaries are fetched — `yarn install` / `npm ci` / `pnpm install` from inside WSL (not from Windows). When the tree is half-populated from another platform, `rm -rf node_modules` first is the reliable form.

**What the dev script can do**: this is an *install-time* defect, so don't auto-reinstall (silent, slow, surprising). But when a service dies at boot with a native-binding signature, the launcher should **name the likely cause** instead of letting the raw stack trace stand. A cheap pre-flight for known-native stacks (Vite/swc):

```bash
if [[ -d node_modules/@swc/core ]] && ! ls -d node_modules/@swc/core-* >/dev/null 2>&1; then
  log_warn "node_modules/@swc has no platform binary (core-* sibling missing) — node_modules looks built for another OS. Run 'yarn install' inside this environment (WSL), not on Windows."
fi
```

Pairs with the skill's boot-time sanity-check philosophy (§idempotency-and-state "sanity check"): surface environment drift loudly rather than letting it masquerade as a code bug.

## P20 — `yarn` name collision: the launcher invokes the wrong binary (Debian `cmdtest`)

**Symptom**, in two stages that look unrelated:

1. First run fails with `dev.sh: line NNN: yarn: command not found` at the first `yarn` step (Prisma generate, install, etc.) — even though `node`, `npm`, and `corepack` are all present.
2. The user "fixes" it with `apt install yarn`; the next run fails *differently*:

```text
==> Gerando Prisma Client...
Parsing scenario file prisma
ERROR: [Errno 21] Is a directory: 'prisma'
```

**Cause**: Modern Node (≥ 16.10) ships **yarn and pnpm via [Corepack](https://nodejs.org/api/corepack.html)**, which is *not enabled by default* — so there is no `yarn` on `PATH` out of the box even though Node is installed. The "command not found" pushes users to `apt install yarn`, and on Debian/Ubuntu the `yarn` apt package is **`cmdtest`** — Lars Wirzenius's unrelated scenario-test runner (`/usr/bin/yarn`, a Python script, `--version` → `0.32+git`). It parses its arguments as "scenario files", so `yarn prisma generate` becomes "parse the scenario file `prisma`" → `Is a directory`. `dpkg -S /usr/bin/yarn` → `cmdtest` confirms the impostor. (Same trap exists for other apt/name collisions; `yarn`↔`cmdtest` is the canonical one.)

**Detection**:

```bash
command -v yarn                 # /usr/bin/yarn = suspicious; nvm/…/bin/yarn = the real shim
yarn --version                  # real Yarn → 1.22.x or 3/4.x ; cmdtest → 0.32+git
dpkg -S "$(command -v yarn)" 2>/dev/null   # → cmdtest: /usr/bin/yarn  (the impostor)
file "$(command -v yarn)"       # cmdtest's is a "Python script"
```

**Fix (environment)**: `corepack enable`. It writes real `yarn`/`yarnpkg`/`pnpm` shims into the **Node bin dir** (`$(dirname "$(command -v node)")`), which on an nvm/fnm setup sits **earlier on `PATH`** than `/usr/bin` — so the genuine shim *shadows* the `cmdtest` impostor without `sudo` and without removing the apt package. Verify with `yarn --version` → a real semver. (If Node is system-installed and its bin dir is *after* `/usr/bin`, `apt remove cmdtest` and `npm i -g yarn`, or invoke `corepack yarn` explicitly.)

**Fix in the generated script** — don't hardcode a bare `yarn`/`pnpm` and trust `PATH`. Resolve the package manager once at the top and sanity-check it. See `bash-patterns.md` §"Resolve the package manager (Corepack-aware)". At minimum, before the first use:

```bash
if command -v yarn >/dev/null 2>&1 && ! yarn --version 2>/dev/null | grep -qE '^[0-9]+\.'; then
  log_error "The 'yarn' on PATH is not the JS package manager ($(command -v yarn)). Run 'corepack enable' (or remove the 'cmdtest' apt package)."
  exit 1
fi
```

**Why it's worth a guard**: both failure modes (`command not found` and `Parsing scenario file`) read as "my project/Prisma is broken", not "my PATH resolves the wrong `yarn`". Naming the real cause in the launcher saves the next contributor the same detour.

## P21 — Ctrl+C tested with the launcher in the background: the trap never runs

**Symptom**: To test the cleanup without a terminal (an agent, CI, a script), you start `./dev.sh &` and send `kill -INT $!`. Nothing happens: no "Stopping…", the services stay up. Or the test follows up with a TERM, the launcher dies of it, and the cleanup is reported as working without the INT path ever running.

**Cause**: in a non-interactive bash, a command started with `&` ignores SIGINT (`man bash`: "When job control is not in effect, asynchronous commands ignore SIGINT and SIGQUIT"), and "Signals ignored upon entry to the shell cannot be trapped or reset". The launcher's `trap … INT` is a no-op there: the test measures the harness, not the script. A real Ctrl+C is a SIGINT the terminal sends to its foreground process group, and a background job is not in it.

**Fix in the test**: run the launcher in a pseudo-terminal and write `^C` (byte `0x03`) to it, as the terminal does. The driver can itself run in the background; `pty.fork()` puts the launcher in the foreground group of the new pty.

```python
import os, pty, signal, sys

pid, master = pty.fork()
if pid == 0:  # the launcher: SIGINT, SIGQUIT and SIGPIPE back to default, a background parent may have them ignored
    for sig in (signal.SIGINT, signal.SIGQUIT, signal.SIGPIPE):
        signal.signal(sig, signal.SIG_DFL)
    os.execvp(sys.argv[1], sys.argv[1:])
signal.signal(signal.SIGUSR1, lambda *_: os.write(master, b"\x03"))  # kill -USR1 <driver> = Ctrl+C
while True:
    try:
        data = os.read(master, 65536)
    except InterruptedError:
        continue
    except OSError:
        break
    if not data:
        break
    sys.stdout.buffer.write(data)
    sys.stdout.flush()
rc = os.waitstatus_to_exitcode(os.waitpid(pid, 0)[1])
sys.exit(128 - rc if rc < 0 else rc)
```

Run it as `python3 driver.py ./dev.sh > out.log &`, wait for the banner in `out.log`, then `kill -USR1 <driver pid>`. Expect rc 130 and no survivor in `ps -eo pid,pgid,args`. Measured on 16/12/2026 (bash 5.2.21, Python 3): a launcher built from `assets/dev.sh.tmpl`'s cleanup answered the pty's `^C` with rc 130, one "Stopped." and no survivor, while the trap pair of the 0.6.3 template (`trap cleanup EXIT SIGINT SIGTERM`) ran its cleanup twice.
