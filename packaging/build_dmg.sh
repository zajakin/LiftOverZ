#!/usr/bin/env bash
# Собирает установочный образ macOS (.dmg) из бандла PyInstaller LiftOverZ.app.
#   packaging/build_dmg.sh <путь к LiftOverZ.app> <версия> <выходной .dmg>
# В образе — LiftOverZ.app, ярлык на «Программы» (установка перетаскиванием), LICENSE.txt и
# THIRD-PARTY-NOTICES.txt; все тексты лицензий есть и внутри программы (кнопка «О программе», --licenses).
set -euo pipefail

if [ "$#" -ne 3 ]; then
  echo "usage: $0 <LiftOverZ.app> <version> <output.dmg>" >&2
  exit 2
fi
APP="$1"
VER="$2"
OUT="$3"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

test -x "$APP/Contents/MacOS/LiftOverZ" || { echo "not a LiftOverZ app bundle: $APP" >&2; exit 1; }

# Версия программы в Info.plist (PyInstaller из командной строки её не задаёт)
PLIST="$APP/Contents/Info.plist"
for key in CFBundleShortVersionString CFBundleVersion; do
  /usr/libexec/PlistBuddy -c "Set :$key $VER" "$PLIST" 2>/dev/null \
    || /usr/libexec/PlistBuddy -c "Add :$key string $VER" "$PLIST"
done

# После правки Info.plist прежняя подпись недействительна, а на Apple Silicon неподписанный код не
# запускается: подписываем заново (ad-hoc, без сертификата разработчика).
codesign --force --deep --sign - "$APP"
codesign --verify --deep --strict "$APP"

STAGE="$(mktemp -d)"
trap 'rm -rf "$STAGE"' EXIT
cp -R "$APP" "$STAGE/"
ln -s /Applications "$STAGE/Applications"
cp "$ROOT/LICENSE" "$STAGE/LICENSE.txt"
cp "$ROOT/licenses/THIRD-PARTY-NOTICES.txt" "$STAGE/THIRD-PARTY-NOTICES.txt"

rm -f "$OUT"
hdiutil create -volname "LiftOverZ $VER" -srcfolder "$STAGE" -ov -format UDZO "$OUT"
ls -la "$OUT"
