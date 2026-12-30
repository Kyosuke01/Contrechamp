#!/bin/sh
# Fabrique le paquet Debian et Ubuntu dans dist/
set -e
cd "$(dirname "$0")/.."
version=$(python3 -B contrechamp.py version)
d=$(mktemp -d)
chmod 755 "$d"
mkdir -p "$d/DEBIAN" "$d/usr/bin" "$d/usr/share/applications" "$d/usr/share/icons/hicolor/scalable/apps" "$d/usr/share/doc/contrechamp" dist
install -D -m 644 -t "$d/usr/share/contrechamp" contrechamp.py page.html
install -m 644 docs/logo.svg "$d/usr/share/icons/hicolor/scalable/apps/contrechamp.svg"
install -m 644 LICENSE LICENSE-lucide "$d/usr/share/doc/contrechamp"
printf '#!/bin/sh\nexec python3 -B /usr/share/contrechamp/contrechamp.py "$@"\n' > "$d/usr/bin/contrechamp"
chmod 755 "$d/usr/bin/contrechamp"
cat > "$d/usr/share/applications/contrechamp.desktop" <<'FIN'
[Desktop Entry]
Type=Application
Name=Contrechamp
Comment=Commente un film à l'image près
Exec=contrechamp
Icon=contrechamp
Categories=AudioVideo;Video;
FIN
cat > "$d/DEBIAN/control" <<FIN
Package: contrechamp
Version: $version
Architecture: all
Maintainer: Kyosuke01 <93272866+Kyosuke01@users.noreply.github.com>
Depends: python3 (>= 3.9), libglib2.0-bin, xdg-utils
Section: video
Priority: optional
Homepage: https://github.com/Kyosuke01/Contrechamp
Description: Commente un film à l'image près sur une timeline
FIN
dpkg-deb --root-owner-group --build "$d" "dist/Contrechamp-$version-linux.deb"
rm -r "$d"
