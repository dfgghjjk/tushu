param(
  [string]$OutputDir
)

$ErrorActionPreference = 'Stop'

$projectRoot = Split-Path -Parent $PSScriptRoot
if (-not $OutputDir) {
  $OutputDir = Join-Path $projectRoot 'output\share'
}

$timestamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$packageName = "office-attendance-share-$timestamp"
$stagingRoot = Join-Path $OutputDir "staging-$timestamp"
$packageRoot = Join-Path $stagingRoot (Split-Path $projectRoot -Leaf)
$zipPath = Join-Path $OutputDir "$packageName.zip"
$resolvedProjectRoot = (Resolve-Path $projectRoot).Path
$baseUri = New-Object System.Uri(($resolvedProjectRoot.TrimEnd('\') + '\'))

function Get-RelativePath {
  param(
    [Parameter(Mandatory = $true)]
    [string]$FullPath
  )

  $fullUri = New-Object System.Uri($FullPath)
  return [System.Uri]::UnescapeDataString(
    $baseUri.MakeRelativeUri($fullUri).ToString()
  ).Replace('/', '\')
}

function Should-ExcludePath {
  param(
    [Parameter(Mandatory = $true)]
    [string]$RelativePath
  )

  $normalized = $RelativePath -replace '/', '\'
  $segments = $normalized.Split('\')
  $fileName = $segments[$segments.Length - 1]

  if ($segments -contains '.git') { return $true }
  if ($segments -contains '.venv') { return $true }
  if ($segments -contains '.npm-cache') { return $true }
  if ($segments -contains '.pip-cache') { return $true }
  if ($segments -contains '.tmp') { return $true }
  if ($segments -contains 'output') { return $true }
  if ($segments -contains 'tmp') { return $true }
  if ($segments -contains 'xiugai') { return $true }
  if ($segments -contains 'node_modules') { return $true }
  if ($segments -contains '__pycache__') { return $true }
  if ($normalized -eq 'models' -or $normalized -like 'models\*') { return $true }
  if ($normalized -eq 'frontend\dist' -or $normalized -like 'frontend\dist\*') { return $true }
  if ($normalized -eq 'ai-service\downloads' -or $normalized -like 'ai-service\downloads\*') { return $true }
  if ($normalized -eq 'output\share' -or $normalized -like 'output\share\*') { return $true }
  if ($normalized -like 'docs\*.log') { return $true }
  if ($normalized -like 'docs\*.err.log') { return $true }
  if ($fileName -like '*.tsbuildinfo') { return $true }
  if ($fileName -like '*.doc') { return $true }
  if ($fileName -like '*.docx') { return $true }
  if ($fileName -like '*.pdf') { return $true }
  if ($fileName -like '*.zip') { return $true }

  return $false
}

New-Item -ItemType Directory -Force -Path $OutputDir, $stagingRoot, $packageRoot | Out-Null

$files = Get-ChildItem -Path $projectRoot -Recurse -File -Force | Where-Object {
  $relativePath = Get-RelativePath -FullPath $_.FullName
  -not (Should-ExcludePath -RelativePath $relativePath)
}

foreach ($file in $files) {
  $relativePath = Get-RelativePath -FullPath $file.FullName
  $destinationPath = Join-Path $packageRoot $relativePath
  $destinationDir = Split-Path -Parent $destinationPath

  if (-not (Test-Path $destinationDir)) {
    New-Item -ItemType Directory -Force -Path $destinationDir | Out-Null
  }

  Copy-Item -LiteralPath $file.FullName -Destination $destinationPath
}

Compress-Archive -Path $packageRoot -DestinationPath $zipPath -Force
Remove-Item -LiteralPath $stagingRoot -Recurse -Force

Write-Host "Share package created: $zipPath"
Write-Host 'Send this zip to the recipient.'
