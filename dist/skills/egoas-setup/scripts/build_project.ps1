<#
.SYNOPSIS
    Build a project component using the workspace-declared build driver.

.DESCRIPTION
    Generic build wrapper. Reads the build command for the targeted component from
    _egoas/integrations.yaml > build_drivers (a map of component → command template), or falls back
    to a single _egoas/integrations.yaml > build.command if the workspace has only one buildable
    component.

    The build runs with stdout + stderr captured into a log file under _egoas/logs/, and the script
    returns the same exit code as the underlying command.

    Build templates may contain these placeholders:
        {project-root}    — absolute path of the project root
        {component}       — value of -Component
        {timestamp}       — ISO timestamp at script run

    Example integrations.yaml :

        build_drivers:
          server: 'dotnet build {project-root}/src/Server/Server.csproj -c Release'
          client: 'msbuild {project-root}/src/Client/Client.sln /t:Rebuild /p:Configuration=Release'

.PARAMETER Component
    Component name as keyed in integrations.yaml > build_drivers. Required if multiple drivers
    are configured; optional otherwise.

.PARAMETER ProjectRoot
    Project root. Defaults to $env:CLAUDE_PROJECT_DIR or current working directory.

.PARAMETER LogFolder
    Folder for build logs, relative to project root. Default: '_egoas/logs'.

.EXAMPLE
    .\build_project.ps1 -Component 'server'
#>

[CmdletBinding()]
param(
    [string] $Component = "",
    [string] $ProjectRoot = "",
    [string] $LogFolder = "_egoas/logs"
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
$integrationsPath = Join-Path $ProjectRoot "_egoas/integrations.yaml"

if (-not (Test-Path -LiteralPath $integrationsPath)) {
    Write-Error "integrations.yaml not found: $integrationsPath. Run /egoas-setup first."
    exit 1
}

# Lightweight YAML parsing — supports two shapes:
#   1) build_drivers:
#        <component>: '<command>'
#   2) build:
#        command: '<command>'
$content = Get-Content -LiteralPath $integrationsPath -Raw -Encoding UTF8

$buildCommand = ""

if ($Component) {
    $pattern = '(?m)^\s*' + [regex]::Escape($Component) + '\s*:\s*[''"]?(.+?)[''"]?\s*$'
    if ($content -match $pattern) {
        $buildCommand = $Matches[1].Trim()
    }
}

if (-not $buildCommand -and $content -match '(?ms)^build\s*:.*?^\s*command\s*:\s*[''"]?(.+?)[''"]?\s*$') {
    $buildCommand = $Matches[1].Trim()
}

if (-not $buildCommand) {
    Write-Error @"
No build command found in integrations.yaml.
Configure either :
  build_drivers:
    <component-name>: '<command-template>'
or :
  build:
    command: '<command-template>'

Available placeholders : {project-root}, {component}, {timestamp}
"@
    exit 1
}

$timestamp = (Get-Date -Format 'yyyyMMddTHHmmss')
$buildCommand = $buildCommand `
    -replace '\{project-root\}', $ProjectRoot.Replace('\', '/') `
    -replace '\{component\}', $Component `
    -replace '\{timestamp\}', $timestamp

$logFolderAbs = Join-Path $ProjectRoot $LogFolder
New-Item -ItemType Directory -Path $logFolderAbs -Force | Out-Null

$componentSlug = if ($Component) { $Component } else { 'default' }
$logPath = Join-Path $logFolderAbs ("build-{0}-{1}.log" -f $componentSlug, $timestamp)

Write-Host "[build_project] Component : $componentSlug"
Write-Host "[build_project] Command   : $buildCommand"
Write-Host "[build_project] Log       : $logPath"
Write-Host "[build_project] ---"

$startedAt = Get-Date
& cmd.exe /c "$buildCommand" 2>&1 | Tee-Object -FilePath $logPath
$exitCode = $LASTEXITCODE
$endedAt = Get-Date
$elapsed = ($endedAt - $startedAt).TotalSeconds

Write-Host "[build_project] ---"
Write-Host ("[build_project] Exit : {0} ({1:N1}s)" -f $exitCode, $elapsed)
exit $exitCode
