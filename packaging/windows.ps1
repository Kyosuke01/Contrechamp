# Fabrique l'installateur Windows dans dist/. Demande PyInstaller, Pillow et Inno Setup.
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
Set-Location (Split-Path $PSScriptRoot)
$version = python -B contrechamp.py version
python packaging/windows-images.py
pyinstaller --noconfirm --clean --windowed --name Contrechamp --icon build/icone.ico --add-data "page.html;." contrechamp.py
& "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe" "/DVersion=$version" packaging\windows.iss
