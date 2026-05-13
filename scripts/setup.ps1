$ErrorActionPreference = 'Stop'

$projectRoot = Split-Path -Parent $PSScriptRoot
$venvDir = Join-Path $projectRoot '.venv'
$python = Join-Path $venvDir 'Scripts\python.exe'
$cacheDir = Join-Path $projectRoot '.npm-cache'
$tmpDir = Join-Path $projectRoot '.tmp'
$pipCacheDir = Join-Path $projectRoot '.pip-cache'

function Resolve-PythonLauncher {
  $pyCommand = Get-Command py -ErrorAction SilentlyContinue
  if ($pyCommand) {
    foreach ($version in @('-3.11', '-3')) {
      & $pyCommand.Source $version --version *> $null
      if ($LASTEXITCODE -eq 0) {
        return @{
          Command = $pyCommand.Source
          Args = @($version)
        }
      }
    }

    return @{
      Command = $pyCommand.Source
      Args = @()
    }
  }

  $pythonCommand = Get-Command python.exe -ErrorAction SilentlyContinue
  if (-not $pythonCommand) {
    $pythonCommand = Get-Command python -ErrorAction SilentlyContinue
  }

  if ($pythonCommand) {
    return @{
      Command = $pythonCommand.Source
      Args = @()
    }
  }

  throw 'Python 3.11+ was not found. Please install Python first.'
}

$npmCommand = Get-Command npm.cmd -ErrorAction SilentlyContinue
if (-not $npmCommand) {
  throw 'npm was not found. Please install Node.js first.'
}

New-Item -ItemType Directory -Force -Path $cacheDir, $tmpDir, $pipCacheDir | Out-Null

$env:npm_config_cache = $cacheDir
$env:PIP_CACHE_DIR = $pipCacheDir
$env:TEMP = $tmpDir
$env:TMP = $tmpDir

if (-not (Test-Path $python)) {
  $launcher = Resolve-PythonLauncher
  Write-Host 'Creating Python virtual environment in .venv ...'
  & $launcher.Command @($launcher.Args) -m venv $venvDir
}

if (-not (Test-Path $python)) {
  throw "Virtual environment creation failed. Expected Python at $python."
}

Write-Host 'Upgrading pip ...'
& $python -m pip install --upgrade pip

Write-Host 'Installing backend dependencies ...'
& $python -m pip install -r (Join-Path $projectRoot 'backend\requirements.txt')

Write-Host 'Installing AI service dependencies ...'
& $python -m pip install -r (Join-Path $projectRoot 'ai-service\requirements.txt')

Write-Host 'Installing frontend dependencies ...'
Push-Location (Join-Path $projectRoot 'frontend')
try {
  & $npmCommand.Source install
} finally {
  Pop-Location
}

Write-Host 'Setup completed.'
Write-Host 'Next step: .\scripts\start-all.ps1'
