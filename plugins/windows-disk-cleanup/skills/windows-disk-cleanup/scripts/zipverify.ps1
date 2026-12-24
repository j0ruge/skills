<#
.SYNOPSIS
  Proves by CONTENT that a .zip and its extracted folder hold the same files. Read-only.
.DESCRIPTION
  Compare all file paths in both directions, including hidden files. Accept a common top-level
  folder named like the target, or paths directly relative to the target. Compare file lengths,
  CRC32 and streamed content without extracting. Reject links, ambiguous paths and read errors.
  Empty directories, alternate data streams and permissions are outside this file comparison.
.EXAMPLE
  pwsh -File zipverify.ps1 -Zips (Get-ChildItem D:\work -Filter *.zip).FullName
#>
param(
    [Parameter(Mandatory)][string[]]$Zips,
    [string]$Folder
)
$src = @'
using System;
using System.IO;
using System.IO.Compression;
using System.Linq;
using System.Collections.Generic;

public static class WdcZipVerifyV2 {
    static readonly uint[] T = Enumerable.Range(0, 256).Select(n => {
        uint c = (uint)n; for (int k = 0; k < 8; k++) c = (c & 1) != 0 ? 0xEDB88320u ^ (c >> 1) : c >> 1; return c; }).ToArray();
    static bool Same(ZipArchiveEntry entry, string file, byte[] a, byte[] b) {
        uint c = 0xFFFFFFFFu;
        using (var disk = File.OpenRead(file))
        using (var archive = entry.Open()) {
            if (entry.Length != disk.Length) return false;
            long total = 0;
            int n;
            while ((n = archive.Read(a, 0, a.Length)) > 0) {
                int offset = 0;
                while (offset < n) {
                    int read = disk.Read(b, offset, n - offset);
                    if (read == 0) return false;
                    offset += read;
                }
                for (int i = 0; i < n; i++) {
                    if (a[i] != b[i]) return false;
                    c = T[(c ^ a[i]) & 0xFF] ^ (c >> 8);
                }
                total += n;
            }
            return total == entry.Length && disk.ReadByte() == -1 && (c ^ 0xFFFFFFFFu) == entry.Crc32;
        }
    }

    static void Inventory(DirectoryInfo dir, string prefix, Dictionary<string,string> files) {
        if ((dir.Attributes & FileAttributes.ReparsePoint) != 0) throw new IOException("Link: " + dir.FullName);
        foreach (var item in dir.EnumerateFileSystemInfos()) {
            if ((item.Attributes & FileAttributes.ReparsePoint) != 0) throw new IOException("Link: " + item.FullName);
            if (item is DirectoryInfo sub) Inventory(sub, prefix + sub.Name + "/", files);
            else files.Add(prefix + item.Name, item.FullName);
        }
    }

    public static string Run(string zipPath, string folder) {
        if (string.IsNullOrEmpty(folder))
            folder = Path.Combine(Path.GetDirectoryName(zipPath), Path.GetFileNameWithoutExtension(zipPath));
        var root = new DirectoryInfo(folder);
        var files = new Dictionary<string,string>(StringComparer.Ordinal);
        Inventory(root, "", files);
        int ok = 0, missing = 0, bad = 0;
        long bytes = 0;
        string first = "";
        var a = new byte[65536];
        var b = new byte[a.Length];
        using (var z = ZipFile.OpenRead(zipPath)) {
            var entries = new Dictionary<string,ZipArchiveEntry>(StringComparer.OrdinalIgnoreCase);
            foreach (var e in z.Entries) {
                string path = e.FullName.Replace('\\', '/');
                if (((e.ExternalAttributes >> 16) & 0xF000) == 0xA000 ||
                    (e.ExternalAttributes & (int)FileAttributes.ReparsePoint) != 0)
                    throw new InvalidDataException("Archive link: " + path);
                if (path.EndsWith("/") && e.Length == 0) continue;
                if (path.Contains(':') || path.Split('/').Any(x => x == "" || x == "." || x == "..") ||
                    !entries.TryAdd(path, e)) throw new InvalidDataException("Ambiguous entry: " + path);
            }
            string prefix = root.Name + "/";
            bool wrapped = entries.Keys.All(x => x.StartsWith(prefix, StringComparison.Ordinal))
                && !entries.Keys.All(files.ContainsKey)
                && entries.Keys.All(x => files.ContainsKey(x.Substring(prefix.Length)));
            foreach (var pair in entries) {
                string rel = wrapped ? pair.Key.Substring(prefix.Length) : pair.Key;
                if (!files.Remove(rel, out string hit)) {
                    missing++;
                    if (first == "") first = "missing: " + rel;
                } else if (Same(pair.Value, hit, a, b)) {
                    ok++;
                    bytes += pair.Value.Length;
                } else {
                    bad++;
                    if (first == "") first = "different: " + rel;
                }
            }
        }
        if (first == "" && files.Count > 0) first = "extra: " + files.Keys.First();
        string verdict = (missing == 0 && bad == 0 && files.Count == 0 && ok > 0) ? "IDENTICAL" : "NOT-IDENTICAL";
        return string.Format("{0} | {1} | equal={2} missing={3} different={4} extra={5} equalMB={6:F1} {7}",
            verdict, Path.GetFileName(zipPath), ok, missing, bad, files.Count, bytes / 1048576.0, first);
    }
}
'@
if (-not ('WdcZipVerifyV2' -as [type])) {
    Add-Type -TypeDefinition $src -Language CSharp -ReferencedAssemblies System.IO.Compression, System.IO.Compression.ZipFile, System.Linq, System.Runtime, System.Collections
}
# "pwsh -File zipverify.ps1 -Zips a.zip,b.zip" arrives as ONE string: split it, unless that string is itself a real path
$Zips = $Zips | ForEach-Object {
    if (Test-Path -LiteralPath $_) { $_ } else { $_ -split ',' | ForEach-Object { $_.Trim().Trim('"', "'") } | Where-Object { $_ } }
}
# rc=0 only when every zip is IDENTICAL: a missing zip or a mismatch must not look green to a caller
$allOk = @($Zips).Count -gt 0
foreach ($z in $Zips) {
    if (-not (Test-Path -LiteralPath $z -PathType Leaf)) { "MISSING | $z"; $allOk = $false; continue }
    try {
        $target = if ($Folder) { (Resolve-Path -LiteralPath $Folder -ErrorAction Stop).Path }
        $line = [WdcZipVerifyV2]::Run((Resolve-Path -LiteralPath $z -ErrorAction Stop).Path, $target)
    } catch {
        $line = "NOT-IDENTICAL | $z | $($_.Exception.GetBaseException().Message)"
    }
    $line
    if ($line -notlike 'IDENTICAL*') { $allOk = $false }
}
if (-not $allOk) { exit 1 }
