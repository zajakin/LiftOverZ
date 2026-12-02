$ErrorActionPreference = 'Stop'

# Portable LiftOverZ: the single-file programs of the GitHub release are put into the tools folder of the
# package (lib\liftoverz.portable\tools); Chocolatey creates a shim for each .exe: LiftOverZ and LiftOverZ-cli.
# The URLs and the SHA-256 sums are filled in when the package is published (.github/workflows/chocolatey.yml).
$toolsDir = Split-Path -Parent $MyInvocation.MyCommand.Definition

$gui = Join-Path $toolsDir 'LiftOverZ.exe'
Get-ChocolateyWebFile -PackageName 'liftoverz.portable' -FileFullPath $gui `
  -Url64bit '[[URL:LiftOverZ-windows.exe]]' `
  -Checksum64 '[[SHA256:LiftOverZ-windows.exe]]' -ChecksumType64 'sha256'

$cli = Join-Path $toolsDir 'LiftOverZ-cli.exe'
Get-ChocolateyWebFile -PackageName 'liftoverz.portable' -FileFullPath $cli `
  -Url64bit '[[URL:LiftOverZ-cli-windows.exe]]' `
  -Checksum64 '[[SHA256:LiftOverZ-cli-windows.exe]]' -ChecksumType64 'sha256'

# GUI program: the shim must not wait until the window is closed.
New-Item -ItemType File -Path "$gui.gui" -Force | Out-Null
