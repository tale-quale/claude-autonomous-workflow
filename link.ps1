<#
Points Claude Code's config folder at this repo: one import line in CLAUDE.md,
and folder links (junctions) for the workflow skills.

Run it after you move or rename this folder, and once on a new PC after cloning:

    .\link.ps1

It needs no admin rights. It changes nothing when the config folder holds real
rules text or a real skill folder. Design: docs/epics/workflow-repo.md.
#>

$ErrorActionPreference = 'Stop'

$repo = $PSScriptRoot
$config = if ($env:CLAUDE_CONFIG_DIR) { $env:CLAUDE_CONFIG_DIR } else { Join-Path $HOME '.claude' }
$config = [IO.Path]::GetFullPath($config)
$skills = @('autonomous-development', 'brainstorming', 'find-skill', 'genre-research')
$skillsDir = Join-Path $config 'skills'
$rulesPath = Join-Path $config 'CLAUDE.md'
$importLine = '@' + ((Join-Path $repo 'CLAUDE.md') -replace '\\', '/')
$utf8 = New-Object System.Text.UTF8Encoding $false
$wanted = $utf8.GetBytes("$importLine`n")

function Get-Kind([string]$path) {
    # 'absent', 'link' or 'real'. A broken link still counts as a link.
    $attributes = [int](New-Object System.IO.DirectoryInfo $path).Attributes
    if ($attributes -eq -1) { return 'absent' }
    if ($attributes -band [int][IO.FileAttributes]::ReparsePoint) { return 'link' }
    return 'real'
}

function Get-FullPath([string]$path) {
    return [IO.Path]::GetFullPath($path).TrimEnd('\')
}

function Get-LinkTarget([string]$path) {
    if (-not (Test-Path -LiteralPath $path)) { return $null }
    $target = @((Get-Item -LiteralPath $path -Force).Target)[0]
    if (-not $target) { return $null }
    return Get-FullPath $target
}

function Remove-Link([string]$path) {
    # Removes the link only. Remove-Item -Recurse could delete the files it points to.
    if ((New-Object System.IO.DirectoryInfo $path).Attributes -band [IO.FileAttributes]::Directory) {
        [IO.Directory]::Delete($path)
    } else {
        [IO.File]::Delete($path)
    }
}

function Test-Pointer([string]$path) {
    $lines = @([IO.File]::ReadAllText($path) -split "`r?`n" | Where-Object { $_.Trim() -ne '' })
    return ($lines.Count -eq 1) -and $lines[0].Trim().StartsWith('@')
}

function Test-SameBytes([string]$path, [byte[]]$bytes) {
    return [Convert]::ToBase64String([IO.File]::ReadAllBytes($path)) -eq [Convert]::ToBase64String($bytes)
}

# 1. Check everything first.
$problems = @()
foreach ($file in @('CLAUDE.md') + @($skills | ForEach-Object { "skills\$_\SKILL.md" })) {
    if (-not (Test-Path -LiteralPath (Join-Path $repo $file) -PathType Leaf)) {
        $problems += "the repo has no $file"
    }
}
if ((Get-Kind $rulesPath) -ne 'absent') {
    if ((Test-Path -LiteralPath $rulesPath -PathType Container) -or -not (Test-Pointer $rulesPath)) {
        $problems += "$rulesPath holds real rules text, not an import line"
    }
}
foreach ($name in $skills) {
    $path = Join-Path $skillsDir $name
    if ((Get-Kind $path) -eq 'real') {
        $problems += "$path is a real folder or file, not a link"
    }
}
if ($problems.Count -gt 0) {
    Write-Output 'link.ps1 changed nothing:'
    $problems | ForEach-Object { Write-Output "  $_" }
    Write-Output 'Move these away first, then run link.ps1 again.'
    exit 1
}

# 2. Then change what differs.
$report = @()
$status = 'unchanged'
if ((Get-Kind $rulesPath) -eq 'absent') {
    $status = 'created'
} elseif (-not (Test-SameBytes $rulesPath $wanted)) {
    $status = 'updated'
}
if ($status -ne 'unchanged') {
    [void](New-Item -ItemType Directory -Force -Path $config)
    [IO.File]::WriteAllBytes($rulesPath, $wanted)
}
$report += '{0,-9} CLAUDE.md -> {1}' -f $status, $importLine

foreach ($name in $skills) {
    $path = Join-Path $skillsDir $name
    $target = Get-FullPath (Join-Path $repo "skills\$name")
    $status = 'created'
    if ((Get-Kind $path) -eq 'link') {
        if ((Get-LinkTarget $path) -eq $target) {
            $status = 'unchanged'
        } else {
            $status = 'updated'
            Remove-Link $path
        }
    }
    if ($status -ne 'unchanged') {
        [void](New-Item -ItemType Directory -Force -Path $skillsDir)
        [void](New-Item -ItemType Junction -Path $path -Target $target)
    }
    $report += '{0,-9} skills/{1} -> {2}' -f $status, $name, $target
}

# 3. Check the result.
$failed = @()
if (-not (Test-SameBytes $rulesPath $wanted)) {
    $failed += "$rulesPath does not hold the import line"
}
foreach ($name in $skills) {
    $path = Join-Path $skillsDir $name
    if ((Get-LinkTarget $path) -ne (Get-FullPath (Join-Path $repo "skills\$name"))) {
        $failed += "$path does not point at the repo"
    } elseif (-not (Test-Path -LiteralPath (Join-Path $path 'SKILL.md') -PathType Leaf)) {
        $failed += "$path\SKILL.md does not read through the link"
    }
}
$report | ForEach-Object { Write-Output $_ }
if ($failed.Count -gt 0) {
    $failed | ForEach-Object { Write-Output "FAILED: $_" }
    exit 1
}
exit 0
