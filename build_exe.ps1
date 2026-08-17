<#
Builds the standalone RealEstateComps.exe: compiles the frontend to static
files, copies them next to the backend so it can serve them directly, then
packages the backend (API + UI, one process, one port) with PyInstaller.

Prerequisites: backend/.venv already created with backend/requirements.txt
and pyinstaller installed (see README.md), and frontend/node_modules
installed (npm install).

Usage (from the project root):
    .\build_exe.ps1

Output: backend\dist\RealEstateComps.exe
#>

$ErrorActionPreference = "Stop"
$root = $PSScriptRoot

Write-Host "==> Building frontend..." -ForegroundColor Cyan
Push-Location "$root\frontend"
npm run build
Pop-Location

Write-Host "==> Copying frontend build into backend/frontend_dist..." -ForegroundColor Cyan
$dist = "$root\backend\frontend_dist"
if (Test-Path $dist) { Remove-Item -Recurse -Force $dist }
Copy-Item -Recurse "$root\frontend\dist" $dist

Write-Host "==> Building RealEstateComps.exe with PyInstaller..." -ForegroundColor Cyan
Push-Location "$root\backend"
.\.venv\Scripts\pyinstaller.exe --onefile --noconfirm --name RealEstateComps `
    --add-data "frontend_dist;frontend_dist" `
    --collect-all uvicorn `
    launcher.py
Pop-Location

Write-Host "==> Done: backend\dist\RealEstateComps.exe" -ForegroundColor Green
