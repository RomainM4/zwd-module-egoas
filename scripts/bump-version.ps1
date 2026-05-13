#!/usr/bin/env pwsh
# bump-version.ps1 -- Bump atomique de la version module egoas.
#
# Met a jour :
#   1. module-manifest.yaml > module.version
#   2. lance sync-from-manifest.py (propage vers tous les fichiers derives)
#   3. CHANGELOG.md : deplace [Unreleased] vers [X.Y.Z] - YYYY-MM-DD
#   4. dist/skills/egoas-setup/assets/egoas-context.md (table Historique : append row, si present)
#
# Usage :
#   .\scripts\bump-version.ps1 -NewVersion 0.1.0
#   .\scripts\bump-version.ps1 -NewVersion 0.2.0 -ReleaseDate 2026-05-15
#
# Apres bump, l'operateur :
#   - revue les diffs : git diff
#   - validate : .\scripts\validate-module.ps1
#   - build :   .\scripts\build-zip.ps1
#   - tag/release : git tag v{X.Y.Z} ; git push origin v{X.Y.Z} ; gh release create

param(
    [Parameter(Mandatory = $true)]
    [string]$NewVersion,

    [string]$ReleaseDate = (Get-Date -Format 'yyyy-MM-dd'),

    [string]$ChangeNote = ""
)

$ErrorActionPreference = "Stop"

if ($NewVersion -notmatch '^\d+\.\d+\.\d+$') {
    throw "Format version attendu : X.Y.Z (recu : $NewVersion)"
}

$repoRoot = Resolve-Path (Join-Path $PSScriptRoot "..")
$manifestPath = Join-Path $repoRoot "module-manifest.yaml"
$changelogPath = Join-Path $repoRoot "CHANGELOG.md"
$contextPath = Join-Path $repoRoot "dist\skills\egoas-setup\assets\egoas-context.md"
$syncScript = Join-Path $repoRoot "scripts\sync-from-manifest.py"

foreach ($p in @($manifestPath, $changelogPath, $syncScript)) {
    if (-not (Test-Path $p)) { throw "Fichier requis introuvable : $p" }
}
# Le egoas-context.md peut etre absent pendant la construction initiale du module.
# Le script gere ce cas en sautant l'etape 4 si absent.

# === 1. Mise a jour module-manifest.yaml ===
Write-Host "[1/4] Update module-manifest.yaml -> version: '$NewVersion'" -ForegroundColor Cyan
$manifestContent = Get-Content $manifestPath -Raw -Encoding UTF8
$oldVersionMatch = [regex]::Match($manifestContent, "(?m)^(?<prefix>\s*version:\s*)['""](?<v>[^'""]+)['""]")
if (-not $oldVersionMatch.Success) {
    throw "Impossible de trouver 'version: ...' dans module-manifest.yaml"
}
$oldVersion = $oldVersionMatch.Groups['v'].Value
if ($oldVersion -eq $NewVersion) {
    Write-Host "  [INFO] version deja a $NewVersion -- skip" -ForegroundColor Yellow
}
else {
    Write-Host "  $oldVersion -> $NewVersion"
    $manifestContent = [regex]::Replace(
        $manifestContent,
        "(?m)^(\s*version:\s*)['""][^'""]+['""]",
        "`$1'$NewVersion'",
        1
    )
    # last_updated tag
    $manifestContent = [regex]::Replace(
        $manifestContent,
        "(?m)^last_updated:\s*['""][^'""]+['""]",
        "last_updated: '$ReleaseDate'",
        1
    )
    Set-Content $manifestPath -Value $manifestContent -Encoding UTF8 -NoNewline
}

# === 2. sync-from-manifest.py ===
Write-Host "`n[2/4] Sync depuis manifest vers fichiers derives" -ForegroundColor Cyan
$pythonLauncher = $null
foreach ($candidate in @("py", "python3", "python")) {
    if (Get-Command $candidate -ErrorAction SilentlyContinue) {
        $pythonLauncher = $candidate
        break
    }
}
if (-not $pythonLauncher) {
    throw "Aucun launcher Python detecte (py / python3 / python)."
}
$cmdArgs = if ($pythonLauncher -eq "py") { @("-3", $syncScript) } else { @($syncScript) }
& $pythonLauncher @cmdArgs
if ($LASTEXITCODE -ne 0) {
    throw "sync-from-manifest.py a echoue (exit $LASTEXITCODE)"
}

# === 3. CHANGELOG.md : [Unreleased] -> [X.Y.Z] ===
Write-Host "`n[3/4] Update CHANGELOG.md ([Unreleased] -> [$NewVersion] - $ReleaseDate)" -ForegroundColor Cyan
$changelog = Get-Content $changelogPath -Raw -Encoding UTF8

