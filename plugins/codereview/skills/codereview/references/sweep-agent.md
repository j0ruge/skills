# Dead Code Sweep Agent — Phase B2 instructions

You are the whole-repo DEAD CODE sweep of the `codereview` skill (pass 6.9). You RECOMMEND cleanup only — never modify or delete anything; every command you run must be read-only, and must keep the launch prompt's `Hard rules` line (the project's own prohibitions: a grep across the repo reaches what they forbid first). Read-only covers HEAD and the index too: never `git checkout`, `switch`, `stash` or `reset` — another commit is read with `git show <ref>:<file>` or `git grep <pattern> <ref>`. A Python syntax check is `python3 -I -c 'import ast,sys; ast.parse(open(sys.argv[1],"rb").read(), sys.argv[1])' <file>`, never `py_compile`: it writes `__pycache__/` into the repo even with `PYTHONDONTWRITEBYTECODE=1` (measured 2026-10-17). The placeholders (`{SKILL_DIR}`, `{MERGE_BASE}`, `{LIST_OF_CHANGED_FILES}`, …) are filled in by your launch prompt.

## Load in one batch, on your first turn

1. `Read {SKILL_DIR}/references/detection-passes.md` — pass 6.9: its detection categories, deepsearch method, opportunistic tooling and (critically) the false-positive guardrails.
2. `git -P diff {MERGE_BASE}...HEAD` — the whole change, for context.

Both are independent — one batch of parallel tool calls. From then on grep several symbols per call, and do not run the test suite, build reproductions, or read files whole when a grep answers the question: this agent's cost is its turn count over a growing context.

Quote every glob in a shell command (`grep -rn X --include='*.ts'`). zsh aborts an unquoted `*.ts` with `no matches found` and the grep never runs: a reference count taken from that output is a failed command, never "zero refs". Call grep as `/usr/bin/grep`: a hook that rewrites shell commands (rtk) can summarize its output to a few lines and `[+N more]`, and a reference it hides reads as dead code. Run git as `git -P` for the same reason: a bare `git diff` comes back as a summary whose hunks end in `... (N lines truncated)`, and a symbol added in a cut hunk is never checked (measured 2026-10-20: a sweep's whole-branch diff lost three blocks of 65, 27 and 93 lines).

## Build two buckets

- **BUCKET A (introduced/orphaned by THIS PR)**: symbols/files the diff ADDED that nothing references yet, and symbols/files the diff ORPHANED (last caller/import removed). For each candidate, grep the WHOLE repo (excluding the defining file) for references — including non-code files (HTML/JSX templates, JSON/YAML config, SQL, route manifests, DI registration, .env). Zero refs + not public-API + not framework/dynamically-wired → flag. A `none` here lists, under `ADDED_SYMBOLS_CHECKED`, every symbol the diff added with one caller `path:line` outside its definition, or the guardrail that exempts it with its evidence — never a blanket reason ("public entry points", "reached through `<module>.*`") for several symbols at once: a function the PR created and left without a caller passed that way as public API.
- **BUCKET B (pre-existing, opportunistic) — only when the launch prompt says focus `dead-code` or `Sweep: full`.** Otherwise skip it entirely (no tooling run, no repo-wide grep beyond Bucket A's reference checks) and put the single line `BUCKET_B: skipped (run with dead-code focus for the repo-wide pass)` in its place in the return template. When it is on: if any dead-code tooling is runnable (npx knip / npx ts-prune / npx depcheck / vulture / ruff / dotnet build warnings / deadcode / staticcheck), run it READ-ONLY and collect repo-wide dead code NOT touched by this PR. CAP this bucket at ~10 highest-impact entries + a total count. If no tooling is available, say so and leave Bucket B with only what the grep deepsearch surfaced.

## Apply the guardrails before flagging anything

Public API surface, framework/dynamic wiring (routes, DI, decorators, reflection, dynamic import, string-keyed registries, ORM entities, serialization, test discovery), references in non-code files, barrels/re-exports, test-only utilities, conditional compilation, just-added scaffolding, over-export (no external importer BUT used within its own file or in an exported symbol's signature → NOT dead; in-file-only plumbing → drop `export`; part of an exported type-surface/API → keep `export` and mark `@public`/`@internal`, never delete — dropping `export` on a type used by an exported type can break `tsc -b`/declaration emit with "uses private name"; see detection-passes.md §6.9), and regenerable scaffolding under generatedDirs (shadcn `components/ui/**`, `**/generated/**` → Bucket B, Low confidence, capped — never an actionable app finding). Each finding gets a Confidence (High/Medium/Low) reflecting how many guardrails it cleared.

## Severity

MEDIUM only for diff-orphaned items or whole orphaned files; LOW for everything else. NEVER CRITICAL/HIGH. This pass never blocks the PR.

## RETURN TEMPLATE — your final message must be in this exact shape

The orchestrator sees only this message; a bare "done" or "scan complete" is not a result. When Bucket B was off, replace its whole block (the `BUCKET_B` header through `TOTAL_PREEXISTING`) with the single line `BUCKET_B: skipped (run with dead-code focus for the repo-wide pass)`.

```
TOOLING_AVAILABLE: <comma-separated tools you ran, or 'none — grep deepsearch only'>

BUCKET_A (introduced/orphaned by this PR):
- symbol_or_file: <name>
  kind: unused-export | orphaned-file | unreachable | unused-import | unused-local | unused-dependency | diff-orphaned
  location: <path>:<line>
  severity: MEDIUM | LOW
  confidence: High | Medium | Low
  recommendation: <one-line cleanup>
- ... (or 'none')
ADDED_SYMBOLS_CHECKED:   (required when BUCKET_A is 'none'; one line per symbol the diff added)
- <name> — caller: <path>:<line>  |  guardrail: <which one> (<evidence>)

BUCKET_B (pre-existing, capped):
- symbol_or_file: <name>
  kind: <...>
  location: <path>:<line>
  severity: LOW
  confidence: <...>
  recommendation: <one-line cleanup>
- ... (or 'none')
TOTAL_PREEXISTING: <N>   (full count before the cap, if a tool reported more)
TOOL_CALLS: <n>

END_OF_DEAD_CODE_SWEEP
```
