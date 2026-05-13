#!/usr/bin/env pwsh
# validate-module.ps1 — Validation module avant commit/release

$ErrorActionPreference = "Stop"

$repoRoot = Resolve-Path (Join-Path $PSScriptRoot "..")
$distDir = Join-Path $repoRoot "dist"

Write-Host "Validation module egoas" -ForegroundColor Cyan
$errors = 0

# 1. Structure dist/
Write-Host "`n[1/7] Verification structure dist/..." -ForegroundColor Cyan
$expectedDirs = @(
    "dist\install.md",
    "dist\README.md",
    "dist\skills"
)
foreach ($path in $expectedDirs) {
    $fullPath = Join-Path $repoRoot $path
    if (-not (Test-Path $fullPath)) {
        Write-Host "  [MANQ] $path" -ForegroundColor Red
        $errors++
    } else {
        Write-Host "  [OK]   $path" -ForegroundColor Green
    }
}

# 2. Skills attendus
Write-Host "`n[2/7] Verification skills attendus..." -ForegroundColor Cyan
# === BEGIN GENERATED FROM module-manifest.yaml — DO NOT EDIT ===
$expectedSkills = @(
    "egoas-agent-analyste",
    "egoas-agent-pm",
    "egoas-agent-architecte",
    "egoas-agent-dev",
    "egoas-agent-recetteur",
    "egoas-agent-archiviste",
    "egoas-setup",
    "egoas-help",
    "egoas-agent-sitia",
    "egoas-agent-technicien-delphi",
    "egoas-continue",
    "egoas-dev",
    "egoas-doc-to-md",
    "egoas-document",
    "egoas-fix-bug",
    "egoas-memory-cure",
    "egoas-migrate-v12",
    "egoas-refactor",
    "egoas-review",
    "egoas-roadmap"
)
$internalOnlySkills = @(
    "zwd-module-builder"
)
# === END GENERATED ===
foreach ($skill in $expectedSkills) {
    $skillMd = Join-Path $distDir "skills\$skill\SKILL.md"
    if (-not (Test-Path $skillMd)) {
        Write-Host "  [MANQ] $skill" -ForegroundColor Red
        $errors++
    } else {
        Write-Host "  [OK]   $skill" -ForegroundColor Green
    }
}
foreach ($skill in $internalOnlySkills) {
    $skillMd = Join-Path $distDir "skills\$skill\SKILL.md"
    if (-not (Test-Path $skillMd)) {
        Write-Host "  [WARN] skill interne $skill absent (exclu des workspaces, mais devrait etre present pour le mainteneur)" -ForegroundColor Yellow
    } else {
        Write-Host "  [OK]   $skill (interne)" -ForegroundColor Green
    }
}

# 3. Assets egoas-setup
Write-Host "`n[3/7] Verification assets egoas-setup..." -ForegroundColor Cyan
$expectedAssets = @(
    "dist\skills\egoas-setup\assets\egoas-context.md",
    "dist\skills\egoas-setup\assets\CLAUDE.md",
    "dist\skills\egoas-setup\assets\module.yaml",
    "dist\skills\egoas-setup\assets\module-help.csv",
    "dist\skills\egoas-setup\assets\hooks\settings.template.json",
    "dist\skills\egoas-setup\assets\hooks\README.md",
    "dist\skills\egoas-setup\assets\hooks\lib\egoas_hook_common.py",
    "dist\skills\egoas-setup\assets\hooks\pre-tool-use\svn-commit-guard.py",
    "dist\skills\egoas-setup\assets\hooks\pre-tool-use\memory-tag-validate.py",
    "dist\skills\egoas-setup\assets\hooks\stop\restitution-lint.py",
    "dist\skills\egoas-setup\assets\hooks\session-start\memory-cure-reminder.py",
    "dist\skills\egoas-setup\scripts\merge-config.py",
    "dist\skills\egoas-setup\scripts\merge-help-csv.py",
    "dist\skills\egoas-setup\scripts\merge-hooks-settings.py"
)
foreach ($asset in $expectedAssets) {
    $fullPath = Join-Path $repoRoot $asset
    if (-not (Test-Path $fullPath)) {
        Write-Host "  [MANQ] $asset" -ForegroundColor Red
        $errors++
    } else {
        Write-Host "  [OK]   $asset" -ForegroundColor Green
    }
}

# 4. Anti-fuite
# Note : "RomainM4/zwd-module-egoas" est l'URL publique du repo GitHub -- whitelistee.
Write-Host "`n[4/7] Check anti-fuite..." -ForegroundColor Cyan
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
$leaks = 0
foreach ($pattern in $patterns) {
    $found = Get-ChildItem -Path $distDir -Recurse -File -ErrorAction SilentlyContinue | Select-String -Pattern $pattern -ErrorAction SilentlyContinue
    if ($found) {
        foreach ($match in $found) {
            $line = $match.Line
            $isWhitelisted = $false
            foreach ($wl in $whitelist) {
                if ($line -match $wl) {
                    $isWhitelisted = $true
                    break
                }
            }
            if (-not $isWhitelisted) {
                Write-Host "  [LEAK] '$pattern' : $($match.Path):$($match.LineNumber)" -ForegroundColor Red
                $leaks++
            }
        }
    }
}
if ($leaks -eq 0) {
    Write-Host "  [OK]   0 fuite" -ForegroundColor Green
} else {
    $errors += $leaks
}

