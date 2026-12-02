$ErrorActionPreference = 'Stop'

Uninstall-BinFile -Name 'LiftOverZ'
Uninstall-BinFile -Name 'LiftOverZ-cli'

$installDir = Join-Path $env:ProgramFiles 'LiftOverZ'
$uninstaller = Join-Path $installDir 'uninstall.exe'

if (Test-Path $uninstaller) {
  $packageArgs = @{
    packageName    = 'liftoverz'
    fileType       = 'exe'
    silentArgs     = "/S _?=$installDir"
    file           = $uninstaller
    validExitCodes = @(0)
  }
  Uninstall-ChocolateyPackage @packageArgs

  # With _?= NSIS runs the uninstaller in place and removes neither uninstall.exe nor the install folder.
  if (Test-Path $installDir) {
    Remove-Item -Path $installDir -Recurse -Force -ErrorAction SilentlyContinue
  }
} else {
  Write-Warning "Uninstaller not found at $uninstaller"
}
