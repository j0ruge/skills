# Configuration

> **Defaults target TypeScript/React projects. Override any value to adapt the skill to a different stack (Vue, Angular, Python, Go, Node-only, etc.).**

## Contents

- [Default Values](#default-values) · [Override Syntax](#override-syntax) (presets per stack, the
  C# probe by type and by registration literal) · [Test probe](#test-probe) (a scratchpad script,
  an import resolved to its file)
- [Base and batching](#base-and-batching) (a stale local base, a branch already merged, an isolated
  worktree) · [Stale copy](#stale-copy) · [Docs this session wrote](#docs-this-session-wrote)
- [Several repositories](#several-repositories) (or one that is not the cwd) ·
  [Folder without git](#folder-without-git) · [Path-scoped reviews](#path-scoped-reviews) ·
  [Code inside docs](#code-inside-docs)
- [Re-review rounds](#re-review-rounds) · [Runtime evidence](#runtime-evidence)

## Default Values

| Variable | Default | Description |
|---|---|---|
| `baseDir` | `src/` | Root directory that contains application source files. |
| `fileExtensions` | `["ts", "tsx"]` | Extensions considered source code. Extend with `["js","jsx","vue","svelte","py","go"]` etc. |
| `testFilePatterns` | `["**/*.{test,spec}.{ts,tsx}", "**/test/**"]` | Globs that identify test files (resolved relative to `baseDir`). |
| `generatedDirs` | `["src/components/ui/**", "prisma/**", "**/generated/**"]` | Globs for auto-generated or UI-lib directories — classified as `UI_LIB` (reduced-rigor). |
| `uiLibReducedRigor` | `true` | When `true`, `UI_LIB` files receive only CRITICAL/HIGH checks. Set to `false` to apply full analysis. |
| `frameworkPatterns` | `react` | Framework hint controlling which framework-specific rules are active. Options: `react` \| `vue` \| `angular` \| `node` \| `dotnet` \| `generic`. |
| `configFilePatterns` | `["*.config.*", "tsconfig*", ".env*", "package.json"]` | Globs matched as CONFIG files. |
| `styleFilePatterns` | `["**/*.css", "**/*.scss", "**/*.less"]` | Globs matched as STYLES files. |
| `base` | — | Commit to diff against, replacing `git merge-base {BASE_BRANCH} HEAD` as `{MERGE_BASE}` in Phase A and in every agent prompt. Use it when the user names the base of a commit range, in prose too ("os commits de X a Y, sobre Z" → `base=Z`): the merge-base would review the whole branch. Also the way to re-review only the fixes after a report: `base=<the head the previous round reviewed>`. The range ends at `HEAD` unless `head=` names another end. Such a round follows *Re-review rounds* below. |
| `head` | `HEAD` | Commit the range ends at, when the user names an end that is not `HEAD`, in prose too ("revise `A..B`", a range already merged with commits after `B`). It replaces `HEAD` in every Phase A command (steps 4–8), and in agent prompts the diff command is written out in full (`git -P diff {MERGE_BASE}..{head} -- {FILE_PATH}`), as in `worktree` mode. Without it, whatever was committed after the end enters the review unannounced. Measured 2026-10-05: a 15-commit range ended two commits before `HEAD`; the seven agents reviewed the right range only because each prompt carried the `A..B` diff written out. The report header names both ends. |
| `worktree` | auto | Review uncommitted work instead of `{MERGE_BASE}...HEAD`. Turns on by itself when the committed diff is empty but `git status --porcelain` is not — typically on the base branch itself, where `git merge-base` returns `HEAD` and the normal Phase A would stop with "No changes detected" over pending work. **Commits plus pending work** do not turn it on, and `{MERGE_BASE}...HEAD` leaves the pending part out of the review and of the secrets pre-scan. When the request covers the pending work, use this mode with `{MERGE_BASE}` in place of `HEAD` in every `git diff HEAD` of this row and redo Phase A's steps 5, 6 and 8: changed files = `git diff {MERGE_BASE} --name-only` plus `git ls-files --others --exclude-standard`, the commit log stays step 7's, and the header says `working tree vs {MERGE_BASE}`. When it does not, or the request does not say, keep the committed range, and the header names the pending files left out. Measured 2026-12-22 (one commit plus pending work): the three-dot stat said 7 files, +80/−13; `git diff {MERGE_BASE} --stat` said 13 files, +212/−56, and one new code file was in neither. Without commits, changed files = `git diff HEAD --name-only` plus `git ls-files --others --exclude-standard`; per-file diff = `git -P diff HEAD -- <file>`, or `git -P diff --no-index /dev/null <file>` for an untracked file (rc 1 is normal there). **The secrets pre-scan needs both sources**: pipe `git diff HEAD --unified=0` and the `--no-index` diff of every untracked file into `scan_secrets.sh` — `git diff HEAD` alone never shows new files. **The header's stat misses them too**: `git diff HEAD --stat` counts only tracked files, so add `git diff --no-index --numstat /dev/null <file>` (rc 1) for each untracked one; Files Changed comes from the changed-files list. Measured 2026-10-23 (Python, 13 changed files, 3 of them untracked): the stat said 10 files and +106, the pre-scan's `added_lines` said 190, and the 84 lines of the three new files closed the gap. Exclude runtime state the user did not author (`*.db`, caches) from CODE. Commit log: none. In agent prompts write the diff command out in full: `{MERGE_BASE}...HEAD` would be empty, or would miss the pending part. The report header says `working tree vs HEAD {sha}`. A repo whose whole history is one commit, asked for as a whole ("o projeto todo", "all of it"), is not this mode: worktree reviews only what is pending. Use `base=4b825dc642cb6eb9a060e54bf8d69288fbee4904`, git's empty tree, with the two-dot `git -P diff <tree> HEAD` written out in every prompt: three-dot needs a commit on both sides (`fatal: Invalid symmetric difference expression`). Measured 2026-10-18: worktree mode would have graded a `TODO.md` and 60 transcripts; the empty-tree range sent the 12 non-empty CODE files to 5 agents. |
| `sweep` | `pr` | Scope of the dead-code sweep (pass 6.9). `pr` = Bucket A only (symbols this PR introduced or orphaned); `full` = also run Bucket B (repo-wide tooling over code the PR did not touch, capped). Focus `dead-code` implies `full`. |

> **Note:** The array values in the table above are in JSON format for clarity only. When overriding, use comma-separated values without brackets (see Override Syntax below).

## Override Syntax

When `$ARGUMENTS` contains key-value overrides, apply them before classification.

**Format**: `key=value` pairs separated by spaces. Array values use commas.

**Examples**:

```text
# Python project
/codereview baseDir=app/ fileExtensions=py testFilePatterns=**/test_*.py frameworkPatterns=generic

# Vue project
/codereview baseDir=src/ fileExtensions=ts,vue frameworkPatterns=vue

# Node-only project (no UI framework)
/codereview fileExtensions=ts,js frameworkPatterns=node

# Shell/bash repo — `bin/tool` with no extension is CODE by its shebang (SKILL.md, Classify)
/codereview baseDir=. fileExtensions=sh,bash testFilePatterns=**/*.bats frameworkPatterns=generic

# Disable reduced rigor for generated files
/codereview uiLibReducedRigor=false

# C#/.NET WPF project
/codereview fileExtensions=cs,xaml testFilePatterns=**/*Tests.cs,**/*.Tests/**/*.cs frameworkPatterns=dotnet generatedDirs=**/obj/**,**/bin/**,**/*.Designer.cs configFilePatterns=*.csproj,*.sln,*.props,appsettings*.json

# C#/.NET Web API (ASP.NET Core)
/codereview fileExtensions=cs testFilePatterns=**/*Tests.cs frameworkPatterns=dotnet

# C#/.NET minimal — just set framework, use sensible auto-detection
/codereview fileExtensions=cs frameworkPatterns=dotnet
```

In a repo whose test scripts are its product — a kit whose `tests/*.sh` are the sensors the change
is about — a test change carries as much risk as the runner's. Keep them out of `testFilePatterns`
(the shell preset counts only `*.bats` as TESTS) so Phase B reviews them as CODE; classified as
TESTS they get no per-file agent at all.

Where an import names a namespace and not a file (C#'s `using`, a Java or Kotlin `import` of a
package, Go), Phase A's probe misses most tests: `{Base}Tests.cs` finds only a test named after the
file, and "a changed test that imports it" never matches. Probe by the type instead: for each public
type the CODE file declares, `git grep -lw <Type> -- <test dirs>`; a hit in a test changed in the
range is `WITH_TESTS (indirect)`, a hit only in unchanged tests is `STALE_TESTS`. Measured
2026-10-18 (a .NET rules engine, 15 CODE files): `{Base}Tests.cs` found 6, the type name found a
test for 7 more, and the last 2 had none (one exercised only through another type's suite, one with
no test at all). The PR before it, on the same repo, had measured 27 of 41 files by type name and
almost none by file name.

A type the tests never name — registered under a string in a catalog, a container or a plugin
table — leaves that probe nothing to find. With no hit by type, probe the literal it registers
under (`Id => "first-strike"`, a `const string`), in quotes, over the changed tests: a hit is
`WITH_TESTS (indirect)`. In quotes, because the bare word matches prose and fixtures. A hit only in
a test that lists the registry proves the registration, not the behavior; Phase C says which.
Measured 2026-10-19 (the same engine, 14 `internal sealed` keyword classes, 37 changed test files):
no test named a type — the `-w` hits were card text in fixture XML, an unrelated `d.Defender` and
an invalid-id literal — and the quoted id hit 14 of 14, all in keyword tests; `reach` bare matched 6
test files, quoted 2. For 4 of the 14 the only hit was the registry listing, while their behavior
tests load fixture cards.

Overrides are applied on top of defaults — only the specified values change; unmentioned values keep their defaults.

## Test probe

Read this in Phase A, before writing the loop that maps each CODE file to its tests.

- **The loop is a scratchpad script, run as `bash <file>`.** Inline as `bash -c '…'` from zsh, a
  regex with `['\"]` closes the single quotes and zsh parses the rest. A glob in a flag goes quoted
  too: unquoted, `--include=*.ts` aborts the zsh command with `no matches found`. Measured
  2026-10-30 (Claude Code, zsh): the inline loop died with `(eval):1: bad pattern: shopt -s
  nullglob; …` and `basename: falta operando`, and the same loop saved to the scratchpad ran on the
  first call.
- **"A changed test that imports it" means an import that resolves to it.** The CODE file's name in
  the test's text misses `from '.'` and `from './'`, which name the folder's `index.*`. Resolve each
  specifier of the changed tests: a relative one against the test's folder, a bare one against
  `baseUrl` (`tsconfig.json` or `jsconfig.json`), then try `<stem>.{ts,tsx,js,jsx}` and
  `<stem>/index.{ts,tsx,js,jsx}`. A `jest.mock('x')` does not count: a mocked module is not
  exercised. Measured 2026-10-30 (9 CODE files): the name probe left
  `src/hooks/index.tsx` at `NO_TESTS`, though `src/hooks/auth.test.tsx` imports `AppProvider from
  '.'`; counting `jest.mock` gave `src/hooks/auth.tsx` 3 tests where 1 imports it; and without
  `baseUrl`, `src/services/api.ts` lost `src/components/buscas.test.tsx` (`from 'services/api'`).

## Base and batching

Read this in Phase A when step 2 lands on a local branch while `origin/<base>` exists, when a merge
base equals `HEAD`, or when the session runs isolated in a worktree.

- **Batching is the default.** Steps 1–3 run as one chain and steps 5–8 as parallel calls in one
  message, because every extra orchestrator turn is a main-model round-trip over the whole session
  context.
- **The local `origin/HEAD` may not exist, so step 2 asks the server.** A clone can lack it, and a
  chain that stops at `main` then reviews everything the default branch has not yet promoted. Offline,
  `ls-remote` fails and the chain goes on to `main`; a repo whose PRs target another branch takes
  `base=`. Measured 2026-11-06 (a private monorepo, flow `develop` → `staging` → `main`):
  `git symbolic-ref refs/remotes/origin/HEAD` exited 128, and `git ls-remote --symref origin HEAD`
  printed `refs/heads/develop`. Against `main`, the range was 687 commits and 706 files; against
  `origin/develop`, the branch's own 15 and 15.
- **A local base can be stale.** When step 2 lands on the local `main`, it may
  sit merged PRs behind. When `git rev-list --count main..origin/main` is above 0, the base is
  `origin/main`. Measured 2026-10-19: the local `main` was 24 commits behind, and its
  merge base gave a 22-commit range holding two PRs already merged.
- **A branch already merged diffs empty against `origin/<base>`** (its merge base is `HEAD`). When
  the user asks for that branch's code ("o código novo"), the range is what its PR brought:
  `git log --merges --ancestry-path --format=%h HEAD..origin/main` lists the merges after it, the last
  line is the one that brought it in, and `git merge-base <that merge>^1 HEAD` is `base=`. The header
  names both ends, and the fixes go on a new branch. Measured 2026-10-19: merge `2e14ab8`, base
  `2074fd5`, exactly the branch's 9 commits.
- **An isolated worktree session refuses the chain.** Its guard rejects any command it cannot prove
  stays in the worktree: a `$(git …) || …` chain ("names git in a form too complex to verify"), a
  `python3 - <<EOF` heredoc (the docstring probe), an argument computed at runtime
  (`python -X pycache_prefix=$S/pyc`). Run each git command plainly, as parallel calls in one
  message; call it as `/usr/bin/git` where a hook rewrites `git` (the rtk hook's `rtk git` is
  refused too); write scripts to the scratchpad and spell their paths out. Measured 2026-10-19
  (Claude Code): the chain, the heredoc and the `$S` argument were refused, and the
  split calls ran.
- **The same hook can summarize `grep`.** Where its output decides a finding (a cross-file check,
  a reference count), call `/usr/bin/grep`: through the rtk hook,
  `grep -n "glob\|st_mtime" monitor/replays.py` printed the `def` lines and `[+32 more]`, while
  `/usr/bin/grep` showed the four lines the check needed (measured 2026-10-19).
- **And it shortens `git diff`.** A bare `git diff` becomes `rtk git diff`, which drops the
  context lines and cuts hunks to `... (N lines truncated)`; `git -P diff` is left alone, so every
  diff a launch prompt writes out is `git -P diff`. Measured 2026-10-20 (rtk 0.42.3, two rounds of
  one branch): 10 agent diffs lost 21 to 210 lines each, and `rtk rewrite 'git -P diff A...HEAD'`
  exits 1, its answer for a command it leaves alone.

## Stale copy

**Phase A checks the loaded skill and its source in separate calls.**

**Codex.** Resolve the path used by the session and read `metadata.version` from the resolved
file. Compare it with `metadata.version` in the published skill from the marketplace's release
commit (or a ref verified against that commit).

```bash
realpath -e -- "{SKILL_DIR}/SKILL.md"
git -C "<marketplace repo>" show "<published ref>:plugins/codereview/skills/codereview/SKILL.md"
```

Record the resolved source and both versions in the Cost footprint. If either read fails,
say the source comparison was incomplete. When the link targets an outdated checkout, report
the mismatch and ask the user to point the installation at a versioned copy of that published tree.
For that repair, use `git archive` on the published plugin tree, verify the extracted copy
against the tree before repointing the link, and leave the shared checkout untouched.

**Claude Code.** Read the two versions with plain `grep` and the path spelled out: the loaded one,
`/usr/bin/grep -m1 '^  version:' {SKILL_DIR}/SKILL.md`, and the install record,
`/usr/bin/grep -B2 -A8 'codereview@' ~/.claude/plugins/installed_plugins.json | /usr/bin/grep -E 'installPath|version'`.

- **Packed into the turn-1 chain, they were lost.** Over 26 `sdd run` REVIEW phases under
  `claude -p` (2026-10-19 to 2026-11-02, 2.23.2 to 2.27.23), the chain came back "This Bash command
  contains multiple operations… require approval" 21 times, and 19 phases never read the
  `installPath` again. One report wrote "carregada do cache instalado" three rounds running without
  that read.
- **No single part is the trigger.** Near-identical chains passed in other phases under the same
  `acceptEdits`. Alone, the record `grep` ran (2026-11-01, rc 0), while `sed` on a path under
  `~/.claude` was asked as an *edit* of a sensitive file. The `SKILL.md` `grep` was not observed there.
- **A refused read is re-run alone, as the secrets pre-scan is.** If it still cannot run, the Cost
  footprint says `installPath not checked` and names no source.

Read the rest when Phase A finds `{SKILL_DIR}` outside the `installPath` that
`~/.claude/plugins/installed_plugins.json` records. The copy outside can be older or newer, so
compare the two versions first, the one Phase A read and that record's `version`
(`printf '%s\n' <loaded> <installed> | sort -V | tail -1` prints the newer).

**Loaded copy older than the installPath:** the session loaded the skill before a
`claude plugin update`.

- Compare the two `SKILL.md`, not the folders:
  `/usr/bin/diff {SKILL_DIR}/SKILL.md <installPath>/skills/codereview/SKILL.md`. A `diff -rq` of the
  two skill folders differs on every release of this skill, because the `version:` line of
  `SKILL.md` moves with it, so it cannot tell a stale instruction from a newer reference.
- Call `diff` by its absolute path. A hook that rewrites shell commands can answer for it: measured
  2026-10-19, `diff` through the `rtk` hook printed `[ok] Files are identical`, rc 0, for the 2.21.2
  and 2.23.0 `SKILL.md`, four hunks apart, while `/usr/bin/diff -q` printed `differ`, rc 1. Read as
  identical, the review would have run the 2.21.2 instructions.
- Only the `version:` line differs: set `{SKILL_DIR}` to the installed skill folder and go on. The
  instructions in context are the installed ones, and the rest (the agents' contracts,
  `detection-passes.md`, `scan_secrets.sh`) is read by absolute path from `{SKILL_DIR}`. Take the
  Cost footprint's version from the installed `SKILL.md`, since Phase A read it before the switch,
  and say there which copy the session had loaded.
- Any other line differs: the instructions in context are not the installed ones. Read each hunk.
  None changes a step (a command, a phase, a gate, a threshold, an agent's contract or launch
  prompt) — they reword, re-date a figure in a rationale, or point at a file this review never
  reads: set `{SKILL_DIR}` to the installed folder, go on, and list the hunks in the Cost footprint.
  A hunk that changes a step: follow the installed text, not the loaded one. The hunk and every
  section it points to, read from the installed folder, are that text (the lines around it are
  equal); with hunks in several phases, Read the installed `SKILL.md` whole. Go on from there, list
  the hunks in the Cost footprint, and say in the closing report that `/reload-plugins` can make the
  next run load the installed copy, which checks again. Measured 2026-10-30
  (PR #11, round 2): with 2.27.18 installed, after a `/reload-plugins` typed while the agent was
  mid-turn and delivered to it as a queued message, the round still loaded `…/codereview/2.27.17/`,
  two step hunks apart; it followed the installed text and closed at grade A one round later.
- Measured 2026-10-18 and 2026-10-19, three sessions that went on from the installed folder: one
  line apart (2.18.4 loaded, 2.19.0 installed: the agents read the 2.19.0 contracts and the pre-scan
  reported `scanned`), four hunks apart with no step (2.20.0 and 2.21.2: grade A), and seven hunks
  apart with one step (2.20.0 and 2.22.0: that step gave the round its only MEDIUM).

**Loaded copy newer than the installPath:** `claude plugin marketplace update` caches the
marketplace's current version of every installed plugin, but only a `claude plugin update` that
names the plugin writes it in `installed_plugins.json`. `/reload-plugins` then loads the cached
version, while a session started fresh loads the `installPath`.

- Do not switch to the `installPath`. It is the older text, and the rules above would trade the
  instructions in context for it.
- Check that the loaded copy is the one the marketplace publishes, by the exit status:
  `/usr/bin/diff -rq -x .git -x .in_use -x .orphaned_at -x __pycache__ {SKILL_DIR}/../.. <installLocation>/plugins/codereview`,
  with the `installLocation` that `~/.claude/plugins/known_marketplaces.json` records for the
  marketplace named in the cache path. rc 0: go on with `{SKILL_DIR}`, put both versions in the
  Cost footprint (`loaded 2.25.2 = marketplace, installed 2.19.0`), and say in the closing report
  that `claude plugin update codereview@<marketplace>` aligns the record; running it is the user's
  call. An `.orphaned_at` in the loaded folder changes nothing: it says only that the record does
  not name that folder.
- rc 1: read the clone's `version:` line. Newer than the loaded copy: the marketplace moved past
  both, so go on with `{SKILL_DIR}`, the newer of the two on disk, and put the three versions in the
  Cost footprint. The same version with other files: the cached copy was edited, so list the files
  and ask the user before going on.
- Measured 2026-10-20 (a plan review): loaded 2.25.2 with 2.19.0 installed,
  recorded on 2026-10-18 by the last `claude plugin update codereview`. That afternoon another
  session ran `claude plugin marketplace update`, then `claude plugin update` for another plugin:
  2.25.2 entered the cache in the same second as new versions of three other plugins, and only the
  named one reached the record. Afterwards each of the 17 plugins installed from that marketplace
  had its current version cached, and three of them, this one included, were not in the record.
  `/reload-plugins` in the reviewing session loaded 2.25.2; a `claude` started 55 minutes later
  loaded 2.19.0 and wrote `.orphaned_at` in the 2.25.2 folder one second after it started. The
  2.25.2 folder matched the marketplace clone (rc 0); 2.19.0 differed from it in `SKILL.md` and five
  references the agents and Phase C read. Followed to the letter, the older-copy rule would have run
  the review on 2.19.0, twelve releases back.

## Docs this session wrote

Read this when a changed DOCS file was written by this session, by you or by a pipeline you run or
follow (a headless phase such as the `sdd run` DOCS phase, a writer agent you launched), or by the
earlier session whose handoff you continue, and makes factual claims (paths, counts, names,
versions, licenses, what a source can or cannot answer). Phase C step 7 is yours, so on your own
file it is a self-review; on the pipeline's, nobody else reads it: its own review ran before that
phase, and step 7 checks the doc against the diff, not against code the range leaves out.

- Send it to a Phase B agent in the same batch, launch prompt unchanged, with category
  `DOCS (written this session; evidence: <path or none>)` — also when Phase B otherwise runs inline
  (≤3 CODE files). The agent's contract says what a DOCS file gets.
- **Records written from one template go in one agent per kind.** Bug records, scenarios and
  charters that share a template and their evidence go in one launch, one `File:` line each, not
  one agent per file and not the cap of 3 of CODE grouping: the agent reads the template once and
  checks every record against the same evidence. Measured 2026-11-11 (codereview 2.27.36, the
  records of a QA cycle): 7 bug records in one agent came back with `END_OF_FILE_REVIEW`, 9 files
  read in full, 2 findings and 4 tool calls; 8 scenarios, 5 charters and 2 QA docs in another came
  back with it, 17 files read in full, 6 findings and 3 tool calls. The largest measured batch is
  those 15 files.
- **The evidence is the measurement's saved output, not its script.** The agent's contract forbids
  running the project's commands, so a script path checks nothing: save each measurement's stdout
  to a file (`script > out.txt`) and pass that file, with the script beside it only as how the
  output was made. The same holds for a fact read in an exploration (the state at one message):
  save what it printed. A claim of absence ("none in X") needs its zero printed: a tally has no
  row for a zero (a Python `Counter` prints none), and a missing line proves nothing to a reader.
- Measured 2026-10-23 (PR #75): with the two measurement scripts as evidence, the
  agent answered "there is no saved output" and left three claims of a protocol note (833
  appearances in 97 replays, a `[1, 376]` example, a one-annotation-per-target example)
  `needs reproduction`. Same doc and launch prompt, only the evidence swapped: the saved output
  checked all three, and a copy with the total changed to 834 came back MEDIUM (`"833 aparições"
  does not match the saved measurement`; its per-count rows add up to 833). Both runs saw that
  "none in the transient ones" rested on a missing line, and the claim from an unsaved exploration
  came back `needs reproduction`.
- **Every evidence file exists before the launch.** A fix that adds a claim needs its own saved
  output for the next round, and a path the prompt names but the session writes after the launch
  races the agent's read. `ls` the evidence list before launching: a missing path exits 2 and
  names itself. Measured 2026-10-23 (PR #77): round 1's fix added a sentence (two
  replays gained a section) with no saved output; round 2's prompt named `secoes.out.txt` before
  it existed, and it was written just after the launch, in time only by luck.
- **Read each evidence file before the launch, too.** A command that fails inside a pipe still
  leaves a plausible line, and the agent checks the doc against it. In zsh, `git show $ref:path`
  reads the `:c`, `:h` or `:t` after `$ref` as a modifier: brace the name, `"${ref}:path"`.
  Measured 2026-10-25 (PR #107): `git show $ref:conhecimento/decks/x.md | wc -c`
  sent `5a42767^onhecimento/…` to git, which failed, and the evidence file said `5a42767^: 0` for
  a page of 20708 bytes; braced, it said 20708 and 22391.
- **An `rc=` line saved after a pipe is the last command's status, not the script's.**
  `script | tail -5; echo "rc=$?"` writes the `tail`'s 0 even when the script failed, and the
  agent reads that `rc=` as the measured result. Save the script unpiped, or read its own status in
  the same line: `${pipestatus[1]}` in zsh, `${PIPESTATUS[0]}` in bash. Measured 2026-10-27 (zsh
  5.9, bash 5.2.21): a script exiting 3 piped into `tail -1` gave `rc=0` with `$?` in both shells
  and `rc=3` with the pipestatus forms. The same day, an evidence file of two mutant-runner probes
  recorded the `tail`'s `rc=0`, right only because the probes passed.
- **A "before → after" claim needs its before measured at the commit before the change.** A script
  that labels the code "as it is" as the before and patches the after in memory measures the after
  twice once the change lands on HEAD. Extract a commit from before the change
  (`git archive <sha> | tar -x -C <tmp>`), put that folder first on the import path, and save both
  runs as the evidence. Measured 2026-10-28 (PR #128): a doc said a zero floor in a
  score moved a replayed draft from B/R at pick 15 (13 cards) to W/B at pick 6. Re-run on HEAD, the
  measuring script printed its "as is" block identical to its "floor" block (W/B at pick 6 in both);
  on the archive of `3678343`, a commit from before the change, it printed B/R at pick 15, the doc's
  before.
- **A comparison across versions needs the same metric on each side, read in each version's code.**
  Evidence that matches the doc cell by cell does not show that a column means the same thing in
  every version: when the PR changes the code that measures (a path removed, a step added before
  the timer starts), read in each version where the measurement starts and ends
  (`git show <ref>:<file>`), and prefer a measure that starts at the same point in all of them, such
  as the wall-clock total over a partial time. Measured 2026-10-31 (PR #150, round 1):
  the agent checked every cell of a three-version table against the saved runs ("all match"), but
  the fix started its `JOGADA em` timer in `_em_fluxo`, after a subscription check, and the removed
  path started it in `perguntar`, before it; on the total time, the PR's headline went from −39% to
  −27%. A derived difference (total − partial) did not isolate the offset in round 2: it also
  carries the rest of the answer.
- **A measurement proves the code at the sha it ran on.** A "Medido" that vouches for a guard of
  today's code holds only if that guard was the same at the measurement's sha. Read it there
  (`git show <sha>:<file>`), pass that output as the evidence, and write the claim for what the old
  code checked. The DOCS agent reads the claim against `HEAD`, so this one is the orchestrator's.
  Measured 2026-11-09 (an IdP account script, the fix of a round's LOWs): a new docstring said every
  `ok` of a run against the dev IdP had passed through `deuCerto`, which now requires a JSON object;
  at `6f16d75`, the commit that recorded the run, `deuCerto` read only the status, so the run proved
  nothing about JSON. Caught before the commit, by reading the guard at that sha.
- **An agent's number that contradicts the doc is recomputed before it keeps its severity.** The
  agent reads the saved outputs by eye, so its range, count or ratio is a claim like the doc's.
  Recompute it from the same files, save that output beside the evidence, and only then edit the
  doc toward it or keep the finding. Measured 2026-10-31 (PR #150, round 2): a MEDIUM
  said a tail "varied from 1.8 to 4.4 s within one version"; recomputed from the saved runs, it went
  from 1.8 to 2.6 s on `main` and from 2.5 to 3.8 s on the fix, so the finding fell to LOW, and the
  doc said "compatible, not isolated" instead of adopting the wrong range.
- **The evidence of a pipeline's doc is the folder its phase saved, not your re-run.** A handoff
  or report a phase wrote cites the measurements that phase made, at the head it reviewed. Pass
  that folder, and each artifact a doc cites by its exact path: given only a parent folder, the
  agent reads the repo's own copy of a report, which may be stale. A re-run at a later head
  confirms neither a volatile value (a timing) nor one stamped with a head, and the agent reports
  the mismatch as a finding. Measured 2026-10-24 (a .NET rules engine, PR #20, round 1): with only
  the orchestrator's re-run at the PR head and the DOCS phase's folder, the agent of the kit
  REVIEW's handoff gave 3 LOW (a 12.8 s and a 22.7 s "without evidence", the re-run reading
  12.6 s, and a `TEST_CMD` "at 8a5c07d" against evidence stamped `7e2ae4a`), and another doc's
  agent the same 12.8 s; the REVIEW's folder held both values. Same launch prompt with that folder
  added: the 3 were gone, and the agent found a real LOW instead (anchors a later commit had moved,
  checked with `git show <head>:<file>`). In the same round an agent given the DOCS folder but not
  the report a doc cited counted 4 reasons in a stale copy under the repo, where the phase's report
  had 3.
- **A phase record ages with every commit after its phase.** A handoff or report a pipeline phase
  wrote (`20-handoff-exec.md`, `45-docs.md`, `50-pr.md`, an earlier round's review) describes the
  head that phase ran on, and each fix round makes some of its lines old again: its agent reads
  them against `HEAD` and finds them, round after round. In Phase C, findings whose only defect is
  a commit after the phase get one fix per record: a note at its top, stamped with its date and
  head, naming the commits after the phase and every value they changed that a reader could act on
  (an ADR's status, the head the PR carries, a count a gate reads). Leave the body as the phase
  wrote it: rewritten to the current head, it ages again at the next fix. A partial note is the
  next round's finding. Measured 2026-11-01 (a .NET rules engine, PR #22, rounds 3 to 5): round 3
  gave 5 of its 16 LOW on four phase records, 3 of them (`50-pr.md`, `45-docs.md`,
  `20-handoff-exec.md`) only because `537ffc8` and `74823a9` came after the phase; the fix added
  dated notes, and round 4 gave 3 LOW on the notes (a past tense for a head that was still the
  PR's, a count left outside the note, an ADR status the note did not name); with the notes
  completed, round 5 gave none on the records.
- **A sentence that confines a change to a list is a claim of absence about the rest.** "the
  split's section now opens at the cast (Replay22, 24 and 25)" says no other section moved. Save
  the per-item detail of everything that changed, not only the totals, so the agent can check the
  list. Measured 2026-10-23 (PR #77): the saved narration diff printed, beside the
  totals (26 lines in, 0 out), the other changed lines per file, and the agent saw two more files
  (38 and 32 lines) whose sections had changed too, a LOW; the totals alone would have left it
  nothing to check.
- Rounds that keep finding the next claim in the same doc: recommend removing the claim, not adding
  evidence. In the series below every added word became the next round's finding (rounds 3 to 6),
  and it closed when the fixes took text out.
- Measured 2026-10-18 (a .NET rules engine, rounds 2 to 7): the orchestrator had written a
  knowledge doc and a handoff; the agent launched by hand for them found every MEDIUM of rounds 2
  to 6 (2, 2, 1, 1, 1), and round 7 closed at grade A.
- Measured 2026-10-19 (the same engine, PR #10, round 2 over the kit's REVIEW): the kit's DOCS
  phase had rewritten a table cell of a knowledge doc and added a pointer to it, after the kit's
  own review. Sent to an agent as written this session, the doc gave the round's only MEDIUM: the
  cell left out a form the parser accepts (`FE_NUM_COLOURS` with `OP_GREATER_THAN`) and ended by
  calling any other operator an error, against a code file the range did not touch.
- Measured 2026-10-24 (PR #81): the branch's docs came from the session before the
  handoff, and no review had read them. Sent to agents as written this session, they gave round 1's
  only docs MEDIUM, `README.md:188`: a known-limitations line outside the diff's hunks that the new
  feature had made false; and 4 LOW.
- **A count next to a named example reads as that example's count.** "the ETB of X, 67 of the 619
  requests" says X made the 67, and a total that matches the measuring script does not check it.
  The agent can only infer from reading the script: in step 7, re-run it grouped by the entity the
  sentence names, and grep the range's diff for that name, since the same pairing can sit in a file
  no agent read. The sentence stays only if the group holds the number; otherwise the count goes on
  the category and the name stays an example ("a trigger of the card itself, e.g. X: 76 of 619").
- Measured 2026-10-21 (a two-commit range): the totals matched the script (619, 129,
  53, 76, 67), and the DOCS agent raised the log entry's "67 of 619" on one card as an inference,
  `needs reproduction`. Grouped by source card, the 76 came from 15 cards (21, 11, 10, 6, 6, …) and
  the named card had 12 target requests in all; the name grep found the same pairing in a test
  comment ("74 times in the replays"), a TESTS file no agent reads on a full review.
- **A state that lasts less than one sample is not measured by polling.** A claim that something
  holds for a moment (a temporary server, a lock between two writes, a retry window) is checked
  against the evidence's timing before it is kept: a loop whose sample costs more than the window
  prints the transitions around it and never the state, and that absence reads as proof either way.
  Take the source's own timestamps (its log, an audit trail) as the evidence and write the claim for
  what they show; a polled result goes in with the sample cost next to the window. The DOCS agent
  checks the claim against the saved output, not the output against its timing, so this one is
  yours while saving the evidence.
- Measured 2026-11-10 (a production runbook, the init of `postgres:17-alpine`): a loop of
  `docker exec … pg_isready` and two `docker logs` with a 0.1 s sleep printed `nao` at 77 and
  1359 ms and `pronto` at 1601 ms, never the temporary server. Its log had it ready at 35.374 and
  asked to shut down at 35.469, a 95 ms window, and the `exec` plus the sleep alone cost 176 ms per
  sample on that station. The doc's sentence (`pg_isready` answers yes to both servers) was rewritten
  to state only what the log showed.

## Several repositories

Read this when `$ARGUMENTS` names more than one repository ("nos repos", "both repos") or one that is
not the session's working directory (a worktree, another clone), or when the handoff the review
answers to lists them. The session's working directory is only one of them, and its
branch can be the smaller part. Measured 2026-10-16 (REP-929): the session ran in the API repo, whose
branch held 5 `.md` files; the code under review (a shell sensor and its test, a measurement script, an
HTML deck engine) sat on a same-named branch in a sibling repo. Reviewed from the cwd alone, the report
grades "A, no CODE files" and never reads the one HIGH.

- **Phase A once per repo**, each with its own base branch (here `origin/develop` and `origin/main`) and
  its own secrets pre-scan: a clean scan of one repo says nothing about the other.
- **One Phase B batch** for the CODE files of every repo. Each launch prompt names its repo and writes the
  diff command out (`git -P -C <repo> diff <merge-base>...HEAD -- <file>`), since `{REPO}` differs per agent.
- **One repo that is not the cwd is this case too.** The orchestrator's shell returns to the session's
  directory after every Bash call, so a `cd` does not carry over: start each call with `cd <repo> &&`
  or write `git -C <repo>`. Each launch prompt writes the diff out as above, gives absolute paths, and
  its `Repository:` line says the default directory is another checkout. Keep the `-P` next to the
  `-C`: rtk 0.42.3 rewrites `git -C <repo> diff …` (`rtk rewrite` rc 0, to `rtk git -C <repo> diff …`)
  and leaves `git -P -C <repo> diff …` alone (rc 1). Measured 2026-10-21 (a plan
  reviewed in a worktree): every Bash call came back with `Shell cwd was reset`, and the session's
  checkout sat at the merge base, where `git diff --stat b466869...HEAD` prints nothing. The 7 agents
  got `git -C <worktree> diff` without the `-P`, and the review held only because each read its file
  by absolute path.
- **One report**: the header lists each repo with branch → base, the head reviewed and its counts; the
  Overall Grade table gets one grade column per repo. A re-review names, per repo, the head it starts from.

## Folder without git

Read this when Phase A step 1 fails with `not a git repository` on the folder the user asked to
review: scripts that never had a repo. Stopping there reviews nothing, and `git init` inside the
folder writes a `.git` the user did not ask for. Build the range in the scratchpad instead. It is the
review's one write, and it stays outside the folder.

- **The git dir in the scratchpad, the folder as work tree:** `export GIT_DIR=<scratchpad>/review.git
  GIT_WORK_TREE=<folder>`, then `git init -q -b main` and a local `git config`: `core.fileMode false`
  (`/mnt/c` reports every file as 0777), `core.autocrlf false`, `user.name` and `user.email`. An empty
  root commit (`git commit --allow-empty`) is `{MERGE_BASE}`; a commit of the authored files, added by
  name so build outputs and downloaded material stay out, is `HEAD`.
- **Every git command carries the prefix:** Phase A, the secrets pre-scan, the docstring probe. The
  agents' shells do not inherit the orchestrator's exports, so the launch prompt's `Repository:` line
  says the folder has no `.git` and gives the prefix, and the diff command is written out with it, as
  in `worktree` mode.
- **A re-review round commits the fixes** to the same git dir and runs with `base=<previous head>`.
- Measured 2026-10-17 (codereview 2.17.0, Python and shell scripts plus an HTML deck in a Windows
  folder under WSL): three rounds of 6, 6 and 5 sonnet agents, each running its prefixed diff, and
  nothing written inside the folder.

## Path-scoped reviews

Read this when the user limits the review to paths (`-- dir/ file`, "only the skill folder", "without docs/"). Pass the pathspecs to every Phase A command and to the agent prompts' diff commands.

- **Exclusions go quoted, in long form:** `':(exclude)docs/qa'`. The short `':!docs/qa'` is unsafe in zsh: unquoted, `!` is history expansion.
- **A path list never goes through an unquoted variable in zsh.** zsh does not word-split: stored
  in a variable (`P="a :!b"; git diff -- $P`), the list reaches git as one bogus pathspec and git
  prints nothing. Write the paths out, or split them with `${=P}`. Measured 2026-10-19 (four files
  named in the scope): `git diff HEAD --stat -- $F` printed nothing, and the same `$F` handed the
  secrets pre-scan an empty diff; only its `empty input` error said so.
- **A file the user names is CODE, whatever its extension.** The classification lists only
  `{fileExtensions}`, so a named `.tex`, `.ps1` or config file would get no agent and no line in
  the report. Measured 2026-10-05: `paper/preambulo.tex`, named in the scope of a Python review,
  had no preset; reviewed as CODE, its one finding was settled from the build output (see
  *Runtime evidence*).
- **Empty output under an explicit path scope is an error, not "No changes detected".** Re-check the pathspecs (`git diff --stat {MERGE_BASE}...HEAD -- <paths>` without exclusions, `git log --oneline -- <paths>`) before stopping. Measured: a 32-commit scope came back as 0 commits from the unquoted form.

## Code inside docs

Read this when the focus names code that lives inside a changed doc: a plan or spec whose fenced
`awk`/`bash`/regex blocks are what the PR promises to ship. Also with no focus, when the diff has
0 CODE and a doc carries commands a later step runs: the Checks of a plan, the recipes of a spec,
the conditions of a handoff. Classified by extension, a docs-only diff is all DOCS, Phase B
launches no agent, and the report grades code nobody read.

- **The doc that carries the code is CODE**, the same rule as a file the user names
  (*Path-scoped reviews*). The other docs in the diff stay DOCS.
- **A long doc goes to more than one agent**, each with a line range on its `File:` line
  (`docs/x/01-plano.md (category: CODE, lines 1–505)`); the rest of the launch prompt stays
  verbatim. The ≤3-file inline shortcut does not apply here: inline, the main model reads the whole
  doc. A long CODE file split the same way needs Phase C to dedup by `{file, line}` across the
  ranges and to drop what an agent reports outside its own: the agent's contract binds it to the
  range (per-file-agent.md, *Scope*), and this dedup is the check that it held.
- **The range names the sections that bind it** (`lines 354–645; also 105–106, § Contexto`). Past
  ~600 lines the agent reads only the changed regions (per-file-agent.md), so a rule written
  outside its range comes back as a gap. Measured 2026-10-20: the agent of lines 354–645 of a plan
  reported the docstring rule missing in I3 and I4, which § Contexto, lines 105–106, already set
  for every new file.
- **A shell block a person pastes is proved by running that block, in each shell it runs in.**
  Extract it from the doc, not from a retyped copy; swap only its write for a dry run
  (`git push --dry-run`); and run one case per check it makes, with a stub on the `PATH` for a call
  only the target host answers. A "Medido" over a block with several guards covers only the guards
  a case exercised. zsh reads a letter after `$VAR:` as a modifier: in zsh 5.9, `a A c e h l q Q r
  s t u f g` all are, so `"$S:refs/heads/main"` reaches git as `<sha>efs/heads/main`, while bash
  5.2.21 keeps it literal. Brace the name: `"${S}:refs/heads/main"`. Measured 2026-11-09 (a
  production runbook): round 1's agents did not flag the `"$S:refs/heads/main"` of a fast-forward
  block; the block extracted from the doc, run under zsh with `--dry-run`, sent git a refspec without
  the `:`, and with `${S}` its four cases (one per check, two with a stubbed `gh`) passed in both
  shells.
- Measured 2026-10-13 (`j0ruge/sdd_agents` PR #247, codereview 2.14.1): a 10-file docs-only diff
  classified 0 CODE; the 1184-line plan, split into two ranges (`1–505`, `506–632 + 973–1184`),
  gave two sonnet agents with findings, one of them a confirmed MEDIUM.
- Measured 2026-10-20 (the plan of a TypeScript library, no focus, 0 CODE):
  reviewed as CODE, the plan gave round 1 its two MEDIUMs, both in Checks a later step runs. The
  `*.tgz` sabotage a Check should catch read 34/0 instead of 33/1, and a Check's floor was already
  met at HEAD, green before the increment it gates.

## Re-review rounds

Read this whenever `base=` names the head an earlier round reviewed (SKILL.md, *Re-review the fix*),
and when the user asks for rounds until a grade. These decide whether the rounds converge:

- **A series asked by grade (`até nota A`, `until grade A`) is review rounds with the fixes between
  them.** Each round runs as written, read-only, and ends in its report. Once every agent has
  returned, the session fixes the findings outside the review (the smallest change: *Ask the fixer*,
  below), commits the fixes, and launches the next round with `base=` the head that round reviewed,
  pasted from git. A finding left unfixed gets its verdict written where the next round's Phase C
  reads it, and a guard the fix adds gets a mutant (*The tests a fix adds*). The series stops at the
  stop rule (SKILL.md, *Re-review the fix*), an A with no MEDIUM, not an A that keeps a minor one;
  the LOW stay in *Consider Fixing* for the user to decide. A series asked to clear the LOW as well
  stops at the first round with no finding. Measured 2026-11-17 (a single-file HTML deck and its QA
  suite, codereview 2.28.5): round 1 gave about 15 MEDIUM and the pre-scan row of detection-passes.md
  6.10, *A base64 image*; rounds 2 and 3 one MEDIUM each, both in the fix of that row; round 4 none,
  with 8 LOW. The series' 14 mutants were all killed.
- **"The whole branch" sets the first round's range, not every round's.** The rounds after it run on
  the fixes (`base=`), as above. A condition that will close the series only on an A from a round over
  the whole branch (a stop hook, a `/goal` evaluator, a literal reading of the request) does not
  converge: fresh agents over the same files raise new MEDIUM and `behavior` findings every time, some
  already refuted by an earlier verdict, and each such round pays the whole fan-out again. When a
  condition like that rejects the close, stop and ask the user, with the measured cost of one full
  round (the `subagent_tokens` of its task notifications, summed); run another full round only on
  their answer, never on the hook's word alone. Measured 2026-12-18 (a TypeScript monorepo branch,
  codereview 2.30.4): round 1, over the whole branch, gave C, and rounds 2 and 3 C and B; round 4, over the fixes
  only, gave A, and a `/goal` stop hook rejected it for not covering the whole branch. Round 19, over
  the whole branch (158 files), launched 47 per-file agents and the sweep, at 144,792 to 222,183
  subagent tokens each, about 7.6M for the round, and graded B on new MEDIUM findings, two of them
  refuted in round 18. The user stopped the series after it had spent half a week's plan in one day.

- **A prose-only fix gets a verification round, not a full one.** On a re-review, each file
  `scripts/prose_units.py` marks `DOCS` or `DOC_ONLY` with at least one unit goes to a verifier
  agent that reads only the units around the changed lines, checks their claims against the code or
  the evidence and greps their identifiers in the project's docs (`references/verification-round.md`
  for when it runs and how it closes findings; `references/verify-agent.md` for the verifier's
  contract); every other file keeps today's flow. Declared limit: older drift outside the edited
  units is not sought; it is the first round's job. On such a fix the verifier stands in for the
  code agent and the sweep that *The clean round covers the head it read* asks for. Measured
  2026-11-15 (a .NET rules engine, PR #30, rounds 3 to 6): four full rounds and 16 agents took the
  Documentation row from B to A, the r5 MEDIUM sat in a bullet whose last sentence r4's fix had
  rewritten while its first still said the opposite, and the r4 MEDIUM lay outside the edited
  units, where a verification round would not have looked.
- **`base=` is pasted from git's output, never retyped.** The head a round starts from was printed
  turns earlier, and a full sha rebuilt from memory names no commit. Take it from
  `git rev-parse <short sha>`, or the short sha as `git log --oneline` printed it, and paste that
  string into Phase A and into every launch prompt. Measured 2026-10-25 (PR #107,
  round 3): one prompt's diff command carried `0fe9e979ecdf…`, while `git rev-parse 0fe9e97`
  gives `0fe9e97adcfed…`; that agent reviewed the right range only because its `Merge base:` line
  had the short sha.
- **The agents never see the earlier reports.** A finding a previous round dismissed with a written
  reason can come back with no new evidence — measured 2026-10-03: the same unreachable "partial
  batch" finding in rounds 2 and 3. Answer it by citing that verdict; it does not count against the
  stop rule. New evidence (a case the earlier reason did not cover) reopens it. Only a verdict written
  per part can be cited: a part of a multi-part finding dropped without one comes back as new
  (report-template.md, *Findings Table*).
- **A finding that asks for the inverse of the fix under review gets a verdict, not an edit.** The
  sibling of the bullet above: the agent reads the text the fix left, not the finding that shaped
  it. A re-review range is the previous round's fix, so in Phase C, before accepting a finding, read
  the range's diff over its lines: a suggestion that puts back what a `-` line removed, or takes out
  what a `+` line added, undoes what the last round accepted. Editing again makes the text oscillate
  between the two forms, and each round finds the defect of the form it left. Decide between them by
  what the sensor or the case proves, write that verdict under the Findings Table, and add it where
  the next round's orchestrator reads (a handoff's verdict table), for that round to cite; it does
  not count against the stop rule. Removing a claim, as *Docs this session wrote* advises, is one
  such fix: the next round may ask for it back. Measured 2026-10-20 (the plan in
  *Code inside docs*): round 29's fix (`1ae5181`) required `COPY vendor/ vendor/` "exactly and
  without options", a clause only a `COPY --from=…` case proved; round 30 (`base=8c788d6`) gave it a
  LOW, and its fix (`5734ee4`) dropped the clause; round 31 (`base=1ae5181`) gave a LOW asking to
  put it back, since `--chown` and `--link` were now undefined. A verdict closed it: the two-stage
  case already fixes that `--from` does not count, and the other options do not change where the
  `COPY` reads from, so whatever the executor writes passes right or fails loud. The series stopped
  there, with A in every row.
- **While agents or a background test run read the tree, it is theirs.** Compare with another ref by
  `git show <ref>:<file>` or `git diff <ref> -- <file>`, never `checkout` or `stash`: a one-second
  `git checkout main` mid-round (2026-10-03, to check whether a lint warning was pre-existing) voided
  a full suite run and forced every finding to be re-checked against the branch.
- **Rounds over uncommitted fixes need a snapshot of what each round reviewed.** `base=<head>`
  assumes a commit per round; when nobody asked for commits there is no such ref, and `git diff HEAD`
  hands every round all the earlier rounds' fixes again. When a round launches, take
  `S=$(git stash create)` (empty output = clean tree: use `HEAD`): a commit object of the working
  tree that leaves the tree, the index and the stash list untouched. The next round writes
  `git -P diff $S -- <file>` out in each prompt, the sweep's too. Untracked files stay out of it, so a
  file new since `HEAD` diffs whole. Measured 2026-10-18 (Python, rounds 3 and 4 over uncommitted
  fixes): scratchpad copies of the reviewed files and `diff -u <copy> <file>` in the prompts did the
  same job. Measured 2026-10-19 (Python, rounds 2 and 3 over uncommitted fixes): one `git stash
  create` taken before the fixes was the base of both rounds, and `git stash list` stayed empty.
- **A fix folded into the reviewed commits takes `base=` off the branch.** `git commit --fixup`
  with `rebase --autosquash` (or an `--amend`) rewrites the commit the last round reviewed: its
  sha is no longer an ancestor of `HEAD`, and `{base}...HEAD` diffs from their merge base, the
  base branch, so the round reviews the whole branch again. Before the round, run
  `git merge-base --is-ancestor <base> HEAD`; on rc 1, write the two-dot tree diff
  (`git -P diff <base> HEAD -- <file>`) out in every prompt and use it in Phase A's steps 5–8,
  the secrets pre-scan included. Measured 2026-10-23 (PR #77): after the fixup,
  `git diff --stat 4f682e1...2bd9a7c` gave 6 files, +181/−47 (the branch), and
  `git diff --stat 4f682e1 2bd9a7c` 2 files, +7/−6 (the fix); the round over the two-dot range
  sent the two docs to one agent and came back clean.
- **A rebase onto the updated base between rounds needs the rebased head as `base=`.** It takes the
  reviewed sha off the branch too (`--is-ancestor` rc 1), but here the two-dot diff from it is not
  the fix: it carries the base's new commits, inside the same files when the fix touches them, so
  the file list does not show them. Right after the rebase, before the first fix,
  `git rev-parse HEAD` is the rebased copy of the reviewed head: the next round's `base=`, with the
  usual three-dot range. Measured 2026-10-24 (PR #81): rebased over a merged PR,
  `6652602` became `68d8139`; `git diff --stat 6652602 daf045e` and
  `git diff --stat 68d8139 daf045e` listed the same 12 files, +160/−45 against +153/−44, and
  `git diff --stat 6652602 68d8139` showed the gap: 2 files, 8 lines of the merged PR, both files
  the fix also edited.
- **A rewrite of the whole branch needs the rewritten copy of the reviewed head, and a search for
  the old shas.** `git filter-branch` or `git filter-repo` (to take a file or field out of the
  history before a push) takes the reviewed sha off the branch like a rebase, but the fixes may
  already sit on top, so `git rev-parse HEAD` is not the copy. Find it by subject
  (`git log --format='%h %s' <base-branch>..HEAD`: the copy keeps subject, author and author date),
  confirm `git merge-base --is-ancestor <copy> HEAD` (rc 0), and use it as `base=` with the usual
  three-dot range. A doc in the tree that cites an old sha (a checkpoint's Commit column, a plan, a
  handoff) now names a commit only the backup ref holds: search the tree for each old short sha
  before the round, since such a file is often outside the round's diff and no agent reads it.
  Measured 2026-10-25 (PR #112): a `filter-branch --tree-filter` over 27 unpushed
  commits turned the reviewed `fa5b44f` into `e1eb8a1`, and `base=e1eb8a1` gave the fix's 9 files;
  the search found the seven old shas of a checkpoint's Commit column, the round's cross-file LOW.
- **Reproduce between rounds, not during one.** A mutant that confirms a `needs reproduction` finding
  (detection-passes.md, 6.12) edits a file: run it after every agent has returned, against the
  related test files, and restore the file before the next launch (`git status --short` empty).
  When the related tests need only a few files, mutate a copy instead: the module and its tests
  copied to the scratchpad take the mutants while agents still read the tree, which never changes.
  Measured 2026-10-19: 9 mutants of a Python module on such a copy, all killed, and `git status`
  as before.
  In Python, run each mutant with `-X pycache_prefix=<new empty dir>`: a mutant that
  only moves a block keeps the file size, and in the same second as the previous one the
  interpreter reuses that one's `.pyc` (it checks mtime in whole seconds and size). Measured
  2026-10-05: a mutant "passed" that way and failed once the cache was isolated. Not the
  `PYTHONPYCACHEPREFIX` variable: `-I` ignores every `PYTHON*` variable, so it is dropped in silence
  (measured 2026-10-17: `sys.pycache_prefix` was `None` and the `.pyc` landed next to the source).
- **Copiar o fonte não isola os artefatos do mutante.** Em Cargo, um `CARGO_TARGET_DIR`
  compartilhado com o checkout pode trocar o executável público mesmo que o fonte original
  permaneça intacto. Use um target dedicado ao laboratório (`--target-dir`), sem publicar
  os binários desse laboratório como controle. Um build `fresh` com exit 0 não comprova a
  identidade do arquivo executado: registre o hash do controle antes, o executável de cada
  variante e o hash restaurado depois. Uma restauração por cópia usa um controle previamente
  validado, não um arquivo escolhido apenas pelo nome. Esse isolamento não transforma erro
  de compilação em mutante detectado; a regra abaixo continua valendo.
  Medido em 2026-11-12, Cargo 1.97.0: após o build da cópia no target comum, o executável
  imprimiu MUTANT e o build original `fresh` continuou imprimindo MUTANT; com target separado,
  o mutante imprimiu MUTANT e o hash do controle permaneceu igual. O mesmo tipo de troca
  havia sido observado num binário GPUI. [Configuração oficial do target](https://doc.rust-lang.org/cargo/reference/config.html#buildtarget-dir).

- **A mutant that does not build is not a kill.** A broken build exits non-zero like a red test, but
  prints neither of the runner's summary lines (`Passed!|Failed!`), so a filter on them stays mute. Write the
  mutant as an exact text replacement that occurs once and must change the file, keep every symbol it leaves in use,
  and filter compiler errors too (`error CS`, `error TS`, `SyntaxError`, `IndentationError`). pytest
  sums up a module that fails to import as `1 error in 0.25s`, with no `failed`: that is a broken
  build, and a mutant that deletes a block's only statement leaves one (write `pass` in its place).
  Measured 2026-10-19: such a mutant was first counted killed. Measured 2026-10-17 (.NET,
  warnings as errors): a regex over a C# line split an interpolated string at its `;` (CS1002), and
  `throw;` left `catch (… e)` unused (CS0168); the filter printed nothing for the three mutants.
  Rewritten (`throw new InvalidDataException(e.Message, e)` for the last), they turned 1, 2 and 1
  tests red. Assert "once" and "changes" before writing: a later round's fix moves or repeats the
  anchor (measured 2026-10-18: `except FileNotFoundError:` appeared twice after one, and the assert
  stopped the run before any file was touched).
- **A mutant run under a name filter is not a survivor.** `vitest -t`, `pytest -k` and `--filter`
  run only the cases whose names match, and the case that kills the mutant may be outside them. Run
  the whole related test file, with a case at the boundary the mutant moves. Measured 2026-11-09 (a
  shell backup gate, vitest): a `/59` in place of `/60` in the age in minutes survived under
  `-t "backup ok"`, and died without the filter once a case at 1 h was in the file; below 59 minutes
  the two divisions give the same number.
- **Ask the fixer for the smallest change that closes the finding.** A new mechanism is new surface
  for the next round. Measured 2026-10-05, twelve rounds over ~670 lines: 8, 16, 13, 15, 9, 4, 5, 2,
  4, 4, 1, 0 findings; the atomic write one round asked for brought 4 of the next round's 15. With
  "a test, a docstring or one line before a new function" in the fixer's prompt, the curve fell
  15 → 9 → 4. Closing the finding is not applying the reviewer's suggestion: a suggestion that
  weakens the sensor is declined with a measurement (`[0-9]` in an id regex would have let a
  Unicode-digit id vanish silently instead of failing as unknown).
- **The fix list the orchestrator writes is prose too.** A user-facing message or a state guarantee
  spelled out in it is implemented literally and becomes the next round's top finding. Measured
  2026-10-14, a bash refresh tool over four rounds (1 HIGH/11 MEDIUM → 1/2 → 0/1 → 0/0): "staging
  nao foi tocado", prescribed for any client exit code above 3, came back HIGH, because ssh also
  returns 255 when the connection drops after the remote command started; "the previous pointer
  survives a failed write" came back MEDIUM, because `rollback` then trusted the stale pointer. Name
  the property ("say only what is known"), not the wording, and ask the fixer what the user does next
  on the path it changed. The round after that came back 0 HIGH / 0 MEDIUM once its two MEDIUM
  claims were reproduced and refuted.
- **A note that records a 6.10 fix is in the next round's diff.** Describe the flagged line in
  words, never between backticks: the pre-scan reads the note as it read the flagged line
  (detection-passes.md, 6.10, *The record of a 6.10 fix*). Measured 2026-11-05: the
  round-1 note that quoted the old form was round 2's only pre-scan row.
- **A text finding in code converges when the sentence is true on every path, or leaves.** A
  warning, a comment or a docstring is a claim, as a doc sentence is: fix it by saying what holds on
  each path that reaches it, the silent one included, or delete it. A rewording that is true on the
  path the finding named comes back on the next path. Measured 2026-10-19 (twelve
  rounds whose LOW count fell from 9 to 2): the doc tail closed when the sentence named the case
  with no warning (a log with no time leaves the file at its time of writing, silently), and the
  next doc round came back with no findings; a warning that said the files kept "the time of
  writing" was false on the path where the folder had stored another date (ext4 clamps the year 3000
  to 2446) until it said only that they did not get the end time.
- **A fix that writes "measured" measures the exact line it writes.** A claim measured on half of a
  recipe vouches for the other half by proximity, and the next round reads the half nobody ran.
  Measured 2026-10-16, rounds over a plan reviewed as CODE: round 2 timed the wait
  (`timeout 590 tail --pid`) and wrote "measured" next to the one-liner the plan prescribed,
  `l=$(mktemp) && nohup … &`; round 3 came back HIGH on that line, because `&` sends the whole `&&`
  list to the background, `l` is set only in that subshell, and the log read `log=[]`
  (`bash -c 'l=$(mktemp) && true & wait; echo "l=[$l]"'` prints `l=[]`). Paste the line as it stands
  in the text, run it, and quote its output next to the claim.
- **Reflow prose by script, never by hand.** A fix that grows a wrapped paragraph invites a hand
  reflow, and a hand reflow joins two lines or drops a word that the next round reports. Measured
  2026-10-16: three hand reflows between rounds each left joined lines, and each came back as a LOW;
  the script below closed it, and was reused on 2026-10-17 for a shell header past 100 columns. It
  keeps every backtick span whole, and every other span `keep` names, and fails unless the words
  before and after match:

  ```python
  import re, textwrap
  def reflow(par: str, first: str = "- ", rest: str = "  ", width: int = 100,
             keep: tuple = (r"`[^`]*`",)) -> str:
      glued = " ".join(par.split())
      for pat in keep:  # spans no line break may split: code spans, tokens a parser reads
          glued = re.sub(pat, lambda m: m[0].replace(" ", "\u00a0"), glued)
      out = textwrap.fill(glued, width, initial_indent=first, subsequent_indent=rest,
                          break_long_words=False, break_on_hyphens=False).replace("\u00a0", " ")
      assert out.split() == first.split() + par.split(), "the reflow changed the words"
      return out
  ```
  Reflow the paragraph, not the lines the fix wrote: from the first changed line to the end of the
  paragraph or list item. A span that stops at the last line written leaves a short line where it
  meets the old text, and that line is the next round's LOW. Measured 2026-10-27
  (`docs/monitor.md`): the fix reflowed its own six lines of a list item, and the last came out at 52
  columns before the untouched text; the next round gave it a readability LOW. Reflowed one line
  further, it ended at 20 columns; reflowed to the end of the item, 18 lines, the round after came
  back clean.

  Three inputs the script takes on trust. **The width** comes from the paragraph's typical full
  line, never from its longest: the longest is often the line the fix just grew. Measured 2026-11-08
  (`docs/knowledge/tooling.md`): the paragraph's lines measured 110, 174, 108, 96, 50, 106, 101, 98,
  101 and 101 columns, the 174 being the line the fix had lengthened; a width taken from that
  maximum folded the 10 lines into 7 of up to 168 columns, the file went back with `git checkout`,
  and width 109 matched it. **A token a parser reads** goes in `keep`, like a code span: in a
  `TODO.md`, `textwrap` left `RESOLVED` at the end of one line and `by 18c370d.` at the start of the
  next, and the repo's `check-todo.sh --check` still printed `ok`; adding
  `r"RESOLVED by [0-9a-f]{7,40}"` to `keep` holds the token on one line. **The paragraph** is found
  by an anchor that occurs once, asserted (`assert text.count(anchor) == 1`): in a `KAIZEN_LOG.md`
  whose entries open alike, the first match for the new entry's first line was an older entry, which
  came out unchanged only because it was already wrapped at its own width.
- **Rename identifiers by syntax position, never by `sed`.** A naming finding is the fix that
  touches the most lines, and a text substitution also rewrites strings, comments, attributes
  (`x.name`) and keyword arguments (`f(name=…)`). Rename the `ast.Name` and `ast.arg` nodes of the
  function that binds the name (the `NAME` tokens, for a name unique in the module), and refuse a
  new name the function already uses. Read the source with `io.StringIO(src).readlines()`:
  `str.splitlines()` also breaks on `\x0c`, `\x85`, `\u2028` and other separators that are not line
  ends for Python, so its line numbers drift from the AST's and tokenize's. `col_offset` counts
  UTF-8 bytes: replace in the encoded line. Then prove the diff: the two token streams have the same
  length, and every token that differs is a `NAME` changed by a pair of the map, counted per pair.
  Measured 2026-10-18: a `cli.py` with one `\u2028` in a string literal gives 5633
  lines to `splitlines()` and 5632 to the AST, and round 4's tokenize renamer stopped with
  `StopIteration` until the lines came from `StringIO`; round 10 renamed 54 locals in 7 files this
  way (182 occurrences, every one a `NAME` of the map) and the suite stayed green.
- **A count in CLAUDE.md that an agent calls stale is checked in the file.** The agents cite the
  value from the start of the session: measured 2026-10-05, four rounds flagged "CLAUDE.md says 1284
  tests" while the file, updated by each round's commit, already said 1336, 1352, 1362 and 1363.
  `grep` the current file before keeping a docs-drift finding.
- **The tests a fix adds get no agent, unless they are contract tests.** On a full review Phase B
  sends TESTS only on a test-quality focus, or as `TESTS (contract)` when they read repo files by
  path (runtime-routing.md), so the round after a fix grades Test Coverage on test files nobody
  read. Back that grade with one mutant per guard the fix added, and per branch of code it moved or extracted
  (to fit a size cap, say), run against its tests (*Reproduce between rounds*; 6.12, *One case for
  two guards*), and give the mutant count in the Test Coverage row. A move adds no guard, so nothing else asks
  whether a test reaches the moved branch. Measured 2026-12-18: a fix moved a query's filter out of
  a 556-line adapter; a mutant that changed one status in the moved branch passed the whole
  integration suite (56/56), because the route tests used an in-memory double with its own copy of
  the filter, and one new integration case killed six mutants of that branch. Measured 2026-10-17:
  round 2 diffed 14 new test files (788 lines) and launched no agent for
  them; the 24 mutants run after round 1's fixes and the 12 after round 2's, all killed, were what
  the two A grades stood on. A mutant killed on one machine proves the guard there only. When the
  test builds the defect from what an installed tool prints, confirm the tool prints it on each
  platform the suite runs on, or send the test to an agent with the code it guards
  (detection-passes.md 6.12, *A defect the installed tool must print*). Measured 2026-11-24 (round 2
  over a fix to a `rev-parse` read): the fix's mutant died on git 2.43; Git for Windows 2.56.0 gave
  rc 0 and no warning, so the same mutant would survive there, and the test reached an agent only
  because the session grouped it with the module.
- **A CSS fix has no guard to mutate: measure it.** A style fix (a color, a selector, a size) adds
  no branch for a mutant to kill, and a unit test of its value is a change detector. Back its grade
  with two readings in a headless browser, over builds of the head the last round reviewed and of
  the fix: the element's `getComputedStyle` before and after, and the bounding box of the pixel
  difference between full-page screenshots, which must enclose only what the fix named. Measured
  2026-10-30 (PR #13, round 2): the chip label went from `rgb(168, 168, 179)`
  to `rgb(108, 108, 128)` and the focused action from `rgb(197, 48, 48)` to `rgb(155, 44, 44)`; on
  six screens (three pages at 1440 and 390 px) the difference box was 27×10 px around the label,
  with the page sizes unchanged.
- **Code this session wrote goes to an agent, as a doc does** (*Docs this session wrote*): a fix
  round's code or the change itself. With ≤3 CODE files the inline shortcut has the orchestrator
  grade its own code: send those files to Phase B agents, launch prompt unchanged. Measured
  2026-10-19 (rounds 2–4 over a two-file Python fix): the agent found each round's only
  MEDIUM — a cached JSON body without `log` that crashed every later run, a `break` that left the
  older items unreachable — and a test written first went red on each. Measured again 2026-10-21 on
  the change itself (PR #49: three CODE files the session wrote, reviewed inline, only
  the docs sent to agents): Codex then raised a P2 in `descricao.py` ("Include costs for cards
  without rules text"), accepted and fixed in `c21197f`.
- **The clean round covers the head it read, and nothing committed after it.** The fix for the last
  LOW, be it a docstring, a comment or one reworded message, is a new head: the series closes on a
  round over it, with the code agent and the sweep (the bullet above), not on the round before it.
  Measured 2026-10-19: the round over a two-line comment commit came back with a LOW
  in a comment the branch had written two rounds before (a 2 s resolution claimed for exFAT), which
  both earlier rounds had read without raising.
- **A line older than the branch is not the round's.** The per-file agent reads the whole file, so a
  round over a two-line fix also reports code the branch never touched. In Phase C, blame the
  finding's lines (`git blame -L <a>,<b> -- <file>`) and test that commit against the branch's base
  (`git merge-base --is-ancestor <sha> <branch base>`; rc 0 means it is older). Report it labeled
  `pre-existing (not introduced by this branch)`: it does not count against the stop rule, and the
  user decides whether it is fixed here or goes to the tracker. A line outside the round's diff that
  the branch wrote is the branch's own and counts. Measured 2026-10-19: the
  comment-commit round above also raised a mistyped `--log` that read as "nothing new" at
  `arquivar.py:229`, written by `5a941e7d`, an ancestor of the branch base (`--is-ancestor`: rc 0).
- **A doc that describes what the series changed belongs to every round.** Step 7 reads the docs in
  the round's CHANGED_FILES, and a re-review range holds only the last fix, so a doc whose clean
  round came before the series added a warning is never read again. In each round, grep the docs for
  every user-visible message or path the series added or changed since that doc's last clean round;
  a doc you then edit goes to an agent (*Docs this session wrote*). Measured 2026-10-19:
  `docs/monitor.md` had its clean round before the date re-read and its warning
  existed, three rounds passed without it, and writing the missing sentence exposed the warning text
  that was false on one path (*A text finding in code converges*, above).
- **A fix to an amended decision greps every place that cites it.** A plan names a decision
  (`P10`) in each section that applies it, and a fix that rewrites it where the finding pointed
  leaves the other citations on the old text, for a later round to find. `grep -n` the decision's
  id over the doc before the fix is done, and fix every hit in the same commit. Measured 2026-10-20
  (the plan in *Code inside docs*): the fix to the amended P10 left three more places citing it.
- **A fix to a finding a round deferred rewrites every living sentence that calls it deferred.**
  The bullet above, with the finding's number for the decision's id. A pipeline's DOCS phase writes
  the deferral into the living docs (the backlog item, the mission's log entry, the roadmap, the PR
  body), and the fix that closes the finding makes each of those sentences false. Before the fix
  is done, `grep -n` the number (`r1 #5`) over them, and read the mission's own entry in each,
  where the deferral can be written without the number. Rewrite every hit in the same commit, the
  backlog item with the project's retire mark; a phase record keeps its body (*Docs this session
  wrote*). Measured 2026-11-07 (a .NET rules engine, PR #24): `95f040f` fixed round 1's LOW #5 to
  #12 and `efec10f` marked their `TODO.md` items `RESOLVED by`, but the `KAIZEN_LOG.md` entry still
  said those LOW had gone to the backlog, once next to the numbers (`3.5e r1 #5 a #12`) and once
  without them (``os LOW foram ao `TODO.md` e adiados``); round 2's agent gave it a LOW, and with a
  clause naming the fix commit in each place, round 3 gave none.
- **A test written for a fix asserts the guard's own message, and a finding about a future edit
  is LOW with a written verdict.** Two things kept the rounds from converging. A test that greps
  the output for a word the task's name also carries goes green when the guard never ran: assert
  the text of the guard's failure message, and that nothing was written. And an agent that reads a
  fix asks what would happen if someone later changed a default, a block or a flag that today has
  one value; that is a hypothetical, graded LOW, with the verdict (what the code does today, and
  where) written in the fix record so the next round's Phase C can cite it instead of grading it
  again. Measured 2026-11-12 (the branch in detection-passes.md 6.10, four rounds): the MEDIUMs
  went 30, about 30, 12 and 3. Round 2 stayed at round 1's count because the fixes' own tests and
  records were its findings; 3 of round 3's 12 were closed by a written verdict with no code
  change, and round 4 was the first to come back in single digits.

## Runtime evidence

Read this in Phase C when the reviewed code already runs (a cron job, a deployed service, a scheduled script), or calls a server that does and relies on its answer — a diff review cannot see behavior that only shows up on real data.

- Look for the latest 2–3 run outputs: the scheduler's output dir (e.g. `cron/output/<job>/`), the service log, the job's last status. Read them, don't summarize them from memory.
- Read the data the code writes or reads too — an audit trail, a telemetry JSONL, a state file — not only its logs: count its events by origin and time window. Measured 2026-10-05: a per-file LOW ("a new client would be miscounted, if it ever wrote events") became MEDIUM when the audit trail showed 6 real events from that client, and the same trail showed two test runs writing to production where the handoff declared one.
- A build's own outputs count too. When a finding is marked `needs reproduction` and the build has
  already left its outputs (a PDF, a `.log`, a `.blg`, a bundle), read them before asking for a
  rebuild. Measured 2026-10-05: a per-file "`extradate` may be an unknown biblatex option" was
  settled without writing anything: no "Unknown option" in the build log, the style file
  declares the option, and `pdftotext` of the PDF shows "2006a"/"2006b" in the reference list.
- A file operation on a mounted destination (drvfs `/mnt/<x>`, a network or cloud-sync folder)
  does what that mount allows, not what the test's `tmp_path` does. When a finding rests on one
  (`utime`, `chmod`, a rename, a lock), run it on a throwaway file in the real destination folder,
  then delete the file. It is a write outside the scratchpad: do it between rounds, and name the
  folder in the report. Measured 2026-10-19: a LOW `needs reproduction` on `os.utime`
  in the Google Drive copy became HIGH. `/mnt/g` answered `PermissionError [Errno 1]` (drvfs files
  owned by root), while `/mnt/j` and ext4 accepted it, so every copy to the Drive had failed since
  the commit.
- **A server the client calls runs as deployed, not as its source.** When the diff's behavior
  depends on that server's answer (a token rotation, a status code, a response shape), read the
  deployed build (the `dist/` in its volume, the image) and date it against the server repo's fix
  commits (`git log -1 --format=%ci <sha>`): the server's `master` can carry a fix its deployment
  lacks. Reads only, on hosts the session may read; for a host the user reserved, hand over the
  command. Measured 2026-10-30 (PR #11, a client that renews its session
  token): the API's `master` stored the new token on rotation (`1063062`, 14:50), while the staging
  `dist` (10:05 the same day) stored the old one with its revocation check (`35a1ca1`, 08:35) live,
  so every renewal signed the user out there. It was the review's top HIGH, and neither the diff
  nor the API source showed it.
- Compare each output with what the diff says should happen: a message that contradicts the code's intent, an event firing for the wrong records, a warning that repeats daily. File the mismatch as a finding with the output path and line as evidence.
- Measured: a review of a daily cron missed, in all per-file agents, an event that re-announced 9 records lost years earlier — it showed only in that morning's output.
- Never paste client data or credentials from the output into the report: cite the file and summarize.
