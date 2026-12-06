#!/bin/bash
# Lays out Drivux's installed files (under /usr and /etc) in a target folder.
# Shared by paketle.sh (.rpm/.deb) and the AUR PKGBUILD.
#   paketleme/agac.sh <target folder>
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")/.."
K="${1:?target folder}"
KIMLIK="io.github.abdullahnil.Drivux"
install -d "$K/usr/bin" "$K/usr/share/drivux" "$K/usr/share/applications" \
           "$K/usr/share/icons/hicolor/scalable/apps" "$K/usr/share/icons/hicolor/symbolic/apps" \
           "$K/etc/xdg/autostart" "$K/usr/lib/systemd/user" \
           "$K/usr/share/doc/drivux" "$K/usr/share/licenses/drivux"
cp -r drivux "$K/usr/share/drivux/"
find "$K" -name __pycache__ -prune -exec rm -rf {} +
sed "s|@PYDIR@|/usr/share/drivux|" veri/drivux.sh > "$K/usr/bin/drivux"
chmod 755 "$K/usr/bin/drivux"
install -m 644 veri/drivux.desktop "$K/usr/share/applications/$KIMLIK.desktop"
install -m 644 "veri/$KIMLIK.svg" "$K/usr/share/icons/hicolor/scalable/apps/"
install -m 644 "veri/$KIMLIK-symbolic.svg" "$K/usr/share/icons/hicolor/symbolic/apps/"
install -m 644 veri/drivux-tray.desktop "$K/etc/xdg/autostart/$KIMLIK.tray.desktop"
for s in systemd/*.service; do
    sed "s|@BINDIR@|/usr/bin|g" "$s" > "$K/usr/lib/systemd/user/$(basename "$s")"
done
install -m 644 README.md README.tr.md "$K/usr/share/doc/drivux/"
install -m 644 LICENSE "$K/usr/share/licenses/drivux/"
find "$K" -type d -exec chmod 755 {} +
find "$K/usr/share" "$K/usr/lib" "$K/etc" -type f -exec chmod 644 {} +
