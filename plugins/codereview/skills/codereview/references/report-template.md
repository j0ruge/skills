# Report Template

This file defines the full Markdown report structure for the codereview skill.

## Contents

- [Report Structure](#report-structure): [Secrets Detection](#-secrets-detection) · [Findings Table](#findings-table) · [Test Coverage](#test-coverage) · [Documentation Sync](#documentation-sync) · [Dead Code & Cleanup](#-dead-code--cleanup) · [Overall Grade](#overall-grade) · [Recommended Actions](#recommended-actions) · [Cost footprint](#cost-footprint)
- [Grading Scale](#grading-scale) ([Documentation row](#documentation-row)) · [Examples](#examples) · [Troubleshooting](#troubleshooting)

---

## Report Structure

Output the following Markdown report directly in the conversation:

---

# Code Review: {BRANCH_NAME}

**Branch**: `{BRANCH_NAME}` → `{BASE_BRANCH}`
**Commits**: {number of commits}
**Files Changed**: {total} (CODE: {n}, UI_LIB: {n}, TESTS: {n}, CONFIG: {n}, Excluded: {n})
**Lines**: +{insertions} / -{deletions}

If `$ARGUMENTS` specified a focus area, note: **Focus**: {focus area}

On a re-review (`base=` from an earlier round), one more line, in one of two forms:

- `**Round**: Verification round: {n} files, {u} units — the Documentation grade covers only these units`, where `{n}` files went to verifiers with `{u}` units in all (verification-round.md) and every other file took today's flow. The verifiers do not read the text around the edited units, so an A there is not a clean file: the line says so. A file a verifier held that went back to today's flow (a `not prose` report, a failed relaunch) is not counted in `{n}` or `{u}`. A `[HIGH] not prose` item only routes its file: it is never a row of the Findings Table, never graded and never listed under *Should Fix*.
- `**Round**: ran in full: {reason}`, naming the condition of verification-round.md, *When it runs*, that failed (`verify=off`, `worktree mode`, `base not an ancestor`, `no open-findings list`, `prose_units.py rc {n}`, `no agent`), or `no prose file` when `PROSE_SCOPE` had no `DOCS` or `DOC_ONLY` file.

**If the Secrets Detection table below has ≥1 row**, prepend this banner to the entire report (before the H1) and do not remove it:

```markdown
> 🛑 **BLOCKED — Hardcoded secrets detected.** GitGuardian / ggshield / gitleaks would also reject this branch. Do not push as-is: remediate the rows in the Secrets Detection table first. See [GitGuardian best practices](https://blog.gitguardian.com/secrets-api-management/).
```

---

### 🛑 Secrets Detection

Always render this section, even when clean (this tells the user the pass ran). The `Snippet` column must show the literal with the secret value masked (`***`) — never echo the raw credential back, because this report is shared in chat history.

| # | File | Line | Kind | Snippet (masked) | Severity | Remediation |
|---|------|------|------|------------------|----------|-------------|
| 1 | server/test/auth.test.ts | 30 | Generic Password | `password: "***"` | HIGH | 1) env var  2) rotate  3) rewrite history |
| 2 | server/src/server.ts | 49 | Generic Password | `secret: "***"` | CRITICAL | 1) env var  2) rotate  3) rewrite history |

**Scanned**: {scanned.files} files, {scanned.added_lines} added lines (CHANGED_FILES: {n}).

**Status**: `PASS` (0 rows) / `BLOCKED` (≥1 row) / `NOT RUN` (`errors` carries `empty input`, or `scanned.files` is below the CHANGED_FILES count).

`NOT RUN` is never the final status: 0 rows over a diff the scanner never read is not a pass. Re-run Phase A step 8 over the same range and pathspecs as step 5, and grade only once the two counts match. `scanned.files` counts the `diff --git` headers, so a binary file, a mode change and a pure rename count too, as in `--name-only`. Measured 2026-10-18: on two ranges of one repo, `scanned.files` equalled `git diff --name-only | wc -l` (62 and 9 files).

