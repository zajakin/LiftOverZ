"""Собирает licenses/Python-<версия>-LICENSE.txt: лицензию Python той версии, на которой собираются
программы LiftOverZ (python-version в .github/workflows/build.yml), — файл LICENSE исходников CPython
и раздел «Licenses and Acknowledgements for Incorporated Software» документации (Doc/license.rst,
сторонний код внутри самого Python: Mersenne Twister, dtoa, expat, libffi, zlib, libmpdec, OpenSSL...).

    python packaging/gen_python_license.py 3.11 licenses/Python-3.11-LICENSE.txt

Нужен при смене версии Python в CI: сборка проверяет, что такой файл есть.
"""
import re
import sys
import urllib.request

RAW = "https://raw.githubusercontent.com/python/cpython/{branch}/{path}"
SECTION = "Licenses and Acknowledgements for Incorporated Software"

_ROLE = re.compile(r":(?:[a-z]+:)?[a-z]+:`!?([^`<]+?)(?:\s*<[^>]*>)?`")   # :mod:`x`, :c:func:`!x`, :mod:`x <y>`
_LINK = re.compile(r"`([^`<]+?)\s*<([^>]+)>`_")                           # `text <url>`_
_CODE = re.compile(r"``([^`]+)``")


def fetch(branch, path):
    req = urllib.request.Request(RAW.format(branch=branch, path=path), headers={"User-Agent": "LiftOverZ-build"})
    with urllib.request.urlopen(req, timeout=60) as response:
        return response.read().decode("utf-8")


def rst_to_text(lines):
    """Разметка reStructuredText убирается только из обычного текста (строки без отступа): тексты
    лицензий в документе — литеральные блоки с отступом, они переносятся без изменений."""
    out = []
    for line in lines:
        if line[:1] not in (" ", "\t", ""):
            if line.startswith(".. "):
                if "include" in line:
                    raise SystemExit(f"unexpected directive (the text would be lost): {line}")
                continue                                        # метки .. _name:
            line = _LINK.sub(r"\1 (\2)", line)
            line = _ROLE.sub(r"\1", line)
            line = _CODE.sub(r"\1", line)
            if line.endswith(" ::"):
                line = line[:-3]
            elif line.endswith("::"):
                line = line[:-1]
            if out and out[-1].strip() and re.fullmatch(r"[-=^~*]{3,}", line):
                line = line[0] * len(out[-1])                   # подчёркивание заголовка — по его длине
        out.append(line.rstrip())
    return out


def main(version, out_path):
    license_text = fetch(version, "LICENSE")
    doc = fetch(version, "Doc/license.rst").splitlines()
    start = doc.index(SECTION)
    incorporated = "\n".join(rst_to_text(doc[start:])).strip()
    for needed in ("Mersenne Twister", "OpenSSL", "expat", "libffi", "zlib", "libmpdec"):
        if needed not in incorporated:
            raise SystemExit(f"'{needed}' not found in Doc/license.rst of Python {version}")
    title = f"Python {version} - license"
    header = f"""{title}
{"=" * len(title)}

The LiftOverZ programs contain the Python {version} interpreter and the parts of its standard
library that LiftOverZ uses. Python is distributed under the PSF License Agreement below. The
second part, "{SECTION}", from the Python
documentation, lists third-party code that is part of Python itself.

Sources: https://github.com/python/cpython/blob/{version}/LICENSE
         https://github.com/python/cpython/blob/{version}/Doc/license.rst

"""
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(header + license_text.strip() + "\n\n\n" + incorporated + "\n")
    print(f"{out_path}: Python {version}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("usage: gen_python_license.py <version, e.g. 3.11> <output file>")
    main(sys.argv[1], sys.argv[2])
