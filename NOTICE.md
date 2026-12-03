# Notices

The source code of LiftOverZ is distributed under the MIT License — see [LICENSE](LICENSE).

Exceptions:

- The chain files in [`chains/`](chains/) (`*.over.chain.gz`) are UCSC Chain Files of the UCSC Genome Browser,
  © 2000 The Regents of the University of California - All Rights Reserved, distributed unmodified. They are
  **not** covered by the MIT License: UCSC makes them available free for non-commercial use by Independent
  Researchers and Nonprofit Organizations, and any other use requires a commercial license from UCSC. The terms
  are in [`chains/README.txt`](chains/README.txt), in the README files of the UCSC download directories
  (`chains/README.UCSC.<assembly>.txt`) and in the UCSC End User License Agreement
  ([`chains/UCSC-EULA.pdf`](chains/UCSC-EULA.pdf)), which must stay in the same folder as the chain files.
- [`chains/chrM_references.fa.gz`](chains/chrM_references.fa.gz) contains human mitochondrial sequences from NCBI
  (NC_012920.1, NC_001807.4, CP068254.1), which places no restrictions on their use.
- The ready-made programs and installation packages also contain Python, Tcl/Tk, pyliftover, pyfaidx, packaging,
  tkinterdnd2 with TkDND, the PyInstaller bootloader and further libraries (on Windows the Microsoft Visual C++
  runtime, on Linux libraries of the build system), each under its own license. They are listed in
  [`licenses/THIRD-PARTY-NOTICES.txt`](licenses/THIRD-PARTY-NOTICES.txt); the [`licenses/`](licenses/) folder
  with the full texts is built into the programs (the **About** button, `--licenses`) and installed by the
  installation packages.
