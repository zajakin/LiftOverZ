![LiftOverZ — genomic coordinate liftover between genome assemblies](assets/banner.png)

# LiftOverZ - A fast, standalone, cross-platform graphical tool for lifting over genomic coordinates across genome assembly builds.

![Python](https://img.shields.io/badge/Language-Python-blue.svg)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey.svg)
![License](https://img.shields.io/badge/License-MIT-orange.svg)

**Languages: [English](#english) | [Русский](#русский)**

---

<a name="english"></a>
## English

**LiftOverZ** is a fast, standalone, cross-platform graphical tool designed for lifting over genomic coordinates across genome assembly builds (e.g., hg19/GRCh37, hg38/GRCh38, T2T-CHM13v2, and mouse builds).

It runs as a single portable executable **without installation** (installation packages for Windows, Linux and macOS are available too), includes **pre-bundled UCSC chain files** (unmodified) with **built-in corrections for the mitochondrial genome**, supports **Drag & Drop**, handles compressed files (`.gz`) out of the box, preserves chromosome naming styles (UCSC vs. Ensembl/NCBI), supports **optional target FASTA reference validation**, features hot-swappable multilingual support, and includes a **full Command Line Interface (CLI)** for headless server integration.

---

## Screenshot

![Screenshot LiftOverZ](assets/Screenshot.png)

---

### Key Features

* **Portable or Installed:** A single executable that runs out of the box on Windows 11/10, Linux and macOS, or an installation package for each system (Windows installer and Chocolatey, Debian/Ubuntu `.deb`, macOS disk image) - see [Downloads & Installation](#downloads--installation).
* **Native Cross-Platform Binaries:**
  * Windows (`LiftOverZ-windows.exe`)
  * Windows console build for terminals and scripts (`LiftOverZ-cli-windows.exe`)
  * Linux x86_64 (`LiftOverZ-linux`)
  * macOS Apple Silicon M1/M2/M3/M4 (`LiftOverZ-macos-arm64`)
  * macOS Intel x86_64 (`LiftOverZ-macos-intel`)
  * Installation versions: `LiftOverZ-windows-installation.exe`, `LiftOverZ-linux-installation.deb`, `LiftOverZ-macos-arm64-installation.dmg`, `LiftOverZ-macos-intel-installation.dmg`
* **Pre-bundled UCSC Chains:** Popular human and mouse assembly chains are embedded directly into the binary, exactly as published by UCSC, together with their license terms (free for non-commercial use - see [Licenses](#-licenses-and-acknowledgements)). `patch_chains.py` downloads missing files and validates them. Mitochondrial coordinates are corrected by LiftOverZ itself while converting (next item); the chain files are not modified.
* **Mitochondrial Reference Recognition:** The three human mitochondrial sequences (rCRS, Yoruba, CHM13) are bundled, so the sequence an input file actually uses is recognised from its `REF` alleles (or header/name) instead of being guessed from the contig name, and its coordinates are translated with a MITOMAP-consistent alignment.
* **Link to the UCSC Chain Catalog:** Need another assembly pair? The GUI contains a link to <https://hgdownload.soe.ucsc.edu/goldenPath> (chains live in `<assembly>/liftOver/`, e.g. `hg19/liftOver/hg19ToHg38.over.chain.gz`). Download the file and drop it onto the chain field, or use **Browse...**.
* **Chromosome Naming & Header Integrity:** Preserves chromosome prefix style for ordinary contigs (e.g. `1` versus `chr1`). If the input uses Ensembl/NCBI-styled mitochondria (`MT`, `M`), that exact style is preserved in the output. For UCSC-styled input (`chrM`, `chrMT`), the exact destination contig name from the Chain is used (e.g. `chrM` stays `chrM` for hg38), because hg19 `chrM` and `chrMT` represent different sequences. In VCF output the `##contig` lines are rebuilt for the **target** assembly (lengths come from the target FASTA, or from the chain file when no FASTA is given) and stale source-assembly metadata is dropped.
* **Automatic Coordinate Sorting (bounded memory):** Re-orders output entries by chromosome and genomic coordinate so that results can be indexed with `tabix` or loaded into genome browsers without external sorting tools. Very large inputs are sorted with an external merge sort (temporary files), so whole-genome VCFs do not have to fit into RAM.
* **Optional Target FASTA Reference Validation:** Provide a target reference genome FASTA file (`pyfaidx`) to enable full biological validation for VCF files:
  * **Strand Flips:** On inverted (`-`) alignment blocks `REF`/`ALT` are reverse-complemented (IUPAC-aware), multi-base alleles are anchored at the correct end, indels are re-anchored to the base on their left using the target FASTA, and records are tagged `LIFTOVER_REVERSE_COMPLEMENTED`.
  * **REF/ALT Swapping:** When the reference allele in the new build switches to the variant allele, alleles are swapped (`REF` <-> `ALT`); diploid **and haploid** genotypes (`GT`), `PL`/`GL`, `AD`/`ADF`/`ADR` and `FORMAT/AF` are recalculated, INFO `AF`/`MLEAF` become `1-x`, `AC`/`MLEAC` become `AN-x`, and entries are flagged with `LIFTOVER_SWAPPED`. Multi-allelic records are swapped too: the `ALT` that matches the new reference becomes `REF`, the old `REF` takes its place among the `ALT`s, allele numbers in `GT` are renumbered and `PL`/`GL` are reordered by genotype. Other custom INFO fields (e.g. frequencies copied from external databases) cannot be recalculated and are left unchanged.
  * **Mismatch Audit:** True reference mismatches are cleanly diverted into a `.rejected.vcf` side file (e.g. `result.rejected.vcf.gz` next to `result.vcf.gz`) with detailed annotations (`LIFTOVER_REJECT_REASON=MismatchedRefAllele`).
* **Intuitive GUI with Drag & Drop & Reset:** Drop input files, chain files, target FASTA, or mapping tables straight into the interface. Includes a one-click Reset button to safely process multiple files consecutively.
* **Full CLI Support:** Launch the executable with command-line arguments to completely bypass the GUI and run liftovers headlessly in automated bash scripts or server pipelines.
* **Broad Genomic Format Support:** Automatically detects and converts 6 major genomic formats (VCF, gVCF, BED, GFF/GTF, Wiggle, MAF).
* **Transparent Gzip / BGZF Compression:** Reads `.gz` / `.bgz` (detected by file signature, not by extension) without pre-decompression. Output files ending in `.gz` or `.bgz` are written as true **BGZF** (block-gzip, built in, no extra dependencies), so they can be indexed directly with `tabix -p vcf out.vcf.gz` or `bcftools index`.
* **Unmapped Records Audit:** Exports unmapped records (including malformed lines and records whose `REF` crosses an alignment gap) into a side file in the same format, with the header of the input file: `result.unmapped.vcf`, `result.unmapped.bed`, `result.unmapped.wig` and so on (compressed like the result).
* **Extensible Internationalization (i18n):** Shipped with 10 languages (English, Russian, Latvian, German, Spanish, Lithuanian, Estonian, Chinese, Hindi, Arabic) with automatic OS language detection.
* **About & Licenses:** the **ℹ About** button shows the version, the license, the terms of the built-in UCSC chain files and the full texts of all licenses contained in the program; on the command line: `--licenses`.

---

### Downloads & Installation

The links below always download the latest version; all versions are on the [Releases](https://github.com/zajakin/LiftOverZ/releases) page.

| System | Without installation | With installation |
| :--- | :--- | :--- |
| **Windows** | [`LiftOverZ-windows.exe`](https://github.com/zajakin/LiftOverZ/releases/latest/download/LiftOverZ-windows.exe) (window) and [`LiftOverZ-cli-windows.exe`](https://github.com/zajakin/LiftOverZ/releases/latest/download/LiftOverZ-cli-windows.exe) (console, for scripts) | [`LiftOverZ-windows-installation.exe`](https://github.com/zajakin/LiftOverZ/releases/latest/download/LiftOverZ-windows-installation.exe) - installs both programs into `Program Files\LiftOverZ` with Start menu and desktop shortcuts; remove it in *Settings → Apps* |
| **Windows (Chocolatey)** | `choco install liftoverz.portable` | `choco install liftoverz` |
| **Linux x86_64** | [`LiftOverZ-linux`](https://github.com/zajakin/LiftOverZ/releases/latest/download/LiftOverZ-linux) | [`LiftOverZ-linux-installation.deb`](https://github.com/zajakin/LiftOverZ/releases/latest/download/LiftOverZ-linux-installation.deb) - `sudo apt install ./LiftOverZ-linux-installation.deb`; then run `liftoverz` or use the *LiftOverZ* menu entry |
| **macOS Apple Silicon** | [`LiftOverZ-macos-arm64`](https://github.com/zajakin/LiftOverZ/releases/latest/download/LiftOverZ-macos-arm64) | [`LiftOverZ-macos-arm64-installation.dmg`](https://github.com/zajakin/LiftOverZ/releases/latest/download/LiftOverZ-macos-arm64-installation.dmg) - drag *LiftOverZ* onto *Applications* |
| **macOS Intel** | [`LiftOverZ-macos-intel`](https://github.com/zajakin/LiftOverZ/releases/latest/download/LiftOverZ-macos-intel) | [`LiftOverZ-macos-intel-installation.dmg`](https://github.com/zajakin/LiftOverZ/releases/latest/download/LiftOverZ-macos-intel-installation.dmg) |

* **Command line in the installed versions:** Windows - `"C:\Program Files\LiftOverZ\LiftOverZ-cli.exe"`; both Chocolatey packages also add the commands `LiftOverZ` (window) and `LiftOverZ-cli` (console) to `PATH`. Linux - `liftoverz` (without arguments it opens the window). macOS - `/Applications/LiftOverZ.app/Contents/MacOS/LiftOverZ --help`.
* **Checksums:** every release contains [`SHA256SUMS.txt`](https://github.com/zajakin/LiftOverZ/releases/latest/download/SHA256SUMS.txt). Check a download with `sha256sum -c SHA256SUMS.txt --ignore-missing` (Linux), `shasum -a 256 -c SHA256SUMS.txt --ignore-missing` (macOS) or `Get-FileHash <file> -Algorithm SHA256` (Windows PowerShell; compare with the line in `SHA256SUMS.txt`).

What changed in each version is listed in [CHANGELOG.md](CHANGELOG.md).

---

### Pre-bundled Chains & Mitochondrial (chrM) Alignment Fixes

LiftOverZ embeds the most common chain files directly into the executable:
* **Human:**
  * hg19 (GRCh37) ⇄ hg38 (GRCh38)
  * hg38 (GRCh38) ⇄ T2T-CHM13v2.0 (hs1)
  * hg19 (GRCh37) ⇄ T2T-CHM13v2.0 (hs1)
* **Mouse:**
  * mm10 (GRCm38) ⇄ mm39 (GRCm39)
  * mm9 (NCBI37) → mm10 (GRCm38)

These are the official UCSC files, unmodified; UCSC makes them available free of charge only for non-commercial use (see [Licenses](#-licenses-and-acknowledgements)). Any other chain file can be used as well.

#### Three different human mitochondrial sequences
The same contig name `chrM` denotes different sequences in different references:

| Sequence | Accession | Length | Used as |
|---|---|---|---|
| rCRS (revised Cambridge Reference Sequence) | NC_012920.1 | 16,569 bp (position 3107 is a placeholder `N`) | hg38 `chrM`, hg19 `chrMT`, GRCh37/GRCh38 `MT` |
| Yoruba | NC_001807.4 | 16,571 bp | UCSC hg18/hg19 `chrM` |
| CHM13 | CP068254.1 | 16,569 bp; the circle is opened at rCRS position 577 | T2T-CHM13v2.0 / hs1 `chrM` |

Compared with rCRS, the Yoruba sequence has three single-C insertions (309.1C, 315.1C, 16193.1C), lacks the 3107 placeholder and differs at 38 positions ([MITOMAP: Yoruban to rCRS Conversion](https://www.mitomap.org/foswiki/bin/view/MITOMAP/YorubanConversion)). The official UCSC hg19 ⇄ hg38 chain encodes each of those substitutions as a pair of 1-bp gaps, so 14 rCRS positions are not mapped at all, among them the haplogroup markers 150, 195, 263, 310, 11719, 15301, 15326, 16183 and 16223. LiftOverZ therefore translates mitochondrial coordinates itself, following the MITOMAP conversion table (method 2), instead of the chain (see below); only the rCRS placeholder 3107 and the three Yoruba insertions remain unmapped.

#### Automatic identification of the mitochondrial sequence
A contig name does not reliably tell which sequence the coordinates refer to (for example, b37 data whose `MT` was renamed to `chrM` are rCRS, not Yoruba). LiftOverZ therefore bundles the three sequences above (`chains/chrM_references.fa.gz`, about 9 KB) and decides separately for every mitochondrial contig of the input:

1. **REF alleles** (VCF, gVCF, MAF): mitochondrial records are held back until the whole file has been read; their `REF` alleles are compared with each candidate sequence of the source assembly, and the best-fitting one is used. If none of them fits, a warning suggests checking the chain file.
2. **Without alleles** (BED, GFF, WIG): a RefSeq accession given in the chromosome mapping file, then the contig length in the header (`##contig=<ID=chrM,length=16571>`, `##sequence-region`), then the name: in hg19 `chrM` is Yoruba, while `chrMT`/`MT`/`M` are rCRS.

The destination sequence is the one present in the **target FASTA** (recognised by its sequence, so an hg19 FASTA with rCRS under `chrM`, or `chm13v2.0_maskedY_rCRS`, is handled correctly); without a FASTA the same naming rule is applied to the target assembly (`chrM` → legacy hg19 `chrM`, `MT`/`chrMT` → rCRS). Coordinates are then translated with the built-in alignments: the MITOMAP table for Yoruba, and for CHM13 a global alignment that agrees with the UCSC hg38ToHs1 chain wherever that chain maps and also covers the D-loop region 1-576 missing from it. The decision is written to the log, e.g. `Mitochondrial DNA, contig chrM: input is Yoruba (NC_001807.4) [REF: Yoruba 5/5, rCRS 3/5], output is rCRS (NC_012920.1).`

Because the new mitochondrial sequence is known, VCF records on it are also checked **without a target FASTA**: at the 38 positions where Yoruba and rCRS differ (and the one where CHM13 differs from rCRS) the old `REF` no longer matches the new reference. If the new reference base is one of the `ALT` alleles, `REF` and `ALT` are swapped exactly as in Strict Mode (genotypes, `AD`, `PL`, `AF`/`AC` recalculated, tag `LIFTOVER_SWAPPED`). Records that cannot be fixed this way (the new base is none of the alleles, or an indel covers such a position) are written to `.rejected.vcf` with `LIFTOVER_REJECT_REASON=MismatchedRefAllele`.

**gVCF reference blocks** (`<NON_REF>` or `<*>` with `END`, and all-sites records with `ALT` `.`) are split: inside a block the sample matches the *former* reference at every position, so wherever the new mtDNA differs the sample now carries a variant. Such positions become variant records - `REF` is the new base, `ALT` the former one (plus `<NON_REF>`), `GT` 0/0 becomes 1/1 - and the parts in between stay blocks with a corrected `END`; all pieces are tagged `LIFTOVER_BLOCK_SPLIT`. Insertions and deletions between the sequences become indel records anchored on the base to the left (e.g. Yoruba -> rCRS: `309 C>CC` and `315 C>CC` for 309.1C and 315.1C), the rCRS placeholder 3107N is simply left out, and a block crossing the point where the CHM13 circle is opened becomes two blocks. `PL`/`GL` of a new variant record are derived from the block (genotypes without the former allele get the block value for "not reference"); the number of reads for the new base in `AD` is unknown and written as `.`. Positions that do not exist in the other sequence (the rCRS placeholder 3107 and the three Yoruba insertions) cannot be lifted at all and go to `.unmapped`. MAF files are not changed.

This happens when the chain file name identifies human assemblies (`hg18`, `hg19`/`GRCh37`, `hg38`/`GRCh38`, `hs1`/`chm13v2`, e.g. `hg19ToHg38.over.chain.gz`) and *Auto-match 'chr' prefix* is on. Otherwise (other species, custom chain names, `--no-auto-chr`, or a target FASTA whose mitochondrion matches none of the bundled sequences) mitochondrial records are converted with the chain file as described below.

#### Fallback: the chain file (`chrM` vs `chrMT`)

When the built-in handling does not apply, mitochondrial records are converted with the chain file as it is. For human coordinates, **`chrM` and `chrMT` must not automatically be treated as aliases**:

* **hg19 has two different mitochondrial contigs.** The legacy `chrM` is 16,571 bp (the older NC_001807 sequence). The current `chrMT` is 16,569 bp and corresponds to rCRS, NC_012920.1. UCSC documents this distinction in its [Genome Browser FAQ](https://genome.ucsc.edu/FAQ/FAQgenes.html#mito).
* **hg38 uses `chrM` for the 16,569-bp rCRS sequence.** Therefore a source record on hg19 `chrM` is not interchangeable with a record on hg19 `chrMT`, even though both are mitochondrial.

With the bundled UCSC chains this means:

* **hg19 -> hg38:** legacy hg19 `chrM` (Yoruba) is converted with the UCSC alignment, which leaves the 14 rCRS positions mentioned above unmapped. The UCSC chain has no `chrMT`, so records on hg19 `chrMT` go to `.unmapped` (the built-in handling converts them 1:1, because both are rCRS).
* **hg38 -> hg19:** hg38 `chrM` is converted to legacy hg19 `chrM`, the only mitochondrial target of the UCSC chain; the results are **not** labelled as hg19 `chrMT`.
* **Conversions involving hs1 (T2T-CHM13v2.0):** Conversion remains enabled and uses the official UCSC chain. LiftOverZ does not replace its mitochondrial alignment with an invented identity map merely because two contigs have the same name or length. Records in gaps of the official chain may remain `.unmapped`; mapped portions continue to convert normally. Some CHM13-derived files explicitly replace the mitochondrial sequence with rCRS, but that is a different FASTA variant and must not be assumed for standard hs1 ([CHM13 reference files](https://github.com/marbl/CHM13)).
* **Mouse presets (mm9 -> mm10, mm10 <-> mm39):** the UCSC chains contain an exact one-to-one alignment of `chrM` (16,299 bp), so mouse mitochondrial positions do not change.

#### Mitochondrial Contig Names (`chrM`, `chrMT`, `MT`, `M`)
* **Chain lookup:** `chrM` is matched only to `chrM`/`M`, and `chrMT` only to `chrMT`/`MT`. Un-prefixed `MT`/`M` (Ensembl/NCBI style, always rCRS) prefer `chrMT`, and fall back to `chrM` only if that contig is not the legacy 16,571 bp hg19 one. `chrM` is **not** auto-matched to a chain contig named `MT` (its length is unknown) - use the chromosome mapping file (`chrM  MT`) for that case.
* **Output names:** UCSC-style input (`chrM`, `chrMT`) is written with the actual target contig name; Ensembl/NCBI-style input (`MT`, `M`) keeps its style, so the output never contains a lone `chrM` next to contigs `1, 2, 3 ...`.
* **Target FASTA:** a FASTA that names the mitochondrion `MT`/`M` (Ensembl/NCBI) is accepted for a UCSC `chrM` target; `chrM` and `chrMT` (both with the `chr` prefix) are never substituted for each other.

---

### Dual Mode: Fast Mathematical Mapping vs. Full FASTA Validation

LiftOverZ provides two flexible operating modes for VCF liftover:

1. **Fast Mode (Target FASTA left empty):**
   * Instantaneous mathematical coordinate translation and automatic chromosome sorting.
   * Does not require downloading multi-gigabyte reference genomes; memory use stays bounded thanks to external sorting.
   * Ideal for targeted sequencing, SNP arrays, mitochondrial analyses, and non-critical research queries.
   * On inverted (`-`) alignment blocks, SNVs and equal-length MNVs are reverse-complemented automatically. Length-changing variants (indels) on inverted blocks cannot be represented correctly without the target sequence, so they are written to `.unmapped` and counted in the log - use Strict Mode for them.
   * Mitochondrial records are the exception: their new reference sequence is built in, so even without a FASTA their `REF` is checked like in Strict Mode. Where the new mtDNA has the former `ALT` allele, `REF` and `ALT` are swapped (`LIFTOVER_SWAPPED`); records that cannot be fixed this way go to `.rejected.vcf`. The log reports both counts.
2. **Strict Mode (Target FASTA provided):**
   * Rapidly queries target nucleotide sequence using indexed FASTA (`pyfaidx`).
   * Validates target `REF` sequence against the new reference build.
   * Handles strand inversion (reverse complement, including re-anchoring of indels) and allele flips (REF/ALT swap) for clinical and research rigor.
   * Discards incompatible variants into a valid, annotated `.rejected.vcf` file.

---

### Supported File Formats

| Format | Extensions | Coordinate System | Notes |
| :--- | :--- | :--- | :--- |
| **VCF** | `.vcf`, `.vcf.gz`, `.vcf.bgz` | 1-based | Retains variant metadata and contig prefix style; rebuilds `##contig` for the target build; lifts `INFO/END`; supports FASTA validation |
| **gVCF** | `.gvcf`, `.g.vcf`, `.gvcf.gz`, `.g.vcf.gz` | 1-based | Reference blocks: `POS` **and** `INFO/END` are both lifted |
| **BED / BEDGraph** | `.bed`, `.bedgraph` (+ `.gz`) | 0-based start, 1-based end | Updates interval spans; flips the strand column on inverted blocks; converts BED12 `thickStart`/`thickEnd`/`blockSizes`/`blockStarts` |
| **GFF / GTF / GFF3** | `.gff`, `.gtf`, `.gff3` (+ `.gz`) | 1-based inclusive | Updates feature bounds; flips the strand column on inverted blocks; keeps a trailing `##FASTA` section intact |
| **Wiggle** | `.wig` (+ `.gz`) | 1-based | Supports `variableStep` and `fixedStep`; output is always `variableStep` because lifted positions are no longer evenly spaced; multiple tracks stay separate |
| **MAF** | `.maf` (+ `.gz`) | 1-based | Mutation Annotation Format: updates `Start_Position` / `End_Position`; reverse-complements allele columns on inverted blocks (`NCBI_Build` is not modified) |

---

### CLI (Command Line Interface)

LiftOverZ fully supports headless execution. If you pass any command-line arguments to the executable, the GUI is bypassed entirely.

```bash
# Show full help menu
./LiftOverZ-linux --help

# Basic VCF liftover
./LiftOverZ-linux -i input.vcf -c hg19ToHg38.over.chain.gz -o output.vcf.gz

# Strict mode with Target FASTA validation and BGZF output
./LiftOverZ-linux -i input.vcf.gz -c hg19ToHg38.over.chain.gz -o output.vcf.bgz --fasta hg38.fa

# Custom chromosome mapping and specific language for logs
./LiftOverZ-linux -i input.bed -c my_chain.chain.gz -o output.bed --map chr_names.txt --lang en
```

**Arguments:**
* `-i, --input` : Input genomic file path (Required)
* `-c, --chain` : Chain file path OR built-in preset name (Required)
* `-o, --output` : Output file path (Required)
* `-f, --format` : Input data format (vcf, gvcf, bed, gff, wig, maf, auto). Default: `auto`
* `--fasta` : Target reference FASTA for strict biological validation (Optional)
* `--map` : Chromosome mapping file (Optional)
* `--no-auto-chr` : Disable auto-matching of `chr` and `MT` prefixes (and the automatic identification of the mitochondrial sequence)
* `--no-unmapped` : Do not save unmapped records to a `.unmapped.<ext>` side file
* `--lang` : Language code for log output (`en`, `ru`, `zh`, `hi`, `es`, `ar`, etc.)
* `-V, --version` : Print the program version and exit
* `--licenses` : Print the licenses of LiftOverZ and of the components and data it contains (including the terms of the built-in UCSC chain files) and exit

**Notes:**
* **Windows:** use `LiftOverZ-cli-windows.exe` in terminals and scripts. The regular `LiftOverZ-windows.exe` is a GUI-subsystem build: it prints nothing to the console and `cmd` does not wait for it to finish.
* **Headless Linux servers:** the CLI works without a display, without `tkinter` and without `pyfaidx` (the latter is only needed for `--fasta`). Started without arguments on a machine without Tk, the program prints a hint instead of crashing.
* Errors are written to `stderr`; the exit code is `0` on success and `1` on any error, so the tool is safe to use in `&&` chains and CI pipelines.
* The same safety checks as in the GUI apply: the input file must exist, the output folder must exist, and the output file must differ from the input file.
* Output protection: neither the output file nor its `.unmapped.<ext>` / `.rejected.<ext>` side files may overwrite the input, the chain file, the target FASTA or the chromosome mapping file.
* Logs are printed with replacement characters if the console cannot display the chosen language (e.g. Chinese in a legacy Windows code page).

---

### How Records Are Handled

* **Chain gaps:** a VCF record whose `REF` span crosses an alignment gap is not lifted (it goes to `.unmapped`), because its allele lengths would no longer be valid. BED / GFF / MAF intervals are lifted when both ends map to the same chromosome and strand (BED12 additionally requires an unchanged length); Wiggle intervals additionally require that their span length is unchanged, otherwise they go to `.unmapped`.
* **Inverted blocks:** coordinates, strand columns and alleles are flipped as described above. VCF breakend (`BND`) alleles on inverted blocks are sent to `.unmapped`.
* **Malformed and short lines:** unparsable lines are written to `.unmapped`; VCF lines with fewer than 8 columns are padded with `.`; blank lines are ignored. Therefore `Total = Mapped + Unmapped + Rejected`.
* **Line endings:** output always uses `LF`, also on Windows (CRLF breaks several VCF tools).
* **Failures:** if a run fails, partially written output files are removed instead of being left behind. The main output and all sidecar outputs (`*.unmapped.<ext>`, `*.rejected.vcf`) are checked against the input, Chain, FASTA, and chromosome mapping files to prevent accidental overwrites.
* **Text encoding:** input is read as UTF-8 and a leading BOM (added by Windows editors) is tolerated and removed; output is always written as UTF-8 without BOM. This also applies to the chromosome mapping file and to custom `locales/*.json` translations.

---

### Quick Start (GUI Mode)

1. Go to the **[Releases](../../releases)** tab of this repository.
2. Download the binary for your platform.
3. Launch the application (double-click on Windows/macOS, or run from terminal without arguments).
4. Drag & drop your genomic data file into **Input File**.
5. Select the desired conversion from the **Built-in Chain Preset** dropdown (or drop your own custom chain file).
   * Your assembly pair is not in the list? Click the link under the chain field to open the UCSC `goldenPath` catalog, download the needed `*.over.chain.gz`, and drop it onto the **Active Chain File** field.
6. *(Optional)* Select or drop a target reference FASTA (e.g., `hg38.fa`) into **Target Reference FASTA** for biological REF validation.
7. Confirm the destination in **Save Result To**.
8. Click **🚀 Run LiftOverZ**.
9. Use **🔄 Reset** to clear paths and state when processing consecutive files.

---

### Running the Downloaded Binaries

* **Linux / macOS:** GitHub release assets do not keep the executable bit — run `chmod +x LiftOverZ-linux` (or `LiftOverZ-macos-*`) once.
* **macOS:** the binaries and `LiftOverZ.app` are not signed with a developer certificate or notarized. On first launch use right-click -> *Open*, or run `xattr -d com.apple.quarantine LiftOverZ-macos-*` (for the installed app: `xattr -dr com.apple.quarantine /Applications/LiftOverZ.app`).
* **Windows:** the programs and the installer are not code-signed, so SmartScreen may show a warning: *More info* -> *Run anyway*.
* **Linux:** the binary and the `.deb` package are built on Ubuntu 24.04 and need a similarly recent glibc (2.39 or newer); on older distributions run from source (`python liftover_gui.py`). Version 1.0.3 was built on Ubuntu 26.04 and needs a processor with AVX2 (Intel Haswell from 2013, AMD from 2015 or newer); on older processors it stops at start with `Illegal instruction` - use a newer version or run from source.

---

### Options & Configuration

* **Target Reference FASTA (Optional):** Path to target assembly FASTA file (`.fa`, `.fasta`, `.fa.gz`). Automatically generates a `.fai` index on first run if missing (the folder must be writable). Compressed FASTA must be **bgzip**-compressed — plain gzip is not supported by `pyfaidx`.
* **Auto-match 'chr' prefix:** When checked, reconciles naming variants of ordinary contigs between NCBI/Ensembl (`1`, `2`) and UCSC (`chr1`, `chr2`) and keeps the input style in the output. Mitochondrial names are matched more strictly: `chrM` and `chrMT` are never treated as aliases of each other, un-prefixed `MT`/`M` are resolved using the names and lengths found in the chain/FASTA, and `chrM` is not matched to a chain contig named `MT` (use the chromosome mapping file for that). See *Mitochondrial Contig Names* above. With this option on, human mitochondrial contigs are also identified by their data and converted with the built-in alignments (see *Automatic identification of the mitochondrial sequence*); with it off, only the chain file is used.
* **Save unmapped records:** Generates a side file in the input format (`*.unmapped.vcf`, `*.unmapped.bed`, ...) containing the records that could not be lifted over, with the header of the input file.
* **Chromosome Mapping File (Optional):** Whitespace-delimited text file mapping custom contig names (lines starting with `#` are ignored). Contigs listed here are written to the output with the target-build name from the chain file (e.g. `NC_000001.10` -> `chr1`):
```text
NC_000001.10   chr1
NC_000002.11   chr2
MT             chrM
```

---

### Running the Tests

```bash
python -m unittest discover -s tests -v
```
The regression tests cover output-path protection, mitochondrial contig handling (including recognition of the mitochondrial sequence and agreement with the MITOMAP conversion table), the built-in data (unmodified UCSC chain files with their README and EULA), the license texts and VCF header rebuilding. `tests/test_pyliftover_api.py` additionally verifies the assumptions made about the real `pyliftover` API and is skipped if `pyliftover` is not installed. The same command runs in the CI workflow before every build.

---

### Adding Custom Translations

1. Create a `locales/` directory next to the executable.
2. Copy any existing JSON file (e.g. `en.json`) to your language code (e.g., `locales/fr.json`, `locales/it.json`).
3. Translate the values in any text editor.
4. Restart the app — the new language will be automatically loaded into the language selector.

---

### Local Build & Development

```bash
# Clone the repository
git clone https://github.com/zajakin/LiftOverZ.git
cd LiftOverZ

# Install dependencies
pip install -r requirements.txt

# Download the official UCSC chain files with their README and EULA, and the mtDNA sequences (into ./chains)
python patch_chains.py

# Run tests
python -m unittest discover -s tests -v

# Run directly
python liftover_gui.py

# Build a standalone binary
pyinstaller --onefile --noconsole \
  --exclude-module readline --exclude-module setuptools --exclude-module pkg_resources \
  --exclude-module _distutils_hack --exclude-module wheel \
  --add-data "assets/liftoverz.png:assets" \
  --add-data "locales:locales" \
  --add-data "chains:chains" \
  --add-data "LICENSE:." \
  --add-data "licenses:licenses" \
  --collect-all tkinterdnd2 \
  --collect-all pyliftover \
  --collect-all pyfaidx \
  --name LiftOverZ liftover_gui.py
```
*(On Windows, use `;` instead of `:` in `--add-data`, e.g. `"chains;chains"` and `"LICENSE;."`)*
*(`--exclude-module readline` keeps GNU Readline (GPL), which the Python standard library would otherwise pull in, out of the program; setuptools and wheel are build tools that the program does not need. `LICENSE`, `licenses/` and `chains/` (with the UCSC README and EULA next to the chain files) must be included: the program shows them under **About** and `--licenses`.)*
*(On Linux the program also contains system libraries (X11, fontconfig, FreeType, Tcl/Tk, OpenSSL ...). To include their licenses, as the release builds do, first make a trial build with `--onedir --distpath dist-scan --workpath build-scan` and the same options, run `bash packaging/collect_linux_notices.sh dist-scan/LiftOverZ licenses/linux`, then build as above.)*
*(Add `--icon assets/liftoverz.ico` on Windows or `--icon assets/liftoverz.icns` on macOS. The icon files are made from `assets/liftoverz.svg` by `python packaging/make_icons.py` (needs `pip install cairosvg pillow`); run it again after changing the SVG.)*
*(To get a Windows executable that prints to the terminal and can be used in scripts, build it with `--console` instead of `--noconsole` and `--name LiftOverZ-cli`; this is what the release workflow does for `LiftOverZ-cli-windows.exe`.)*

### Releases & Packaging

* The workflow `.github/workflows/build.yml` runs the tests and builds all files for every push and pull request. The installation versions are made by the scripts in `packaging/`: `build_deb.sh` (Debian package), `build_dmg.sh` (macOS disk image with `LiftOverZ.app`) and `installer.nsi` (NSIS installer from the two Windows programs). Every installation package is installed, started with `--version` and removed again in CI.
* Pushing a tag `vX.Y.Z` (it must match `__version__` in `liftover_gui.py`) creates a **draft** release with all files and `SHA256SUMS.txt`. The file names contain no version, so the `releases/latest/download/...` links above always point to the newest release.
* Publishing the draft starts `.github/workflows/chocolatey.yml`: it fills in the URLs and SHA-256 sums of the release files, packs the Chocolatey packages `liftoverz` (installer) and `liftoverz.portable` (single-file programs), tests installing and uninstalling them and pushes them to Chocolatey when the repository secret `CHOCO_API_KEY` exists. It can also be started by hand for an existing tag (*Run workflow*; with *push* switched off it only builds and tests the packages).
* Chocolatey versions are immutable: once a version is published there, do not delete and re-create its tag or replace the release files (their checksums are fixed in the package) - release a new version instead.
* Licenses in the builds: CI checks that `licenses/Python-<version>-LICENSE.txt` exists for the Python version of the build. After changing `python-version` in the workflow, run `python packaging/gen_python_license.py <version> licenses/Python-<version>-LICENSE.txt`, delete the file of the old version and update `licenses/THIRD-PARTY-NOTICES.txt`. Every installation package is also checked for the license texts (`--licenses` and the installed files).

---

### 📜 Licenses and Acknowledgements

* **LiftOverZ** is distributed under the MIT License — see [LICENSE](LICENSE).
* **UCSC chain files** — the built-in `chains/*.over.chain.gz` are UCSC Chain Files from the [UCSC Genome Browser](https://hgdownload.soe.ucsc.edu/goldenPath/), © 2000 The Regents of the University of California, distributed unmodified. They are **not** covered by the MIT License: UCSC makes them available free of charge only for **non-commercial use by independent researchers and nonprofit organizations**; any other use (for example, at the direction or for the benefit of a for-profit organization) requires a commercial license from UCSC (genome-browser-store-group@ucsc.edu). The terms are in [`chains/README.txt`](chains/README.txt), in the README files of the UCSC download directories (`chains/README.UCSC.<assembly>.txt`) and in the [UCSC End User License Agreement](chains/UCSC-EULA.pdf), which are distributed together with the chain files. LiftOverZ works with any other chain file as well (*Custom Chain File*, `-c <file>`).
* **Mitochondrial sequences** — `chains/chrM_references.fa.gz` contains NC_012920.1, NC_001807.4 and CP068254.1 from [NCBI](https://www.ncbi.nlm.nih.gov/nuccore/), which places no restrictions on their use. The Yoruba ⇄ rCRS correspondence follows the "Yoruban to rCRS Conversion" table of [MITOMAP](https://www.mitomap.org).
* **Components of the programs** — Python (PSF License), Tcl/Tk (Tcl/Tk license), pyliftover (MIT), pyfaidx (BSD-3-Clause), packaging (BSD-2-Clause), tkinterdnd2 (MIT) with TkDND (Tcl-style license), the PyInstaller bootloader (GPL-2.0-or-later with the bootloader exception; run-time hooks Apache-2.0), OpenSSL (Apache-2.0), libffi, expat, zlib, bzip2, liblzma and libmpdec; on Windows the Microsoft Visual C++ runtime, on Linux the X11, fontconfig, FreeType, libpng and other libraries of the build system. GNU Readline is not included.
* Details and the full license texts: [`licenses/`](licenses/) (`THIRD-PARTY-NOTICES.txt`, `Python-3.11-LICENSE.txt`, `Tcl-Tk-LICENSE.txt`, `Apache-2.0.txt`; the Linux programs also contain `licenses/linux/`, made by the build) and [NOTICE.md](NOTICE.md). In the program: the **ℹ About** button, or `--licenses` on the command line. The installation packages also install them: `licenses\` in the program folder (Windows), `/usr/share/doc/liftoverz/` (Linux), `LICENSE.txt` and `THIRD-PARTY-NOTICES.txt` in the disk image (macOS).

---

<a name="русский"></a>
## Русский

**LiftOverZ** — это быстрый автономный кроссплатформенный графический инструмент для переноса (liftover) геномных координат между сборками референсного генома (hg19/GRCh37, hg38/GRCh38, T2T-CHM13v2, а также сборками генома мыши).

Программа работает **без установки** как один портативный исполняемый файл (есть и установочные пакеты для Windows, Linux и macOS), содержит **встроенные chain-файлы UCSC** (без изменений) со **встроенными поправками для митохондриального генома**, поддерживает **Drag & Drop**, напрямую работает со сжатыми архивами (`.gz`), сохраняет нотацию хромосом (Ensembl против UCSC), автоматически сортирует координаты, поддерживает **опциональную строгую валидацию по целевой FASTA**, включает 10 языков интерфейса и имеет **полноценную поддержку командной строки (CLI)** для автоматизации.

---

## Скриншот

![Screenshot LiftOverZ](assets/Screenshot.png)

---

### Основные возможности

* **Без установки или с установкой:** Один исполняемый файл без внешних зависимостей запускается без инсталлятора на Windows 11/10, Linux и macOS; для каждой системы есть и установочный вариант (установщик Windows и Chocolatey, пакет `.deb` для Debian/Ubuntu, образ диска macOS) — см. [Загрузка и установка](#загрузка-и-установка).
* **Нативные бинарники под все платформы:**
  * Windows (`LiftOverZ-windows.exe`)
  * Windows, консольная версия для терминала и скриптов (`LiftOverZ-cli-windows.exe`)
  * Linux x86_64 (`LiftOverZ-linux`)
  * macOS на процессорах Apple Silicon M1/M2/M3/M4 (`LiftOverZ-macos-arm64`)
  * macOS на процессорах Intel (`LiftOverZ-macos-intel`)
  * Установочные версии: `LiftOverZ-windows-installation.exe`, `LiftOverZ-linux-installation.deb`, `LiftOverZ-macos-arm64-installation.dmg`, `LiftOverZ-macos-intel-installation.dmg`
* **Встроенные цепочки UCSC:** Популярные цепочки для человека и мыши включены в программу в точности такими, какими их публикует UCSC, вместе с условиями их использования (бесплатно для некоммерческих целей — см. [Лицензии](#-лицензии-и-благодарности)). Скрипт `patch_chains.py` скачивает недостающие файлы и проверяет их. Координаты митохондрии LiftOverZ исправляет сам во время переноса (следующий пункт); chain-файлы не изменяются.
* **Распознавание митохондриального референса:** В программу встроены три последовательности мтДНК человека (rCRS, Yoruba, CHM13), поэтому последовательность, которую на самом деле использует входной файл, определяется по его `REF`-аллелям (или по заголовку и имени), а не угадывается по имени контига; координаты переносятся по выравниванию, согласованному с MITOMAP.
* **Ссылка на каталог chain-файлов UCSC:** Нужна другая пара сборок? В программе есть ссылка на <https://hgdownload.soe.ucsc.edu/goldenPath> (цепочки лежат в `<сборка>/liftOver/`, например `hg19/liftOver/hg19ToHg38.over.chain.gz`). Скачайте файл и перетащите его в поле chain-файла либо нажмите **Обзор...**.
* **Умное сохранение стиля префиксов и валидность заголовков VCF:** 
  * Если исходный файл использует нотацию Ensembl/NCBI (`1`, `MT`), результат сохраняет её без принудительного добавления `chr`. 
  * Если на входе используется нотация UCSC (`chrM`, `chrMT`), в результат записывается точное целевое имя контига из цепочки. 
  * Строки `##contig` в выходном VCF пересобираются для **целевой** сборки (длины берутся из целевой FASTA, а без неё — из chain-файла); устаревшие объявления `##reference` и `##assembly` удаляются.
* **Автоматическая сортировка координат (ограниченная память):** Записи в выходном файле упорядочиваются по хромосоме и координатам, поэтому результат можно сразу индексировать с помощью `tabix` или загружать в IGV без внешних утилит сортировки. Очень большие файлы сортируются внешней сортировкой слиянием (временные файлы), поэтому VCF полного генома не обязан помещаться в ОЗУ.
* **Опциональная биологическая валидация по целевой FASTA:** Подключение референсного файла новой сборки (`pyfaidx`) позволяет выполнять полную валидацию VCF:
  * **Инверсия цепей (Strand Flip):** На инвертированных блоках (`-`) аллели `REF`/`ALT` переводятся в обратный комплемент (с учётом кодов IUPAC), многобазовые аллели привязываются к правильному концу, инделы заново якорятся на основание слева по целевой FASTA, а записи получают тег `LIFTOVER_REVERSE_COMPLEMENTED`.
  * **Замена аллелей (REF/ALT Swap):** Если референс в новой сборке сменился на мутантный аллель, программа производит замену `REF` <-> `ALT`; пересчитываются диплоидные **и гаплоидные** генотипы `GT`, поля `PL`/`GL`, `AD`/`ADF`/`ADR` и `FORMAT/AF`, в INFO `AF`/`MLEAF` становятся `1-x`, а `AC`/`MLEAC` — `AN-x`; запись маркируется тегом `LIFTOVER_SWAPPED`. Многоаллельные записи тоже меняются: `ALT`, совпавший с новым референсом, становится `REF`, прежний `REF` занимает его место среди `ALT`, номера аллелей в `GT` перенумеровываются, а `PL`/`GL` переставляются по генотипам. Прочие пользовательские поля INFO (например, частоты из внешних баз) пересчитать невозможно, они остаются без изменений.
  * **Отбраковка несовпадений:** Строки, где референс не сошёлся с новой сборкой, выводятся в отдельный валидный файл `.rejected.vcf` (например, `result.rejected.vcf.gz` рядом с `result.vcf.gz`) с указанием причины `LIFTOVER_REJECT_REASON=MismatchedRefAllele`.
* **Интерфейс с Drag & Drop и кнопкой Reset:** Перетаскивайте входные файлы, сторонние chain-файлы, целевую FASTA и карты хромосом мышью. Кнопка «Сброс» позволяет быстро очистить состояние при пакетной обработке файлов.
* **Полноценный CLI (Командная строка):** При передаче аргументов командной строки программа не загружает графический интерфейс (GUI) и работает в консольном режиме, что идеально подходит для серверных bash-скриптов.
* **Поддержка 6 основных геномных форматов:** Автоматическое распознавание VCF, gVCF, BED, GFF/GTF, Wiggle, MAF.
* **Прозрачная работа с Gzip / BGZF:** Чтение `.gz` / `.bgz` (определяется по сигнатуре файла, а не по расширению) без предварительной распаковки. Выходные файлы с расширением `.gz` или `.bgz` записываются как настоящий **BGZF** (блочный gzip, реализован встроенно, без дополнительных зависимостей), поэтому их можно сразу индексировать командами `tabix -p vcf out.vcf.gz` или `bcftools index`.
* **Аудит неперенесённых строк:** Запись пропущенных строк (включая некорректные и те, у которых `REF` пересекает разрыв выравнивания) в отдельный файл того же формата с заголовком входного файла: `result.unmapped.vcf`, `result.unmapped.bed`, `result.unmapped.wig` и т. д. (сжатый так же, как результат). Выходной файл и служебные файлы защищены от случайной перезаписи входных данных.
* **Мультиязычность (i18n):** Встроенная поддержка 10 языков (английский, русский, латышский, немецкий, испанский, литовский, эстонский, китайский, хинди, арабский) с автоопределением языка системы.
* **О программе и лицензии:** кнопка **ℹ О программе** показывает версию, лицензию, условия встроенных chain-файлов UCSC и полные тексты всех лицензий, входящих в программу; в командной строке — `--licenses`.

---

### Загрузка и установка

Ссылки ниже всегда скачивают последнюю версию; все версии — на странице [Releases](https://github.com/zajakin/LiftOverZ/releases).

| Система | Без установки | С установкой |
| :--- | :--- | :--- |
| **Windows** | [`LiftOverZ-windows.exe`](https://github.com/zajakin/LiftOverZ/releases/latest/download/LiftOverZ-windows.exe) (окно) и [`LiftOverZ-cli-windows.exe`](https://github.com/zajakin/LiftOverZ/releases/latest/download/LiftOverZ-cli-windows.exe) (консоль, для скриптов) | [`LiftOverZ-windows-installation.exe`](https://github.com/zajakin/LiftOverZ/releases/latest/download/LiftOverZ-windows-installation.exe) — ставит обе программы в `Program Files\LiftOverZ` с ярлыками в «Пуске» и на Рабочем столе; удаляется в *Параметры → Приложения* |
| **Windows (Chocolatey)** | `choco install liftoverz.portable` | `choco install liftoverz` |
| **Linux x86_64** | [`LiftOverZ-linux`](https://github.com/zajakin/LiftOverZ/releases/latest/download/LiftOverZ-linux) | [`LiftOverZ-linux-installation.deb`](https://github.com/zajakin/LiftOverZ/releases/latest/download/LiftOverZ-linux-installation.deb) — `sudo apt install ./LiftOverZ-linux-installation.deb`, затем команда `liftoverz` или пункт меню *LiftOverZ* |
| **macOS Apple Silicon** | [`LiftOverZ-macos-arm64`](https://github.com/zajakin/LiftOverZ/releases/latest/download/LiftOverZ-macos-arm64) | [`LiftOverZ-macos-arm64-installation.dmg`](https://github.com/zajakin/LiftOverZ/releases/latest/download/LiftOverZ-macos-arm64-installation.dmg) — перетащите *LiftOverZ* в *Программы* |
| **macOS Intel** | [`LiftOverZ-macos-intel`](https://github.com/zajakin/LiftOverZ/releases/latest/download/LiftOverZ-macos-intel) | [`LiftOverZ-macos-intel-installation.dmg`](https://github.com/zajakin/LiftOverZ/releases/latest/download/LiftOverZ-macos-intel-installation.dmg) |

* **Командная строка в установленных версиях:** Windows — `"C:\Program Files\LiftOverZ\LiftOverZ-cli.exe"`; оба пакета Chocolatey добавляют в `PATH` команды `LiftOverZ` (окно) и `LiftOverZ-cli` (консоль). Linux — `liftoverz` (без аргументов открывает окно). macOS — `/Applications/LiftOverZ.app/Contents/MacOS/LiftOverZ --help`.
* **Контрольные суммы:** в каждом релизе есть [`SHA256SUMS.txt`](https://github.com/zajakin/LiftOverZ/releases/latest/download/SHA256SUMS.txt). Проверка: `sha256sum -c SHA256SUMS.txt --ignore-missing` (Linux), `shasum -a 256 -c SHA256SUMS.txt --ignore-missing` (macOS) или `Get-FileHash <файл> -Algorithm SHA256` (Windows PowerShell; сравните со строкой в `SHA256SUMS.txt`).

Что изменилось в каждой версии, перечислено в [CHANGELOG.md](CHANGELOG.md) (на английском).

---

### Встроенные цепочки и исправление митохондриальных разрывов (chrM)

В состав LiftOverZ включены готовые цепочки UCSC:
* **Человек:**
  * hg19 (GRCh37) ⇄ hg38 (GRCh38)
  * hg38 (GRCh38) ⇄ T2T-CHM13v2.0 (hs1)
  * hg19 (GRCh37) ⇄ T2T-CHM13v2.0 (hs1)
* **Мышь:**
  * mm10 (GRCm38) ⇄ mm39 (GRCm39)
  * mm9 (NCBI37) → mm10 (GRCm38)

Это официальные файлы UCSC без изменений; UCSC разрешает бесплатно использовать их только в некоммерческих целях (см. [Лицензии](#-лицензии-и-благодарности)). Можно использовать и любой другой chain-файл.

#### Три разные митохондриальные последовательности человека
Одно и то же имя контига `chrM` в разных референсах означает разные последовательности:

| Последовательность | Accession | Длина | Где используется |
|---|---|---|---|
| rCRS (пересмотренная Кембриджская референсная последовательность) | NC_012920.1 | 16 569 п. н. (позиция 3107 — заглушка `N`) | hg38 `chrM`, hg19 `chrMT`, GRCh37/GRCh38 `MT` |
| Yoruba | NC_001807.4 | 16 571 п. н. | UCSC hg18/hg19 `chrM` |
| CHM13 | CP068254.1 | 16 569 п. н.; кольцо «разрезано» у позиции 577 rCRS | T2T-CHM13v2.0 / hs1 `chrM` |

По сравнению с rCRS в последовательности Yoruba есть три вставки по одному C (309.1C, 315.1C, 16193.1C), нет заглушки 3107 и 38 замен ([MITOMAP: Yoruban to rCRS Conversion](https://www.mitomap.org/foswiki/bin/view/MITOMAP/YorubanConversion)). Официальная цепочка UCSC hg19 ⇄ hg38 кодирует каждую такую замену парой однонуклеотидных разрывов, поэтому 14 позиций rCRS вообще не переносятся — среди них маркеры гаплогрупп 150, 195, 263, 310, 11719, 15301, 15326, 16183 и 16223. Поэтому координаты митохондрии LiftOverZ переносит сам, по таблице конверсии MITOMAP (метод 2), а не по цепочке (см. ниже); не переносятся только заглушка rCRS 3107 и три вставки Yoruba.

#### Автоматическое распознавание митохондриальной последовательности
Имя контига не говорит надёжно, к какой последовательности относятся координаты (например, данные b37, где `MT` просто переименовали в `chrM`, — это rCRS, а не Yoruba). Поэтому LiftOverZ содержит три последовательности из таблицы выше (`chains/chrM_references.fa.gz`, около 9 КБ) и решает отдельно для каждого митохондриального контига входного файла:

1. **По REF-аллелям** (VCF, gVCF, MAF): записи митохондрии откладываются до конца чтения файла, их `REF` сравниваются с каждой последовательностью-кандидатом исходной сборки, и выбирается та, что подходит лучше. Если не подходит ни одна, в журнал выводится предупреждение — стоит проверить chain-файл.
2. **Без аллелей** (BED, GFF, WIG): по accession RefSeq из файла соответствия хромосом, затем по длине контига в заголовке (`##contig=<ID=chrM,length=16571>`, `##sequence-region`), затем по имени: в hg19 `chrM` — Yoruba, а `chrMT`/`MT`/`M` — rCRS.

Целевая последовательность — та, что есть в **целевой FASTA** (она распознаётся по самой последовательности, поэтому hg19 FASTA с rCRS под именем `chrM` или `chm13v2.0_maskedY_rCRS` обрабатываются правильно); без FASTA то же правило имён применяется к целевой сборке (`chrM` → устаревший hg19 `chrM`, `MT`/`chrMT` → rCRS). Координаты переносятся по встроенным выравниваниям: для Yoruba — по таблице MITOMAP, для CHM13 — по глобальному выравниванию, которое совпадает с цепочкой UCSC hg38ToHs1 везде, где она что-то переносит, и дополнительно покрывает D-петлю 1–576, которой в ней нет. Решение записывается в журнал, например: `Митохондриальная ДНК, контиг chrM: во входном файле Yoruba (NC_001807.4) [REF: Yoruba 5/5, rCRS 3/5], в результате rCRS (NC_012920.1).`

Поскольку новая последовательность митохондрии известна, записи VCF на ней проверяются и **без целевой FASTA**: в 38 позициях, где Yoruba и rCRS различаются (и в одной, где CHM13 отличается от rCRS), прежний `REF` уже не совпадает с новым референсом. Если новая буква референса — один из аллелей `ALT`, `REF` и `ALT` меняются местами так же, как в строгом режиме (пересчитываются генотипы, `AD`, `PL`, `AF`/`AC`, ставится тег `LIFTOVER_SWAPPED`). Записи, которые так исправить нельзя (новой буквы нет среди аллелей или индел накрывает такую позицию), пишутся в `.rejected.vcf` с причиной `LIFTOVER_REJECT_REASON=MismatchedRefAllele`.

**Блоки gVCF** (`<NON_REF>` или `<*>` с `END`, а также записи VCF «по всем позициям» с `ALT` `.`) режутся: внутри блока образец совпадает с *прежним* референсом в каждой позиции, поэтому там, где новая мтДНК отличается, у образца теперь вариант. Такие позиции становятся записями-вариантами — `REF` новая буква, `ALT` прежняя (и `<NON_REF>`), `GT` 0/0 становится 1/1, — а части между ними остаются блоками с исправленным `END`; все части получают тег `LIFTOVER_BLOCK_SPLIT`. Вставки и делеции между последовательностями становятся записями-инделами с привязкой к основанию слева (например, Yoruba → rCRS: `309 C>CC` и `315 C>CC` для 309.1C и 315.1C), заглушка rCRS 3107N просто исключается, а блок через точку, где «разрезано» кольцо CHM13, становится двумя блоками. `PL`/`GL` новой записи-варианта выводятся из блока (генотипы без прежнего аллеля получают значение блока для «не референс»); число прочтений новой буквы в `AD` неизвестно и пишется как `.`. Позиции, которых нет в другой последовательности (заглушка rCRS 3107 и три вставки Yoruba), перенести нельзя вообще — они попадают в `.unmapped`. Файлы MAF не меняются.

Так происходит, если имя chain-файла указывает на сборки человека (`hg18`, `hg19`/`GRCh37`, `hg38`/`GRCh38`, `hs1`/`chm13v2`, например `hg19ToHg38.over.chain.gz`) и включено *авто-сопоставление префикса 'chr'*. В остальных случаях (другие виды, нестандартные имена цепочек, `--no-auto-chr` или целевая FASTA, митохондрия которой не совпадает ни с одной встроенной) записи митохондрии переносятся по chain-файлу, как описано ниже.

#### Запасной путь: chain-файл (`chrM` и `chrMT`)

Если встроенная обработка не применяется, записи митохондрии переносятся по chain-файлу как есть. Для человеческих сборок **`chrM` и `chrMT` нельзя автоматически считать синонимами**:

* **В hg19 есть два разных митохондриальных контига.** Устаревший `chrM` имеет длину 16 571 п. н. и соответствует старой последовательности NC_001807. Актуальный `chrMT` имеет длину 16 569 п. н. и соответствует rCRS, NC_012920.1. Это различие описано в [FAQ UCSC Genome Browser](https://genome.ucsc.edu/FAQ/FAQgenes.html#mito).
* **В hg38 контиг `chrM` — это rCRS длиной 16 569 п. н.** Поэтому координаты hg19 `chrM` и hg19 `chrMT` не взаимозаменяемы, хотя оба контига являются митохондриальными.

Со встроенными цепочками UCSC это означает:

* **hg19 -> hg38:** устаревший hg19 `chrM` (Yoruba) переносится по выравниванию UCSC, в котором 14 упомянутых выше позиций rCRS не переносятся. В цепочке UCSC нет `chrMT`, поэтому записи на hg19 `chrMT` попадают в `.unmapped` (встроенная обработка переносит их 1:1: обе последовательности — rCRS).
* **hg38 -> hg19:** hg38 `chrM` переносится в устаревший hg19 `chrM` — единственную митохондрию в цепочке UCSC; результаты **не** переименовываются в hg19 `chrMT`.
* **Преобразования с hs1 (T2T-CHM13v2.0):** конвертация не отключается — используется официальная цепочка UCSC. LiftOverZ не подменяет митохондриальное выравнивание искусственным тождественным соответствием только потому, что имена или длины контигов совпадают. Участки, отсутствующие в официальной цепочке, могут попасть в `.unmapped`, но все реально сопоставленные участки продолжают конвертироваться. Существуют отдельные варианты FASTA на основе CHM13, в которых митохондрия заменена на rCRS; эту замену нельзя автоматически предполагать для стандартной hs1 ([файлы референса CHM13](https://github.com/marbl/CHM13)).
* **Мышиные пресеты (mm9 -> mm10, mm10 <-> mm39):** в цепочках UCSC `chrM` (16 299 п. н.) выровнена точно один к одному, поэтому позиции митохондрии мыши не меняются.

#### Имена митохондриального контига (`chrM`, `chrMT`, `MT`, `M`)
* **Поиск в цепочке:** `chrM` сопоставляется только с `chrM`/`M`, а `chrMT` — только с `chrMT`/`MT`. Имена без префикса `MT`/`M` (стиль Ensembl/NCBI, всегда rCRS) предпочитают `chrMT` и переходят к `chrM` лишь тогда, когда это не legacy-контиг hg19 длиной 16 571 п.н. `chrM` **не** сопоставляется автоматически с контигом цепочки `MT` (длина входного контига неизвестна) — для такого случая используйте файл соответствия хромосом (`chrM  MT`).
* **Имена в результате:** вход в стиле UCSC (`chrM`, `chrMT`) записывается под фактическим именем контига целевой сборки; вход в стиле Ensembl/NCBI (`MT`, `M`) сохраняет свой стиль, поэтому в результате никогда не появится одинокий `chrM` рядом с контигами `1, 2, 3 ...`.
* **Целевая FASTA:** FASTA, в которой митохондрия названа `MT`/`M` (Ensembl/NCBI), подходит для целевого `chrM` из UCSC; `chrM` и `chrMT` (оба с префиксом `chr`) никогда не подменяют друг друга.

---

### Два режима работы: Быстрый перенос vs. Строгая валидация по FASTA

1. **Быстрый режим (поле Target FASTA оставлено пустым):**
   * Мгновенный перенос координат по цепочкам и автоматическая сортировка.
   * Не требует загрузки многогигабайтных референсов и сторонних баз; потребление памяти ограничено благодаря внешней сортировке.
   * Оптимален для таргетных панелей, микрочипов, митохондрий и рутинных исследовательских задач.
   * На инвертированных блоках (`-`) SNV и MNV одинаковой длины автоматически переводятся в обратный комплемент. Варианты с изменением длины (инделы) на таких блоках нельзя корректно записать без целевой последовательности, поэтому они попадают в `.unmapped` и учитываются в логе — для них используйте строгий режим.
   * Исключение — записи митохондрии: их новая последовательность встроена в программу, поэтому и без FASTA их `REF` проверяется так же, как в строгом режиме. Если в новой мтДНК стоит бывший аллель `ALT`, `REF` и `ALT` меняются местами (`LIFTOVER_SWAPPED`); записи, которые так исправить нельзя, попадают в `.rejected.vcf`. Оба числа выводятся в журнал.
2. **Строгий режим (указан файл Target FASTA):**
   * Мгновенное чтение нуклеотидов новой сборки по индексу FASTA (`pyfaidx`).
   * Полная проверка совпадения референсного нуклеотида новой сборки с полем `REF`.
   * Корректная обработка инверсий (обратный комплемент, включая повторное якорение инделов) и смены референса (REF/ALT Swap).
   * Вывод биологически несовместимых вариантов в файл `.rejected.vcf`.

---

### Поддерживаемые форматы данных

| Формат | Расширения | Система координат | Примечание |
| :--- | :--- | :--- | :--- |
| **VCF** | `.vcf`, `.vcf.gz`, `.vcf.bgz` | 1-based | Сохраняет аннотации и стиль префиксов; пересобирает `##contig` для целевой сборки; переносит `INFO/END`; поддерживает проверку по FASTA |
| **gVCF** | `.gvcf`, `.g.vcf`, `.gvcf.gz`, `.g.vcf.gz` | 1-based | Невариантные блоки: переносятся и `POS`, **и** `INFO/END` |
| **BED / BEDGraph** | `.bed`, `.bedgraph` (+ `.gz`) | 0-based старт, 1-based конец | Обновляет границы интервалов; инвертирует столбец strand на инвертированных блоках; пересчитывает `thickStart`/`thickEnd`/`blockSizes`/`blockStarts` у BED12 |
| **GFF / GTF / GFF3** | `.gff`, `.gtf`, `.gff3` (+ `.gz`) | 1-based включительно | Обновляет границы признаков; инвертирует столбец strand на инвертированных блоках; секцию `##FASTA` в конце сохраняет без изменений |
| **Wiggle** | `.wig` (+ `.gz`) | 1-based | Поддерживает `variableStep` и `fixedStep`; на выходе всегда `variableStep`, так как после переноса позиции уже не равноотстоят; несколько дорожек остаются раздельными |
| **MAF** | `.maf` (+ `.gz`) | 1-based | Mutation Annotation Format: обновляет `Start_Position` / `End_Position`; на инвертированных блоках заменяет столбцы аллелей обратным комплементом (`NCBI_Build` не изменяется) |

---

### CLI (Запуск из командной строки)

LiftOverZ полностью поддерживает работу в терминале. Если вы передадите хотя бы один аргумент командной строки, графический интерфейс не загружается.

```bash
# Вызов справки
./LiftOverZ-linux --help

# Базовый перенос VCF
./LiftOverZ-linux -i input.vcf -c hg19ToHg38.over.chain.gz -o output.vcf.gz

# Строгий режим с валидацией по FASTA и выводом в BGZF
./LiftOverZ-linux -i input.vcf.gz -c hg19ToHg38.over.chain.gz -o output.vcf.bgz --fasta hg38.fa

# Пользовательская карта хромосом и язык логов (русский)
./LiftOverZ-linux -i input.bed -c my_chain.chain.gz -o output.bed --map chr_names.txt --lang ru
```

**Аргументы:**
* `-i, --input` : Путь к входному файлу (Обязательно)
* `-c, --chain` : Путь к Chain-файлу ИЛИ имя встроенного пресета (Обязательно)
* `-o, --output` : Путь для сохранения результата (Обязательно)
* `-f, --format` : Формат данных (vcf, gvcf, bed, gff, wig, maf, auto). По умолчанию: `auto`
* `--fasta` : Файл FASTA целевой сборки для строгой биологической валидации (Опционально)
* `--map` : Файл пользовательской карты хромосом (Опционально)
* `--no-auto-chr` : Отключить авто-сопоставление префиксов `chr` и `MT` (и автоматическое распознавание митохондриальной последовательности)
* `--no-unmapped` : Не создавать файл `.unmapped.<расширение>` для пропущенных записей
* `--lang` : Код языка для вывода в консоль (`en`, `ru`, `zh`, `hi`, `es`, `ar`, и т.д.)
* `-V, --version` : Показать версию программы и выйти
* `--licenses` : Вывести лицензии LiftOverZ и входящих в программу компонентов и данных (в том числе условия встроенных chain-файлов UCSC) и выйти

**Примечания:**
* **Windows:** в терминале и скриптах используйте `LiftOverZ-cli-windows.exe`. Обычный `LiftOverZ-windows.exe` — сборка с GUI-подсистемой: она ничего не выводит в консоль, а `cmd` не дожидается её завершения.
* **Серверы Linux без графики:** CLI работает без дисплея, без `tkinter` и без `pyfaidx` (последний нужен только для `--fasta`). При запуске без аргументов на машине без Tk программа выводит подсказку, а не падает.
* Ошибки пишутся в `stderr`; код возврата `0` при успехе и `1` при любой ошибке, поэтому утилиту безопасно использовать в цепочках `&&` и CI-конвейерах.
* Действуют те же проверки, что и в GUI: входной файл должен существовать, папка вывода — тоже, а выходной файл не может совпадать с входным.
* Защита выходных файлов: ни выходной файл, ни его побочные `.unmapped.<расширение>` / `.rejected.<расширение>` не могут перезаписать входной файл, chain-файл, целевую FASTA или файл соответствия хромосом.
* Если консоль не умеет отображать выбранный язык (например, китайский в устаревшей кодовой странице Windows), вместо символов выводится «?».

---

### Как обрабатываются записи

* **Разрывы цепочки:** запись VCF, у которой `REF` пересекает разрыв выравнивания, не переносится (попадает в `.unmapped`), поскольку длины аллелей перестали бы быть корректными. Интервалы BED / GFF / MAF переносятся, если оба конца попадают на одну хромосому и одну цепь (для BED12 дополнительно требуется неизменная длина); интервалы Wiggle дополнительно должны сохранить длину (span), иначе они попадают в `.unmapped`.
* **Инвертированные блоки:** координаты, столбцы цепи и аллели переворачиваются, как описано выше. Аллели-брейкенды VCF (`BND`) на инвертированных блоках отправляются в `.unmapped`.
* **Некорректные и короткие строки:** строки, которые не удалось разобрать, пишутся в `.unmapped`; строки VCF короче 8 столбцов дополняются `.`; пустые строки игнорируются. Поэтому всегда `Всего = Перенесено + Пропущено + Отклонено`.
* **Переводы строк:** на выходе всегда `LF`, в том числе в Windows (CRLF ломает ряд VCF-утилит).
* **Сбои:** при ошибке недописанные выходные файлы удаляются, а не остаются на диске. Основной выходной файл и все побочные (`*.unmapped.<расширение>`, `*.rejected.vcf`) проверяются на совпадение с входным файлом, chain-файлом, FASTA и файлом соответствия хромосом, чтобы исключить случайную перезапись.
* **Кодировка текста:** вход читается как UTF-8, ведущий BOM (его добавляют редакторы Windows) допускается и отбрасывается; выход всегда записывается как UTF-8 без BOM. Это относится и к файлу соответствия хромосом, и к собственным переводам `locales/*.json`.

---

### Быстрый старт (GUI Режим)

1. Перейдите во вкладку **[Releases](../../releases)** репозитория.
2. Скачайте файл под свою операционную систему.
3. Запустите программу (двойным кликом в Windows/macOS, или без аргументов в терминале).
4. Перетащите геномный файл в поле **Входной файл**.
5. Выберите нужное направление в списке **Встроенный пресет Chain** (или укажите свой chain-файл).
   * Нужной пары сборок нет в списке? Нажмите ссылку под полем chain-файла, откройте каталог UCSC `goldenPath`, скачайте нужный `*.over.chain.gz` и перетащите его в поле **Используемый Chain-файл**.
6. *(Опционально)* Укажите файл референса целевого генома (например, `hg38.fa`) в поле **Целевой референс FASTA** для биологической валидации REF.
7. Проверьте путь сохранения в поле **Сохранить результат**.
8. Нажмите **🚀 Запустить LiftOverZ**.
9. При необходимости используйте кнопку **🔄 Сброс** для очистки путей и лога перед обработкой следующего файла.

---

### Запуск скачанных бинарников

* **Linux / macOS:** файлы релизов GitHub не сохраняют бит исполнения — один раз выполните `chmod +x LiftOverZ-linux` (или `LiftOverZ-macos-*`).
* **macOS:** бинарники и `LiftOverZ.app` не подписаны сертификатом разработчика и не нотаризованы. При первом запуске используйте правый клик -> *Открыть* или выполните `xattr -d com.apple.quarantine LiftOverZ-macos-*` (для установленного приложения: `xattr -dr com.apple.quarantine /Applications/LiftOverZ.app`).
* **Windows:** программы и установщик не подписаны, поэтому SmartScreen может показать предупреждение: *Подробнее* -> *Выполнить в любом случае*.
* **Linux:** бинарник и пакет `.deb` собраны на Ubuntu 24.04 и требуют достаточно свежей glibc (2.39 и новее); на старых дистрибутивах запускайте из исходников (`python liftover_gui.py`). Версия 1.0.3 собрана на Ubuntu 26.04 и требует процессора с AVX2 (Intel Haswell 2013 года, AMD 2015 года и новее); на более старом процессоре она сразу останавливается с `Illegal instruction` — возьмите более новую версию или запускайте из исходников.

---

### Настройки и параметры

* **Целевой референс FASTA (Опционально):** Путь к FASTA-файлу целевой сборки (`.fa`, `.fasta`, `.fa.gz`). При первом запуске автоматически создаёт `.fai` индекс, если он отсутствует (папка должна быть доступна для записи). Сжатая FASTA должна быть упакована **bgzip** — обычный gzip `pyfaidx` не поддерживает.
* **Авто-сопоставление префикса 'chr':** Устраняет различия в названиях обычных контигов между NCBI/Ensembl (`1`, `2`) и UCSC (`chr1`, `chr2`), сохраняя в результате стиль входного файла. Для митохондрии правила строже: `chrM` и `chrMT` никогда не считаются псевдонимами друг друга, имена без префикса `MT`/`M` сопоставляются с учётом имён и длин, найденных в chain/FASTA, а `chrM` не сопоставляется автоматически с контигом цепочки `MT` (для этого используйте файл соответствия хромосом). См. раздел «Имена митохондриального контига» выше. Когда опция включена, митохондриальные контиги человека дополнительно распознаются по данным и переносятся по встроенным выравниваниям (см. «Автоматическое распознавание митохондриальной последовательности»); когда выключена — используется только chain-файл.
* **Сохранять неперенесённые записи:** Создаёт файл в формате входного (`*.unmapped.vcf`, `*.unmapped.bed`, …) с записями, которые не удалось перенести, и с заголовком входного файла.
* **Файл соответствия хромосом (Опционально):** Текстовый файл с соответствиями нестандартных имен (разделитель — пробел или табуляция, строки с `#` игнорируются). Перечисленные здесь контиги записываются в результат под именем целевой сборки из chain-файла (например, `NC_000001.10` -> `chr1`).
```text
NC_000001.10   chr1
NC_000002.11   chr2
MT             chrM
```

---

### Запуск тестов

```bash
python -m unittest discover -s tests -v
```
Регрессионные тесты покрывают защиту выходных путей, обработку митохондриальных контигов (включая распознавание митохондриальной последовательности и совпадение с таблицей конверсии MITOMAP), встроенные данные (неизменённые chain-файлы UCSC с их README и EULA), тексты лицензий и пересборку заголовка VCF. `tests/test_pyliftover_api.py` дополнительно проверяет допущения о настоящем API `pyliftover` и пропускается, если `pyliftover` не установлен. Та же команда выполняется в CI перед каждой сборкой.

---

### Добавление новых языков

1. Создайте папку `locales/` рядом с бинарником.
2. Скопируйте любой JSON файл (например, `ru.json` или `en.json`) с новым кодом языка (например, `locales/fr.json`).
3. Переведите строки в любом текстовом редакторе.
4. Перезапустите LiftOverZ — новый язык появится в выпадающем меню вверху.

---

### Сборка из исходного кода

```bash
# Клонирование репозитория
git clone https://github.com/zajakin/LiftOverZ.git
cd LiftOverZ

# Установка зависимостей
pip install -r requirements.txt

# Скачивание официальных chain-файлов UCSC с их README и EULA и последовательностей мтДНК (в папку ./chains)
python patch_chains.py

# Запуск тестов
python -m unittest discover -s tests -v

# Запуск скрипта
python liftover_gui.py

# Сборка автономного бинарника
pyinstaller --onefile --noconsole \
  --exclude-module readline --exclude-module setuptools --exclude-module pkg_resources \
  --exclude-module _distutils_hack --exclude-module wheel \
  --add-data "assets/liftoverz.png:assets" \
  --add-data "locales:locales" \
  --add-data "chains:chains" \
  --add-data "LICENSE:." \
  --add-data "licenses:licenses" \
  --collect-all tkinterdnd2 \
  --collect-all pyliftover \
  --collect-all pyfaidx \
  --name LiftOverZ liftover_gui.py
```
*(В Windows в `--add-data` вместо `:` пишется `;`, например `"chains;chains"` и `"LICENSE;."`)*
*(`--exclude-module readline` не пускает в программу GNU Readline (GPL), которую иначе подтянула бы стандартная библиотека Python; setuptools и wheel — инструменты сборки, программе они не нужны. `LICENSE`, `licenses/` и `chains/` (README и EULA UCSC рядом с chain-файлами) обязательно включаются: программа показывает их в окне **О программе** и по `--licenses`.)*
*(В Linux в программу входят и системные библиотеки (X11, fontconfig, FreeType, Tcl/Tk, OpenSSL...). Чтобы включить их лицензии, как в релизных сборках, сначала сделайте пробную сборку с `--onedir --distpath dist-scan --workpath build-scan` и теми же параметрами, выполните `bash packaging/collect_linux_notices.sh dist-scan/LiftOverZ licenses/linux` и затем соберите программу, как выше.)*
*(Добавьте `--icon assets/liftoverz.ico` в Windows или `--icon assets/liftoverz.icns` в macOS. Файлы значка делаются из `assets/liftoverz.svg` командой `python packaging/make_icons.py` (нужно `pip install cairosvg pillow`); после правки SVG её нужно запустить снова.)*
*(Чтобы получить exe для Windows, который выводит текст в терминал и годится для скриптов, соберите его с `--console` вместо `--noconsole` и `--name LiftOverZ-cli`; именно так release-workflow собирает `LiftOverZ-cli-windows.exe`.)*

### Выпуск релиза и пакеты

* Workflow `.github/workflows/build.yml` при каждом push и pull request запускает тесты и собирает все файлы. Установочные версии делают скрипты из `packaging/`: `build_deb.sh` (пакет Debian), `build_dmg.sh` (образ диска macOS с `LiftOverZ.app`) и `installer.nsi` (установщик NSIS из двух программ для Windows). Каждый установочный пакет в CI устанавливается, запускается с `--version` и удаляется.
* Push тега `vX.Y.Z` (он должен совпадать с `__version__` в `liftover_gui.py`) создаёт **черновик** релиза со всеми файлами и `SHA256SUMS.txt`. В именах файлов нет версии, поэтому ссылки `releases/latest/download/...` выше всегда ведут на последний релиз.
* Публикация черновика запускает `.github/workflows/chocolatey.yml`: он подставляет ссылки и SHA-256 файлов релиза, собирает пакеты Chocolatey `liftoverz` (установщик) и `liftoverz.portable` (однофайловые программы), проверяет их установку и удаление и публикует их в Chocolatey, если в репозитории есть секрет `CHOCO_API_KEY`. Его можно запустить и вручную для существующего тега (*Run workflow*; с выключенным *push* пакеты только собираются и проверяются).
* Версии в Chocolatey неизменяемы: после публикации версии там нельзя удалять и пересоздавать её тег или заменять файлы релиза (их контрольные суммы записаны в пакет) — выпускайте новую версию.
* Лицензии в сборках: CI проверяет, что для версии Python сборки есть `licenses/Python-<версия>-LICENSE.txt`. После смены `python-version` в workflow выполните `python packaging/gen_python_license.py <версия> licenses/Python-<версия>-LICENSE.txt`, удалите файл прежней версии и поправьте `licenses/THIRD-PARTY-NOTICES.txt`. В каждом установочном пакете проверяются и тексты лицензий (`--licenses` и установленные файлы).

---

### 📜 Лицензии и благодарности

* **LiftOverZ** распространяется под лицензией MIT — см. [LICENSE](LICENSE).
* **Chain-файлы UCSC** — встроенные `chains/*.over.chain.gz` — это UCSC Chain Files из [UCSC Genome Browser](https://hgdownload.soe.ucsc.edu/goldenPath/), © 2000 The Regents of the University of California, распространяемые без изменений. Лицензия MIT на них **не** распространяется: UCSC разрешает бесплатно использовать их только **в некоммерческих целях независимым исследователям и некоммерческим организациям**; для любого другого использования (например, по указанию или в интересах коммерческой организации) нужна коммерческая лицензия UCSC (genome-browser-store-group@ucsc.edu). Условия — в [`chains/README.txt`](chains/README.txt), в README каталогов загрузки UCSC (`chains/README.UCSC.<сборка>.txt`) и в [лицензионном соглашении UCSC](chains/UCSC-EULA.pdf), которые распространяются вместе с chain-файлами. LiftOverZ работает и с любым другим chain-файлом (*пользовательский chain-файл*, `-c <файл>`).
* **Митохондриальные последовательности** — `chains/chrM_references.fa.gz` содержит NC_012920.1, NC_001807.4 и CP068254.1 из [NCBI](https://www.ncbi.nlm.nih.gov/nuccore/), который не ограничивает их использование. Соответствие Yoruba ⇄ rCRS следует таблице «Yoruban to rCRS Conversion» базы [MITOMAP](https://www.mitomap.org).
* **Компоненты программ** — Python (лицензия PSF), Tcl/Tk (лицензия Tcl/Tk), pyliftover (MIT), pyfaidx (BSD-3-Clause), packaging (BSD-2-Clause), tkinterdnd2 (MIT) с TkDND (лицензия в стиле Tcl), загрузчик PyInstaller (GPL-2.0-or-later с исключением для загрузчика; runtime-хуки — Apache-2.0), OpenSSL (Apache-2.0), libffi, expat, zlib, bzip2, liblzma и libmpdec; в Windows — среда выполнения Microsoft Visual C++, в Linux — библиотеки X11, fontconfig, FreeType, libpng и другие из системы сборки. GNU Readline в программы не входит.
* Подробности и полные тексты лицензий: [`licenses/`](licenses/) (`THIRD-PARTY-NOTICES.txt`, `Python-3.11-LICENSE.txt`, `Tcl-Tk-LICENSE.txt`, `Apache-2.0.txt`; в программах для Linux есть и `licenses/linux/`, его делает сборка) и [NOTICE.md](NOTICE.md). В программе — кнопка **ℹ О программе** или `--licenses` в командной строке. Установочные пакеты ставят их и на диск: `licenses\` в папке программы (Windows), `/usr/share/doc/liftoverz/` (Linux), `LICENSE.txt` и `THIRD-PARTY-NOTICES.txt` в образе диска (macOS).
