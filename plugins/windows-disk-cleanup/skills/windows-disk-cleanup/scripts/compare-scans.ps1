<#
.SYNOPSIS
  Compare two directory inventories from the same root. Missing rows have unknown sizes.
.EXAMPLE
  ./compare-scans.ps1 -Before old/J_dirs.csv -After new/J_dirs.csv -Depth 2
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$Before,
    [Parameter(Mandatory)][string]$After,
    [ValidateRange(0, 512)][int]$Depth = 0
)
$ErrorActionPreference = 'Stop'
function Read-WdcInventory([string]$File) {
    $rows = @{}
    if ((Get-Content -LiteralPath $File -TotalCount 1) -ne 'Path,Depth,Bytes,Files') {
        throw "Invalid scan header in $File"
    }
    foreach ($row in Import-Csv -LiteralPath $File) {
        if (!$row.Path -or ![IO.Path]::IsPathFullyQualified($row.Path)) {
            throw "Expected absolute path in $File"
        }
        $row.Path = [IO.Path]::GetFullPath($row.Path)
        if ($rows.ContainsKey($row.Path) -or $row.Depth -notmatch '^\d+$' -or
            $row.Bytes -notmatch '^\d+$' -or $row.Files -notmatch '^\d+$') {
            throw "Invalid or duplicate scan row in $File"
        }
        $rows[$row.Path] = $row
    }
    return $rows
}
$old = Read-WdcInventory $Before
$new = Read-WdcInventory $After
$roots = @(@($old.Keys) + @($new.Keys) | ForEach-Object { [IO.Path]::GetPathRoot($_) } | Sort-Object -Unique)
if ($roots.Count -gt 1) { throw 'Cannot compare different volumes' }
$paths = @($old.Keys) + @($new.Keys) | Sort-Object -Unique
$changes = foreach ($path in $paths) {
    $a = $old[$path]
    $b = $new[$path]
    $level = if ($a) { [int]$a.Depth } else { [int]$b.Depth }
    if ($Depth -and $level -ne $Depth) { continue }
    $delta = if ($a -and $b) { [long]$b.Bytes - [long]$a.Bytes }
    $state = if (!$a) { 'only-after' } elseif (!$b) { 'only-before' }
             elseif ($delta -gt 0) { 'grew' } elseif ($delta -lt 0) { 'shrank' } else { 'unchanged' }
    [pscustomobject]@{
        Path = $path
        Depth = $level
        State = $state
        BeforeBytes = $a.Bytes
        AfterBytes = $b.Bytes
        DeltaBytes = $delta
    }
}
$changes | Sort-Object DeltaBytes -Descending
