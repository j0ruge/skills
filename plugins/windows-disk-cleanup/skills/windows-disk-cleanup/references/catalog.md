# Catalog — where Windows disk space usually goes, and how to reclaim each kind safely

Read this when classifying the inventory into rounds (step 3). Each entry: how to recognize it, the evidence that
makes it safe, the reclaim method, and the trap. Paths use `%LOCALAPPDATA%` etc.; confirm every path on the
real disk before citing it — layouts vary by version and by user.

## Contents
1. Regenerable caches (round 1)
2. Unused models, installers, proven duplicates (round 2)
3. Sync-client caches → `google-drive.md`
4. Dead profiles and old installs (round 4)
5. Personal data — the user's decision (round 5)
6. Programs and environments (round 6)
7. System files (round 7, admin)
8. Do not touch

## 1. Regenerable caches

Close the apps that own them first. Prefer each tool's own clean command: it knows what is in use.

| Cache | Default location | Reclaim | Trap |
|---|---|---|---|
| pip | `%LOCALAPPDATA%\pip\cache` (`pip cache dir`) | `pip cache purge` | several Pythons share one cache — fine |
| npm | `%LOCALAPPDATA%\npm-cache` (`npm config get cache`) | `npm cache clean --force` | `_npx` stays (packages `npx` runs, often MCP servers) — leave it |
| Yarn v1 | `%LOCALAPPDATA%\Yarn\Cache` | `yarn cache clean` | — |
| uv | `%LOCALAPPDATA%\uv\cache` (`uv cache dir`) | `uv cache prune` | venvs hardlink into it, so the folder size overstates the gain (7.4 GB folder → 0.42 GB freed in one run, 2026-10). No dry-run flag exists (checked with `uv cache prune --help`, uv 0.11.29): measure before/after. `uv cache clean` empties it but forces re-downloads |
| NuGet | `%USERPROFILE%\.nuget\packages` | `dotnet nuget locals all --clear` | next restore re-downloads everything |
| `%TEMP%` | `%LOCALAPPDATA%\Temp` | entries older than ~2 days via a saved list (`safe-deletion.md`); or Settings › System › Storage › Temporary files | skip the agent's own session folder; installer-created folders need admin |
| Visual Studio Installer leftovers | `%TEMP%\xxxxxxxx.xxx` folders (~142 MB each, observed 2026-10) + an update-payload folder | delete when no installer runs | the background download runs every few hours and leaves one copy per run (logs `%TEMP%\dd_BackgroundDownload_*`). Identify by `resources\app\ServiceHub\Services\Microsoft.VisualStudio.Setup.Service` inside. Root cause: VS › Tools › Options › Environment › Product Updates › automatic download |
| VS Code / Cursor / Windsurf old extension versions | `%USERPROFILE%\.vscode\extensions` (`.cursor`, `.windsurf`) | `scripts/vscode-obsolete.ps1`; restarting the editor after a full close also works | removed only at startup after a full close; never delete with the editor running; verify `extensions.json` afterwards |
| HuggingFace aborted downloads | `%USERPROFILE%\.cache\huggingface\hub\models--*\blobs\*.incomplete` | delete the `.incomplete` file | if the newer model is incomplete, the older version is probably the working one — keep it |
| Browser caches | profile `Cache`, `Code Cache`, `Service Worker` | the browser's own "clear browsing data" | never delete a live profile folder |
| Chrome on-device AI model | `...\Chrome\User Data\OptGuideOnDeviceModel` (~4 GB observed 2026-10; measure the folder) | Chrome › Settings › System › on-device AI toggle, if present in that version | deleting the folder alone: Chrome downloads it again |

## 2. Unused models, installers, proven duplicates

