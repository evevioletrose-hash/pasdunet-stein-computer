[CmdletBinding()]
param(
    [switch]$Prepare,
    [string]$NativeRoot = '',
    [string]$PublicRoot = ''
)
$ErrorActionPreference = 'Stop'
$Lanae = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
if (-not $NativeRoot) { $NativeRoot = Join-Path $Lanae 'stein-odin' }
if (-not $PublicRoot) { $PublicRoot = Join-Path $Lanae 'pasdunet-web' }
$Arguments = @('-3.13', (Join-Path $PSScriptRoot 'web/publish.py'),
    '--native', $NativeRoot, '--public', $PublicRoot)
if ($Prepare) { $Arguments += '--prepare' }
& py @Arguments
if ($LASTEXITCODE -ne 0) { throw "PUB1 refused ($LASTEXITCODE); inspect output before retrying." }
