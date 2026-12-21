# CD Verification & Rollback — Making a Deploy Prove Itself

A deploy pipeline is a chain of claims: "the image built", "the containers are healthy",
"the app serves traffic", "the backup runs". Each claim is only worth the sensor behind
it, and the failures collected here share one shape — **the sensor said yes while the
thing it stood for was false**, or the sensor never ran at all and its silence read as
success.

These bite on cutovers and first production deploys, where there is no previous good
state to fall back on and nobody has yet learned what "normal" looks like.

> **Quando ler este arquivo (sintomas-chave por seção):** você está desenhando (ou depurando) a parte do CD que **prova** que o deploy deu certo — rollback, smoke, gates de saúde — ou desconfia de um sinal verde. Tema unificador: **o sensor disse sim enquanto a coisa que ele representa era falsa**, ou o sensor nunca rodou e o silêncio passou por sucesso. Sintomas-chave: (§1) rollback "concluiu" e a versão quebrada segue servindo — capturou tag mutável; `previous_tag=unknown` no 1º deploy é correto, mas precisa aparecer no summary; (§2) run vermelho diz "rollback complete" e produção está fora — `up -d` retornando 0 não prova que a versão anterior boota, fica healthy e responde; (§3) um gate `if: success()` não aparece no log **justo** no deploy que falhou — e o posicionamento deliberado **depois** do rollback é o que faz uma falha marcar o run vermelho SEM derrubar a aplicação; (§4) container de backup `healthy` há meses sem um único dump, porque o healthcheck olha a porta HTTP de status e não o artefato — prova real é `gzip -t` + contar `COPY` + registro conhecido (tamanho é proxy fraco: um dump só com DDL é grande e inútil); (§5) `pg_dump` autenticando como `erp,zitadel`; (§6) captura de log vazia lida como "limpo"; (§7) `vars.X` que parece ausente porque só o environment foi consultado. Complementa o `cd-pipeline-pitfalls.md`, que trata de camadas divergentes; aqui o assunto é a **evidência**.

---

## Sumário

