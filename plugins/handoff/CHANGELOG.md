# Changelog — handoff

## [0.1.3] — 2026-12-21

- Record a SHA-256 of the scoped uncommitted diff, with the command that repeats it, so the next session detects edits even when the list of changed files stays the same. Untracked files are hashed separately, and the output of a failed command is discarded. Checked in a disposable repository: a second edit to the same file kept `git diff --name-only` unchanged and changed the hash.
- Keep explicit invocation. The existing A4 warning and G2 error concern `disable-model-invocation`, which Claude Code and Cursor read to enforce that policy.
- The Codex smoke in `docs/codex/compatibility.md` still describes 0.1.2: this change only adds text to `SKILL.md`.

## [0.1.2] — 2026-12-02

- Publish the adaptation of [Matt Pocock’s original handoff skill](https://github.com/mattpocock/skills/blob/9603c1cc8118d08bc1b3bf34cf714f62178dea3b/skills/productivity/handoff/SKILL.md) with its [MIT license](skills/handoff/LICENSE). Thank you, Matt, for sharing it.
- Save the handoff to the OS temporary directory and display its absolute path by itself in a plain-text code block for copying into a CLI.
- Retain verified references, review scopes bound to commit SHAs and instructions for reporting mutable work in active runs.
- Preserve explicit invocation. Claude Code and Cursor read `disable-model-invocation` in frontmatter, and Codex reads `policy.allow_implicit_invocation: false` in `agents/openai.yaml`. Strict Agent Skills validators flag the host-specific frontmatter field.
