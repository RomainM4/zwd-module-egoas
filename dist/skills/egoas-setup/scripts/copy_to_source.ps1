<#
.SYNOPSIS
    Copy validated workfiles back to the project source tree.

.DESCRIPTION
    Symmetric counterpart of copy_from_source.ps1. Operator-triggered only — never run automatically
    by an agent. Copies workfiles/<rel> to <project-root>/<rel>, with optional encoding conversion
    if the workspace declares a non-default encoding.

    No .bak files are written into the source tree; the rollback snapshot lives in backups/ from
    the initial copy_from_source pass.

.PARAMETER Slug
    Slug of the active case. Required.

.PARAMETER ProjectRoot
    Project root. Defaults to $env:CLAUDE_PROJECT_DIR or current working directory.

.PARAMETER OutputFolder
    Path of {egoas_output_folder} relative to project root. Default: '_egoas/egoas-court'.

.PARAMETER TargetEncoding
    Override of the target encoding. If empty: read from _egoas/integrations.yaml or default UTF-8.

.PARAMETER WhatIf
    Dry-run: print the operations that would be performed, without writing.

.EXAMPLE
    .\copy_to_source.ps1 -Slug '2026-04-30_fix-bug-42'
.EXAMPLE
    .\copy_to_source.ps1 -Slug '2026-04-30_refactor-x' -WhatIf
#>

[CmdletBinding(SupportsShouldProcess = $true)]
param(
    [Parameter(Mandatory = $true)] [string] $Slug,
    [string] $ProjectRoot = "",
    [string] $OutputFolder = "_egoas/egoas-court",
    [string] $TargetEncoding = ""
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
$caseRoot = Join-Path $ProjectRoot (Join-Path $OutputFolder $Slug)
$workfilesRoot = Join-Path $caseRoot 'workfiles'

if (-not (Test-Path -LiteralPath $workfilesRoot)) {
    Write-Error "workfiles/ folder not found: $workfilesRoot"
    exit 1
}

function Read-TargetEncoding {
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

function Read-EolStyle {
    param([string]$ProjectRoot)
    $integrationsPath = Join-Path $ProjectRoot "_egoas/integrations.yaml"
    if (-not (Test-Path -LiteralPath $integrationsPath)) { return "lf" }
    $content = Get-Content -LiteralPath $integrationsPath -Raw -Encoding UTF8 -ErrorAction SilentlyContinue
    if (-not $content) { return "lf" }
    if ($content -match '(?m)^\s*eol\s*:\s*[''"]?(lf|crlf)') {
        return $Matches[1].ToLowerInvariant()
    }
    return "lf"
}

$encoding = Read-TargetEncoding -ProjectRoot $ProjectRoot -Override $TargetEncoding
$eol = Read-EolStyle -ProjectRoot $ProjectRoot
$convert = ($encoding.ToLowerInvariant() -ne 'utf-8' -or $eol -eq 'crlf')

$count = 0
$files = Get-ChildItem -LiteralPath $workfilesRoot -Recurse -File
foreach ($file in $files) {
    $rel = $file.FullName.Substring($workfilesRoot.Length).TrimStart('\', '/')
    $dst = Join-Path $ProjectRoot $rel

    if (-not $PSCmdlet.ShouldProcess($dst, "copy_to_source")) {
        Write-Host "[copy_to_source] DRY-RUN $rel → $dst"
        continue
    }

    New-Item -ItemType Directory -Path (Split-Path -Parent $dst) -Force | Out-Null

    if ($convert) {
        $text = [System.IO.File]::ReadAllText($file.FullName, [System.Text.UTF8Encoding]::new($false))
        if ($eol -eq 'crlf') {
            $text = $text -replace "(?<!\r)\n", "`r`n"
        }
        try {
            $dstEnc = [System.Text.Encoding]::GetEncoding($encoding)
        }
        catch {
            Write-Error "Unknown target encoding: $encoding"
            exit 1
        }
        $bytes = $dstEnc.GetBytes($text)
        [System.IO.File]::WriteAllBytes($dst, $bytes)
    }
    else {
        Copy-Item -LiteralPath $file.FullName -Destination $dst -Force
    }

    $count++
    Write-Host "[copy_to_source] $rel"
}

Write-Host "[copy_to_source] Done. $count file(s) copied to project source."
Write-Host "[copy_to_source] Rollback snapshot still available in $caseRoot/backups/"