# 5. Coherence references egoas-context.md (ne doit exister QUE dans egoas-setup/assets)
Write-Host "`n[5/7] Check coherence references egoas-context.md..." -ForegroundColor Cyan
$wrongRefs = Get-ChildItem -Path "$distDir\skills" -Recurse -Filter "SKILL.md" -ErrorAction SilentlyContinue |
    Where-Object { $_.Directory.Name -ne "egoas-setup" } |
    Select-String -Pattern "\./assets/egoas-context\.md" -ErrorAction SilentlyContinue
if ($wrongRefs) {
    foreach ($match in $wrongRefs) {
        Write-Host "  [BAD]  reference './assets/egoas-context.md' hors egoas-setup : $($match.Path):$($match.LineNumber)" -ForegroundColor Red
        $errors++
    }
} else {
    Write-Host "  [OK]   References coherentes" -ForegroundColor Green
}

# 6. Coherence version : module.yaml vs git tag le plus recent
Write-Host "`n[6/7] Check coherence version (module.yaml vs git tag)..." -ForegroundColor Cyan
$moduleYamlPath = Join-Path $repoRoot "dist\skills\egoas-setup\assets\module.yaml"
$moduleYamlVersion = $null
if (Test-Path $moduleYamlPath) {
    $content = Get-Content $moduleYamlPath -Raw
    if ($content -match '(?m)^version:\s*[''"]?([\w.-]+)') {
        $moduleYamlVersion = $Matches[1]
    }
}
$lastGitTag = $null
try {
    $lastGitTag = (& git -C $repoRoot describe --tags --abbrev=0 2>$null).Trim()
    if ($lastGitTag -match "^v(.+)$") {
        $lastGitTag = $Matches[1]
    }
} catch {
    # Pas de tag encore -- skip silencieux
}
if ($moduleYamlVersion -and $lastGitTag) {
    if ($moduleYamlVersion -eq $lastGitTag) {
        Write-Host "  [OK]   module.yaml = $moduleYamlVersion = git tag v$lastGitTag" -ForegroundColor Green
    } else {
        Write-Host "  [WARN] module.yaml ($moduleYamlVersion) != git tag v$lastGitTag (bump prevu ?)" -ForegroundColor Yellow
    }
} elseif ($moduleYamlVersion) {
    Write-Host "  [INFO] module.yaml = $moduleYamlVersion (aucun git tag encore)" -ForegroundColor Cyan
} else {
    Write-Host "  [WARN] version introuvable dans module.yaml" -ForegroundColor Yellow
}

# 7. Sync drift : module-manifest.yaml vs fichiers derives
Write-Host "`n[7/7] Check sync drift (manifest vs derived files)..." -ForegroundColor Cyan
$syncScript = Join-Path $repoRoot "scripts\sync-from-manifest.py"
$manifestPath = Join-Path $repoRoot "module-manifest.yaml"
if (-not (Test-Path $syncScript) -or -not (Test-Path $manifestPath)) {
    Write-Host "  [WARN] sync-from-manifest.py ou module-manifest.yaml absent -- skip" -ForegroundColor Yellow
}
else {
    $pythonLauncher = $null
    foreach ($candidate in @("py", "python3", "python")) {
        $exe = (Get-Command $candidate -ErrorAction SilentlyContinue)
        if ($exe) { $pythonLauncher = $candidate; break }
    }
    if (-not $pythonLauncher) {
        Write-Host "  [WARN] Aucun launcher Python detecte -- check sync skip" -ForegroundColor Yellow
    }
    else {
        $cmdArgs = if ($pythonLauncher -eq "py") { @("-3", $syncScript, "--check-only") } else { @($syncScript, "--check-only") }
        & $pythonLauncher @cmdArgs
        if ($LASTEXITCODE -eq 0) {
            Write-Host "  [OK]   manifest et fichiers derives synchronises" -ForegroundColor Green
        }
        else {
            Write-Host "  [DRIFT] Lancer 'python scripts/sync-from-manifest.py' pour aligner." -ForegroundColor Red
            $errors++
        }
    }
}

# Resume
Write-Host "`n========================" -ForegroundColor Cyan
if ($errors -eq 0) {
    Write-Host "Module valide -- 0 erreur" -ForegroundColor Green
    exit 0
} else {
    Write-Host "$errors erreur(s) detectee(s) -- corriger avant commit/release" -ForegroundColor Red
    exit 1
}
