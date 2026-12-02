$ErrorActionPreference = 'Stop'

# The URL and the SHA-256 are filled in when the package is published (.github/workflows/chocolatey.yml).
$packageArgs = @{
  packageName    = 'liftoverz'
  fileType       = 'exe'
  url64bit       = '[[URL:LiftOverZ-windows-installation.exe]]'
  checksum64     = '[[SHA256:LiftOverZ-windows-installation.exe]]'
  checksumType64 = 'sha256'
  silentArgs     = '/S'
  validExitCodes = @(0)
}

Install-ChocolateyPackage @packageArgs

# The installer does not change PATH: the commands LiftOverZ (window) and LiftOverZ-cli (console)
# are Chocolatey shims.
$installDir = Join-Path $env:ProgramFiles 'LiftOverZ'
Install-BinFile -Name 'LiftOverZ' -Path (Join-Path $installDir 'LiftOverZ.exe') -UseStart
Install-BinFile -Name 'LiftOverZ-cli' -Path (Join-Path $installDir 'LiftOverZ-cli.exe')
