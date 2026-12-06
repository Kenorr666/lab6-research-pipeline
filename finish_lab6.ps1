param([switch]$SkipDocker)
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
function Run($exe, [string[]]$arguments) {
    & $exe @arguments
    if ($LASTEXITCODE -ne 0) { throw "Failed: $exe $($arguments -join ' ')" }
}
# Run on Windows with Python 3.9, Git and Docker Desktop installed.
# Start Docker Desktop first. Run this script on a fresh extracted copy.
if (Test-Path '.dvc') { throw 'DVC already initialized. Use README manual steps or a fresh copy.' }
if (-not (Test-Path '.git')) { Run 'git' @('init','-b','main') }
if (-not (git config user.name)) { throw 'Set git config user.name first.' }
if (-not (git config user.email)) { throw 'Set git config user.email first.' }
Run 'py' @('-3.9','-m','venv','.venv')
$python = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
$dvc = Join-Path $PSScriptRoot '.venv\Scripts\dvc.exe'
$mlflow = Join-Path $PSScriptRoot '.venv\Scripts\mlflow.exe'
Run $python @('-m','pip','install','-r','requirements.txt')
Run $dvc @('init')
Run 'git' @('add','.dvc','.dvcignore')
Run 'git' @('commit','-m','Initialize DVC')
Run $dvc @('add','data/experiment_data.csv')
Run 'git' @('add','data/experiment_data.csv.dvc','data/.gitignore')
Run 'git' @('commit','-m','Track baseline data')
New-Item -ItemType Directory -Force '../lab6-dvc-storage' | Out-Null
Run $dvc @('remote','add','-d','myremote','../lab6-dvc-storage')
Run 'git' @('add','.dvc/config')
Run 'git' @('commit','-m','Configure local DVC remote')
Run $dvc @('push')
# Create a genuine second data version, then restore the original.
$original = [System.IO.File]::ReadAllBytes((Join-Path $PSScriptRoot 'data/experiment_data.csv'))
$csv = Join-Path $PSScriptRoot 'data/experiment_data.csv'
[System.IO.File]::AppendAllText($csv,"40,0.8,1.2,0.4,0.28,1`n",[System.Text.Encoding]::ASCII)
Run $dvc @('add','data/experiment_data.csv')
Run 'git' @('diff','data/experiment_data.csv.dvc')
Run 'git' @('add','data/experiment_data.csv.dvc')
Run 'git' @('commit','-m','Add one synthetic scenario')
Run $dvc @('push')
Run 'git' @('checkout','HEAD~1','--','data/experiment_data.csv.dvc')
Run $dvc @('checkout')
if ([Convert]::ToBase64String([System.IO.File]::ReadAllBytes($csv)) -ne [Convert]::ToBase64String($original)) { throw 'Restored data differs.' }
Run 'git' @('commit','-m','Restore original data')
Run $dvc @('status')
Run $python @('train.py')
if (-not $SkipDocker) {
    Run 'docker' @('build','-t','research-pipeline','.')
    Run 'docker' @('run','--rm','research-pipeline')
    Run 'docker' @('image','ls','research-pipeline')
}
Write-Host 'Open http://127.0.0.1:5000 and capture the real MLflow UI. Ctrl+C stops the server.'
Run $mlflow @('ui','--backend-store-uri','./mlruns')
