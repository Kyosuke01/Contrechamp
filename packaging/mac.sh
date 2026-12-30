#!/bin/sh
# Fabrique l'application Mac dans dist/, pour le processeur de cette machine. Demande PyInstaller.
set -e
cd "$(dirname "$0")/.."
version=$(python3 -B contrechamp.py version)
[ "$(uname -m)" = arm64 ] && puce=apple || puce=intel
pyinstaller --noconfirm --clean --windowed --name Contrechamp --icon icone.icns --add-data page.html:. \
    --osx-bundle-identifier local.contrechamp contrechamp.py
infos=dist/Contrechamp.app/Contents/Info.plist
plutil -replace CFBundleShortVersionString -string "$version" "$infos"
plutil -replace LSMinimumSystemVersion -string 15.0 "$infos"
cp LICENSE LICENSE-lucide dist/Contrechamp.app/Contents/Resources/
codesign --force --deep --sign - dist/Contrechamp.app
ditto -c -k --keepParent dist/Contrechamp.app "dist/Contrechamp-$version-mac-$puce.zip"
