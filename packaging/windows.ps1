# Fabrique l'installateur Windows dans dist/. Demande PyInstaller, Pillow et Inno Setup.
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
Set-Location (Split-Path $PSScriptRoot)
$version = python -B contrechamp.py version
python -c "from PIL import Image; Image.open('icone.icns').convert('RGBA').save('icone.ico', sizes=[(n, n) for n in (16, 24, 32, 48, 64, 128, 256)])"
pyinstaller --noconfirm --clean --windowed --name Contrechamp --icon icone.ico --add-data "page.html;." contrechamp.py
& "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe" "/DVersion=$version" packaging\windows.iss
