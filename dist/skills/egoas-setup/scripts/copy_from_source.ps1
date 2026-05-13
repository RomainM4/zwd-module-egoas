<#
.SYNOPSIS
    Copy source files from the project tree into the workfiles/ folder of an active egoas case.

.DESCRIPTION
    Generic copy-from-source script. Default behavior: byte-faithful copy preserving the original
    encoding, with a parallel snapshot in backups/ for rollback.

    If the workspace declares a non-default encoding via integrations.yaml > project.encoding
    (e.g. 'cp1252'), the workfiles/ copy is decoded to UTF-8 (without BOM) and the backup keeps
    the original bytes. Otherwise both copies are byte-identical to the source.

    The destination layout under {egoas_output_folder}/{slug}/ :
        workfiles/<rel-path>     — UTF-8 working copy (editable by the agent)
        backups/<rel-path>       — byte-faithful snapshot of the source for rollback

.PARAMETER Src
    Source path relative to the project root, or absolute path inside the project root.

.PARAMETER Slug
    Slug of the active case (folder name in {egoas_output_folder}). Required.

.PARAMETER Recurse
    If set and -Src is a directory, copy recursively.

.PARAMETER ProjectRoot
    Project root. Defaults to $env:CLAUDE_PROJECT_DIR or current working directory.

.PARAMETER OutputFolder
    Path of {egoas_output_folder} relative to project root. Default: '_egoas/egoas-court'.

.PARAMETER SourceEncoding
    Override of the source encoding. If empty: read from _egoas/integrations.yaml or default UTF-8.

.EXAMPLE
    .\copy_from_source.ps1 -Src 'src/Foo.cs' -Slug '2026-04-30_fix-bug-42'
.EXAMPLE
    .\copy_from_source.ps1 -Src 'src/Module/' -Slug '2026-04-30_refactor-x' -Recurse
#>

[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)] [string] $Src,
    [Parameter(Mandatory = $true)] [string] $Slug,
    [switch] $Recurse,
    [string] $ProjectRoot = "",
    [string] $OutputFolder = "_egoas/egoas-court",
    [string] $SourceEncoding = ""
)

$ErrorActionPreference = 'Stop'

if (-not $ProjectRoot) {
    if ($env:CLAUDE_PROJECT_DIR) {
        $ProjectRoot = $env:CLAUDE_PROJECT_DIR
    }
    else {
        $ProjectRoot = (Get-Location).Path
    }
}

$ProjectRoot = (Resolve-Path -LiteralPath $ProjectRoot).Path

# Resolve source absolute path (must remain inside the project root — containment).
if ([System.IO.Path]::IsPathRooted($Src)) {
    $absSrc = (Resolve-Path -LiteralPath $Src -ErrorAction SilentlyContinue)
}
else {
    $absSrc = (Resolve-Path -LiteralPath (Join-Path $ProjectRoot $Src) -ErrorAction SilentlyContinue)
}

if (-not $absSrc) {
    Write-Error "Source path not found: $Src"
    exit 1
}
$absSrc = $absSrc.Path

if (-not $absSrc.StartsWith($ProjectRoot, [System.StringComparison]::OrdinalIgnoreCase)) {
    Write-Error "Source path is outside the project root (containment violation): $absSrc"
    exit 1
}

$caseRoot = Join-Path $ProjectRoot (Join-Path $OutputFolder $Slug)
if (-not (Test-Path -LiteralPath $caseRoot)) {
    Write-Error "Case folder not found: $caseRoot — the case must exist before copy_from_source."
    exit 1
}

# Determine source encoding (optional override > integrations.yaml > default UTF-8).
function Read-SourceEncoding {
    param([string]$ProjectRoot, [string]$Override)
    if ($Override) { return $Override }
    $integrationsPath = Join-Path $ProjectRoot "_egoas/integrations.yaml"
    if (-not (Test-Path -LiteralPath $integrationsPath)) { return "utf-8" }
    $content = Get-Content -LiteralPath $integrationsPath -Raw -Encoding UTF8 -ErrorAction SilentlyContinue
    if (-not $content) { return "utf-8" }
    if ($content -match '(?m)^\s*encoding\s*:\s*[''"]?([\w.-]+)') {
        return $Matches[1]
    }
    return "utf-8"
}

$encoding = Read-SourceEncoding -ProjectRoot $ProjectRoot -Override $SourceEncoding
$convert = ($encoding.ToLowerInvariant() -ne 'utf-8')

# Build the file list.
$files = @()
if ((Get-Item -LiteralPath $absSrc).PSIsContainer) {
    if (-not $Recurse) {
        Write-Error "Source is a directory; use -Recurse to copy recursively: $absSrc"
        exit 1
    }
    $files = Get-ChildItem -LiteralPath $absSrc -Recurse -File
}
else {
    $files = @(Get-Item -LiteralPath $absSrc)
}

$count = 0
foreach ($file in $files) {
    $rel = $file.FullName.Substring($ProjectRoot.Length).TrimStart('\', '/')
    $dstWorkfile = Join-Path (Join-Path $caseRoot 'workfiles') $rel
    $dstBackup = Join-Path (Join-Path $caseRoot 'backups') $rel

    New-Item -ItemType Directory -Path (Split-Path -Parent $dstWorkfile) -Force | Out-Null
    New-Item -ItemType Directory -Path (Split-Path -Parent $dstBackup) -Force | Out-Null

    # Backup: byte-faithful snapshot (always).
    Copy-Item -LiteralPath $file.FullName -Destination $dstBackup -Force

    if ($convert) {
        # Decode source to UTF-8 (no BOM) into workfiles/.
        $bytes = [System.IO.File]::ReadAllBytes($file.FullName)
        try {
            $srcEnc = [System.Text.Encoding]::GetEncoding($encoding)
        }
        catch {
            Write-Error "Unknown source encoding: $encoding (configure _egoas/integrations.yaml > project.encoding)"
            exit 1
        }
        $text = $srcEnc.GetString($bytes)
        $utf8NoBom = New-Object System.Text.UTF8Encoding($false)
        [System.IO.File]::WriteAllText($dstWorkfile, $text, $utf8NoBom)
    }
    else {
        Copy-Item -LiteralPath $file.FullName -Destination $dstWorkfile -Force
    }

    $count++
    Write-Host "[copy_from_source] $rel"
}

Write-Host "[copy_from_source] Done. $count file(s) copied to workfiles/ and backups/."
