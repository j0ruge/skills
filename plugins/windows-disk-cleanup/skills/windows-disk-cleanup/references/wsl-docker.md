# WSL and Docker virtual disks (.vhdx)

Read this when an `ext4.vhdx` / `docker_data.vhdx` is among the biggest files, or an old one turns up in a dead profile.

## Where they are

```powershell
Get-ChildItem "$env:LOCALAPPDATA\Packages","$env:LOCALAPPDATA\wsl","$env:LOCALAPPDATA\Docker" -Recurse -Filter *.vhdx -ErrorAction SilentlyContinue |
  Select-Object FullName, @{n='GB';e={[math]::Round($_.Length/1GB,1)}}, LastWriteTime
wsl -l -v      # distros and state (docker-desktop is Docker's backend, not a workspace)
```

## A live distro: measure inside before promising anything

The `.vhdx` grows and does not shrink on its own. Compacting frees only what is free **inside** it:

```powershell
wsl -d <distro> -- bash -lc "df -h /; du -xh --max-depth=2 ~ 2>/dev/null | sort -rh | head -20; du -xsh /var/cache/apt ~/.cache 2>/dev/null"
```

Compare the guest's used bytes with the host VHDX length to decide whether to investigate, but the difference is
**not a reclaim estimate**. Guest-free blocks may still contain data and may not be reclaimable by the selected
compaction mode. With a 116.0 GiB VHDX and 98.4 GiB used in the guest, an offline compaction shrank the VHDX by
only 0.26 GiB and the Windows volume gained 0.27 GiB (2026-11). A successful exit does not imply a meaningful gain.

Do useful Windows-side rounds first. Inspect the guest for genuinely disposable data (`catalog.md` § 6) before
considering compaction. If a stopped distro must be started to measure it, say that you started it. Record guest
free bytes (`df -B1`), host VHDX length and host volume free bytes as separate metrics. Compare VHDX length and
host volume free space immediately before and after compaction. Space freed in the guest does not by itself prove
that space returned to Windows.

Compacting needs admin: `wsl --shutdown`, then `Optimize-VHD -Path <vhdx> -Mode Full` (Hyper-V module) or diskpart
(`select vdisk file=<vhdx>`, `attach vdisk readonly`, `compact vdisk`, `detach vdisk`).

`wsl --shutdown` stops **every** distro and kills whatever the user has open in WSL — shells, editors, agents. Ask
before it and leave compaction for the end of the session; in 2026-11 the user had a live WSL session and deferred
it. To stop only Docker's backend, `wsl --terminate docker-desktop` leaves the user's distro running.

## Docker Desktop

`docker system df` shows images, containers, volumes, build cache and RECLAIMABLE — use that number. Ask first whether
the machine's Docker holds production data. If it is test-only: `docker system prune -a --volumes`; otherwise
`docker system prune -a` without `--volumes`. Then compact `docker_data.vhdx` as above (Docker Desktop stopped).
If Docker is not used at all, uninstalling Docker Desktop removes the program and the vhdx.

With Docker Desktop stopped, `docker system df` cannot connect to the engine. If the data is test-only: stop just its
backend (`wsl --terminate docker-desktop`) and delete `%LOCALAPPDATA%\Docker\wsl\disk\docker_data.vhdx` (13.5 GB in
2026-11); uninstall later if the program goes too.

## An old vhdx in a dead profile

Inspect without mounting and without admin — 7-Zip reads VHDX and ext4:

```powershell
& "$env:ProgramFiles\7-Zip\7z.exe" l <old>\ext4.vhdx | Select-String 'docker[\\/]volumes[\\/][^\\/]+[\\/]_data[\\/]' | Select-Object -First 20
```

Docker volumes live under `data\docker\volumes\<name>\_data\` inside Docker Desktop's data disk. Database markers:
`PG_VERSION` (PostgreSQL), `ibdata1` / `mysql` (MySQL/MariaDB), `WiredTiger` (MongoDB), `dump.rdb` (Redis).
One real old disk (2026-10) held a wiki (MariaDB) and a PostgreSQL volume, ~420 MB of a 19 GB file.

Ask whether that Docker was production or test **before** extracting anything. If data matters, extract just the volume
folders (`7z x <vhdx> -o<dest> "data\docker\volumes\<name>\*" -r`) and note the DB versions for a later restore;
the rest of the disk (images, layers) is rebuildable.
