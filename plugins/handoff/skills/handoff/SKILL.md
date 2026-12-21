---
name: handoff
description: "Create a temporary Markdown handoff for another agent to resume a session. Record the review scope and active run state, then show the absolute file path for the CLI. Triggers — handoff, session handoff, resume in a new session."
license: MIT
disable-model-invocation: true
metadata:
  author: Matt Pocock
  version: "0.1.3"
---

Write a handoff document summarising the current conversation so a fresh agent can continue the work. Save to the user’s OS temporary directory (`$TMPDIR`, falling back to `/tmp`, or `%TEMP%` on Windows).

After saving, show the handoff file's absolute path on its own line in a plain-text code block so it can be copied into a CLI.

Include a "suggested skills" section in the document, naming the skills the next agent should invoke when the host supports them.

Do not duplicate content already captured in other artifacts (specs, plans, ADRs, issues, commits, diffs). Reference them by path or URL instead.

Use absolute local paths, or state the repository or worktree root before giving paths relative to it. Before saving, check that local references resolve from the stated base, not from the handoff's temporary directory.

If the next session must review only part of a change, include the repository or worktree, the exact base and head revisions (or the relevant uncommitted state), and explicit pathspecs or exclusions. Confirm the resulting file list with `git diff --name-only <base> <head> -- <pathspecs>` or the equivalent for uncommitted changes. Carry forward any instruction to review only.

For uncommitted Git work, record the SHA-256 of the scoped diff and include the exact command to repeat from the repository root. For net tracked changes in Bash, enable `set -o pipefail` and run `git diff --binary --no-color --no-ext-diff --no-textconv HEAD -- 'path/to/file' | sha256sum`. Replace the example with the actual quoted pathspecs. For staged changes only, use `--cached HEAD` in place of `HEAD`. For unstaged changes only, omit `HEAD`.

Hash in-scope untracked files separately with `sha256sum -- 'path/to/file'`. Discard output from failed commands. Ask the next session to rerun the checks and inspect any mismatch before relying on the prior review.

For an active run, timestamp the observed state. Pin the last reviewed scope to exact commit SHAs and label any uncommitted file list as work in progress. Include the current owner or run pointer when available. Tell the next session to recheck ownership, HEAD, and the working tree before resuming.

Redact any sensitive information, such as API keys, passwords, or personally identifiable information.

If the user passed arguments, treat them as a description of what the next session will focus on and tailor the doc accordingly.

Adapted by Chewiesoft from [Matt Pocock’s original handoff skill](https://github.com/mattpocock/skills/blob/9603c1cc8118d08bc1b3bf34cf714f62178dea3b/skills/productivity/handoff/SKILL.md). Thank you, Matt, for sharing it. See [LICENSE](LICENSE) for the original MIT notice.