- [§1. Capture the rollback tag from immutable tags only](#1-capture-the-rollback-tag-from-immutable-tags-only)
- [§2. A rollback that isn't re-smoked proves nothing](#2-a-rollback-that-isnt-re-smoked-proves-nothing)
- [§2a. A `trap ERR` rollback: `exit` never fires it, and `set -E` fires it twice](#2a-a-trap-err-rollback-exit-never-fires-it-and-set--e-fires-it-twice)
- [§3. `if: success()` never runs after a red step — order your gates deliberately](#3-if-success-never-runs-after-a-red-step--order-your-gates-deliberately)
- [§4. A backup gate must check the artifact, not the container's health](#4-a-backup-gate-must-check-the-artifact-not-the-containers-health)
- [§5. `prodrigestivill/postgres-backup-local` accepts a CSV list only in `POSTGRES_DB`](#5-prodrigestivillpostgres-backup-local-accepts-a-csv-list-only-in-postgres_db)
- [§6. Prove the sensor before trusting its silence](#6-prove-the-sensor-before-trusting-its-silence)
- [§6a. When you prove a sensor by BREAKING the code, the sabotage is the probe — and it can fail to land](#6a-when-you-prove-a-sensor-by-breaking-the-code-the-sabotage-is-the-probe--and-it-can-fail-to-land)
- [§6b. A text-scanning assertion reads the COMMENT that explains the thing it guards](#6b-a-text-scanning-assertion-reads-the-comment-that-explains-the-thing-it-guards)
- [§6c. A sensor that reads the script's TEXT stays green with the wrong script](#6c-a-sensor-that-reads-the-scripts-text-stays-green-with-the-wrong-script)
- [§7. `${{ vars.X }}` resolves at repository level too, not just environment](#7--varsx--resolves-at-repository-level-too-not-just-environment)
- [§8. `cmd | tail` throws the exit code away — and `PIPESTATUS` does not exist in zsh](#8-cmd--tail-throws-the-exit-code-away--and-pipestatus-does-not-exist-in-zsh)
- [§9. Passo one-shot cujo produto é ESTADO: o smoke prova que o serviço responde, não que o passo escreveu](#9-passo-one-shot-cujo-produto-é-estado-o-smoke-prova-que-o-serviço-responde-não-que-o-passo-escreveu)
- [§10. `migrate deploy` green does not say WHICH role the application runs as](#10-migrate-deploy-green-does-not-say-which-role-the-application-runs-as)
- [§11. A gate that observes shared state through its OWN connection measures itself](#11-a-gate-that-observes-shared-state-through-its-own-connection-measures-itself)
- [§12. A loop's HEALTHCHECK: `pgrep -f` finds itself, and an unconditional heartbeat lies](#12-a-loops-healthcheck-pgrep--f-finds-itself-and-an-unconditional-heartbeat-lies)
- [§13. One deploy script for two environments: the discriminator comes from the environment's name, never from its config file](#13-one-deploy-script-for-two-environments-the-discriminator-comes-from-the-environments-name-never-from-its-config-file)
- [§13a. The compose cannot be shared, so guard the copy with an equality contract, not a checklist](#13a-the-compose-cannot-be-shared-so-guard-the-copy-with-an-equality-contract-not-a-checklist)
- [§14. A production deploy agent on a repo without branch protection: gate on ancestry through the compare API](#14-a-production-deploy-agent-on-a-repo-without-branch-protection-gate-on-ancestry-through-the-compare-api)
- [Symptoms → section](#symptoms--section)

## §1. Capture the rollback tag from immutable tags only

**Symptom**: a deploy fails, the automatic rollback "succeeds", and the broken version
is still being served.

**Cause**: the rollback captured `latest` (or `staging`, or any moving tag) as the
"previous" version. Those tags are mutable, and **this very deploy just re-pointed them
at the image that is breaking**. Rolling back to `latest` rolls back to the failure.

**Fix**: capture the tag actually being served by the running container, and accept it
only if it is immutable:

```bash
prev_tag="$(docker inspect --format '{{.Config.Image}}' <container> 2>/dev/null | awk -F: '{print $NF}' || true)"
case "$prev_tag" in
  sha-*) ;;            # immutable, usable
  *) prev_tag="" ;;    # latest / staging / empty → not a rollback target
esac
echo "previous_tag=${prev_tag:-unknown}" >> "$GITHUB_OUTPUT"
```

**First deploy has no previous version, and that is fine** — `previous_tag=unknown`, the
rollback step is skipped by its own condition. What is *not* fine is being quiet about
it: say so in `$GITHUB_STEP_SUMMARY`, because "rollback skipped" and "rollback ran" look
identical in a red run, and the operator needs to know that recovery is manual this time.

**Corollary**: this only works if your build publishes immutable `sha-<short>` tags
alongside the moving ones. If your scheme is `:staging` / `:latest` only (see
`checklist-shared.md` §2), you have no rollback target at all — fix the tagging first.

---

## §2. A rollback that isn't re-smoked proves nothing

**Symptom**: the run is red, the log says "rollback complete", and production is down.
You find out from a user.

**Cause**: the rollback step ends at `docker compose up -d`. `up -d` returning 0 means
Docker accepted the request — not that the previous image booted, passed its healthcheck,
and answered traffic. A rollback that restores service and one that doesn't are
**indistinguishable** at that point.

**Fix**: after the rollback `up -d`, wait for healthy and run the same smoke you ran for
the forward deploy. If it fails, escalate loudly — this is the worst state the pipeline
can be in, and it must not be reported as a successful recovery:

```bash
# ...wait-healthy loop over the app services first...
if ! curl -fsS --max-time 10 https://api.example.com/health/ready | grep -q '"status":"ok"' \
   || ! curl -fsS --max-time 10 -o /dev/null -w '%{http_code}' https://app.example.com/ | grep -q '^200$'; then
  echo "::error::ROLLBACK DID NOT RESTORE SERVICE — production is down."
  docker compose -f "$COMPOSE_FILE" ps
  exit 1
fi
echo "::warning::Rollback complete and RE-SMOKED: the previous version is serving."
```

Note the asymmetry: a successful rollback is a `::warning::` (the deploy still failed,
somebody must look), a failed rollback is an `::error::` with an explicit "production is
down".

**Migrations are not rolled back.** `prisma migrate deploy` (and `manage.py migrate`) have
no down step, so the previous image runs against the newer schema. Destructive migrations
break it; additive ones leave the schema readable. That asymmetry is an argument for keeping
migrations additive in the deploy path, and for documenting the manual `migrate resolve`
route in your runbook.

**A readable schema is not readable data.** Widening a `CHECK` or an enum is additive and no
old row violates it, but once the new version writes the new value, the previous image reads
a value its code doesn't know. Nothing has to throw: a lookup by value can come back empty,
enum validation can discard the whole record, a rule can fall into the wrong branch. The
re-smoke above stays green, because it doesn't read such a row. Measured on 2026-12-21: the two
previous versions, run on an in-memory record with the new status, kept totals and rewrites correct but returned
an empty audit trail (`{}`) and classified a cancelled item as still being tracked.

Before promoting a migration that widens a value set:

1. Extract the rollback target into a throwaway directory
   (`git archive <rollback-sha> | tar -x -C <dir>`) and list **every** consumer of that value
   there. Running only the readers you remember is not enough: in the case above the wrong
   classification escaped the run and was found by reading the code.
2. Run those consumers on a record carrying the new value, and on a control record with a
   value the old code knows. Without the control, an empty result may just be a bad setup.
3. Write in the runbook's rollback section what holds and what the old version stops saying
   or gets wrong, so whoever rolls back knows it before trusting the screen.

---

## §2a. A `trap ERR` rollback: `exit` never fires it, and `set -E` fires it twice

A deploy script outside Actions (a host agent, an operator script) usually arms the
rollback as `trap rollback ERR` after the build and disarms it after the last proof. Two
bash rules decide whether it runs, and both fail silently. Measured on 2026-10-13
(`infra/__tests__/deploy-comportamento.test.ts`, which runs the real
`deploy.sh` with `docker`/`dig` stubs on `PATH`):

1. **`exit` does not fire `ERR`.** A proof written as
   `grep -qx portal <<< "$users" && fail "connected as the DB owner"`, where `fail`
   does `exit 1`, ended the deploy with rc=1, **zero** `rolling back to` lines and the new
   image still serving — connected as the owner, with the append-only `REVOKE` decorative.
   Inside the armed window, fail with `return 1` (or `false`): the nonzero status of the
   call is what fires the trap.
2. **With `set -E` the trap is inherited by `$(…)` subshells.** `users="$(compose exec … psql …)"`
   failing inside the substitution runs `rollback` **in the subshell** (up + smoke, output
   swallowed by the variable), then the assignment fails in the parent and runs it again:
   three `up -d` in the stub log. Guard the first line of the handler:

   ```bash
   rollback() {
     [[ "$BASHPID" == "$$" ]] || exit 1   # in a subshell: only propagate; the main shell rolls back
     trap - ERR
     ...
   }
   ```

`set -E` stays: without it the trap does not fire for a failure inside a function at all.
Prove both with a stub run, never by reading the script — the text looks right in all
three variants (§6c).

---

## §3. `if: success()` never runs after a red step — order your gates deliberately

**Symptom**: the deploy failed on smoke, and the backup gate you added "to be safe" simply
isn't in the log. It never ran, on the exact deploy where you most wanted the extra check.

**Cause**: step conditions are evaluated against the job status so far. `if: success()`
is false once any earlier step failed. This is correct behaviour, but it means a gate
written that way is a **fair-weather gate**: it verifies only the deploys that were
already fine.

**Fix**: decide what each gate should do to the run, and place it accordingly.

| You want | Condition | Placement |
| --- | --- | --- |
| Verify only a healthy deploy | `if: success()` | anywhere after the smoke |
| Always clean up | `if: always()` | last |
| React to failure | `if: failure()` | after the step that can fail |
| **Mark the run red without taking the app down** | `if: success()` | **after** the rollback step |

That last row is the non-obvious one. Putting a secondary gate (backup health, metrics
scrape, license check) **after** the rollback step means the rollback's `if: failure()`
has already been evaluated by the time you get there. A failure in your gate then turns
the run red **without** triggering a rollback of a perfectly healthy application. That is
usually the semantics you want: *the app is up, the backup is not, and somebody needs to
act* — rolling the app back would fix nothing and cause an outage.

---

## §4. A backup gate must check the artifact, not the container's health

**Symptom**: the backup container has been `healthy` for months. There are no dumps.

**Cause**: the healthcheck watches something adjacent to the job — typically an HTTP
status port the image exposes — not the file the job is supposed to produce. The
container is genuinely healthy: the web server inside it is running. The `pg_dump` inside
it has failed every night since installation, and nothing in the system disagrees.

Seen in the wild: three months, zero dumps, `healthy` the whole time. The database being
silently unprotected was the one belonging to the identity provider that authenticated
every other service on the host.

**Fix**: gate on the artifact, and prove it has *content*:

```bash
docker exec <backup-container> /backup.sh          # force a cycle, don't wait for cron
docker exec <backup-container> ls -lh /backups/last/

# 1. Integrity: is it a valid gzip at all?
gzip -t /backups/last/<db>-latest.sql.gz && echo "gzip OK"

# 2. Content: does it contain DATA, not just schema?
gzip -dc /backups/last/<db>-latest.sql.gz | grep -c '^COPY public'

# 3. Truth: is a record you KNOW exists actually in there?
gzip -dc /backups/last/<db>-latest.sql.gz | grep -c '<a known value>'
```

Size alone is a weak proxy — a dump containing only `CREATE TABLE` statements is large,
well-formed, and useless for recovery. `COPY` count separates schema from data.

**Why the gate belongs in CD at all**: a nightly cron failure is invisible by
construction — nobody watches a job that produces nothing. Attaching a health assertion
to the deploy means the question "is this database backed up?" gets asked on a schedule
somebody actually reads. Combine with §3: place it after the rollback so a broken backup
turns the run red without taking the app down.

---

## §5. `prodrigestivill/postgres-backup-local` accepts a CSV list only in `POSTGRES_DB`

**Symptom**: multi-database backup container is `unhealthy` (or quietly failing) and
`pg_dump` logs an authentication error naming a user that doesn't exist — something like
`role "erp,zitadel" does not exist`.

**Cause**: the image supports backing up several databases by taking a comma-separated
list in **`POSTGRES_DB`**, against **one** host, user and password. Passing lists in
`POSTGRES_HOST` / `POSTGRES_USER` / `POSTGRES_PASSWORD` does not fan out — the values are
used literally, so the whole comma-joined string becomes the username.

**Fix**: one service per cluster/credential, each with its own `POSTGRES_HOST`,
`POSTGRES_USER`, `POSTGRES_PASSWORD`, and a CSV `POSTGRES_DB` only if those databases
share that one credential.

**Adjacent trap — image version**: the backup image tag pins the `pg_dump` version. A
`pg_dump` older than the server refuses to dump (`server version mismatch`), so a Postgres
17 cluster needs `…:17-alpine`, not `16-alpine`. This fails loudly, unlike the CSV trap,
but it fails *nightly and unwatched*, which amounts to the same thing.

---

## §6. Prove the sensor before trusting its silence

**Symptom**: you tail logs during a verification window, the capture file is empty, and
you report "no errors".

**Cause**: an empty capture is produced by two different worlds — *nothing bad happened*,
and *the capture was never running*. A broken pipe, an SSH session that died, a `grep`
pattern that matches nothing, a `docker logs --since` that resolved to the wrong window:
all of them look exactly like a clean run.

**Fix**: fire a deliberate probe and confirm it lands, before drawing any conclusion from
the absence of output:

```bash
# capture is supposedly running and filtering for 4xx/5xx
curl -s -o /dev/null "https://api.example.com/zz-probe-$$"   # a 404 you caused on purpose
sleep 5
grep -c "zz-probe-$$" "$CAPTURE_FILE"    # 0 → your sensor is dead, not your service clean
```

The same reasoning applies to any negative assertion in CD: a log dump step that prints
nothing, a `find` that returns no stale files, a grep for secrets that finds none. Ask
"would this have shown me a positive?" before believing the negative.

**Related**: `cd-pipeline-pitfalls.md` §5 covers the mirror image — a step that emits a
warning and is ignored because `continue-on-error` masks it.

---

## §6a. When you prove a sensor by BREAKING the code, the sabotage is the probe — and it can fail to land

**Symptom**: you sabotage a file to confirm a linter/test actually catches the defect, the
tool exits 0, and you conclude the sensor is blind. You then write that conclusion down —
in a commit message, a review reply, a lessons file — and it is false.

**Cause**: §6 above is about a probe that never ran. This is the same failure one layer
in: the *edit* never happened. The scripted edits people reach for here fail **silently**
when the pattern misses:

| Edit method | Pattern doesn't match | Silent? |
| --- | --- | --- |
| Python `str.replace(a, b)` | returns the string **unchanged** | **yes** — no exception, no return code |
| `sed -i 's/a/b/'` | leaves the file unchanged, exits **0** | **yes** |
| `patch` / `git apply` | rejects with a non-zero exit | no |

A multi-line pattern assembled from memory is the common way to miss: an intervening
comment line, a different indent, a line you thought was adjacent and isn't. The two
transcripts are byte-identical — *"I ran the sensor over the sabotaged code and it
passed"* — and only one of them is true.

This is worse than a wasted check. You publish a claim that a tool is blind when it is
not, and the next person trusts it and skips the guard.

**Fix — assert the sabotage landed, in both directions:**

```bash
python3 - <<'EOF'
s = open(path).read()
assert PATTERN in s, "pattern did not match — the sabotage never applied"
open(path, 'w').write(s.replace(PATTERN, BROKEN, 1))
EOF
grep -n "<the defect>" "$path"     # must print the line you just injected
<the sensor>; echo "exit=$?"       # must be non-zero
git checkout -- "$path"
<the sensor>; echo "exit=$?"       # must be zero again
```

Measured 2026-09-22: a sabotage meant to show `actionlint` ignoring
`${{ }}` inside a shell comment never applied — the replace pattern skipped an intervening
comment line. `actionlint` ran against the **original** file and exited 0, and that was
recorded as "the sensor is blind". Re-run with the assertion in place: exit 1,
`expression: potentially untrusted`, with line:column. The tool had been right all along
(it is the same detection `cd-pipeline-pitfalls.md` §9 relies on).

**Rule of thumb**: a green sensor over code you *believe* is sabotaged proves nothing
until you have seen the defect in the file. Prefer `sed`+`grep` verification or a tool
that fails loudly (`git apply`) over a silent string replace.

**The replace can also land in the wrong place.** `s.replace(pattern, bad, 1)` edits the
**first** occurrence, and the first occurrence of a guarded string is often the header
comment that explains it. The sabotage "landed", the code is intact, and the sensor stays
green *for the right reason* (measured 2026-10-13: a `local/ci` sabotage hit the script's
header). Assert the pattern occurs **exactly once** before replacing
(`assert s.count(old) == 1`), and widen the pattern until it does.

---

## §6b. A text-scanning assertion reads the COMMENT that explains the thing it guards

**Symptom**: you delete the line the sensor exists to protect, run the sensor, and it stays
green. The sensor is a `grep`/`toContain` over the file, and the file also contains a
comment explaining why that line matters.

**Cause**: the better the documentation, the blinder this sensor. A `<CRITICAL>` block
that names the exact flag, function or variable is doing its job — and it satisfies the
substring search all by itself. Deleting the real code changes nothing the assertion can
see.

Two measured instances, hours apart, on the same codebase:

| Assertion | What kept it green | Fix |
| --- | --- | --- |
| compose must not contain `STORAGE_PATH`, `ACME_API`, `ZITADEL_` | the provenance header listing exactly those names, to say why they were left out | parse the file and scan the **resolved config**, not the text |
| the role-proof SQL must contain `pid <> pg_backend_pid()` | the `<CRITICAL>` block explaining that exclusion | scan only **non-comment lines** |

Note the first one is worse than a false negative: a raw-text assertion **forbids its own
explanation**. The comment that would teach the next person becomes a test failure, so it
gets deleted — the sensor quietly removes the documentation it depends on.

**Fix**: make the assertion read the same thing the machine reads.

- Structured file (YAML/JSON/TOML) → parse it and assert on the resolved object.
- Code or script → strip comment lines before searching.
- Either way, **sabotage it**: delete the guarded line and confirm red. Both cases above
  were found exactly that way, and in both the first sabotage passed.

**Related**: §6a — there the probe never landed; here it landed and the sensor could not
see it. Same outcome, opposite cause, identical transcript.

---

## §6c. A sensor that reads the script's TEXT stays green with the wrong script

A contract test that regex-matches a deploy script proves the text is there, not that the
script does it. An independent review on 2026-10-13 found three
defects behind green text-sensors, each then caught by running the script:

| Text the sensor matched | What the script actually did |
| --- | --- |
| the gate greps the build for `chunks larger than` | Vite 7 prints `Some chunks are larger than 500 kB` — the 500 kB ceiling never failed a build, since the original `ci.yml` |
| the proof of the DB role calls `fail` | `fail` is `exit`, which does not fire the `ERR` rollback (§2a) |
| the HEALTHCHECK runs `pgrep -f agente.sh` | the pattern matches the healthcheck's own `sh -c` (§12) |

- **A gate that fails on a tool's warning text** is a sensor over that tool's *wording*.
  Prove the pattern against the real output of the version in use (run the build with the
  ceiling forced down, e.g. `build.chunkSizeWarningLimit: 1`, and see red) — and re-prove
  on major upgrades. Match loosely (`chunks (are )?larger than`, case-insensitive).
- **Run the script with stubs on `PATH`** (`docker`, `dig`, `npm`, `gh` as tiny bash files
  that log their argv and answer per a `MODE` variable), then assert on rc and output. It
  costs tens of milliseconds per case, and it is the only layer where `exit` vs `return`
  shows.
- Keep a **green control** in every behavioural case: a stub harness that fails everything
  passes every "must fail" assertion. And `tee /dev/stderr` fails with `ENXIO` when stderr
  is a socket (Node's `spawnSync` pipes are): the "must fail" case went red for that
  reason, not the grep, until the control exposed it.

---

## §7. `${{ vars.X }}` resolves at repository level too, not just environment

**Symptom**: a workflow references `${{ vars.SOMETHING }}`, the environment's variable
list is empty, and you conclude the deploy is missing a configuration value.

**Cause**: `vars` (like `secrets`) resolves through a hierarchy — organization →
repository → environment, with the most specific winning. A variable documented as
"set on the `production` environment" may in fact live at repository level and work
perfectly.

**Fix**: check both before declaring a blocker:

```bash
gh api repos/<owner>/<repo>/actions/variables --jq '.variables[] | "\(.name)=\(.value)"'
gh api repos/<owner>/<repo>/environments/<env>/variables --jq '.variables[] | "\(.name)=\(.value)"'
```

The practical consequence is the reverse too: a repository-level variable is shared by
*every* environment. That is right for something like a shared docker network name, and
wrong for anything that must differ between staging and production — put those on the
environment, where they can diverge.

---

## §8. `cmd | tail` throws the exit code away — and `PIPESTATUS` does not exist in zsh

**Symptom**: a pre-flight or gate script prints `EXIT_TEST=` — empty, neither `0` nor a
number — and the run is reported as passing. Or worse: it prints nothing about the exit
status at all, and whoever reads the output assumes green because no failure was printed.

**Cause**: two separate faults that usually arrive together.

A pipeline's exit status is the status of its **last** command. So `npm test | tail -25`
exits with the status of `tail`, which is `0` no matter how the tests went. Piping a gate
to `tail`/`head`/`grep` to keep the log short silently converts every failure into a pass.

The reflex fix is `${PIPESTATUS[0]}` — and that is a **bash** array. In zsh the equivalent
is `$pipestatus`, and it is **1-indexed**, so `${pipestatus[1]}` is the first command.
Referencing `${PIPESTATUS[0]}` under zsh does not error: it expands to the empty string.
The gate then assigns `EXIT_TEST=` and every later comparison operates on nothing.

This matters beyond a developer's laptop. CI `run:` steps default to bash on GitHub
Actions, but the same gate run locally as a pre-flight — by a human, or by an agent whose
shell is zsh — silently stops measuring. The local filter that was supposed to catch the
failure before CI becomes decorative, and the discrepancy is invisible because both
transcripts look identical.

**Fix**: do not read the exit status through a pipe at all. Redirect to a file and read
`$?` directly — portable across shells, and it keeps the full log for when you need it:

```bash
npm run test      > test.log 2>&1; echo "EXIT_TEST=$?"  > exits.txt
npm run lint      > lint.log 2>&1; echo "EXIT_LINT=$?" >> exits.txt
npm run typecheck > tsc.log  2>&1; echo "EXIT_TSC=$?"  >> exits.txt
cat exits.txt          # three real numbers, or the gate is lying to you
```

If you genuinely need the pipe, set `set -o pipefail` (bash and zsh both honour it) so the
pipeline adopts the first non-zero status, instead of reaching for a `PIPESTATUS` spelling
that differs between the two shells.

**How to tell you have this bug**: the value is *empty*, not wrong — so a check for
"non-zero" never fires. Grep your own output for an assignment with nothing after the `=`:

```bash
grep -E 'EXIT_[A-Z]+=$' exits.txt && echo "the gate measured nothing"
```

**Related**: this is §6 applied to the gate command itself — the sensor was silent because
it never ran, not because the thing it watches is clean. Ask the same question: *would
this have shown me a positive?* A gate that cannot print a non-zero is not a gate.

**The mirror image — a false RED after success.** An `EXIT` trap that reads a `local`
variable of the function that set it, under `set -u`:

```bash
deploy() { local tmp; tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT; ...; }
```

The trap runs when the **script** exits, after `deploy` returned and `tmp` went out of
scope: `tmp: unbound variable`, and the script ends **rc=1 after a green deploy**
(measured 2026-10-13: `PLAY RECAP … failed=0` followed by rc=1). The next operator
"retries" a deploy that worked. Use a global for anything a trap reads, or clean up inside
the function.

---

## §9. Passo one-shot cujo produto é ESTADO: o smoke prova que o serviço responde, não que o passo escreveu

**Symptom**: o CD fica verde de ponta a ponta — pré-condições, `healthy`, o
passo de provisionamento, o smoke — e a coisa que o deploy existia para fazer
não aconteceu. Ninguém percebe no dia; percebe-se quando alguém tenta usar o que
deveria ter sido criado.

**Cause**: os deploys que este runbook trata normalmente entregam um **serviço**,
e o smoke certo para serviço é "ele responde pelo caminho do usuário". Mas
certos passos entregam **estado**: um bootstrap de IdP que cria papéis, um seed
que insere linhas de catálogo, uma migration de dados que converte colunas. Para
esses, "o serviço responde" é verdadeiro **antes e depois** do passo — inclusive
quando ele não fez nada.

Agrava que esses passos são idempotentes por desenho, e idempotência tem
vocabulário próprio (`reuse`, `already exists`, `no changes`, `skipped`) que é
**indistinguível** entre dois mundos opostos: *"já estava certo"* e *"eu li uma
declaração velha e concordei com ela"*. O log mais tranquilizador do pipeline é
justamente o que não distingue o sucesso do vazio.

Mesma família do §4 (backup `healthy` sem um dump) e do §6 (provar o sensor
antes de confiar no silêncio): o sinal observa algo **adjacente** ao trabalho.

**Fix — asseverar o estado, e de preferência a partir da declaração**:

- **A asserção nasce do input.** Se o passo é dirigido por um arquivo
  declarativo (YAML, JSON, uma lista), o pós-teste é: *cada item declarado
  existe depois?* Isso pega tanto o passo que não rodou quanto o que rodou
  contra uma declaração velha (`cd-pipeline-pitfalls.md §10`).
- **A saída do próprio passo costuma bastar**, e é mais barata que consultar o
  banco: um bootstrap que imprime `created X` / `reuse X` por item permite
  cruzar a lista impressa com a declarada, sem credencial nova nem acesso ao
  datastore.
- **Se for consultar o estado, prefira o caminho sem segredo.** Ler a projeção
  ou a tabela direto no container do banco não exige token, não expira e não
  precisa de rede — e não some quando alguém rotaciona um PAT.

**A pergunta que generaliza**: *este passo produz um serviço ou um fato?* Se
produz fato, o gate tem de olhar o fato. Um smoke a mais sobre o endpoint não
compensa a ausência dessa pergunta.

Medido em 2026-09-18 (um IdP real): quatro passos verdes enquanto o bootstrap não
criava papel nenhum; quem desmentiu foi um `SELECT` na projeção de papéis,
rodado à mão **depois**, por desconfiança — não pelo pipeline.

## §10. `migrate deploy` green does not say WHICH role the application runs as

**Symptom**: migrations apply, the container is `healthy`, the smoke passes — and the
append-only guarantee you wrote a migration for is not in force. Nothing anywhere is red.

**Cause**: a schema with `REVOKE UPDATE/DELETE` on audit tables needs **two** database
identities, and the deploy carries both:

| Who | Role | Why |
| --- | --- | --- |
| `prisma migrate deploy` / `migrate` / `alembic upgrade`, and the seed | the **owner** | it creates tables, roles and grants — the restricted role cannot |
| the running application | the **restricted** role | the REVOKE is enforced by the database, not by the use case |

Swapping them is worse than omitting one. Run migrations as the restricted role and they
fail loudly, which is fine. Run the **application** as the owner and everything works —
the REVOKE becomes decorative at runtime and survives only inside the integration test,
where the fixture happens to connect correctly. The audit trail is rewritable and every
signal says healthy.

**Fix — prove the role from the database, after the smoke has opened the pool:**

```bash
docker compose -p "$PROJECT" -f "$COMPOSE_FILE" exec -T postgres \
  psql -v ON_ERROR_STOP=1 -U <owner> -d <db> -tAc \
  "SELECT DISTINCT usename FROM pg_stat_activity
   WHERE datname='<db>' AND backend_type='client backend';"
```

Assert **both halves**: the restricted role is present, and the owner is **absent**. Only
the first is the obvious check, and alone it passes while a second connection pool runs as
the owner.

Order matters and is easy to get wrong: the check must run **after** something opened the
pool. A readiness endpoint that touches the database is the cheapest trigger — before any
query, `pg_stat_activity` is legitimately empty and the assertion fails for the wrong
reason.

**Related**: if the migration creates the application role without a password (the right
call — migrations are versioned and run in every environment, so they must not carry
secrets), the deploy needs an explicit `ALTER ROLE ... PASSWORD` step **between** the
migration and `up -d`. Skip it and the first boot is a crashloop that reads like a broken
image. Feed that SQL through **stdin**, never `-c` or an argument: command arguments show
up in `ps`, in the runner log and in the transcript.

---

## §11. A gate that observes shared state through its OWN connection measures itself

**Symptom**: a verification step that reads live server state fails every single time, on a
system that is provably correct. Worse than a flaky gate: it reports a specific defect —
often a security one — that does not exist, and sends the next person to audit code that
is right.

**Cause**: the gate opens a connection to ask the question, and the connection shows up in
the answer. `pg_stat_activity` is the sharp case because the natural query runs through
`psql` **as the database owner** — precisely the identity the gate asserts must be absent:

```sql
-- always fails: this psql session is itself a client backend owned by <owner>
SELECT DISTINCT usename FROM pg_stat_activity
WHERE datname='<db>' AND backend_type='client backend';
```

Measured on a live environment where the application was correct:

```text
with the probe's own connection:  <owner>, <app_role>
excluding it:                     <app_role>
detail:                           <owner>|psql|1    <app_role>||3
```

`<owner>|psql|1` is the question appearing in its own answer.

**A gate that can never pass is as useless as one that never fails**, and it decays the
same way: someone adds `continue-on-error`, or stops reading the step. Both ends of the
range are broken — that is why §6 says to prove a sensor in **both** directions, not just
that it can fail.

**Fix**: exclude the observer.

```sql
AND pid <> pg_backend_pid()
```

The class is broader than Postgres. Any check that inspects shared state through something
it created has to subtract itself: `docker ps` from inside a container that the same
compose project owns, a process listing that includes the listing shell, a connection
count taken by opening a connection, a lock check held by the checker. Ask **"does my own
act of measuring appear in this result?"** before asserting absence — asserting *presence*
usually survives the pollution, which is why only half of these gates are ever caught.

---

## §12. A loop's HEALTHCHECK: `pgrep -f` finds itself, and an unconditional heartbeat lies

A long-running deploy agent (a container that polls a branch and deploys) replaces the
runner *and* its watchdog, so its `HEALTHCHECK` is the only liveness signal left. The
usual one is two checks, and both were blind (measured 2026-10-13, the real healthcheck
command exec'd in three containers: no agent → rc=1, agent alive → rc=0, stale heartbeat
→ rc=1, only after the fixes below):

1. **`pgrep -f agent.sh` matches its own shell.** Docker runs `HEALTHCHECK CMD …` as
   `sh -c "<cmd>"`; `pgrep` excludes itself but not its parent `sh`, whose argv contains
   the pattern. With no agent process at all: rc=0, "alive". This is §11's class with a
   *presence* assertion — the case §11 says usually survives. Use the bracket trick,
   `pgrep -f '[a]gent\.sh'`: the regex no longer matches its own text.
2. **A heartbeat touched after every iteration** keeps the container `healthy` while every
   iteration fails (expired token, API down). Touch it only when the iteration **closed
   without error**; then an hour of failures turns it `unhealthy`.

And the gap no healthcheck closes: **`unhealthy` notifies nobody.** `restart: always`
ignores it, and the hosted watchdog that used to e-mail is gone. Wire an external monitor
(Zabbix, an uptime checker) on `docker inspect --format '{{.State.Health.Status}}'`,
running somewhere else. Also give the slow step (the test gate) a `timeout`: a hung test
would otherwise hold the loop forever, with no status anywhere.

Prove the pattern by matching it against the healthcheck's own command line in a unit
test, not by asking the system "is there such a process?" — in production the gate runs
*inside* the agent, which is alive, so that probe passes for the wrong reason.

---

## §13. One deploy script for two environments: the discriminator comes from the environment's name, never from its config file

When staging and production share one deploy script, what differs moves to a file per
environment (`infra/<env>/env.env`: the compose project and the hostnames). The trap is to
put the **discriminator** in that same file too. Say the TLD is the discriminator (`.net` is
staging, `.com` is production). With the TLD in the file, a production file with one staging
name pasted in is self-consistent, and every check that reads the file agrees with it.

The script maps the environment's name to the TLD, then rejects every name in the file that
does not end in it, before the build:

```bash
load_environment() {
  local name
  case "${ENVIRONMENT:-}" in
    staging)    TLD=net; OTHER_TLD=com ;;
    production) TLD=com; OTHER_TLD=net ;;
    *) echo "ENVIRONMENT='${ENVIRONMENT:-}'; expected staging or production" >&2; return 1 ;;
  esac
  . "infra/${ENVIRONMENT}/env.env" || return 1
  for name in SPA_HOST API_HOST IDP_HOST; do
    [[ "${!name:-}" =~ ^[a-z0-9.-]+\.example\.${TLD}$ ]] || {
      echo "${name}='${!name:-}'; expected a *.example.${TLD} name for ${ENVIRONMENT}" >&2
      return 1
    }
  done
}
```

- **Gate both directions.** The served bundle and the compose fail on `OTHER_TLD`, not only
  when they lack `TLD`. "Contains `.com`" still passes with a `.net` left beside it.
- **Sensor:** run the script with stubs on `PATH` (§6c). The sabotage "accept any TLD" turned
  2 cases red (measured 2026-11-09).

---

## §13a. The compose cannot be shared, so guard the copy with an equality contract, not a checklist

The compose is the file the host's `docker compose` reads, so each environment keeps its own
copy, and copies drift. If a hardening lands in staging and is missing in production, nothing
complains. A checklist of assertions on the production file (has `init: true`, no `ports:`)
only catches what someone remembered to list. And a check on the production file can never
see a change that was made only in staging.

Instead, assert that production **is** staging with the environment swapped:

```typescript
const SWAPS: Array<[RegExp, string]> = [[/example\.net/g, "example.com"], [/acme-staging/g, "acme-prod"]];
const swap = (v: unknown): unknown =>
  typeof v === "string" ? SWAPS.reduce((s, [from, to]) => s.replace(from, to), v)
  : Array.isArray(v) ? v.map(swap)
  : v !== null && typeof v === "object"
    ? Object.fromEntries(Object.entries(v).map(([k, x]) => [swap(k), swap(x)]))
    : v;

it("production is staging with the environment swapped, and nothing else", () => {
  const expected = swap(parse(read("infra/staging/docker-compose.yml"))) as Compose;
  Object.assign(expected.services.deployer.environment,
    { ENVIRONMENT: "production", BRANCH: "main", ANCESTOR: "staging" });
  const prod = parse(read("infra/production/docker-compose.yml")) as Compose;
  delete prod.services.deployer.deploy; // deliberate: the agent's CPU/memory cap, measured in its own case
  expect(prod).toEqual(expected);
});
```

- **Parse, don't grep.** The YAML parser drops the comments, which text sensors read by
  mistake (§6b), and the `toEqual` diff gives the path of the drift.
- **Name each deliberate difference.** Remove it from the comparison by name, with the reason
  (a resource cap, a backup service only production has), and measure it in a case of its
  own. Never loosen the comparison as a whole.
- **Sabotages that went red** (2026-11-09): `init` removed from production, a tweak made only
  in staging, a `.net` left in production.

---

## §14. A production deploy agent on a repo without branch protection: gate on ancestry through the compare API

Without branch protection, nothing stops a commit pushed straight to `main` that never went
through staging. The agent that deploys `main` can ask the API, before it downloads the
tree, whether the sha is already in `staging`'s history:

```bash
# 0 deploy · 1 the API failed: do NOT record the attempt, ask again next loop · 2 refuse
check_ancestor() {
  local status
  [[ -n "${ANCESTOR:-}" ]] || return 0          # the staging agent has nothing to check
  # A failed request leaves $status empty and falls to *): the pipe drops gh_get's rc (§8).
  status="$(gh_get "compare/${ANCESTOR}...$1" | jq -r '.status')"
  case "$status" in
    identical|behind) return 0 ;;               # $1 is ANCESTOR's head or one of its ancestors
    ahead|diverged)   return 2 ;;               # $1 carries commits ANCESTOR never had
    *) return 1 ;;
  esac
}
```

`status` describes the head relative to the base. Measured 2026-11-09 against a real repo:
`compare/staging...<staging head>` gives `identical`, `…<staging^1>` gives `behind`, and
`…<develop head>` gives `diverged`, because develop lacks staging's promotion merge commits.

- **An API failure is not recorded.** Record it as an attempt, and one network blip skips
  that sha forever.
- **A refusal is recorded.** It publishes `deploy/production = failure` once. If it is not
  recorded, it publishes again every loop.
- **Sensor:** run the agent's real loop twice with a `gh` stub. Each of these sabotages went
  red: `compare` accepting `ahead`, an API failure becoming a recorded refusal, and the
  production agent started without `ANCESTOR`.

**The consequence: the promotion `staging → main` becomes a fast-forward.** A merge commit
on `main` is not in `staging`'s history (`ahead`), so it is refused. And none of GitHub's PR
merge methods keeps the SHA: the merge commit uses `--no-ff`, squash makes one new commit,
and rebase-and-merge "creates new commit SHAs" (GitHub docs, *About merge methods on GitHub*,
read 2026-11-09). Promote by pushing the ref. Without `--force`, git refuses a push that is
not a fast-forward:

```bash
gh api repos/<o>/<r>/compare/staging...main --jq .status   # must be behind (or identical)
git push origin <staging-sha>:refs/heads/main
```

If `main` ever got a merge commit or a direct commit, that compare says `diverged`, and no
fast-forward exists until someone decides how `main` gets back into `staging`'s line.

---

## Symptoms → section

| Symptom | Section |
| --- | --- |
| Rollback "succeeded" but the broken version is still served | §1 |
| Rollback ran and production is down anyway | §2 |
| `previous_tag=unknown` on a first deploy | §1 |
| A gate you added never appears in the log of a failed deploy | §3 |
| Backup container `healthy` for months, no dumps exist | §4 |
| `pg_dump` authenticating as a comma-joined username | §5 |
| `pg_dump: server version mismatch` in the backup container | §5 |
| Empty log capture / no-output check reported as "clean" | §6 |
| `vars.X` looks unset because the environment list is empty | §7 |
| A gate prints `EXIT_X=` with nothing after the `=` | §8 |
| `cmd \| tail` reports success on a failing test suite | §8 |
| Green deploy whose provisioning step (bootstrap/seed/data migration) did nothing | §9 |
| Idempotent step logging `reuse`/`already exists` for everything — and it is a stale input | §9 |
| A linter/test passes over code you believe you sabotaged | §6a |
| Migrations green, container healthy, and an append-only REVOKE is not in force | §10 |
| App cannot authenticate with a password that works in `psql` | §10, and `cd-pipeline-pitfalls.md` §11 |
| A sensor stays green after you delete the very line it guards | §6b |
| A verification step fails on every run, reporting a defect that is not there | §11 |
| Failed proof after the deploy, rc=1, and no `rolling back` line in the log | §2a |
| Rollback runs twice / `up -d` appears three times after one failure | §2a |
| A sabotage "landed" and the sensor stayed green — the edit hit a comment | §6a |
| Text-matching contract tests green, the script misbehaves when run | §6c |
| A bundle-size / warning gate has never failed a build | §6c |
| Deploy green, then the script exits 1 with `unbound variable` | §8 |
| Agent container `healthy` with the loop dead, or failing every iteration | §12 |
| A staging name in the production config file (or the reverse) passes every check that reads the file | §13 |
| A hardening added to the staging compose is missing in production, and the production contract is green | §13a |
| A commit pushed straight to `main` reaches production without ever being on staging | §14 |
| The production agent refuses a promotion that came in through a PR merge (`ahead`) | §14 |
