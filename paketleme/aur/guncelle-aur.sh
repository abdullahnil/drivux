#!/bin/bash
# Points the AUR PKGBUILD at the current version (ortak.SURUM) and pushes it to the AUR.
#   paketleme/aur/guncelle-aur.sh          → updates PKGBUILD and .SRCINFO here
#   paketleme/aur/guncelle-aur.sh --push   → also commits and pushes to aur.archlinux.org
# Run after the GitHub release for the version exists. Needs an AUR account with your SSH key.
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
SURUM="$(cd ../.. && python3 -c 'from drivux import ortak; print(ortak.SURUM)')"
URL="https://github.com/abdullahnil/drivux/archive/refs/tags/v$SURUM.tar.gz"
OZET="$(curl -fsSL "$URL" | sha256sum | cut -d' ' -f1)"
sed -i -e "s/^pkgver=.*/pkgver=$SURUM/" -e "s/^pkgrel=.*/pkgrel=1/" -e "s/^sha256sums=.*/sha256sums=('$OZET')/" PKGBUILD
# .SRCINFO, written by hand so this works without makepkg (Fedora etc.)
. ./PKGBUILD
{
  echo "pkgbase = $pkgname"
  echo "	pkgdesc = $pkgdesc"
  echo "	pkgver = $pkgver"
  echo "	pkgrel = $pkgrel"
  echo "	url = $url"
  echo "	arch = ${arch[0]}"
  for l in "${license[@]}"; do echo "	license = $l"; done
  for d in "${depends[@]}"; do echo "	depends = $d"; done
  for d in "${optdepends[@]}"; do echo "	optdepends = $d"; done
  for b in "${backup[@]}"; do echo "	backup = $b"; done
  echo "	source = ${source[0]}"
  echo "	sha256sums = ${sha256sums[0]}"
  echo
  echo "pkgname = $pkgname"
} > .SRCINFO
echo "PKGBUILD → $SURUM ($OZET)"
if [ "${1:-}" = "--push" ]; then
  IS="$(mktemp -d)"; trap 'rm -rf "$IS"' EXIT
  git clone -q ssh://aur@aur.archlinux.org/drivux.git "$IS/aur"
  cp PKGBUILD .SRCINFO "$IS/aur/"
  cd "$IS/aur" && git add PKGBUILD .SRCINFO && git commit -qm "Update to $SURUM" && git push -q origin HEAD:master
  echo "Pushed to https://aur.archlinux.org/packages/drivux"
fi
