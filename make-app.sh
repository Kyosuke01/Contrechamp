#!/bin/sh
# Fabrique Contrechamp.app dans ce dossier, pour ouvrir l'outil d'un double-clic.
set -e
cd "$(dirname "$0")"
rm -rf Contrechamp.app
osacompile -o Contrechamp.app -e 'do shell script "cd " & quoted form of (POSIX path of (path to me)) & "..; /usr/bin/python3 -B contrechamp.py > /dev/null 2>&1 &"'
cp icone.icns Contrechamp.app/Contents/Resources/applet.icns
rm -f Contrechamp.app/Contents/Resources/Assets.car
plutil -remove CFBundleIconName Contrechamp.app/Contents/Info.plist
plutil -replace CFBundleIdentifier -string local.contrechamp Contrechamp.app/Contents/Info.plist
codesign --force --sign - Contrechamp.app 2> /dev/null
echo "Contrechamp.app est prête."
