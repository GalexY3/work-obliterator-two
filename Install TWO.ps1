param([switch]$DesktopPanel)
$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot
if (!(Get-Command pythonw.exe -ErrorAction SilentlyContinue)) {
    throw 'Install Python 3 with PATH enabled, then run setup again.'
}
$shell = New-Object -ComObject WScript.Shell
function Shortcut($folder, $name, $script) {
    $link = $shell.CreateShortcut((Join-Path $folder ($name + '.lnk')))
    $link.TargetPath = Join-Path $root $script
    $link.WorkingDirectory = $root
    $link.IconLocation = (Join-Path $root 'two.ico') + ',0'
    $link.Save()
}
Shortcut ([Environment]::GetFolderPath('DesktopDirectory')) 'TWO' 'Open TWO.cmd'
if ($DesktopPanel) {
    Shortcut ([Environment]::GetFolderPath('Startup')) 'TWO Desktop Panel' 'Open desktop panel.cmd'
    Start-Process -FilePath 'powershell.exe' -ArgumentList "-NoLogo -NoProfile -STA -File `"$root\panel-escritorio.ps1`"" -WindowStyle Hidden
}
& (Join-Path $root 'Open TWO.cmd')
