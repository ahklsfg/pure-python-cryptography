$ErrorActionPreference = "Stop"
$repoRoot = Split-Path -Parent $PSScriptRoot
$python = Join-Path $repoRoot ".venv\Scripts\python.exe"
if (-not (Test-Path -LiteralPath $python)) {
    $python = (Get-Command python -ErrorAction Stop).Source
}

Push-Location $repoRoot
try {
    & $python -c "import importlib.util, sys; sys.exit(0 if importlib.util.find_spec('PyInstaller') else 1)"
    if ($LASTEXITCODE -ne 0) {
        & $python -m pip install -r requirements-build.txt
        if ($LASTEXITCODE -ne 0) { throw "Could not install the Windows build dependency." }
    }

    $icon = Join-Path $repoRoot "assets\cse242crypto.ico"
    $dist = Join-Path $repoRoot "dist"
    New-Item -ItemType Directory -Path $dist -Force | Out-Null

    & $python -m PyInstaller --noconfirm --clean --onefile --console `
        --name cse242crypto --icon $icon --paths $repoRoot `
        --distpath $dist --workpath (Join-Path $repoRoot "build\pyinstaller-cli") `
        (Join-Path $repoRoot "tools\cli_entry.py")
    if ($LASTEXITCODE -ne 0) { throw "The CLI executable build failed." }

    & $python -m PyInstaller --noconfirm --clean --onefile --windowed `
        --name CSE242FileProtection --icon $icon --paths $repoRoot `
        --distpath $dist --workpath (Join-Path $repoRoot "build\pyinstaller-gui") `
        (Join-Path $repoRoot "tools\gui_entry.py")
    if ($LASTEXITCODE -ne 0) { throw "The GUI executable build failed." }

    $guiExe = Join-Path $dist "CSE242FileProtection.exe"
    $desktop = [Environment]::GetFolderPath("Desktop")
    $shortcutPath = Join-Path $desktop "CSE242 File Protection.lnk"
    $shell = New-Object -ComObject WScript.Shell
    $shortcut = $shell.CreateShortcut($shortcutPath)
    $shortcut.TargetPath = $guiExe
    $shortcut.WorkingDirectory = $dist
    $shortcut.IconLocation = "$guiExe,0"
    $shortcut.Description = "Open CSE242 File Protection"
    $shortcut.Save()

    Write-Host "Built $dist\cse242crypto.exe"
    Write-Host "Built $guiExe"
    Write-Host "Created $shortcutPath"
}
finally {
    Pop-Location
}
