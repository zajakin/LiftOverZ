"""Скачивает и проверяет встроенные данные LiftOverZ (папка chains/):

  * chain-файлы UCSC — без изменений: EULA UCSC (п. 3.2a) запрещает изменять их без письменного
    согласия университета; поправки для митохондрии LiftOverZ делает сам во время переноса
    (liftover_gui.MitoResolver);
  * README.txt каталогов liftOver сервера UCSC (его требуется распространять вместе с файлами)
    и копию EULA UCSC;
  * последовательности мтДНК человека из NCBI (chrM_references.fa.gz).

Недостающие файлы скачиваются; при любой ошибке скрипт завершается с кодом 1, и сборка в CI
останавливается. Имя файла историческое: раньше скрипт ещё и исправлял цепочки chrM.
"""
import os
import gzip
import sys
import shutil
import hashlib
import urllib.request

UCSC = "https://hgdownload.soe.ucsc.edu/goldenPath"

# Chain-файлы UCSC (распространяются без изменений)
CHAIN_URLS = {
    "hg38ToHg19.over.chain.gz": f"{UCSC}/hg38/liftOver/hg38ToHg19.over.chain.gz",
    "hg19ToHg38.over.chain.gz": f"{UCSC}/hg19/liftOver/hg19ToHg38.over.chain.gz",
    "hs1ToHg19.over.chain.gz": f"{UCSC}/hs1/liftOver/hs1ToHg19.over.chain.gz",
    "hg19ToHs1.over.chain.gz": f"{UCSC}/hg19/liftOver/hg19ToHs1.over.chain.gz",
    "hg38ToHs1.over.chain.gz": f"{UCSC}/hg38/liftOver/hg38ToHs1.over.chain.gz",
    "hs1ToHg38.over.chain.gz": f"{UCSC}/hs1/liftOver/hs1ToHg38.over.chain.gz",
    "mm9ToMm10.over.chain.gz": f"{UCSC}/mm9/liftOver/mm9ToMm10.over.chain.gz",
    "mm10ToMm39.over.chain.gz": f"{UCSC}/mm10/liftOver/mm10ToMm39.over.chain.gz",
    "mm39ToMm10.over.chain.gz": f"{UCSC}/mm39/liftOver/mm39ToMm10.over.chain.gz",
}

# README каталогов UCSC с условиями использования chain-файлов (у каталога hs1 своего README нет)
README_URLS = {f"README.UCSC.{db}.txt": f"{UCSC}/{db}/liftOver/README.txt"
               for db in ("hg19", "hg38", "mm9", "mm10", "mm39")}
EULA_FILE, EULA_URL = "UCSC-EULA.pdf", "https://genome.ucsc.edu/license/EULA.pdf"

# Встроенные последовательности мтДНК человека, по которым LiftOverZ определяет вариант митохондрии во
# входном файле (liftover_gui.MITO_VARIANTS). Источник — NCBI nuccore; они совпадают с chrM.fa UCSC
# hg38 (rCRS), hg19 (Yoruba) и hs1 (CHM13).
MITO_REF_FILE = "chrM_references.fa.gz"
MITO_REFERENCES = (   # имя, accession, длина, md5 (верхний регистр), описание
    ("rCRS", "NC_012920.1", 16569, "c68f52674c9fb33aef52dcf399755519",
     "Homo sapiens mitochondrion, revised Cambridge Reference Sequence (hg38 chrM, hg19 chrMT, GRCh37/GRCh38 MT)"),
    ("Yoruba", "NC_001807.4", 16571, "d2ed829b8a1628d16cbeee88e88e39eb",
     "Homo sapiens mitochondrion, Yoruba (UCSC hg18/hg19 chrM)"),
    ("CHM13", "CP068254.1", 16569, "ec493a132ac4823aa696e37109f64972",
     "Homo sapiens isolate CHM13 mitochondrion (T2T-CHM13v2.0 / UCSC hs1 chrM)"),
)
NCBI_EFETCH = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=nuccore&rettype=fasta&retmode=text&id="


def _parse_fasta(text):
    seqs, name, chunks = {}, None, []
    for line in text.splitlines():
        line = line.strip()
        if line.startswith(">"):
            if name:
                seqs[name] = "".join(chunks).upper()
            name, chunks = line[1:].split()[0], []
        elif line:
            chunks.append(line)
    if name:
        seqs[name] = "".join(chunks).upper()
    return seqs