$unreleasedHeaderRe = '(?m)^## \[Unreleased\]\s*$'
if ($changelog -match $unreleasedHeaderRe) {
    # Replace [Unreleased] with [X.Y.Z] - date and add a fresh empty [Unreleased] above.
    $changelog = [regex]::Replace(
        $changelog,
        $unreleasedHeaderRe,
        "## [Unreleased]`n`n## [$NewVersion] - $ReleaseDate",
        1
    )
    Write-Host "  [Unreleased] block promu en [$NewVersion]"
}
else {
    Write-Host "  [WARN] Aucune section [Unreleased] trouvee -- pas de promotion auto" -ForegroundColor Yellow
}

# Append link reference if not already present
$linkRefRe = "(?m)^\[$([regex]::Escape($NewVersion))\]:"
if ($changelog -notmatch $linkRefRe) {
    $repoUrlMatch = [regex]::Match((Get-Content $manifestPath -Raw), "(?m)^\s*github_repo:\s*['""]([^'""]+)['""]")
    if ($repoUrlMatch.Success) {
        $repoUrl = $repoUrlMatch.Groups[1].Value
        $newLink = "[$NewVersion]: https://github.com/$repoUrl/releases/tag/v$NewVersion"
        if ($changelog -match "(?ms)\n(\[\d+\.\d+\.\d+\]: .+)$") {
            $changelog = $changelog.TrimEnd() + "`n$newLink`n"
        }
        else {
            $changelog = $changelog.TrimEnd() + "`n`n$newLink`n"
        }
    }
}

Set-Content $changelogPath -Value $changelog -Encoding UTF8 -NoNewline

# === 4. egoas-context.md : append row dans table Historique (si fichier present) ===
Write-Host "`n[4/4] Update egoas-context.md (Historique des versions)" -ForegroundColor Cyan
if (-not (Test-Path $contextPath)) {
    Write-Host "  [INFO] egoas-context.md absent (construction initiale ?) -- skip" -ForegroundColor Yellow
}
else {
    $context = Get-Content $contextPath -Raw -Encoding UTF8

    $histTableRe = '(?ms)(## Historique des versions\s*\r?\n\s*\r?\n\| Version \| Date \| Changements \|\s*\r?\n\|[^\r\n]+\|\s*\r?\n)((?:\|[^\r\n]+\|\s*\r?\n)+)'
    $histMatch = [regex]::Match($context, $histTableRe)
    if ($histMatch.Success) {
        $existingRows = $histMatch.Groups[2].Value
        $existingRowAlreadyHasVersion = $existingRows -match "(?m)^\|\s*``$([regex]::Escape($NewVersion))``"
        if ($existingRowAlreadyHasVersion) {
            Write-Host "  [INFO] ligne deja presente pour $NewVersion -- skip" -ForegroundColor Yellow
        }
        else {
            $note = if ($ChangeNote) { $ChangeNote } else { "Bump $oldVersion -> $NewVersion (cf. CHANGELOG.md)." }
            $newRow = "| ``$NewVersion`` | $ReleaseDate | $note |`n"
            $context = [regex]::Replace(
                $context,
                $histTableRe,
                { param($m) $m.Groups[1].Value + $m.Groups[2].Value + $newRow },
                1
            )
            Set-Content $contextPath -Value $context -Encoding UTF8 -NoNewline
            Write-Host "  Ligne ajoutee dans Historique."
        }
    }
    else {
        Write-Host "  [WARN] Table 'Historique des versions' introuvable -- patch skip" -ForegroundColor Yellow
    }
}

Write-Host "`n========================" -ForegroundColor Cyan
Write-Host "Bump termine : $oldVersion -> $NewVersion ($ReleaseDate)" -ForegroundColor Green
Write-Host ""
Write-Host "Prochaines etapes :" -ForegroundColor Cyan
Write-Host "  1. git diff                                       -- revue des modifications"
Write-Host "  2. .\scripts\validate-module.ps1                  -- check coherence"
Write-Host "  3. Editer CHANGELOG.md section [$NewVersion]      -- decrire les changements"
Write-Host "  4. git add . ; git commit -m 'release v$NewVersion'"
Write-Host "  5. git tag -a v$NewVersion -m 'egoas v$NewVersion'"
Write-Host "  6. git push ; git push origin v$NewVersion"
Write-Host "  7. .\scripts\build-zip.ps1                        -- produit le zip"
Write-Host "  8. gh release create v$NewVersion .\releases\egoas-v$NewVersion.zip"
