#!/usr/bin/env pwsh
# build-zip.ps1 — Assemble dist/ en archive egoas-v{version}.zip

param(
    [string]$Version = $null,
    [string]$OutputDir = "releases"
)

$ErrorActionPreference = "Stop"

# === BEGIN GENERATED FROM module-manifest.yaml — DO NOT EDIT ===
$internalOnlySkills = @(
    "zwd-module-builder"
)
# === END GENERATED ===

# Résolution de la version
if (-not $Version) {
    $moduleYaml = Join-Path $PSScriptRoot "..\dist\skills\egoas-setup\assets\module.yaml"
    if (Test-Path $moduleYaml) {
        $content = Get-Content $moduleYaml -Raw
        if ($content -match '(?m)^version:\s*[''"]?([\w.-]+)') {
            $Version = $Matches[1]
        }
    }
    if (-not $Version) {
        throw "Version non fournie et introuvable dans module.yaml. Utiliser -Version X.Y.Z"
    }
}

Write-Host "Build egoas-v$Version.zip" -ForegroundColor Cyan

$repoRoot = Resolve-Path (Join-Path $PSScriptRoot "..")
$distDir = Join-Path $repoRoot "dist"
$outputFullPath = Join-Path $repoRoot $OutputDir

if (-not (Test-Path $distDir)) {
    throw "Dossier dist/ introuvable a $distDir"
}

if (-not (Test-Path $outputFullPath)) {
    New-Item -ItemType Directory -Path $outputFullPath | Out-Null
}

# Anti-fuite avant packaging
# Note : "RomainM4/zwd-module-egoas" est l'URL publique du repo GitHub -- whitelistee.
Write-Host "Check anti-fuite sur dist/..." -ForegroundColor Cyan
# === BEGIN GENERATED FROM module-manifest.yaml — DO NOT EDIT ===
$patterns = @(
    "Romain",
    "r\.molle",
    "rorororopo"
)
$whitelist = @(
    "RomainM4/zwd-module-egoas",
    "github\.com/RomainM4"
)
# === END GENERATED ===
$leaksFound = $false
foreach ($pattern in $patterns) {
    $found = Get-ChildItem -Path $distDir -Recurse -File | Select-String -Pattern $pattern
    if ($found) {
        foreach ($m in $found) {
            $line = $m.Line
            $isWhitelisted = $false
            foreach ($wl in $whitelist) {
                if ($line -match $wl) {
                    $isWhitelisted = $true
                    break
                }
            }
            if (-not $isWhitelisted) {
                Write-Host "  Fuite detectee : $($m.Path):$($m.LineNumber) (pattern '$pattern')" -ForegroundColor Red
                $leaksFound = $true
            }
        }
    }
}
if ($leaksFound) {
    throw "Fuites detectees -- corriger avant packaging"
}
Write-Host "  0 fuite detectee" -ForegroundColor Green

# Création du zip
$zipPath = Join-Path $outputFullPath "egoas-v$Version.zip"
if (Test-Path $zipPath) {
    Remove-Item $zipPath -Force
}

Write-Host "Creation $zipPath..." -ForegroundColor Cyan

# Staging temporaire dans le repo (evite les chemins 8.3 du %TEMP% Windows).
$stagingDir = Join-Path $repoRoot ".build-staging-$(Get-Random)"
if (Test-Path $stagingDir) {
    Remove-Item -Path $stagingDir -Recurse -Force
}
New-Item -ItemType Directory -Path $stagingDir | Out-Null
try {
    Copy-Item -Path "$distDir\*" -Destination $stagingDir -Recurse -Force

    foreach ($internalSkill in $internalOnlySkills) {
        $internalPath = Join-Path $stagingDir "skills\$internalSkill"
        if (Test-Path -LiteralPath $internalPath) {
            Write-Host "  Exclusion du zip : $internalSkill (skill interne)" -ForegroundColor Yellow
            Remove-Item -LiteralPath $internalPath -Recurse -Force
        }
    }

    Compress-Archive -Path "$stagingDir\*" -DestinationPath $zipPath -CompressionLevel Optimal
}
finally {
    if (Test-Path -LiteralPath $stagingDir) {
        Remove-Item -LiteralPath $stagingDir -Recurse -Force -ErrorAction SilentlyContinue
    }
}

$size = (Get-Item $zipPath).Length / 1KB
Write-Host "Archive produite : $zipPath ($([math]::Round($size, 1)) KB)" -ForegroundColor Green
Write-Host ""
Write-Host "Prochaine etape : publier la release GitHub" -ForegroundColor Cyan
Write-Host "   gh release create v$Version `"$zipPath`" --title `"egoas v$Version`" --notes-file CHANGELOG.md"
