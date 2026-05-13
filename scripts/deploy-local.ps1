#!/usr/bin/env pwsh
# deploy-local.ps1 -- Deploie dist/skills/ vers un workspace de test local
# ASCII-only pour compatibilite PowerShell 5.1 sans BOM UTF-8

param(
    [Parameter(Mandatory=$true)]
    [string]$TargetWorkspace,

    [switch]$Force,

    [switch]$IncludeInternalBuilder
)

$ErrorActionPreference = "Stop"

# Skills internes : par defaut exclus du deploiement workspace.
# === BEGIN GENERATED FROM module-manifest.yaml — DO NOT EDIT ===
$internalOnlySkills = @(
    "zwd-module-builder"
)
# === END GENERATED ===

$repoRoot = Resolve-Path (Join-Path $PSScriptRoot "..")
$sourceSkills = Join-Path $repoRoot "dist\skills"

if (-not (Test-Path $TargetWorkspace)) {
    throw "Workspace cible introuvable : $TargetWorkspace"
}

$targetSkills = Join-Path $TargetWorkspace ".claude\skills"

Write-Host "Deploiement local egoas" -ForegroundColor Cyan
Write-Host "   Source : $sourceSkills"
Write-Host "   Cible  : $targetSkills"
Write-Host ""

if (-not (Test-Path $targetSkills)) {
    New-Item -ItemType Directory -Path $targetSkills -Force | Out-Null
    Write-Host "  [OK] Cree $targetSkills" -ForegroundColor Green
}

# On collecte les skills distribuables (egoas-*) plus les internes si demande explicite.
$skills = Get-ChildItem -Path $sourceSkills -Directory | Where-Object {
    $_.Name -like "egoas-*" -or ($internalOnlySkills -contains $_.Name)
}

foreach ($skill in $skills) {
    $skillName = $skill.Name

    if (($internalOnlySkills -contains $skillName) -and (-not $IncludeInternalBuilder)) {
        Write-Host "  [SKIP] $skillName (skill interne -- utiliser -IncludeInternalBuilder pour le deployer)" -ForegroundColor Yellow
        continue
    }

    $targetSkill = Join-Path $targetSkills $skillName

    if ((Test-Path $targetSkill) -and -not $Force) {
        Write-Host "  [SKIP] $skillName existe deja -- utiliser -Force pour ecraser" -ForegroundColor Yellow
        continue
    }

    if (Test-Path $targetSkill) {
        Remove-Item $targetSkill -Recurse -Force
    }

    Copy-Item -Path $skill.FullName -Destination $targetSkill -Recurse -Force
    Write-Host "  [OK] $skillName deploye" -ForegroundColor Green
}

Write-Host ""
Write-Host "Deploiement termine" -ForegroundColor Green
Write-Host ""
Write-Host "Prochaines etapes :"
Write-Host "  1. Redemarrer Claude Code dans le workspace cible"
Write-Host "  2. Lancer /egoas-setup"
Write-Host "  3. Tester les workflows"
