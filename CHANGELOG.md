# Changelog

All notable changes to LiftOverZ, newest first. Every version is the tag `vX.Y.Z` of this repository; the downloads are on the [Releases](https://github.com/zajakin/LiftOverZ/releases) page, and the program is described in the [README](README.md).

## [1.0.4] — 2026-12-09

### Changed
- Windows programs: the PyInstaller bootloader is compiled during the build instead of using the prebuilt one, and both programs carry version information (product, version, author, copyright), to reduce false positives of antivirus programs; a few VirusTotal engines reported the 1.0.3 installer as malicious.
- Chocolatey packages: `projectSourceUrl` points to the source code of the release tag.

### Fixed
- The Linux programs are built on Ubuntu 24.04 again. Version 1.0.3 was built on Ubuntu 26.04, whose libraries need a processor with AVX2 (x86-64-v3), and stopped at start with `Illegal instruction` on older processors; CI now also runs the Linux build on an emulated older processor.

## [1.0.3] — 2026-12-03

### Added
- **Recognition of the mitochondrial reference of the input.** The three human mtDNA sequences are built in (`chains/chrM_references.fa.gz`): rCRS (NC_012920.1 — hg38 `chrM`, hg19 `chrMT`, GRCh37/GRCh38 `MT`), Yoruba (NC_001807.4 — UCSC hg18/hg19 `chrM`) and CHM13 (CP068254.1 — hs1 `chrM`). For every mitochondrial contig of the input LiftOverZ decides which of them the coordinates refer to: by the `REF` alleles (VCF, gVCF, MAF), otherwise by a RefSeq accession in the chromosome mapping file, the contig length in the header or the contig name. The destination is the mtDNA found in the target FASTA (recognised by its sequence) or, without a FASTA, given by the naming rule of the target assembly. Coordinates are then translated with built-in alignments instead of the chain file, and the decision is written to the log; a warning appears when no known reference fits the `REF` alleles. This works for chain files named after human assemblies (`hg18`, `hg19`/`GRCh37`, `hg38`/`GRCh38`, `hs1`/`chm13v2`) with *Auto-match 'chr' prefix* on.
- **`REF` check of mitochondrial records without a target FASTA**, against the built-in sequence of the new mtDNA: `REF` and `ALT` are swapped where the new reference has the former `ALT` allele (`LIFTOVER_SWAPPED`); records that cannot be fixed go to `.rejected.vcf`.
- **gVCF reference blocks on the mitochondrion are split** where the new sequence differs from the former one: substitutions, insertions and deletions between the sequences become variant records (`REF` the new sequence, `ALT` the former one, `GT` 0/0 → 1/1), the parts in between stay blocks with a corrected `END`, all tagged `LIFTOVER_BLOCK_SPLIT`. All-sites records with `ALT` `.` are handled the same way.
- **REF/ALT swap for multi-allelic records** (with and without FASTA): the `ALT` that matches the new reference becomes `REF`, allele numbers in `GT` are renumbered, `PL`/`GL` are reordered by genotype, `AD`/`ADF`/`ADR` and `AF`/`AC`/`MLEAF`/`MLEAC` are recalculated.
- **Installation versions**: Windows installer `LiftOverZ-windows-installation.exe` (both programs in *Program Files*, Start menu and desktop shortcuts, uninstaller), Debian/Ubuntu package `LiftOverZ-linux-installation.deb` (`liftoverz` command and menu entry) and macOS disk images `LiftOverZ-macos-arm64-installation.dmg` / `LiftOverZ-macos-intel-installation.dmg` with `LiftOverZ.app`. Every installation package is installed, started and removed in CI.
- **Chocolatey packages** `liftoverz` (installer) and `liftoverz.portable` (single-file programs), both with the commands `LiftOverZ` (window) and `LiftOverZ-cli` (console); they are published when a release is published.
- **Program icon** for the executables, the installer, the shortcuts, `LiftOverZ.app`, the Linux menu and the program window.
- **`SHA256SUMS.txt`** in every release, and this changelog.
- **About window and license texts.** The *ℹ About* button shows the version, the license, the terms of the built-in UCSC chain files (with a link to the UCSC license agreement) and the full texts of all licenses contained in the program; `--licenses` prints them on the command line. The texts are in the new `licenses/` folder (`THIRD-PARTY-NOTICES.txt`, the Python, Tcl/Tk and Apache 2.0 licenses; in the Linux programs also the Debian copyright files of the bundled system libraries, collected by the build) and in [NOTICE.md](NOTICE.md); they are built into every program and installed by the installation packages (`licenses\` on Windows with a license page in the installer, `/usr/share/doc/liftoverz/` on Linux, the disk image on macOS).

### Changed
- **The built-in chain files are the official UCSC files, unmodified**, distributed with the README files of the UCSC download directories and the UCSC End User License Agreement, as UCSC requires (the EULA does not allow modified chain files). The mitochondrial corrections are made by LiftOverZ while converting instead: **hg19 ⇄ hg38 mitochondrial coordinates follow the MITOMAP "Yoruban to rCRS Conversion" table** (method 2). The UCSC chain records every Yoruba/rCRS substitution as a pair of 1-bp gaps and leaves 14 rCRS positions unmapped, among them the haplogroup markers 150, 195, 263, 310, 11719, 15301, 15326, 16183 and 16223; with LiftOverZ only the rCRS placeholder 3107 and the three Yoruba insertions (310, 317, 16195) have no counterpart. `patch_chains.py` only downloads and checks the built-in data now. Note that the UCSC chain files are free only for non-commercial use by independent researchers and nonprofit organizations.
- GNU Readline (GPL) and the build tools setuptools and wheel are no longer included in the programs.
- **Side files keep the input format and the compression of the result**, and contain the header of the input file: `result.unmapped.vcf.gz` and `result.rejected.vcf.gz` instead of `result.vcf.gz.unmapped` and `result.vcf.gz.rejected.vcf`, likewise `.unmapped.bed`, `.unmapped.gff`, `.unmapped.maf`; the Wiggle side file is valid WIG (`variableStep` blocks).
- Without a FASTA the summary shows the swapped and rejected counts when mitochondrial records were swapped or rejected, so that *Total = Mapped + Unmapped + Rejected* still holds.
- Ensembl-style hg38 `MT` converted to hg19 stays rCRS (`MT`) instead of receiving the coordinates of the legacy hg19 `chrM`.
- Unphased genotypes are written in ascending order after a swap (`0/1`, not `1/0`).
- The README describes the downloads, the installation versions and the release process; the documentation of the mitochondrial sequences is corrected (there is no artificial `NN` in hg19 `chrM`, and hs1 has the CHM13 mitochondrion, not rCRS).

### Fixed
- The hg19 ⇄ hg38 `chrM` patch of 1.0.2 placed positions from 311 to about 16190 one or two bases off (for example hg38 `chrM:750` corresponds to hg19 `chrM:752`); the patch is gone (see *Changed*).
- The licenses of the third-party components and the UCSC terms were not distributed with the programs.
- The *Save as* dialog keeps a compound extension such as `.vcf.gz` instead of offering `.gz`, and the suggested output name of a gVCF keeps `.g.vcf` (`sample_lifted.g.vcf.gz`, not `sample.g_lifted.vcf.gz`).
- Comment and `browser` lines inside a Wiggle track keep their position in the output.
- `LiftOverZ.app` started from the Finder no longer falls into command-line mode because of the `-psn_…` argument.

## [1.0.2] — 2026-10-22

### Added
- Console Windows build `LiftOverZ-cli-windows.exe` for terminals and scripts (the regular build has no console).
- Name-aware mitochondrial handling: hg19 `chrM` (legacy, 16,571 bp) and `chrMT` (rCRS) are kept apart; hg19 `chrMT` gets an identity mapping to hg38 `chrM`; Ensembl/NCBI-style `MT`/`M` keep their style in the output.
- A link to the UCSC chain catalog in the program window.
- `-V`/`--version`; the command-line mode works without Tkinter.
- Arabic, Hindi and Chinese translations (10 languages).
- Regression tests and a check of the assumptions about the `pyliftover` API; CI runs them before every build and checks that the release tag matches the program version.

### Changed
- `patch_chains.py` validates the chain files and patches by both source-contig name and length.

### Fixed
- Chains involving hs1 use the official UCSC mitochondrial alignment again instead of a synthetic 1:1 map: the hs1 mitochondrion is the CHM13 sequence, whose circle starts at a different position than rCRS.
- Input files, chromosome mapping files and translations with a UTF-8 BOM are read correctly.
- The output file and its side files can no longer overwrite the input, the chain file, the target FASTA or the chromosome mapping file.
- Console output no longer fails on characters that the terminal encoding cannot show.

## [1.0.1] — 2026-10-19

### Added
- `.gz`/`.bgz` output is written as real BGZF, so it can be indexed with `tabix`.
- Missing chain files are downloaded by `patch_chains.py`.

### Changed
- Large files are sorted with an external merge sort (temporary files), so memory use stays bounded.
- Wiggle `fixedStep` input is converted and written as `variableStep` (positions are no longer evenly spaced after a liftover); several tracks stay separate.

### Fixed
- The window is updated only from the main thread (the worker thread passes messages through a queue).
- gVCF `END` is lifted together with `POS`.
- Inverted (`-`) alignment blocks: IUPAC-aware reverse complement, multi-base alleles anchored at the correct end, indels re-anchored with the target FASTA in strict mode; without a FASTA, inverted indels go to `.unmapped` and are counted in the log.
- Haploid `GT`, `PL`/`GL`, `AD`/`ADF`/`ADR`, `FORMAT/AF` and INFO `AF`/`AC`/`MLEAF`/`MLEAC` are recalculated when alleles are swapped.
- `##contig` lines are rebuilt for the target assembly and the outdated `##reference` is removed.
- Strand-dependent columns: BED strand and BED12 blocks, GFF strand, MAF alleles.
- Format detection for compressed files (`.bed.gz`, `.g.vcf.gz`, …); compression is detected by the file signature.
- Drag & Drop of paths with spaces.
- Files are always closed, partially written output is removed after an error, the input and the output cannot be the same file, short VCF lines are padded and malformed lines go to `.unmapped`, so that *Total = Mapped + Unmapped + Rejected*.

## [1.0.0] — 2026-10-13

First release: a graphical and command-line tool to lift VCF, gVCF, BED, GFF/GTF, Wiggle and MAF files over between genome assemblies with UCSC chain files; built-in human and mouse chains with mitochondrial fixes, optional REF/ALT validation against a target FASTA (`pyfaidx`), automatic sorting of the output, and the interface in 7 languages. Single-file programs for Windows, Linux and macOS (Apple Silicon and Intel).
