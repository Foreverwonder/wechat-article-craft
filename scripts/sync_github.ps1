param(
  [string]$Message = "chore(skill): update wechat-article-craft skill"
)

$OutputEncoding = [Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
chcp 65001 > $null

$repoRoot = Split-Path -Parent $PSScriptRoot
Set-Location $repoRoot

git add -A
$status = git status --porcelain
if (-not $status) {
  Write-Host "No changes to commit."
  exit 0
}

git commit -m $Message
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

git push origin main
exit $LASTEXITCODE
