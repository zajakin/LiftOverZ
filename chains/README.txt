LiftOverZ - built-in data files
===============================

UCSC chain files (*.over.chain.gz)
----------------------------------

The *.over.chain.gz files in this directory are UCSC Chain Files, copied unmodified
from the UCSC Genome Browser download server:

  hg19ToHg38, hg19ToHs1          https://hgdownload.soe.ucsc.edu/goldenPath/hg19/liftOver/
  hg38ToHg19, hg38ToHs1          https://hgdownload.soe.ucsc.edu/goldenPath/hg38/liftOver/
  hs1ToHg19, hs1ToHg38           https://hgdownload.soe.ucsc.edu/goldenPath/hs1/liftOver/
  mm9ToMm10                      https://hgdownload.soe.ucsc.edu/goldenPath/mm9/liftOver/
  mm10ToMm39                     https://hgdownload.soe.ucsc.edu/goldenPath/mm10/liftOver/
  mm39ToMm10                     https://hgdownload.soe.ucsc.edu/goldenPath/mm39/liftOver/

Copyright (c) 2000 The Regents of the University of California - All Rights Reserved.

They are NOT covered by the MIT License of LiftOverZ. UCSC distributes them under
the following terms (quoted from the README.txt files of those directories, which are
included here as README.UCSC.<assembly>.txt; the hs1 directory has no README of its own):

  The data files ("UCSC Chain Files") in this directory are property of The
  Regents of the University of California, and made available free for
  non-commercial use by Independent Researchers and Nonprofit Organizations. Any
  other use of UCSC Chain Files requires a commercial license, for which users
  should contact genome-browser-store-group@ucsc.edu. As used herein, "Independent
  Researcher" means an individual who is autonomous with respect to the
  research activities for which he or she uses the UCSC Chain Files (note: such
  use does not extend to any use of the UCSC Chain Files at the direction and/or
  for the benefit of a for-profit organization); and "Nonprofit
  Organization" means a university or other institution of higher education,
  or a not-for-profit organization officially recognized or qualified under the
  laws of the country in which it is organized or located, or any nonprofit
  scientific or educational organization qualified under a federal, state or local
  jurisdiction's nonprofit organization statute. Downloading or using UCSC Chain
  Files indicates your acceptance of the End User License Agreement (EULA) posted
  at "https://genome.ucsc.edu/license/EULA.pdf"; redistribution of UCSC Chain
  Files by you must include this README file with these license restrictions, in
  the same archive or directory with the chain files.

A copy of that End User License Agreement is included as UCSC-EULA.pdf.

In short: the built-in chain files may be used free of charge only for non-commercial
research by independent researchers and nonprofit organizations (including government
agencies). Commercial use (for example by or for a for-profit organization) needs a
license from UCSC; alternatively use your own chain file with LiftOverZ.

LiftOverZ does not change these files. The corrections for the mitochondrial genome
(chrM / MT) are done by LiftOverZ itself at run time, with the sequences below.


Mitochondrial reference sequences (chrM_references.fa.gz)
---------------------------------------------------------

chrM_references.fa.gz contains three human mitochondrial genome sequences from the
NCBI Nucleotide database: NC_012920.1 (revised Cambridge Reference Sequence, rCRS),
NC_001807.4 (Yoruba) and CP068254.1 (CHM13). NCBI places no restrictions on the use
or distribution of these data (https://www.ncbi.nlm.nih.gov/home/about/policies/).
They are not UCSC Chain Files.
