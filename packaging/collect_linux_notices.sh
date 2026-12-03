#!/usr/bin/env bash
# Лицензии системных библиотек, которые PyInstaller кладёт в программу для Linux (X11, fontconfig, FreeType,
# libpng, Tcl/Tk, OpenSSL...). По пробной сборке в режиме onedir находит, из каких пакетов Debian/Ubuntu
# взяты эти библиотеки, и копирует файлы copyright этих пакетов в <выходную папку> (обычно licenses/linux)
# вместе со списком README.txt; окончательная сборка встраивает их в программу с остальной папкой licenses/.
#   packaging/collect_linux_notices.sh <папка пробной сборки onedir> <выходная папка>
set -euo pipefail

if [ "$#" -ne 2 ]; then
  echo "usage: $0 <PyInstaller onedir folder> <output folder>" >&2
  exit 2
fi
SRC="$1"
OUT="$2"
test -d "$SRC" || { echo "not a folder: $SRC" >&2; exit 1; }
rm -rf "$OUT"
mkdir -p "$OUT"

LIST="$(mktemp)"
trap 'rm -f "$LIST"' EXIT
CACHE="$( { /sbin/ldconfig -p || ldconfig -p; } 2>/dev/null )"
ARCH="$(uname -m)"

# Системная библиотека — та, что с тем же именем есть в кэше загрузчика (там же её находит PyInstaller).
# Модулей самого Python, libpython из установки Python и TkDND там нет: их лицензии — в остальных файлах licenses/.
while read -r name; do
  case "$name" in libpython*) continue ;; esac   # интерпретатор — лицензия Python (Python-*-LICENSE.txt)
  path="$(printf '%s\n' "$CACHE" | awk -v n="$name" -v a="$ARCH" '$1 == n && index($NF, a) { print $NF; exit }')"
  [ -n "$path" ] || path="$(printf '%s\n' "$CACHE" | awk -v n="$name" '$1 == n { print $NF; exit }')"
  [ -n "$path" ] || continue
  real="$(realpath "$path")"
  # С объединённым /usr пакет может числить файл как в /usr/lib, так и в /lib
  pkg="$( { dpkg -S "$real" || dpkg -S "${real#/usr}" || dpkg -S "$path" || true; } 2>/dev/null | head -1 | cut -d: -f1 )"
  if [ -z "$pkg" ]; then
    echo "No Debian package contains $real ($name)" >&2
    exit 1
  fi
  printf '%s\t%s\n' "$name" "$pkg" >> "$LIST"
done < <(find "$SRC" -type f -name 'lib*.so*' -printf '%f\n' | sort -u)

if [ ! -s "$LIST" ]; then
  echo "No system libraries found in $SRC" >&2
  exit 1
fi

while read -r pkg; do
  if [ ! -f "/usr/share/doc/$pkg/copyright" ]; then
    echo "No copyright file of $pkg (/usr/share/doc/$pkg/copyright)" >&2
    exit 1
  fi
  cp "/usr/share/doc/$pkg/copyright" "$OUT/$pkg.copyright"
done < <(cut -f2 "$LIST" | sort -u)

{
  echo "System libraries in the Linux programs of LiftOverZ"
  echo "==================================================="
  echo
  echo "The Linux programs contain these shared libraries of the build system, unmodified."
  echo "The Debian copyright file of each package (<package>.copyright, in this folder)"
  echo "gives the copyright notices and the license of its library."
  echo
  printf '  %-30s %s\n' "Library" "Package"
  sort "$LIST" | awk -F'\t' '{ printf "  %-30s %s\n", $1, $2 }'
  echo
  echo "Build system: $( . /etc/os-release && echo "${PRETTY_NAME:-unknown}" )"
} > "$OUT/README.txt"

cat "$OUT/README.txt"
ls -la "$OUT"