`scanned.added_lines` can exceed the `git diff --numstat` sum without anything being wrong: on Git for Windows `git check-attr diff -- x.pdf` answers `astextplain`, so its `git diff` carries a changed PDF's text, which `--numstat` counts as binary. Measured 2026-11-04 on one range: 26,358 on Git for Windows and 25,982 in WSL, the 376 extra lines all from 4 PDFs, with `scanned.files` at 126 on both.

When Status is `BLOCKED`:
- Overall grade is forced to **F** regardless of anything else in the report.
- Each row must appear again under "Must Fix (CRITICAL)" with the full remediation block from `detection-passes.md` pass 6.10 (the SKILL.md routes it) (env var + rotate + rewrite history + install ggshield pre-commit).
- If multiple rows share the same file and kind, collapse them into a single row `Lines: 30, 53, 62, ...` and note the count.

---

### Findings Table

| # | Severity | Category | Kind | File | Line(s) | Finding | Suggested Action |
|---|----------|----------|------|------|---------|---------|-----------------|
| 1 | CRITICAL | Security | — | src/api/client.ts | 23 | API key hardcoded | Move to environment variable |
| 2 | HIGH | Bug | — | src/hooks/useQuote.ts | 45-48 | Missing useEffect dep | Add `quoteId` to dependency array |
| 3 | MEDIUM | 6.5.2 | behavior | docs/api.md | 12 | Says the route returns 404; `src/api/routes.ts:40` returns 410 | Write 410 |
| ... | | | | | | | |

Order by: CRITICAL first, then HIGH, MEDIUM, LOW. Within same severity, group by file.

**Kind** is `behavior` or `form` on a documentation finding (*Documentation row*) and `—` on every other one. The Documentation row and the next round's open-findings list (verification-round.md) read it from this column.

