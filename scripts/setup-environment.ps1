[CmdletBinding()]
param(
    [string]$Distribution = 'Ubuntu',
    [switch]$InstallExtensions,
    [switch]$SystemOnly,
    [switch]$AsWslRoot
)
$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path -Parent $PSScriptRoot
if ($env:OS -ne 'Windows_NT') {
    throw 'BLOCKED: Run scripts/setup-environment.sh on Linux.'
}
if ($AsWslRoot -and -not $SystemOnly) {
    throw 'BLOCKED: WSL root is restricted to the explicit -SystemOnly installation step.'
}
if (-not (Get-Command wsl.exe -ErrorAction SilentlyContinue)) {
    throw 'BLOCKED: WSL is unavailable. Windows administrator installation/restart is required.'
}
$distros = @(& wsl.exe --list --quiet) | ForEach-Object { ($_ -replace "`0", '').Trim() } | Where-Object { $_ }
if ($LASTEXITCODE -ne 0) { throw 'BLOCKED: WSL access denied or the WSL service is unavailable.' }
if ($Distribution -notin $distros) {
    $admin = [Security.Principal.WindowsPrincipal]::new([Security.Principal.WindowsIdentity]::GetCurrent())
    if (-not $admin.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
        throw 'BLOCKED: Installing Ubuntu requires an approved elevated Windows session.'
    }
    & wsl.exe --install --distribution $Distribution --no-launch
    if ($LASTEXITCODE -ne 0) { throw 'BLOCKED: WSL installation failed or requires a restart.' }
    throw 'BLOCKED: Complete the new distribution first-run account setup, then rerun this script.'
}
$kernel = (& wsl.exe -d $Distribution -- uname -r | Out-String).Trim()
if ($LASTEXITCODE -ne 0 -or $kernel -notmatch 'WSL2') {
    throw 'BLOCKED: The selected distribution is not a working WSL2 environment. Existing distributions were not converted.'
}
Write-Output "PASS Existing WSL2 distribution: $Distribution"
# Read-only discovery avoids duplicating Docker Desktop, including custom install locations.
$desktop = Test-Path 'C:\Program Files\Docker\Docker\Docker Desktop.exe'
$uninstallRoots = @('HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall', 'HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall')
$desktopEntries = Get-ChildItem $uninstallRoots -ErrorAction SilentlyContinue |
    Get-ItemProperty -ErrorAction SilentlyContinue |
    Where-Object { $_.DisplayName -eq 'Docker Desktop' }
if ($desktopEntries) { $desktop = $true }
$windowsRoot = $repoRoot.Replace('\', '/')
$linuxRoot = (& wsl.exe -d $Distribution -- wslpath -a $windowsRoot | Out-String).Trim()
if ($LASTEXITCODE -ne 0 -or -not $linuxRoot.StartsWith('/')) {
    throw 'FAIL: Cannot map the current repository into WSL.'
}
# No repository copy, migration, profile edits, or execution-policy changes.
$arguments = @('-d', $Distribution)
if ($AsWslRoot) { $arguments += @('-u', 'root') }
$arguments += @('--', 'env', "AZURECLOUDOPS_DOCKER_DESKTOP=$([int]$desktop)", 'bash', "$linuxRoot/scripts/setup-environment.sh")
if ($SystemOnly) { $arguments += '--system-only' }
& wsl.exe @arguments
$setupExit = $LASTEXITCODE
$extensionExit = 0
if ($InstallExtensions) {
    if (Get-Command code -ErrorAction SilentlyContinue) {
        $installed = @(& code --list-extensions)
        if ($LASTEXITCODE -ne 0) { $extensionExit = 1 }
        $recommendations = (Get-Content -Raw -LiteralPath (Join-Path $repoRoot '.vscode/extensions.json') | ConvertFrom-Json).recommendations
        foreach ($extension in $recommendations) {
            if ($extension -notin $installed) {
                & code --install-extension $extension
                if ($LASTEXITCODE -ne 0) { Write-Warning "BLOCKED: Extension installation failed: $extension"; $extensionExit = 1 }
            } else { Write-Output "PASS Existing VS Code extension: $extension" }
        }
    } else { Write-Warning 'BLOCKED: VS Code CLI unavailable; recommendations remain in the repository.'; $extensionExit = 1 }
}
if ($setupExit -ne 0 -or $extensionExit -ne 0) {
    Write-Output 'BLOCKED: Setup has unresolved checks. Independent installation steps were attempted.'
    exit 1
}
Write-Output 'PASS Development setup completed. Run make doctor in Ubuntu.'
