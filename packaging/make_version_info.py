"""Файл ресурса версии (VERSIONINFO) для программ Windows, для параметра PyInstaller --version-file.

В свойствах exe появляются продукт, описание, версия, автор и copyright. Программа без них (и без
подписи) выглядит для эвристик антивирусов как «безымянный» файл, что повышает риск ложных срабатываний.
Версия берётся из __version__ в liftover_gui.py.

    python packaging/make_version_info.py <имя exe, например LiftOverZ-cli.exe> <выходной файл>
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUTHOR = "Pawel Zayakin"


def app_version():
    with open(os.path.join(ROOT, "liftover_gui.py"), encoding="utf-8") as f:
        return re.search(r'__version__\s*=\s*"([^"]+)"', f.read()).group(1)


def version_tuple(version):
    """'1.0.3' -> (1, 0, 3, 0); нечисловые хвосты ('1.0.4rc1') отбрасываются."""
    nums = [int(m.group()) for m in (re.match(r"\d+", part) for part in version.split(".")) if m][:4]
    return tuple(nums + [0] * (4 - len(nums)))


def version_info_text(exe_name, version):
    console = "-cli" in exe_name.lower()
    description = ("LiftOverZ command line - genomic coordinate converter" if console
                   else "LiftOverZ - genomic coordinate converter")
    vt = version_tuple(version)
    strings = [
        ("CompanyName", AUTHOR),
        ("FileDescription", description),
        ("FileVersion", version),
        ("InternalName", os.path.splitext(exe_name)[0]),
        ("LegalCopyright", f"(c) 2026 {AUTHOR}. MIT License"),
        ("OriginalFilename", exe_name),
        ("ProductName", "LiftOverZ"),
        ("ProductVersion", version),
        ("Comments", "https://github.com/zajakin/LiftOverZ"),
    ]
    table = ",\n          ".join(f"StringStruct({k!r}, {v!r})" for k, v in strings)
    return f"""# UTF-8
VSVersionInfo(
  ffi=FixedFileInfo(
    filevers={vt},
    prodvers={vt},
    mask=0x3f,
    flags=0x0,
    OS=0x40004,
    fileType=0x1,
    subtype=0x0,
    date=(0, 0)
  ),
  kids=[
    StringFileInfo([
      StringTable(
        '040904B0',
        [{table}])
    ]),
    VarFileInfo([VarStruct('Translation', [1033, 1200])])
  ]
)
"""


def main(argv):
    if len(argv) != 3:
        sys.exit("usage: make_version_info.py <exe name> <output file>")
    exe_name, out = argv[1], argv[2]
    version = app_version()
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(version_info_text(exe_name, version))
    print(f"{out}: {exe_name} {version}")


if __name__ == "__main__":
    main(sys.argv)