| Item | Evidence that makes it safe | Reclaim |
|---|---|---|
| LM Studio / GGUF models (`%USERPROFILE%\.cache\lm-studio\models`) | the app is not installed; the user uses another runtime; dates | delete the folder; remove its `bin` from PATH afterwards |
| HuggingFace models (`hub\models--org--name`) | last write date; no installed package uses it (search site-packages of the venvs) | delete the model folder (re-downloadable) |
| HF duplicate storage | on Windows without symlinks, `blobs\` and `snapshots\` both hold full copies | Developer Mode makes new downloads use symlinks; old models stay duplicated until re-downloaded |
| Ollama models (`%USERPROFILE%\.ollama\models`) | `ollama list`; the user's intent | `ollama rm <model>` — never delete blobs by hand while Ollama stays. To remove Ollama itself: its per-user uninstaller (`safe-deletion.md` § Uninstalling a program), then `~\.ollama`, `%LOCALAPPDATA%\Ollama` and the `OLLAMA_*` user variables (2026-11: 2.8 GB program + 5.2 GB models + 1.5 GB data) |
| Duplicate files | **full SHA256** equal (`dups.ps1`), re-hash right before deleting | delete the extra copies, keep one; re-check the kept copy exists |
| Same content, two containers (`.nsp` + `.nsp.7z`, `.zip` + extracted folder) | `zipverify.ps1` IDENTICAL for zips; base-name match + the user's choice for other formats | keep one form |
| Old installers / firmware in Downloads | dates, the device/app no longer in use | user's call — list them with sizes |

## 3. Sync-client caches

Google Drive for desktop: read `google-drive.md` — the order (cap, restart, then clear) matters, or the cache
refills at hundreds of MB per minute. OneDrive: "Free up space" on the folder (files become online-only).

## 4. Dead profiles and old installs

A folder that looks like a user profile (`AppData`, `Desktop`, `Downloads`...) outside `C:\Users`, or a
`Windows.old`.

- **Recognize**: not in `HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\ProfileList`; the whole tree shares one
  `LastWriteTime` (the date it was copied).
- **Prove nothing uses it**: `scripts/refs-scan.ps1 -Path <folder>` must say CLEAR (its control must not be BLIND).
- **Rescue what cannot come back** (copy with robocopy, verify by SHA256 file by file), usually small:
  - emulator saves and keys: `Roaming\Ryujinx\bis\*\save`, `Roaming\Ryujinx\sdcard\Nintendo\save`, `Roaming\Ryujinx\system\*.keys`,
    `...\yuzu\...\nand\*\save`, `...\yuzu\...\keys`
  - Unity games: `LocalLow\<studio>`; Unreal games: `Local\<game>\Saved\SaveGames`; `Roaming\.minecraft\saves`
  - anything the user names
- **Do not rescue**: Chromium-based app data (WhatsApp Desktop, Discord, Notion, Teams): it is `Cache`, `Service Worker`
  and encrypted `IndexedDB`, with no usable files in it; launcher logs (`Epic...\Saved`).
- **Old Docker/WSL disks inside it**: see `wsl-docker.md` — ask whether the machine's Docker held production data.
- **Reclaim**: rename (`AppData` → `AppData.DELETE-<date+7d>`), wait about a week, then delete. Large: often the biggest single win.

## 5. Personal data — the user's decision

Media, games, courses, ROM collections, project archives. Give evidence, never a verdict:
- Steam: `scripts/steam-games.ps1` (measured folder size, with the manifest's SizeOnDisk beside it because it lags
  behind patched games; last played, where "never" is common). Uninstall through Steam, then run the script again:
  its second table lists the folders in `steamapps\common` that no manifest claims. Steam removes only what came from
  the depot, and what the game created stays behind. It can be personal data (in 2026-10, 85 MTG Arena replays with the
  account name inside, 5 renamed by hand). Show the leftover, copy what the user keeps (verified by hash), and only then
  delete the folder.
- Movies/series: size, date, whether a duplicate in another quality exists.
- Work folders (`*_aplicado`, project exports): only state facts (e.g. "zip IDENTICAL to the folder next to it").

## 6. Programs and environments

| Item | Check before |
|---|---|
| Docker Desktop + `docker_data.vhdx` | production or test? `docker system df`; uninstall if unused, else `docker system prune -a` (add `--volumes` only for test data). Daemon off and test-only data: `wsl-docker.md` § Docker Desktop |
| Unity editors (`Program Files\Unity\Hub\Editor\<ver>`) | Unity Hub › Installs; projects registered |
| Several Python installs with heavy packages | which one is default (`py -0p`, `where python`); which projects use the others |
| SDKs (Windows SDK, Android SDK/NDK, .NET packs) | the user's current dev targets; remove through their installers. Windows SDKs install side by side, one Uninstall entry per version (10.0.22621 and 10.0.26100, ~2.4 GB each, 2026-11); `Windows Kits\10\Include` lists the versions on disk — keep the one the projects target |
| Git worktrees and agent scratch folders | Follow the Git worktrees checklist below. Loose drafts, logs and handoffs need a separate decision. |
| App VM disks (Claude Desktop `%APPDATA%\Claude\vm_bundles`, 8.1 GB in 2026-11) | whether the user uses the desktop features that run the VM — a Claude Code-only user does not; quit the app first |
| TeX Live, game launchers, trial software | usage; uninstall properly |
| Repos duplicated between Windows and WSL | which copy is live (`git log -1`, dates); never assume from memory |

### Git worktrees

1. Inventory each repository with `git worktree list --porcelain` on the system that owns the paths.
   Confirm a Linux path in its distro and a drive-letter path in Windows. If either side is unavailable,
   keep the registration. A foreign path marked `prunable` can still be live. Avoid blanket pruning.
   Classify loose folders separately, even under `~/.wt`. Keep handoffs and ask about drafts and logs.
2. Check the default branch against the remote. A clean status and an ancestor check alone miss ignored
   files. Use `git status --porcelain --untracked-files=all --ignored` in each candidate and check
   active sessions, locks and pending operations. Preserve local changes and unproved merges.
   With the optional `git-housekeeping` skill, use its per-repo analysis and review the merge evidence,
   including equivalent patches. Without it, keep uncertain cases such as squash merges. Require
   `git merge-base --is-ancestor HEAD <verified-default>` to succeed for a manual candidate.
3. Separate regenerable outputs, verified copies and everything else. List the last group by path,
   count and size without displaying contents. Estimate immediate gain as folder bytes less bytes
   retained on the same volume. Report logical bytes separately from measured free space.
4. Get approval for exact worktree paths. Save branch names and commit IDs before removal. With
   `git-housekeeping`, use its local dry run with one `--only` per approved absolute worktree path,
   then repeat the same selection without `--dry-run`. Respect refusals. For manual removal, quarantine
   unique ignored files first, verify them and recheck the tree before `git worktree remove <path>`.
   Never force removal. Preserve branches, remote refs and unrelated registrations.
5. Compare the worktree list and branch IDs afterwards. Verify relative paths and SHA-256 of files
   moved to quarantine against the pre-move manifest. Record the restore paths and measure free space.
   Purging quarantine is a separate decision. For a manual purge follow the manual completion checklist
   in `safe-deletion.md`. For Linux files measure guest and host separately per `wsl-docker.md`.

## 7. System files (admin)

| Item | Measure | Reclaim | Do not |
|---|---|---|---|
| `hiberfil.sys` | size at root | `powercfg /h off` (disables hibernate + fast startup) or `/h /type reduced` | — |
| WinSxS | `Dism /Online /Cleanup-Image /AnalyzeComponentStore` | only if it says cleanup recommended: `/StartComponentCleanup` | delete anything by hand |
| Restore points / shadow copies | `vssadmin list shadowstorage` | System Protection settings | — |
| Windows Update leftovers, old dumps | Disk Cleanup › "Clean up system files" | same | — |
| Recycle Bin on non-system drives | `scripts/recyclebin-list.ps1` (original names) | `Clear-RecycleBin -DriveLetter X -Force` after showing the list | empty blind |

## 8. Do not touch

- `pagefile.sys` while a crash/BSOD investigation is open (full/automatic dumps need it). Check the machine's notes first.
- `C:\Windows\Installer`, `WinSxS`, `System32\DriverStore` by hand.
- A WSL distro's `ext4.vhdx` that is in use — measure inside instead (`wsl-docker.md`).
- An app's VM disk while the app runs (closed and unused, it is a § 6 decision), live browser profiles, password managers' data.
- Anything only "probably" duplicated.
