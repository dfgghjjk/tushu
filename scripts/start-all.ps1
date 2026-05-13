$ErrorActionPreference = 'Stop'

$projectRoot = Split-Path -Parent $PSScriptRoot
$venvDir = Join-Path $projectRoot '.venv'
$python = Join-Path $projectRoot '.venv\Scripts\python.exe'
$frontendNodeModules = Join-Path $projectRoot 'frontend\node_modules'
$npmCmd = (Get-Command npm.cmd -ErrorAction Stop).Source
$cacheDir = Join-Path $projectRoot '.npm-cache'
$tmpDir = Join-Path $projectRoot '.tmp'
$pipCacheDir = Join-Path $projectRoot '.pip-cache'
$logDir = Join-Path $projectRoot 'docs'
$modelDir = if ($env:ATTENDANCE_MODEL_DIR) {
  $env:ATTENDANCE_MODEL_DIR
} elseif ($env:PUBLIC) {
  Join-Path $env:PUBLIC 'office-attendance-models'
} else {
  'C:\Users\Public\office-attendance-models'
}
$bundledModelDirs = @(
  (Join-Path $projectRoot 'ai-service\models'),
  (Join-Path $projectRoot 'models')
) | Where-Object { Test-Path $_ }

function Copy-BundledModels {
  param(
    [Parameter(Mandatory = $true)]
    [string]$TargetDir,
    [Parameter(Mandatory = $true)]
    [string[]]$SourceDirs
  )

  $modelFiles = @(
    'face_detection_yunet_2023mar.onnx',
    'face_recognition_sface_2021dec.onnx'
  )

  foreach ($modelFile in $modelFiles) {
    $destinationPath = Join-Path $TargetDir $modelFile
    if (Test-Path $destinationPath) {
      continue
    }

    foreach ($sourceDir in $SourceDirs) {
      $sourcePath = Join-Path $sourceDir $modelFile
      if (Test-Path $sourcePath) {
        Copy-Item -LiteralPath $sourcePath -Destination $destinationPath
        break
      }
    }
  }
}

if (-not (Test-Path $python)) {
  throw "Python virtual environment not found at $venvDir. Run .\scripts\setup.ps1 first."
}

if (-not (Test-Path $frontendNodeModules)) {
  throw "Frontend dependencies not found at $frontendNodeModules. Run .\scripts\setup.ps1 first."
}

New-Item -ItemType Directory -Force -Path $cacheDir, $tmpDir, $pipCacheDir, $logDir, $modelDir | Out-Null
Copy-BundledModels -TargetDir $modelDir -SourceDirs $bundledModelDirs

function Wait-HttpService {
  param(
    [Parameter(Mandatory = $true)]
    [string]$Url,
    [Parameter(Mandatory = $true)]
    [string]$Name,
    [int]$TimeoutSeconds = 60
  )

  $deadline = (Get-Date).AddSeconds($TimeoutSeconds)
  do {
    try {
      Invoke-WebRequest -Uri $Url -UseBasicParsing -TimeoutSec 5 | Out-Null
      return
    } catch {
      Start-Sleep -Seconds 1
    }
  } while ((Get-Date) -lt $deadline)

  throw "$Name did not become ready within $TimeoutSeconds seconds. Check logs in $logDir."
}

$aiLog = Join-Path $logDir 'ai-service.log'
$aiErrLog = Join-Path $logDir 'ai-service.err.log'
$backendLog = Join-Path $logDir 'backend.log'
$backendErrLog = Join-Path $logDir 'backend.err.log'
$frontendLog = Join-Path $logDir 'frontend.log'
$frontendErrLog = Join-Path $logDir 'frontend.err.log'

$env:npm_config_cache = $cacheDir
$env:PIP_CACHE_DIR = $pipCacheDir
$env:TEMP = $tmpDir
$env:TMP = $tmpDir
$env:ATTENDANCE_MODEL_DIR = $modelDir

Write-Host "Using model directory: $modelDir"
Write-Host 'Starting AI service on http://127.0.0.1:8001 ...'
Start-Process -FilePath $python `
  -WorkingDirectory (Join-Path $projectRoot 'ai-service') `
  -ArgumentList '-m','uvicorn','app.main:app','--host','127.0.0.1','--port','8001' `
  -RedirectStandardOutput $aiLog `
  -RedirectStandardError $aiErrLog

Wait-HttpService -Url 'http://127.0.0.1:8001/health' -Name 'AI service'

Write-Host 'Starting backend service on http://127.0.0.1:8000 ...'
Start-Process -FilePath $python `
  -WorkingDirectory (Join-Path $projectRoot 'backend') `
  -ArgumentList '-m','uvicorn','app.main:app','--host','127.0.0.1','--port','8000' `
  -RedirectStandardOutput $backendLog `
  -RedirectStandardError $backendErrLog

Wait-HttpService -Url 'http://127.0.0.1:8000/health' -Name 'Backend service'

Write-Host 'Starting frontend on http://127.0.0.1:5173 ...'
Start-Process -FilePath $npmCmd `
  -WorkingDirectory (Join-Path $projectRoot 'frontend') `
  -ArgumentList 'run','dev' `
  -RedirectStandardOutput $frontendLog `
  -RedirectStandardError $frontendErrLog

Wait-HttpService -Url 'http://127.0.0.1:5173' -Name 'Frontend service'

Write-Host "All services started. Logs: $logDir"