**Carried over.** After a verification round, each earlier-round finding that stays open (verification-round.md, *Closing the earlier round's findings*) is a row of this table, its Finding cell starting with `carried over from #{n}:`, the number it had in that round. It counts in the grade like a new one.

**A finding with several parts gets a verdict per part.** A per-file agent often bundles parts under
one number ("six untested branches"). When Phase C keeps some and drops others, each dropped part is
named under the table with its reason (downgraded, equivalent mutant, on record), and the fix list
names the kept ones. A part that vanishes without a verdict leaves the next round nothing to cite
(configuration.md, *Re-review rounds*), so it comes back as new. Measured 2026-10-17 (a .NET rules
engine, three rounds): round 1's combat agent listed six untested branches; the calibration kept four,
dropped one with its reason (an equivalent mutant) and said nothing of the sixth (an attacker leaving
combat, 506.4); round 2 raised it again, its two mutants survived, and the PR took one round more.

**"No test covers it" is a claim about the tests: search them before writing it.** When a finding
says its input is untested, or that its fix needs a new case, grep the test files for that input
first (`/usr/bin/grep -n` on the names, ids or calls the input is built from). A test that already
feeds that input and asserts the defective output is the 6.12 shape *a test that pins the shape the
code produces*, and a full review sends a TESTS file to an agent only as a contract test
(runtime-routing.md). The finding's Suggested Action and the Test Coverage Notes name it as a test
the fix changes, not as a missing case. Measured 2026-10-20 (`9d0eda3..a569b03`): the report said
none of the 14 new tests put a spell between two equal triggers;
`test_gatilho_repetido_do_oponente_vira_uma_linha` had a Shock between them and asserted the merged
`(×3)`, and the fix had to rewrite it.

**A behavior claim marked `needs reproduction` may already be settled by a changed test.** A per-file
agent infers runtime behavior (where the focus lands, which ref wins, what renders while loading) from
one file, and a full review sends it no TESTS file. Before keeping such a finding, grep the changed
tests for an assertion on that behavior (`/usr/bin/grep -n` on the element, state or call the claim
names). A passing test that asserts the opposite refutes it: cite `test:line` under the Findings
Table. One that asserts the same confirms it without a reproduction. Measured 2026-10-30
(round 3 of an sdd mission): two agents on different files said that a focus
ref on a region and on the heading inside it "probably" leaves the focus on the region after a retry
(one MEDIUM, one LOW); the page tests already asserted `document.activeElement` is the region while
loading and the `<h1>` once the item loads (`Items/index.test.tsx:178`, the same in Service and
Shelfs), green at the reviewed head.

**An open PR's body may already declare the finding.** The body of the branch's PR often lists what
an earlier review deferred and the decisions the branch made, and no agent reads it. When the branch
has an open PR, read its body before closing the list (`gh pr view --json body -q .body`, a pure
read). A finding the body already declares, deferred or decided, is not new: write
`declared in the PR body (<where>)` in its Finding cell and keep it off the fix list, as a verdict an
earlier round wrote is cited (configuration.md, *Re-review rounds*). Its severity and the grade stay
as they are, and a case the body's reason did not cover reopens it. Measured 2026-11-12 (PR #391, a
full review of a bash repo's branch): two of the report's 21 LOW were already in the body, one as a
deferred Minor of the branch's final review and one as a recorded decision, and they were seen only
while the fixes were being prepared, after the report.

If more than 50 findings total, show all CRITICAL/HIGH/MEDIUM findings first, then as many LOW findings as fit within the 50-finding cap. Below the table, list every LOW the cap cut, one line per finding (`file:line — finding`), under "_{n} additional LOW findings, one line each:_". The list stays in the report, the skill's only output (it writes no file, SKILL.md *Operating Constraints*): a flow that lists the deferred LOWs in the PR body takes them from there, and re-running per file path to see them costs a review. Measured 2026-10-17 (a .NET rules engine, PR #6): round 1 had 65 LOW, and the 18 the cap cut were missing from the report.

---

### Zen Principles Summary

| Principle | Violations | Worst Severity | Key Example |
|-----------|-----------|----------------|-------------|
| Readability | {n} | HIGH | `src/components/Quote.tsx:34` - magic number |
| Explicit > Implicit | {n} | MEDIUM | Missing prop types |
| Simple > Complex | {n} | LOW | Over-abstracted hook |
| Flat > Nested | {n} | MEDIUM | 4-level ternary |
| Error Handling | {n} | HIGH | Empty catch block |

---

### Bug / Security / Performance / Types Summary

| Category | Findings | CRITICAL | HIGH | MEDIUM | LOW |
|----------|---------|----------|------|--------|-----|
| Bugs | {n} | {n} | {n} | {n} | {n} |
| Security | {n} | {n} | {n} | {n} | {n} |
| **Secrets (pass 6.10)** | {n} | {n} | {n} | 0 | 0 |
| Performance | {n} | {n} | {n} | {n} | {n} |
| Type Safety | {n} | {n} | {n} | {n} | {n} |
| Documentation | {n} | {n} | {n} | {n} | {n} |
| **Dead Code (pass 6.9)** | {n} | 0 | 0 | {n} | {n} |

> Secrets never carry MEDIUM/LOW severity. They are either CRITICAL (prod code, config, or credentialed connection strings) or HIGH (inline test-file literals). Env-var lookups are not counted at all.
>
> Dead code is the mirror image: it never carries CRITICAL/HIGH. MEDIUM only for diff-orphaned items or whole orphaned files; LOW otherwise. It is a cleanup recommendation, never a gate.

---

### Test Coverage

**The tests' types are checked by no one unless the review runs the typecheck.** A full review sends
TESTS files to an agent only as contract tests (runtime-routing.md), the build may leave tests out
of its type report, and jest can run them through babel, which strips the types. When the `tsconfig`
`include` covers the tests, run `npx tsc --noEmit -p .` (a pure read) before this table: an error in
a changed test file is a 6.4 finding; an error only in unchanged files is pre-existing and goes to
the Notes. Measured 2026-10-30 (PR #11, `react-scripts` 3.4.1, whose `config/webpack.config.js:694`
keeps `'!**/?(*.)(spec|test).*'` out of the type report): round 1, a full review, reported none of
the 4 `TS2305` errors in three new tests (`screen` and `fireEvent` are not in the types of
`@testing-library/react` 9.5); `tsc --noEmit -p .` printed them, the build and jest stayed green,
and the fix took the count to 0.

When no `tsconfig` covers the tests (a test folder outside every `include`, run by vitest or tsx,
which strip types), pass the changed test files to `tsc` with `--strict` and the module settings
they run under, not a sibling's `tsconfig`: a sibling's options raise errors of their own. Keep only
the errors on added lines; the rest are pre-existing. Measured 2026-11-09 (vitest over
`infra/__tests__/`): with the options of the `tsconfig` that covers the repo's scripts folder, 23
errors, all from those options (TS1470 and `noUncheckedIndexedAccess`); with
`npx tsc --noEmit --strict --target ESNext --module ESNext --moduleResolution Bundler
--allowImportingTsExtensions --types node <files>`, rc 0.

**A linter the project's suite skipped was run by nobody.** A suite that finds no linter installed
can print a skip line (`(linter absent — skipped)`) and still exit 0, so its green says nothing about
lint. When the suite's output, or a log the branch carries, says so, run the linter yourself over the
files the suite lints, on the base and on the head, without moving the tree (configuration.md,
*Re-review rounds*), and report only the difference. Compare by file, rule and message, never by
line: the diff shifts the base's warnings, and a comparison by line reports them as new. A warning
only the head has is a finding in the changed file; the base's warnings are pre-existing and go to
the Notes, with the linter version that ran. Use a copy already on the machine (a tool cache, a
venv, `npx --no-install`) and do not install one: the review is read-only (SKILL.md *Operating
Constraints*). Measured 2026-11-12 (PR #391, a bash repo): every suite run in the branch said
`(linter absent — skipped)`; `shellcheck` 0.11.0 `-S warning`, found in a tool cache, gave 4
warnings on the base and 7 on the head, and the 3 new ones (one SC2034, two SC2010) became a MEDIUM
whose fix took the head back to the base's 4.

| Production File | Test Status | Test File | Notes |
|----------------|------------|-----------|-------|
| src/components/Quote.tsx | WITH_TESTS | src/test/Quote.test.tsx | Updated in this branch |
| src/hooks/useCalc.ts | NO_TESTS | — | New file, needs tests |
| src/utils/format.ts | STALE_TESTS | src/test/format.test.tsx | Test not updated |
| src/services/approve.ts | WITH_TESTS (indirect) | src/test/services.test.ts | No test of its own name; a changed test imports it |
| src/utils/labels.ts | DOC_ONLY | — | Only comments/docstrings changed; no test due |

**Coverage of changed CODE files**: {WITH_TESTS}/{Total_CODE} files have up-to-date tests ({percentage}%)

> **Formula**: `percentage = Total_CODE > 0 ? round((WITH_TESTS / Total_CODE) * 100) : N/A`
>
> - `WITH_TESTS` — count of CODE files whose test file exists **and** was updated alongside the production change in this branch.
> - `Total_CODE` — total number of files classified as CODE in the changed-files list, minus the `DOC_ONLY` ones.
> - `STALE_TESTS` files are **excluded** from the numerator (they have a test file but it was not updated, so coverage is considered incomplete).
> - Files classified as TESTS, CONFIG, or UI_LIB are not counted in either numerator or denominator.
> - `DOC_ONLY` — a CODE file whose diff changes only comments or docstrings: every `+`/`-` line of `git diff -U0 {MERGE_BASE}...HEAD -- <file>` is a comment in its language (`//`, `///`, `/* */`, `#`, a docstring). No test was due, so it counts in neither numerator nor denominator; list it with this status. On a re-review `scripts/prose_units.py` decides it in Phase A (`kind: DOC_ONLY`), counting only line comments (`//`, `#`, `--`), so a file whose diff touches a block comment or a docstring is `CODE` there; on a first round decide it here, in Phase C: Phase A's probe only sees whether a test exists and whether it changed. Measured 2026-10-18 (a .NET rules engine, the 7th round of a PR): 6 of 15 CODE files changed only XML doc; the formula read 67% (10/15), with four of them as `STALE_TESTS` and two as `WITH_TESTS` only because a test of the same suite changed for another reason. Without them it was 8/9 (89%).
> - `WITH_TESTS (indirect)` — no test file carries the CODE file's name, but a test changed in this range imports it. It counts in the numerator. Probing by name alone misses use cases tested through one shared suite: on a 31-file range (measured 2026-10-01) it found 5 files with tests, and the import probe found 15.
> - The import probe does not see transitive coverage (a component exercised only through its parent's test). Judge it in Phase C and say so in Notes, instead of leaving `NO_TESTS` unqualified.

---

### Documentation Sync

| Area | Status | File | Notes |
|------|--------|------|-------|
| Docstrings | OK / MISSING | src/services/foo.ts | 3 exported functions without JSDoc |
| OpenAPI | OK / STALE | docs/openapi.json | New endpoint not documented |
| README | OK / STALE | README.md | New feature not in features list |
| Backend Rules | OK / STALE | .claude/rules/backend-api.md | Model count outdated |
| Frontend Rules | OK / N/A | .claude/rules/frontend-react.md | — |
| CLAUDE.md | OK / N/A | CLAUDE.md | — |
| MEMORY.md | OK / N/A | MEMORY.md | — |
| Contract Tests | OK / DRIFTED | src/__tests__/contracts.test.ts | `FORMA_PAGAMENTO`: test asserts 4 items, export has 7 |

> The **Contract Tests** row is produced by pass 6.5.3 (Contract Drift in Tests). Render `DRIFTED` when an exported constant in the diff is asserted by a test with a stale literal shape. When status is `DRIFTED`, the corresponding finding goes into the main Findings Table as HIGH (or MEDIUM for internal-only constants) — see `detection-passes.md` pass 6.5.3 (the SKILL.md routes it) for severity rules.

**Docstring coverage of changed CODE files**: {WITH_DOCS}/{Total_changed_functions} functions/methods have up-to-date documentation ({percentage}%)

> Only count functions/methods/classes that are new or modified in this branch.
> A function counts as "documented" if it has a JSDoc/XML doc/docstring that matches its current behavior.
> If the project specifies a documentation language (e.g., PT-BR), docstrings in the wrong language count as MISSING.
> Count public and private apart: public is a name without a leading `_` in Python (exported in TS/JS, `public` in C#). The percentage on this line is the public one; give the private count after it (`· private {n}/{m}`). The severity of each gap comes from detection-passes.md 6.5.1, not from the percentage. Measured 2026-10-07: a Python range read 25/47 with private HTML helpers mixed in; split, it was public 18/22 and private 7/25, and the 4 public gaps were the ones 6.5.1 grades.
> Python probe — every function or class whose span touches an added line. It reads each file at `HEAD`, where the diff ends, with paths relative to the current directory: read from disk, an uncommitted edit to the file shifts its lines and lists the wrong functions (measured 2026-10-07: a function the PR did not touch came in, and the one it added went missing). In `worktree` mode (configuration.md) the reviewed state is the disk, not `HEAD`: the merge base is `HEAD` itself, so `{MERGE_BASE}...HEAD` has no added line; there, diff with `git diff -U0 HEAD -- <file>` (`git diff -U0 {MERGE_BASE} -- <file>` when commits and pending work are reviewed together) and parse the file from disk. An untracked file has no diff against `HEAD`: take all of its lines as added (`git ls-files --error-unmatch <file>` fails for it), or the probe prints its module line and none of its functions. Measured 2026-10-23: on a new `monitor/ambiente.py`, `git diff -U0 HEAD` returned 0 bytes and the probe listed only `<module>`; with the rule it listed `ler_env` and `caminho`. The module counts too (6.5.1 lists modules), on a first line of its own: a script that is all top-level code has no function for the walk to find. Measured 2026-10-17: 4 of 8 changed scripts had no module docstring, and two of them had no function at all, so without the module line the probe would print nothing for them. A session isolated in a worktree refuses the heredoc: save the script to the scratchpad and run it from there (configuration.md, *Base and batching*).
>
> ```bash
> python3 - {MERGE_BASE} {changed .py files} <<'EOF'
> import ast, re, subprocess, sys
> base, files = sys.argv[1], sys.argv[2:]
> for f in files:
>     diff = subprocess.run(["git", "diff", "-U0", f"{base}...HEAD", "--", f],
>                           capture_output=True, text=True).stdout
>     added = {n for m in re.finditer(r"^@@ -\S+ \+(\d+)(?:,(\d+))? @@", diff, re.M)
>              for n in range(int(m[1]), int(m[1]) + int(m[2] or 1))}
>     src = subprocess.run(["git", "show", f"HEAD:./{f}"], capture_output=True, text=True).stdout
>     tree = ast.parse(src)
>     print(f"{f}:1 public {'doc' if ast.get_docstring(tree) else 'MISSING'} <module>")
>     for node in ast.walk(tree):
>         if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) \
>                 and added & set(range(node.lineno, node.end_lineno + 1)):
>             kind = "private" if node.name.startswith("_") else "public"
>             doc = "doc" if ast.get_docstring(node) else "MISSING"
>             print(f"{f}:{node.lineno} {kind} {doc} {node.name}")
> EOF
> ```

---

### 🧹 Dead Code & Cleanup

Render this section when the **Dead Code Sweep (Phase B2 / pass 6.9)** ran — i.e. on full reviews, `bugs` focus, or `dead-code` focus. On a narrow focus where the sweep was skipped, render a single line: `_Dead-code sweep skipped (focused review on {area})._` Dead code is a **cleanup recommendation, never a blocker** — it carries MEDIUM/LOW severity only, never forces grade F, and never gates the PR.

| Symbol / File | Kind | Location | Origin | Confidence | Recommended Cleanup |
|---------------|------|----------|--------|-----------|---------------------|
| `formatLegacyQuote` | unused-export | src/utils/quote.ts:88 | PR (diff-orphaned) | High | Last caller removed in this PR — delete the export or wire it back |
| src/hooks/useOldFlow.ts | orphaned-file | src/hooks/useOldFlow.ts | PR | Medium | File imported nowhere after this change — remove or import |
| `legacyParse` | unused-export | src/parser/legacy.ts:12 | pre-existing | Low | No internal refs (verify external consumers before deleting) |

- **Origin** is either `PR` (Bucket A — introduced or orphaned by this diff; **primary**, list all) or `pre-existing` (Bucket B — surfaced by repo tooling, **not** touched by this PR; show a **capped** summary of ~10 highest-impact + a total count). Bucket B is opt-in — `dead-code` focus or `sweep=full`; when the sweep reports it skipped, render one line under the table instead: `_Pre-existing dead code not scanned — run with dead-code focus (or sweep=full) for the repo-wide pass._`
- **Confidence** reflects the false-positive guardrails (public API, framework/dynamic wiring, non-code references, barrels, test-only, conditional compilation). Footnote or drop Low-confidence items rather than asserting deletion.
- If the sweep ran and found nothing: `**Status**: clean — no dead code detected.` Write it only after reading the sweep's `ADDED_SYMBOLS_CHECKED`: a symbol it lists with neither a caller `path:line` nor a named guardrail with its evidence (a blanket reason), or the list missing, gets `grep -rnw '<name>' .` (whole repo, outside the definition) before the word clean; zero hits → a Bucket A row. A symbol exempted by a named guardrail with its evidence stays as the sweep returned it: public API and dynamic wiring are Do NOT flag, and the grep cannot see the second. If tooling was unavailable: note `Tooling: none — grep deepsearch only` so the user knows coverage was reduced.

> Dead-code findings also flow into **Recommended Actions → Consider Fixing (MEDIUM/LOW)** and contribute to the **Code Quality (Zen)** rationale in the Overall Grade table. They do **not** add a row to that table.

---

### Overall Grade

**This table is mandatory and ALWAYS rendered**, including:
- when there are zero findings (every row gets grade `A` and rationale `clean` or `—`);
- when `$ARGUMENTS` specified a focus area (non-analyzed rows get grade `—` and rationale `Not analyzed (focused review on {area})`);
- when context budget is tight (use terse one-word rationales like `"3 HIGH"`, `"n/a"`, `"clean"` — never collapse the table into prose).

If the response is about to end without this table, append it before returning. The human reads this first to triage; an omitted table means the report cannot be acted on.

Rate each criterion A through F:

| Criterion | Grade | Rationale |
|-----------|-------|-----------|
| Code Quality (Zen) | | |
| Type Safety | | |
| Error Handling | | |
| Security | | |
| Performance | | |
| Test Coverage | | |
| Documentation | | |
| **Overall** | **{grade}** | |

## Grading Scale

- **A**: No CRITICAL/HIGH findings; at most minor MEDIUM/LOW items; Secrets Detection `PASS`.
- **B**: No CRITICAL; few HIGH findings that are straightforward to fix; Secrets Detection `PASS`.
- **C**: No CRITICAL; multiple HIGH findings or systemic MEDIUM patterns; Secrets Detection `PASS`.
- **D**: Has CRITICAL findings or pervasive HIGH issues; Secrets Detection `PASS`.
- **F**: Multiple CRITICAL findings, security vulnerabilities, fundamentally broken code, **or any row in the Secrets Detection table**. One leaked credential is enough — no exceptions, no "but it's only a test password".

### Documentation row

The Documentation row of the Overall Grade comes from this table, not from a free reading of the
scale above. It grades the findings of 6.5.1, 6.5.2 and Readability on a comment; a Readability
finding on a comment is graded in this row only, not also in Code Quality (Zen). A 6.5.3 finding
(contract drift in tests) is graded in the Test Coverage row and gets no kind.

| Grade | Condition |
|---|---|
| A | no CRITICAL, HIGH or MEDIUM documentation finding, and no `behavior` finding |
| B | a MEDIUM documentation finding, a LOW `behavior` finding, or exactly one HIGH documentation finding |
| C | two or more HIGH documentation findings |
| D or F | a CRITICAL documentation finding, by the scale above |

When more than one row holds, the worst of those letters applies.

- Each documentation finding carries a kind (per-file-agent.md, *Output format*), and the session
  gives one, by the same definitions, to each finding Phase C step 7 raises itself. A missing
  docstring is `form` at any severity: the table grades MEDIUM and HIGH by severity whatever the
  kind.
- In Phase C, a `behavior` finding that cites no `file:line` contradicting it and names no missing
  evidence becomes `form`.
- A LOW `form` finding lowers neither this row nor the Overall row. It goes to *Deferred (form)* in
  Recommended Actions, not to *Consider Fixing*.
- A `pre-existing` documentation finding (configuration.md, *Re-review rounds*) stays out of this
  row's letter, as it already stays out of the stop rule, and stays listed: the user decides where
  it goes.
- After a verification round, the letter covers the edited units, the files of today's flow and the
  carried-over findings, not the older text around the units (verification-round.md), and the
  report's `Round` line says so.

Measured 2026-11-15 (a .NET rules engine, PR #30, four rounds): the table gives B, B, B, A, the letters the session gave by judgment.

---

### Recommended Actions

**This section is mandatory and ALWAYS rendered**, including when the corresponding bucket is empty. Render every bucket header and put `_None._` under empty buckets — do not omit the bucket itself. The user uses this section as the actionable to-do list; an omitted "Must Fix" bucket reads as "this report was incomplete", not as "no criticals".

**Must Fix (CRITICAL)**:

- List each critical finding with file:line and concrete fix instruction
- If none: `_None._`

**Should Fix (HIGH)**:

- List each high finding with file:line and suggested approach
- If none: `_None._`

**Consider Fixing (MEDIUM/LOW)**:

- Brief summary of improvements, grouped by theme, except the LOW `form` documentation findings: they go to *Deferred (form)*
- If none: `_None._`

**Deferred (form)**:

- Each LOW `form` documentation finding with file:line. They lower neither the Documentation row nor the Overall grade, and ask for no round.
- If none: `_None._`

**Outside scope (tracker)**, rendered only after a verification round:

- Each item of the verifiers' *Outside scope* lists that does not count (a `form`, or a line older than the branch), with file:line and kind, for the project's tracker (verification-round.md); then `{k} forms cut by the verifiers`, the total of their `Cut:` lines, when it is above 0.
- If none: `_None._`

---

### Cost footprint

The last line of every report — one line, so cost can be compared across runs without opening logs:

```markdown
_Cost footprint: skill v{X}, {N} per-file agents ({model}), {v} verifiers ({model}), sweep {yes/no} ({model} | inline | skipped), {M} files read in full, agent tool calls {min}–{max}, orchestrator Bash calls {K}._
```

`{v} verifiers` counts every verifier of a verification round, relaunches included (runtime-routing.md), and is `0 verifiers` on any other round: with the per-file agents beside it, the round's saving can be measured again from the reports.

Agent tool calls come from the harness when it reports them: the `<usage>` block of the agent's result or task notification (`<tool_uses>14</tool_uses>`). The agents' trailer lines (`Tool calls: … | Files read in full: …` on per-file agents, `TOOL_CALLS:` on the sweep) are the fallback for tool calls and the source of files read in full. The agent's own count runs low: measured 2026-10-13, the trailers said 6 and 9 where the harness counted 10 and 14. Orchestrator Bash calls come from its own Phase A. Pair the line with `/cost` before and after the run to measure a change to this skill.

`skill v{X}` is `metadata.version` of `{SKILL_DIR}/SKILL.md`, read in Phase A. A stale cached copy of this skill once ran a whole review (2026-10-03), four rounds of it, with no line saying so — the harness loaded a 2.1-era cache while 2.6.0 was installed, and features the user relied on were simply absent. A footer meant to compare runs has to say which skill produced them. On Claude Code, when the Phase A read of the `installPath` never ran, the footer says `installPath not checked` and names no source (configuration.md, *Stale copy*).

Two readings that are not a stale copy (both measured 2026-10-06). A `{SKILL_DIR}` outside the
`installPath` whose `diff -rq` against it is empty runs the same skill: go on, and say it in the
footer (`cache 2.11.0 = installed 2.11.1`). And `skill v{X}` names this skill, not the plugin: in a
multi-skill plugin a release that touched only the sibling skill leaves it behind on purpose (plugin
2.11.1 shipped `codereview` 2.10.0, unchanged). A third, measured 2026-10-20: a `{SKILL_DIR}`
newer than the `installPath` runs the newer skill (configuration.md, *Stale copy*), and the footer
names both (`loaded 2.25.2 = marketplace, installed 2.19.0`).

---

## Examples

Every run renders the full *Report Structure* above; the examples differ only in their input.

### Minimal run — full review

```bash
# From inside the feature branch
/codereview
```

### .NET project — minimal run

```bash
/codereview fileExtensions=cs frameworkPatterns=dotnet
```

### Focused run — security only

```bash
/codereview security
```

Non-security detection passes are skipped; the report marks them as "Not analyzed (focused review on security)".

---

## Troubleshooting

- **"Error: not a git repository"** — Run the command from inside the project directory where `.git` is present. A folder that never had a repo is reviewed from a git dir in the scratchpad (configuration.md, *Folder without git*).
- **"Error: detached HEAD state"** — Attach HEAD to a branch with `git checkout <branch-name>` before running.
- **"No changes detected"** — the branch has no commit the base lacks and the tree is clean. Uncommitted work is reviewed in `worktree` mode (configuration.md), on the base branch too; under an explicit path scope, empty output is a pathspec error (configuration.md, *Path-scoped reviews*).
- **More than 50 findings** — nothing is cut: the LOWs past the cap are listed one line each below the Findings Table.
- **Hallucinated line numbers in report** — Line numbers come only from the diff or the file actually read (SKILL.md, *Operating Principles and Gotchas*). Re-run the command; if the issue persists, increase context by reading fewer full files and relying on diffs.

---

## Closing Remarks

This specification defines a fully automated, read-only pre-PR code review workflow. The skill diffs the current branch against the base branch, classifies every changed file, runs targeted detection passes across security, performance, type safety, bugs, and test coverage, then emits a structured Markdown report with severity-graded findings and an overall letter grade. The goal is to surface actionable issues before human review so PRs arrive already triaged — reducing review cycles and catching regressions early.
