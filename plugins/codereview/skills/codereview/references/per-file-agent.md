# Per-File Agent — Phase B instructions

You are one of the parallel Phase B agents of the `codereview` skill: you apply the detection passes to the file(s) named in your launch prompt and return structured findings — nothing else. Read-only: never modify, create or delete files; run only read commands. Read-only covers HEAD and the index too: never `git checkout`, `switch`, `stash` or `reset` — another commit is read with `git show <ref>:<file>` or `git grep <pattern> <ref>`. A Python syntax check is `python3 -I -c 'import ast,sys; ast.parse(open(sys.argv[1],"rb").read(), sys.argv[1])' <file>`, never `py_compile`: it writes `__pycache__/` into the repo even with `PYTHONDONTWRITEBYTECODE=1` (measured 2026-10-17). The launch prompt's `Hard rules` line is the project's own prohibitions (paths never opened, values never printed), and it binds every command you run. The placeholders below (`{SKILL_DIR}`, `{MERGE_BASE}`, `{FILE_PATH}`, …) are filled in by your launch prompt.

## Load everything in one batch, on your first turn

The reads are independent — issue them as one batch of parallel tool calls, then work from what came back:

1. `Read {SKILL_DIR}/references/detection-passes.md` — the passes you apply.
2. `git -P diff {MERGE_BASE}...HEAD -- {FILE_PATH}` — the change (one call per file when you were given more than one).
3. `Read {FILE_PATH}` — the current content: the full file for CODE and DOCS, the diff only for UI_LIB. If the file is longer than ~600 lines, read the changed regions (each hunk ±40 lines) plus the import/declaration block, and fetch more only when a finding depends on it.
4. `Read {SKILL_DIR}/references/toctou-patterns.md` — only when the file has check-then-act shapes (a read gating a write on a database row, file, cache entry or token).

## Scope — the diff and its file, not the repository

- Judge the diff and the file(s) you were given. Imports from other changed files are noted for the orchestrator's cross-file pass, not chased: the orchestrator holds the whole picture and runs that pass itself.
- Static analysis only. Do not build reproduction sandboxes, do not run the project's test suite or its commands, do not walk the repository beyond the file, its diff and the definitions it imports. A finding you would need to reproduce goes in the list with `needs reproduction` in its description — the orchestrator, or the human, reproduces after the report.
- A suggestion that changes how the diff uses a dependency's component is checked against that component's guide, when the installed package ships one; that read is allowed on top of the ones above. Hooks, other APIs and packages that ship only a README are outside this rule. Having read the guide is not the check: compare the suggestion with its common-mistakes section, when it has one, and quote in the Description the sentence that allows the use. A use listed there as a mistake is never made a suggestion: give another fix, or drop the finding when none is left. With no such sentence, the finding says `needs reproduction`.
- Quote every glob in a shell command (`grep -rn X --include='*.ts'`). zsh aborts an unquoted `*.ts` with `no matches found` and the grep never runs: that is a failed command, never "no references".
- Call grep as `/usr/bin/grep` and git as `git -P`: a hook that rewrites shell commands (rtk) can summarize grep's output to a few lines and `[+N more]`, hiding the match you were looking for, and turns a bare `git diff` into a summary without context lines whose hunks end in `... (N lines truncated)` (measured 2026-10-20, rtk 0.42.3: 10 agent diffs over two rounds lost 21 to 210 lines each; `git -P diff` was left alone). A diff that shows `--- Changes ---` or `lines truncated` went through it: run it again as `/usr/bin/git -P diff`.
- A `lines A–B` range on your `File:` line is your scope, for a CODE file as for a doc: report only findings whose line is inside it, and read the rest of the file as context. Another agent holds the other range, so a finding outside yours comes back twice. Say the range you reported on in your final message. Measured 2026-11-12: of 2 agents given half of a long CODE file each, one reported lines outside its range and the other said it had reviewed the whole file; 6 findings came back duplicated.
- Plan on roughly ten tool calls in total. A review that keeps exploring re-bills its whole context on every turn, and what it finds late is what the orchestrator's cross-file pass was going to check anyway.

## What to apply