def ensure_mito_references(chains_dir):
    """Проверяет встроенный файл мтДНК; если его нет — скачивает последовательности из NCBI и собирает его."""
    path = os.path.join(chains_dir, MITO_REF_FILE)
    if os.path.isfile(path):
        with gzip.open(path, "rt", encoding="ascii") as f:
            seqs = _parse_fasta(f.read())
        by_name = {name: seqs.get(name) for name, *_ in MITO_REFERENCES}
        downloaded = False
    else:
        print(f"[СКАЧИВАНИЕ] Загрузка {MITO_REF_FILE} из NCBI...")
        url = NCBI_EFETCH + ",".join(acc for _, acc, *_ in MITO_REFERENCES)
        req = urllib.request.Request(url, headers={"User-Agent": "LiftOverZ-build"})
        with urllib.request.urlopen(req, timeout=60) as response:
            seqs = _parse_fasta(response.read().decode("ascii"))
        by_name = {name: seqs.get(acc) for name, acc, *_ in MITO_REFERENCES}
        downloaded = True
    for name, acc, length, digest, _desc in MITO_REFERENCES:
        seq = by_name.get(name)
        if seq is None or len(seq) != length or hashlib.md5(seq.encode("ascii")).hexdigest() != digest:
            raise ValueError(f"последовательность {name} ({acc}) отсутствует или не совпадает с эталоном")
    if downloaded:
        tmp_path = path + ".tmp"
        with open(tmp_path, "wb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0, filename="") as gz:
            for name, acc, _length, _digest, desc in MITO_REFERENCES:
                seq = by_name[name]
                gz.write(f">{name} {acc} {desc}\n".encode("ascii"))
                gz.write("".join(seq[i:i + 70] + "\n" for i in range(0, len(seq), 70)).encode("ascii"))
        os.replace(tmp_path, path)
    return path


def _verify_gzip(path):
    """Файл — читаемый gzip с корректным заголовком chain-файла UCSC."""
    found_chain = False
    with gzip.open(path, "rt", encoding="utf-8", errors="replace") as f:
        for line in f:
            if not line.startswith("chain "):
                continue
            parts = line.split()
            if len(parts) < 13:
                raise ValueError("повреждённый заголовок chain-файла UCSC")
            try:
                int(parts[1])
                int(parts[3]); int(parts[5]); int(parts[6])
                int(parts[8]); int(parts[10]); int(parts[11]); int(parts[12])
            except ValueError as exc:
                raise ValueError("некорректные числовые поля заголовка chain-файла UCSC") from exc
            found_chain = True
            break
        for _ in f:
            pass
    if not found_chain:
        raise ValueError("файл не похож на chain-файл UCSC")


def _verify_readme(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        if "UCSC Chain Files" not in f.read():
            raise ValueError("в файле нет условий использования UCSC Chain Files")


def _verify_pdf(path):
    with open(path, "rb") as f:
        if f.read(5) != b"%PDF-":
            raise ValueError("файл не PDF")


def download(url, target_path, verify):
    print(f"[СКАЧИВАНИЕ] Загрузка {os.path.basename(target_path)}...")
    tmp_path = target_path + ".download"
    req = urllib.request.Request(url, headers={"User-Agent": "LiftOverZ-build"})
    try:
        with urllib.request.urlopen(req, timeout=60) as response, open(tmp_path, "wb") as out_file:
            shutil.copyfileobj(response, out_file)
        verify(tmp_path)
        os.replace(tmp_path, target_path)
        return True
    except Exception as e:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
        print(f"[ОШИБКА] Не удалось скачать {os.path.basename(target_path)} с {url}: {e}")
        return False


def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    chains_dir = os.path.join(base_dir, "chains")
    os.makedirs(chains_dir, exist_ok=True)
    print(f"Проверка встроенных данных в папке '{chains_dir}/':\n" + "-" * 50)

    files = ([(name, url, _verify_gzip) for name, url in CHAIN_URLS.items()]
             + [(name, url, _verify_readme) for name, url in README_URLS.items()]
             + [(EULA_FILE, EULA_URL, _verify_pdf)])
    failed = []
    for name, url, verify in files:
        path = os.path.join(chains_dir, name)
        if not os.path.isfile(path) and not download(url, path, verify):
            failed.append(name)
            continue
        try:
            verify(path)
            print(f"[OK]     {name}")
        except Exception as e:
            print(f"[ОШИБКА] {name}: {e}")
            failed.append(name)

    try:
        ensure_mito_references(chains_dir)
        print(f"[OK]     {MITO_REF_FILE}: последовательности мтДНК (rCRS, Yoruba, CHM13) проверены")
    except Exception as e:
        print(f"[ОШИБКА] {MITO_REF_FILE}: {e}")
        failed.append(MITO_REF_FILE)

    print("-" * 50)
    if failed:
        print(f"Готово с ошибками. Проблемные файлы: {', '.join(failed)}")
        return 1
    print(f"Готово: chain-файлов {len(CHAIN_URLS)} (без изменений), README UCSC {len(README_URLS)}, EULA, мтДНК.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
