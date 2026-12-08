#!/usr/bin/env pwsh
# Run Neopin's own tools/np.ps1 with this repository's libraries in front of
# Neopin's: `vpp` from library/, then `base` from the Neopin checkout.
#
#   ./tools/np.ps1 editor --table tables/demo
#   ./tools/np.ps1 check tables/demo
#
# The checkout is $env:NEOPIN_ROOT, else ../np beside this repository. A table
# path is taken against this repository, not Neopin's.
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$np = if ($env:NEOPIN_ROOT) { $env:NEOPIN_ROOT } else { Join-Path (Split-Path -Parent $root) 'np' }
if (-not (Test-Path (Join-Path $np 'tools/np.ps1'))) { throw "no Neopin checkout at $np (set NEOPIN_ROOT)" }

$env:NEOPIN_LIBRARY_PATH = @((Join-Path $root 'library'), (Join-Path $np 'library')) -join [IO.Path]::PathSeparator

# Anything naming a directory under this repository goes over as an absolute
# path, so Neopin's script does not read it against its own root.
$out = foreach ($a in $args) {
    $p = Join-Path $root $a
    if ($a -notmatch '^-' -and -not [IO.Path]::IsPathRooted($a) -and (Test-Path $p)) { (Resolve-Path $p).Path } else { $a }
}
& (Join-Path $np 'tools/np.ps1') @out
exit $LASTEXITCODE