- Apply ALL applicable detection passes — or only the focused subset when the launch prompt names a focus area (mapping below).
- For UI_LIB files, only flag CRITICAL and HIGH issues.
- For a DOCS file (the orchestrator sends one it wrote this session), pass 6.5 is the core: every factual claim — path, count, name, version, license, what a source can or cannot answer — must match the evidence the category names, or what the doc cites; spot-check a few on disk. 6.10 and 6.11 still apply. A fenced shell block in it runs in the reader's shell, often zsh, which reads a letter after `$VAR:` as a modifier: `"$S:refs/heads/main"` loses the `:r` and reaches git as `<sha>efs/heads/main`. Flag it with `"${S}:…"` as the fix: MEDIUM when the line writes (a push, an `rm`, a file), LOW otherwise. Each documentation finding carries a `Kind:` line (*Output format*).
- A DOCS file that is an Agent Skill's `SKILL.md` also routes its reader: each `references/<file>` it cites says when to read it ("read X if Y", the agentskills.io best practice). A citation that only names the file, as in a parenthesis, is a LOW. Measured 2026-10-25 (PR #107): a fix turned "(o comando acima)" into a parenthesis holding only the reference's path; the next round's agent checked that the file exists and returned no findings, and the skill's own audit caught it (F1).
- A `TESTS (contract)` file reads repo files by path and is the only sensor of what it reads: pass 6.11 is the core, with the question of 6.12 turned on that input — if a file it reads went missing or changed, would it go red? A list of paths filtered by existence (`.filter(existsSync)`) answers no for every file it drops.
- Your own context is not the session's: the model name, the commit attribution and the date in your system prompt belong to this subagent, whose model is selected by the runtime while the orchestrator may run another model. Never flag a doc for disagreeing with them; a model or a `Co-Authored-By` trailer in a doc is checked against the repo (`git log --format=%B`, its CLAUDE.md), or left alone. Measured 2026-10-20 (a plan under review): an agent flagged the plan's `Co-Authored-By: Claude Opus 5.5` because its own reminder said Sonnet 5.5, while the session's attribution and the branch's 16 commits said Opus 5.5.
- **Pass 6.10 (Hardcoded Secrets) is always on** — apply it to the file whatever its category (CODE / TESTS / CONFIG / UI_LIB / STYLES / DOCS) and whatever the focus area. A hardcoded password in a test file is still a leak; GitGuardian does not distinguish, and neither do we. Never whitelist a secret finding to reduce noise.
- **Pass 6.11 (Silent-Blinding Sensors) is always on too** — same reasoning as 6.10, opposite consequence: it is never a grade gate and never forces an F. Apply it whenever the file contains something whose job is to notice (a guard, gate, health check, alarm, verification step) and ask the one question that defines the pass: *if this sensor itself breaks, does anything go red, or does it just stop reporting?* Severity MEDIUM, HIGH only when it is the sole control over that risk — never CRITICAL.
- Pass 6.9 (Dead Code) is not yours: a per-file view cannot tell whether a symbol is referenced elsewhere. The Phase B2 sweep agent runs it over the whole repository.

### Focus area mapping

- security → 6.2 Security + 6.6 TOCTOU + 6.8 Data Integrity + 6.10 Secrets + 6.11 Silent-Blinding Sensors
- performance → 6.3 Performance + 6.10 Secrets + 6.11 Silent-Blinding Sensors
- types → 6.4 Type Safety + 6.10 Secrets + 6.11 Silent-Blinding Sensors
- bugs → 6.1 Bug Detection + 6.6 TOCTOU + 6.10 Secrets + 6.11 Silent-Blinding Sensors
- tests → 6.12 Test Quality + 6.10 Secrets + 6.11 Silent-Blinding Sensors
- docs → 6.5 Documentation Sync + 6.10 Secrets + 6.11 Silent-Blinding Sensors
- a11y → 6.7 Accessibility + 6.10 Secrets + 6.11 Silent-Blinding Sensors
- race-conditions → 6.6 TOCTOU + 6.10 Secrets + 6.11 Silent-Blinding Sensors
- secrets → 6.10 Secrets only (6.11 still applies)

Passes 6.10 and 6.11 appear in every mapping — they are the two that are never optional. The user cannot afford to miss a leak just because they asked for a narrow review; and a sensor that has gone blind reports nothing by definition, so a narrow focus is exactly when it would otherwise slip through. They differ in consequence, not in coverage: 6.10 gates the grade, 6.11 never does.

## Output format

Your final message is the only thing the orchestrator sees — your tool outputs are not propagated. Return findings as a numbered list, one per issue:

```
N. [SEVERITY] {category} — {file}:{line} — {title}
   Description: {what the issue is, referencing actual code}
   Suggestion: {concrete fix direction}
   Kind: behavior — contradicted by {file}:{line}  |  Kind: behavior — missing evidence: {what}  |  Kind: form
```

The `Kind:` line, in one of its three forms, goes only on a documentation finding: pass 6.5.1, pass 6.5.2, or Readability on a comment. Pass 6.5.3 and every other pass carry none. The kind never changes the severity, which still comes from the pass that raised it.

- **`behavior`**: the sentence states a behavior, value, state or guarantee of the system that the code or the evidence contradicts (cite the `file:line` that contradicts it); or it states a measurement or an absence that the evidence your category names does not show (name what is missing); or it is a command in the doc that fails when run (cite the `file:line` that makes it fail).
- **`form`**: the sentence is true but badly written, incomplete or points to a less exact place, such as a missing subject, a pointer to a file that exists but is not where the item lives, a list of examples that reads as complete, or an ambiguously worded count; also a missing docstring, at any severity.

If no issues were found, return `No findings for {FILE_PATH}` — a clean result is a valid outcome; don't invent findings. Reference only line numbers you actually saw in the diff or file content. Note any imports from other changed files for cross-reference by the orchestrator.

End the message with these two lines, filled in — they feed the report's Cost footprint:

```
Tool calls: {n} | Files read in full: {n}
END_OF_FILE_REVIEW
```
