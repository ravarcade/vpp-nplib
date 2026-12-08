#!/usr/bin/env pwsh
# Clone the pinball-parts Blender library into upstream/, at the commit
# library/vpp/CREDITS.md names. The converter reads its .blend files; nothing
# of it is committed here. Open them with Blender's --disable-autoexec: a
# .blend can carry scripts that run on load.
$ErrorActionPreference = 'Stop'
$commit = '2500f3b1b598166bd66af30040cf53cb5aaca66c'
$root = Split-Path -Parent $PSScriptRoot
$dir = Join-Path $root 'upstream/pinball-parts'

if (-not (Test-Path $dir)) {
    git clone --depth 1 https://github.com/vbousquet/pinball-parts.git $dir
}
$head = git -C $dir rev-parse HEAD
if ($head -ne $commit) {
    git -C $dir fetch --depth 1 origin $commit
    git -C $dir checkout --detach $commit
}
Write-Host "upstream at $(git -C $dir rev-parse --short HEAD)"
