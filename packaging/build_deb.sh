#!/usr/bin/env bash
# Собирает установочный пакет Linux (.deb) из однофайловой сборки PyInstaller.
#   packaging/build_deb.sh <исполняемый файл> <версия> <выходной .deb>
# Пакет liftoverz ставит программу как /usr/bin/liftoverz (без аргументов — графический режим,
# с аргументами — командная строка) и ярлык в меню приложений; тексты лицензий — в /usr/share/doc/liftoverz
# (licenses/, в том числе licenses/linux от packaging/collect_linux_notices.sh, и условия UCSC из chains/).
set -euo pipefail

if [ "$#" -ne 3 ]; then
  echo "usage: $0 <binary> <version> <output.deb>" >&2
  exit 2
fi
BIN="$1"
VER="$2"
OUT="$3"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

test -x "$BIN" || chmod +x "$BIN"
case "$VER" in
  [0-9]*) ;;
  *) echo "version must start with a digit: $VER" >&2; exit 2 ;;
esac

WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
PKG="$WORK/liftoverz"
DOC="$PKG/usr/share/doc/liftoverz"
ICONS="$PKG/usr/share/icons/hicolor"
mkdir -p "$PKG/DEBIAN" "$PKG/usr/bin" "$PKG/usr/share/applications" "$DOC" \
         "$ICONS/256x256/apps" "$ICONS/scalable/apps"

install -m 755 "$BIN" "$PKG/usr/bin/liftoverz"
# Значок для меню приложений (кэш значков обновляют триггеры dpkg)
install -m 644 "$ROOT/assets/liftoverz.png" "$ICONS/256x256/apps/liftoverz.png"
install -m 644 "$ROOT/assets/liftoverz.svg" "$ICONS/scalable/apps/liftoverz.svg"

# Без %F в Exec: файлы, переданные ярлыку, включили бы режим командной строки.
cat > "$PKG/usr/share/applications/liftoverz.desktop" << 'EOF'
[Desktop Entry]
Type=Application
Name=LiftOverZ
GenericName=Genomic coordinate converter
Comment=Convert genomic coordinates between genome assemblies (liftOver)
Exec=liftoverz
Icon=liftoverz
Terminal=false
Categories=Science;Biology;
Keywords=liftover;genome;assembly;VCF;BED;GFF;chain;hg19;hg38;
EOF

# Тексты лицензий: сводка и полные тексты (licenses/), условия UCSC для chain-файлов (chains/)
cp -R "$ROOT/licenses/." "$DOC/"
mkdir -p "$DOC/chains"
cp "$ROOT"/chains/README*.txt "$ROOT/chains/UCSC-EULA.pdf" "$DOC/chains/"

# /usr/share/doc/liftoverz/copyright в формате Debian DEP-5
{
  echo "Format: https://www.debian.org/doc/packaging-manuals/copyright-format/1.0/"
  echo "Upstream-Name: LiftOverZ"
  echo "Upstream-Contact: https://github.com/zajakin/LiftOverZ/issues"
  echo "Source: https://github.com/zajakin/LiftOverZ"
  echo "Comment: /usr/bin/liftoverz is a self-contained PyInstaller executable. Besides"
  echo " LiftOverZ (MIT) it contains Python, Tcl/Tk, pyliftover, pyfaidx, packaging,"
  echo " tkinterdnd2/TkDND, the PyInstaller bootloader and libraries of the build system,"
  echo " each under its own license: see THIRD-PARTY-NOTICES.txt and the other license"
  echo " files in this directory (linux/ for the system libraries). It also contains the"
  echo " UCSC chain files, which are NOT covered by the MIT License (see below and"
  echo " chains/ in this directory), and the mitochondrial reference sequences"
  echo " NC_012920.1, NC_001807.4 and CP068254.1 from NCBI, which places no restrictions"
  echo " on their use. In the program: liftoverz --licenses, or About in the window."
  echo ""
  echo "Files: *"
  echo "Copyright: 2026 Pawel Zayakin"
  echo "License: Expat"
  sed -e 's/[[:space:]]*$//' -e 's/^$/./' -e 's/^/ /' "$ROOT/LICENSE"
  echo ""
  echo "Files: chains/*.over.chain.gz"
  echo "Copyright: 2000 The Regents of the University of California - All Rights Reserved"
  echo "License: UCSC-Chain-Files"
  # условия из README каталогов UCSC (их цитирует chains/README.txt); полностью — chains/UCSC-EULA.pdf
  sed -n '/^  The data files ("UCSC Chain Files")/,/same archive or directory with the chain files\./p' \
      "$ROOT/chains/README.txt" | sed -e 's/^  //' -e 's/[[:space:]]*$//' -e 's/^/ /'
  echo " ."
  echo " A copy of the End User License Agreement is chains/UCSC-EULA.pdf in this directory."
} > "$DOC/copyright"
if ! grep -q "Nonprofit Organizations" "$DOC/copyright"; then
  echo "The UCSC license terms were not found in chains/README.txt" >&2
  exit 1
fi

INSTALLED_SIZE="$(du -sk --apparent-size "$PKG/usr" | cut -f1)"
cat > "$PKG/DEBIAN/control" << EOF
Package: liftoverz
Version: ${VER}
Section: science
Priority: optional
Architecture: amd64
Installed-Size: ${INSTALLED_SIZE}
Maintainer: Pawel Zayakin <pz@magisters.net>
Homepage: https://github.com/zajakin/LiftOverZ
Description: genomic coordinate converter (liftOver) with a GUI and a command line
 LiftOverZ converts VCF, gVCF, BED, GFF/GTF, Wiggle and MAF files between genome
 assemblies using UCSC chain files, with optional validation against a target
 FASTA. Chain files for common human and mouse assemblies are built in, and the
 mitochondrial reference used by an input file (rCRS, Yoruba, CHM13) is
 recognised from its data.
EOF

find "$PKG" -type d -exec chmod 755 {} +
find "$PKG" -type f -exec chmod 644 {} +
chmod 755 "$PKG/usr/bin/liftoverz"

dpkg-deb --root-owner-group --build "$PKG" "$OUT"
dpkg-deb --info "$OUT"
