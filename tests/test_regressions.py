"""Focused regression tests for the reviewed LiftOverZ fixes.

Run from the repository root with:
    python -m unittest discover -s tests -v

A tiny pyliftover stub is used so these safety/format tests can also run in
minimal environments without the external conversion library installed.
"""
from __future__ import annotations

import gzip
import importlib.util
import sys
import tempfile
import types
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Import the application's pure-Python validation and format logic without
# requiring a real chain reader. Individual tests supply fake coordinate maps.
try:
    import pyliftover  # noqa: F401  (настоящая библиотека, если установлена)
except ImportError:
    stub = types.ModuleType("pyliftover")
    class UnusedLiftOver:
        def __init__(self, *args, **kwargs):
            raise RuntimeError("The pyliftover stub is not a real chain reader")
    stub.LiftOver = UnusedLiftOver
    sys.modules["pyliftover"] = stub

spec = importlib.util.spec_from_file_location("liftover_gui_tested", ROOT / "liftover_gui.py")
app = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = app
assert spec.loader is not None
spec.loader.exec_module(app)

patch_spec = importlib.util.spec_from_file_location("patch_chains_tested", ROOT / "patch_chains.py")
patcher = importlib.util.module_from_spec(patch_spec)
sys.modules[patch_spec.name] = patcher
assert patch_spec.loader is not None
patch_spec.loader.exec_module(patcher)


class FakeLiftOver:
    def __init__(self, mapper):
        self.mapper = mapper

    def convert_coordinate(self, chrom, pos):
        return self.mapper(chrom, pos)


class RegressionTests(unittest.TestCase):
    def test_unmapped_sidecar_cannot_overwrite_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "result.vcf"
            for kind in ("unmapped", "rejected"):
                input_path = Path(tmp) / f"result.{kind}.vcf"
                input_path.write_text("important input\n", encoding="utf-8")
                err = app.check_paths(str(input_path), str(output), cmd_type="vcf", save_unmapped=True)
                self.assertEqual(err, "err_output_conflict", kind)
                self.assertEqual(input_path.read_text(encoding="utf-8"), "important input\n")

    def test_output_cannot_overwrite_chain_or_map(self):
        with tempfile.TemporaryDirectory() as tmp:
            input_path = Path(tmp) / "input.bed"
            chain_path = Path(tmp) / "chain.gz"
            input_path.write_text("chr1\t0\t1\n", encoding="utf-8")
            chain_path.write_bytes(b"chain placeholder")
            self.assertEqual(
                app.check_paths(str(input_path), str(chain_path), protected_paths=[str(chain_path)]),
                "err_output_conflict",
            )

    def test_wig_interval_with_changed_span_is_unmapped(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "input.wig"
            output = Path(tmp) / "output.wig"
            source.write_text("variableStep chrom=chrM span=5\n1 2.5\n", encoding="utf-8")

            def mapper(chrom, pos):
                # Source bases 0..4 map to target bases 10..13: length changes 5 -> 4.
                return [("chr1", 10 + pos if pos < 3 else 13, "+")]

            logs = []
            engine = app.LiftOverEngine(
                FakeLiftOver(mapper), None, {}, True, True, logs.append, lambda key, **kw: key,
            )
            stats = engine.run("wig", str(source), str(output))
            self.assertEqual(stats["mapped"], 0)
            self.assertEqual(stats["unmapped"], 1)
            # .unmapped.wig — настоящий WIG: объявление variableStep и точка в исходных координатах
            unmapped = (Path(tmp) / "output.unmapped.wig").read_text(encoding="utf-8").splitlines()
            self.assertEqual(unmapped, ["variableStep chrom=chrM span=5", "1\t2.5"])
            self.assertNotIn("2.5", output.read_text(encoding="utf-8"))

    def test_stale_assembly_metadata_is_removed_from_vcf(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "input.vcf"
            output = Path(tmp) / "output.vcf"
            source.write_text(
                "##fileformat=VCFv4.2\n"
                "##assembly=hg19\n"
                "##reference=old_reference.fa\n"
                "##contig=<ID=chr1,length=100>\n"
                "#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\n"
                "chr1\t1\t.\tA\tC\t.\tPASS\t.\n",
                encoding="utf-8",
            )
            def mapper(chrom, pos):
                return [(chrom, pos, "+")]
            engine = app.LiftOverEngine(
                FakeLiftOver(mapper), None, {}, True, False, lambda msg: None,
                lambda key, **kw: key,
            )
            engine.run("vcf", str(source), str(output))
            text = output.read_text(encoding="utf-8")
            self.assertNotIn("##assembly=hg19", text)
            self.assertNotIn("##reference=old_reference.fa", text)
            self.assertNotIn("##contig=<ID=chr1,length=100>", text)
            self.assertIn("##contig=<ID=chr1>", text)

    def test_chrmt_source_does_not_fall_back_to_legacy_chrm(self):
        class Chain:
            source_name = "chrM"
            source_size = 16571
        class ChainFile:
            chains = [Chain()]
        class NamedLiftOver(FakeLiftOver):
            chain_file = ChainFile()

        lo = NamedLiftOver(lambda chrom, pos: [("chrM", pos, "+")] if chrom == "chrM" else None)
        engine = app.LiftOverEngine(lo, None, {}, True, False, lambda msg: None,
                                    lambda key, **kw: key)
        # chrMT represents the current 16,569-bp contig; don't route it to
        # the explicitly known legacy 16,571-bp chrM just because auto_chr is on.
        self.assertIsNone(engine._lift_coord("chrMT", 100))
        self.assertEqual(engine._lift_coord("chrM", 100), ("chrM", 100, "+"))

    def test_mitochondrial_output_keeps_actual_target_contig_name(self):
        fmt = app.LiftOverEngine._format_output_chrom
        # UCSC-style input (chr prefix): the actual target contig name is used
        self.assertEqual(fmt("chrM", "chrMT"), "chrMT")
        self.assertEqual(fmt("chrM", "chrM"), "chrM")

    def test_mitochondrial_output_keeps_ensembl_style_of_the_input(self):
        # Ensembl/NCBI-style input must not get a lone "chrM" next to contigs 1, 2, 3 ...
        fmt = app.LiftOverEngine._format_output_chrom
        self.assertEqual(fmt("MT", "chrM"), "MT")
        self.assertEqual(fmt("M", "chrM"), "M")
        self.assertEqual(fmt("1", "chr1"), "1")

    def test_ensembl_named_fasta_is_usable_for_ucsc_chrm_target(self):
        fasta = {"MT": "A" * 16569}
        self.assertEqual(app.get_fasta_seq(fasta, "chrM", 0, 1), "A")
        self.assertEqual(app.lookup_length({"MT": 16569}, "chrM"), 16569)
        # ... but chrM and chrMT (both chr-prefixed) are still never mixed up
        self.assertIsNone(app.get_fasta_seq({"chrMT": "C" * 16569}, "chrM", 0, 1))
        self.assertIsNone(app.get_fasta_seq({"chrM": "A" * 16571}, "chrMT", 0, 1))

    def test_strict_mode_ensembl_fasta_does_not_reject_mito_records(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "in.vcf"
            output = Path(tmp) / "out.vcf"
            source.write_text(
                "##fileformat=VCFv4.2\n#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\n"
                "MT\t10\t.\tA\tC\t.\tPASS\t.\n", encoding="utf-8")
            fasta = {"MT": "A" * 16569}
            lo = FakeLiftOver(lambda chrom, pos: [("chrM", pos, "+")] if chrom in ("MT", "chrMT", "chrM") else None)
            engine = app.LiftOverEngine(lo, fasta, {}, True, False, lambda m: None, lambda key, **kw: key)
            stats = engine.run("vcf", str(source), str(output))
            self.assertEqual((stats["mapped"], stats["rejected"]), (1, 0))
            data = [l for l in output.read_text(encoding="utf-8").splitlines() if not l.startswith("#")]
            self.assertTrue(data[0].startswith("MT\t10\t"), data)


    def test_unprefixed_mt_alias_prefers_chrmt_when_both_source_contigs_exist(self):
        class LegacyChain:
            source_name = "chrM"
            source_size = 16571
        class CurrentChain:
            source_name = "chrMT"
            source_size = 16569
        class ChainFile:
            chains = [LegacyChain(), CurrentChain()]
        class NamedLiftOver(FakeLiftOver):
            chain_file = ChainFile()

        calls = []
        def mapper(chrom, pos):
            calls.append(chrom)
            if chrom == "chrMT":
                return [("chrM", pos, "+")]
            if chrom == "chrM":
                return [("chrM_legacy", pos, "+")]
            return None

        engine = app.LiftOverEngine(
            NamedLiftOver(mapper), None, {}, True, False, lambda msg: None,
            lambda key, **kw: key,
        )
        self.assertEqual(engine._lift_coord("MT", 12), ("chrM", 12, "+"))
        self.assertIn("chrMT", calls)
        self.assertNotIn("chrM", calls)

    def test_fasta_lookup_does_not_use_legacy_chrm_for_chrmt(self):
        fasta = {"chrM": "A" * 16571}
        self.assertIsNone(app.get_fasta_seq(fasta, "chrMT", 0, 1))
        self.assertEqual(app.get_fasta_seq(fasta, "chrM", 0, 1), "A")
        self.assertIsNone(app.get_fasta_seq({"chrMT": "C" * 16569}, "chrM", 0, 1))
        self.assertIsNone(app.lookup_length({"chrM": 16571}, "chrMT"))
        self.assertIsNone(app.lookup_length({"chrMT": 16569}, "chrM"))
        self.assertEqual(app.lookup_length({"chrM": 16571, "chrMT": 16569}, "chrMT"), 16569)



class BundledUcscDataTests(unittest.TestCase):
    """Chain-файлы UCSC распространяются без изменений, вместе с README каталогов UCSC и копией EULA."""

    CHAINS = ROOT / "chains"

    def test_chain_files_are_not_patched(self):
        self.assertFalse(hasattr(patcher, "PATCHES"))
        self.assertFalse(hasattr(patcher, "patch_chain_file"))

    def test_readmes_eula_and_notice_are_next_to_the_chain_files(self):
        for name in list(patcher.README_URLS) + [patcher.EULA_FILE, "README.txt"]:
            self.assertTrue((self.CHAINS / name).is_file(), name)
        for name in patcher.README_URLS:
            self.assertIn("UCSC Chain Files", (self.CHAINS / name).read_text(encoding="utf-8"))
        readme = (self.CHAINS / "README.txt").read_text(encoding="utf-8")
        self.assertIn("Copyright (c) 2000 The Regents of the University of California - All Rights Reserved", readme)
        for name in patcher.CHAIN_URLS:     # каждый встроенный файл назван в README.txt
            self.assertIn(name.replace(".over.chain.gz", ""), readme)
        self.assertEqual(sorted(p.name for p in self.CHAINS.glob("*.over.chain.gz")), sorted(patcher.CHAIN_URLS))


class BomAndVersionTests(unittest.TestCase):
    """Файлы из Блокнота/Excel Windows часто начинаются с UTF-8 BOM."""

    def _engine(self, cmap=None):
        lo = FakeLiftOver(lambda chrom, pos: [(chrom, pos, "+")] if chrom.startswith("chr") else None)
        return app.LiftOverEngine(lo, None, cmap or {}, True, False, lambda m: None, lambda k, **kw: k)

    def test_vcf_with_utf8_bom_keeps_fileformat_header(self):
        with tempfile.TemporaryDirectory() as tmp:
            src, out = Path(tmp) / "in.vcf", Path(tmp) / "out.vcf"
            src.write_bytes("##fileformat=VCFv4.2\n#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\n"
                            "chr1\t5\t.\tA\tC\t.\t.\t.\n".encode("utf-8-sig"))
            stats = self._engine().run("vcf", str(src), str(out))
            text = out.read_text(encoding="utf-8")
            self.assertEqual((stats["mapped"], stats["unmapped"]), (1, 0))
            self.assertTrue(text.startswith("##fileformat=VCFv4.2"), text[:40])
            self.assertNotIn("\ufeff", text)

    def test_bed_with_utf8_bom_has_clean_chromosome_name(self):
        with tempfile.TemporaryDirectory() as tmp:
            src, out = Path(tmp) / "in.bed", Path(tmp) / "out.bed"
            src.write_bytes("chr1\t1\t10\tname\n".encode("utf-8-sig"))
            self._engine().run("bed", str(src), str(out))
            self.assertTrue(out.read_text(encoding="utf-8").startswith("chr1\t"))

    def test_chromosome_map_and_locale_with_bom_are_readable(self):
        with tempfile.TemporaryDirectory() as tmp:
            m = Path(tmp) / "map.txt"
            m.write_bytes("NC_000001.10\tchr1\n".encode("utf-8-sig"))
            self.assertEqual(app.load_chrom_map(str(m)), {"NC_000001.10": "chr1"})

    def test_version_is_defined(self):
        self.assertRegex(app.__version__, r"^\d+\.\d+\.\d+$")


class HumanChrMAlignmentTests(unittest.TestCase):
    """Встроенное соответствие Yoruba <-> rCRS сверяется с таблицей MITOMAP «Yoruban to rCRS Conversion»."""

    # 1-based позиции rCRS (hg38 chrM) -> Yoruba (hg19 chrM) по таблице MITOMAP, метод 2
    KNOWN = {1: 1, 73: 73, 309: 309, 310: 311, 315: 316, 316: 318, 750: 752, 1438: 1440,
             2706: 2708, 3106: 3108, 3108: 3109, 4769: 4770, 8860: 8861, 15326: 15327,
             16183: 16184, 16189: 16190, 16193: 16194, 16194: 16196, 16519: 16521, 16569: 16571}
    # примеры, приведённые на странице MITOMAP (Yoruba -> rCRS)
    MITOMAP_EXAMPLES = {100: 100, 3100: 3098, 3111: 3110, 16225: 16223}

    def test_rcrs_to_yoruba_offsets_follow_mitomap(self):
        m = app._mito_position_map("rCRS", "Yoruba")
        for p38, p19 in self.KNOWN.items():
            self.assertEqual(m[p38 - 1] + 1, p19, f"rCRS {p38}")
        self.assertEqual(m[3107 - 1], -1)    # 3107N в rCRS — заглушка, в Yoruba её нет

    def test_yoruba_to_rcrs_is_the_exact_inverse(self):
        fwd = app._mito_position_map("rCRS", "Yoruba")
        rev = app._mito_position_map("Yoruba", "rCRS")
        self.assertEqual({y: r for y, r in enumerate(rev) if r >= 0},
                         {y: r for r, y in enumerate(fwd) if y >= 0})
        for p19, p38 in self.MITOMAP_EXAMPLES.items():
            self.assertEqual(rev[p19 - 1] + 1, p38, f"Yoruba {p19}")
        for insertion in (310, 317, 16195):   # 309.1C, 315.1C, 16193.1C
            self.assertEqual(rev[insertion - 1], -1)


class MitoReferenceTests(unittest.TestCase):
    """Встроенные последовательности мтДНК и их выравнивания на rCRS."""

    @classmethod
    def setUpClass(cls):
        cls.refs = app.load_mito_references()

    def test_bundled_sequences_are_intact(self):
        self.assertIsNotNone(self.refs, "chains/chrM_references.fa.gz is missing or damaged")
        for name, acc, length, digest, _ in patcher.MITO_REFERENCES:
            self.assertEqual(app.MITO_VARIANTS[name], (acc, length, digest))
            self.assertEqual(len(self.refs[name]), length)

    def test_alignments_reproduce_the_sequences(self):
        rcrs = self.refs["rCRS"]
        for variant, min_identity in (("Yoruba", 0.997), ("CHM13", 0.9999)):
            seq, pairs = self.refs[variant], 0
            same = 0
            for v0, r0, size in app.MITO_TO_RCRS[variant]:
                pairs += size
                same += sum(seq[v0 + k] == rcrs[r0 + k] for k in range(size))
            self.assertEqual(pairs, 16568, variant)          # всё, кроме вставок и заглушки 3107
            self.assertGreaterEqual(same / pairs, min_identity, variant)

    def test_identify_sequence(self):
        for name, seq in self.refs.items():
            self.assertEqual(app.identify_mito_sequence(seq.lower(), self.refs), name)
        masked = self.refs["Yoruba"][:100] + "N" * 50 + self.refs["Yoruba"][150:]
        self.assertEqual(app.identify_mito_sequence(masked, self.refs), "Yoruba")
        self.assertIsNone(app.identify_mito_sequence("A" * 16569, self.refs))

    def test_assemblies_from_chain_names(self):
        f = app.mito_assemblies_from_chain
        self.assertEqual(f("/x/hg19ToHg38.over.chain.gz"), ("hg19", "hg38"))
        self.assertEqual(f("hs1ToHg19.over.chain.gz"), ("hs1", "hg19"))
        self.assertEqual(f("GRCh37_to_GRCh38.chain.gz"), ("hg19", "hg38"))
        self.assertEqual(f("hg38-chm13v2.over.chain.gz"), ("hg38", "hs1"))
        self.assertIsNone(f("mm10ToMm39.over.chain.gz"))
        self.assertIsNone(f("custom.chain"))
        self.assertIsNone(f(""))


class MitoResolverTests(unittest.TestCase):
    """Вариант мтДНК входного файла определяется по данным, а не только по имени контига."""

    VCF_HEAD = "##fileformat=VCFv4.2\n{extra}#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\n"

    @classmethod
    def setUpClass(cls):
        cls.refs = app.load_mito_references()
        cls.R, cls.Y, cls.C = cls.refs["rCRS"], cls.refs["Yoruba"], cls.refs["CHM13"]

    def _run(self, fmt, text, chain_name, fasta=None, auto_chr=True, cmap=None):
        logs = []
        with tempfile.TemporaryDirectory() as tmp:
            src, out = Path(tmp) / f"in.{fmt}", Path(tmp) / f"out.{fmt}"
            src.write_text(text, encoding="utf-8")
            engine = app.LiftOverEngine(
                FakeLiftOver(lambda chrom, pos: [(chrom, pos, "+")]), fasta, cmap or {}, auto_chr, False,
                logs.append, lambda key, **kw: key + " " + " ".join(f"{k}={v}" for k, v in sorted(kw.items())),
                chain_file=str(Path(tmp) / chain_name),
            )
            stats = engine.run(fmt, str(src), str(out))
            return stats, out.read_text(encoding="utf-8"), logs, engine

    def _vcf(self, records, extra=""):
        body = "".join(f"{c}\t{p}\t.\t{ref}\t{alt}\t.\t.\t.\n" for c, p, ref, alt in records)
        return self.VCF_HEAD.format(extra=extra) + body

    @staticmethod
    def _alt(ref):
        return "A" if ref != "A" else "G"

    def _records(self, chrom, seq, positions):
        return [(chrom, p, seq[p - 1], self._alt(seq[p - 1])) for p in positions]

    @staticmethod
    def _data(text):
        return [l.split("\t")[:2] for l in text.splitlines() if l and not l.startswith("#")]

    def test_hg19_chrm_with_yoruba_alleles_is_shifted_to_rcrs(self):
        yoruba_pos = [752, 1440, 4770, 15327, 16196]
        _, out, logs, _ = self._run("vcf", self._vcf(self._records("chrM", self.Y, yoruba_pos)),
                                    "hg19ToHg38.over.chain.gz")
        self.assertEqual(self._data(out), [["chrM", "750"], ["chrM", "1438"], ["chrM", "4769"],
                                           ["chrM", "15326"], ["chrM", "16194"]])
        self.assertTrue(any("source=Yoruba" in m and "target=rCRS" in m for m in logs), logs)
        self.assertIn("##contig=<ID=chrM,length=16569>", out)

    def test_hg19_chrm_with_rcrs_alleles_is_not_shifted(self):
        # b37-данные, у которых MT просто переименовали в chrM: координаты уже rCRS
        positions = [750, 1438, 4769, 15326, 16194]
        _, out, logs, _ = self._run("vcf", self._vcf(self._records("chrM", self.R, positions)),
                                    "hg19ToHg38.over.chain.gz")
        self.assertEqual(self._data(out), [["chrM", str(p)] for p in positions])
        self.assertTrue(any("source=rCRS" in m for m in logs), logs)

    def test_hg38_mt_stays_rcrs_and_chrm_goes_to_legacy_hg19(self):
        records = self._records("MT", self.R, [750]) + self._records("chrM", self.R, [750])
        _, out, _, _ = self._run("vcf", self._vcf(records), "hg38ToHg19.over.chain.gz")
        self.assertEqual(sorted(self._data(out)), [["MT", "750"], ["chrM", "752"]])
        self.assertIn("##contig=<ID=MT,length=16569>", out)
        self.assertIn("##contig=<ID=chrM,length=16571>", out)

    def test_header_length_decides_when_there_are_no_alleles(self):
        gff = "chrM\tsrc\tgene\t5000\t5010\t.\t+\t.\tID=g1\n"
        _, out, _, _ = self._run("gff", "##gff-version 3\n##sequence-region chrM 1 16569\n" + gff,
                                 "hg19ToHg38.over.chain.gz")
        self.assertIn("chrM\tsrc\tgene\t5000\t5010", out)          # rCRS -> rCRS
        _, out, logs, _ = self._run("gff", "##gff-version 3\n" + gff, "hg19ToHg38.over.chain.gz")
        self.assertIn("chrM\tsrc\tgene\t4999\t5009", out)          # по имени: hg19 chrM = Yoruba
        self.assertTrue(any("mt_basis_name" in m for m in logs), logs)

    def test_target_fasta_decides_which_hg19_mitochondrion(self):
        fasta = {"chrM": self.R, "chr1": "N" * 1000}                # hg19 с rCRS под именем chrM
        stats, out, _, _ = self._run("vcf", self._vcf(self._records("chrM", self.R, [750])),
                                     "hg38ToHg19.over.chain.gz", fasta=fasta)
        self.assertEqual((stats["mapped"], stats["rejected"]), (1, 0))
        self.assertEqual(self._data(out), [["chrM", "750"]])

    def test_unknown_mitochondrion_in_target_fasta_falls_back_to_chain(self):
        logs = []
        resolver = app.MitoResolver.create("hg38ToHg19.over.chain.gz", {"chrM": "ACGT" * 4000},
                                           logs.append, lambda key, **kw: key)
        self.assertIsNone(resolver)
        self.assertEqual(logs, ["log_mt_fasta_unknown"])

    def test_hg38_to_hs1_follows_the_rotated_chm13_mitochondrion(self):
        bed = "chrM\t999\t1000\ta\nchrM\t99\t100\tb\n"
        _, out, _, _ = self._run("bed", bed, "hg38ToHs1.over.chain.gz")
        rows = {l.split("\t")[3]: l.split("\t")[:3] for l in out.splitlines()}
        self.assertEqual(rows["a"], ["chrM", "423", "424"])
        self.assertEqual(rows["b"], ["chrM", "16091", "16092"])
        self.assertEqual(self.C[423], self.R[999])
        self.assertEqual(self.C[16091], self.R[99])

    def test_maf_reference_allele_is_used_as_evidence(self):
        head = "Hugo_Symbol\tChromosome\tStart_Position\tEnd_Position\tReference_Allele\tTumor_Seq_Allele2\n"
        rows = "".join(f"MT-X\tchrM\t{p}\t{p}\t{self.Y[p - 1]}\t{self._alt(self.Y[p - 1])}\n"
                       for p in (752, 4770))
        _, out, _, _ = self._run("maf", head + rows, "hg19ToHg38.over.chain.gz")
        self.assertEqual([l.split("\t")[2] for l in out.splitlines()[1:]], ["750", "4769"])

    def test_alleles_that_fit_nothing_produce_a_warning(self):
        # hg38-файл, а REF-аллели взяты из Yoruba со сдвигом: такой chain-файл не подходит
        _, _, logs, _ = self._run("vcf", self._vcf(self._records("chrM", self.Y, [1440, 4770, 8861, 15327])),
                                  "hg38ToHg19.over.chain.gz")
        self.assertTrue(any(m.startswith("log_mt_poor_fit") for m in logs), logs)

    def test_resolver_is_off_without_auto_chr_or_for_unknown_chains(self):
        records = self._records("chrM", self.Y, [752])
        _, out, _, engine = self._run("vcf", self._vcf(records), "hg19ToHg38.over.chain.gz", auto_chr=False)
        self.assertIsNone(engine.mito)
        self.assertEqual(self._data(out), [["chrM", "752"]])         # только FakeLiftOver
        _, out, _, engine = self._run("vcf", self._vcf(records), "custom.over.chain.gz")
        self.assertIsNone(engine.mito)



class MiscFixTests(unittest.TestCase):
    def test_compressed_extension_is_kept_whole(self):
        self.assertEqual(app._split_genomic_ext("/d/x.vcf.gz"), ("/d/x", ".vcf.gz"))
        self.assertEqual(app._split_genomic_ext("x.BED.BGZ"), ("x", ".BED.BGZ"))
        self.assertEqual(app._split_genomic_ext("x.bed"), ("x", ".bed"))
        self.assertEqual(app._split_genomic_ext("x.g.vcf.gz"), ("x", ".g.vcf.gz"))
        self.assertEqual(app.suggest_output_path("a/s.vcf.gz"), "a/s_lifted.vcf.gz")
        self.assertEqual(app.suggest_output_path("a/s.g.vcf.gz"), "a/s_lifted.g.vcf.gz")
        self.assertEqual(app.suggest_output_path("a/s.G.VCF"), "a/s_lifted.G.VCF")

    def test_wig_comment_inside_track_keeps_its_position(self):
        with tempfile.TemporaryDirectory() as tmp:
            src, out = Path(tmp) / "in.wig", Path(tmp) / "out.wig"
            src.write_text("variableStep chrom=chr1\n1 1.0\n# middle\n5 2.0\n", encoding="utf-8")
            lo = FakeLiftOver(lambda chrom, pos: [(chrom, pos, "+")])
            app.LiftOverEngine(lo, None, {}, True, False, lambda m: None,
                               lambda k, **kw: k).run("wig", str(src), str(out))
            lines = out.read_text(encoding="utf-8").splitlines()
            self.assertLess(lines.index("1\t1.0"), lines.index("# middle"))
            self.assertLess(lines.index("# middle"), lines.index("5\t2.0"))


VCF_SAMPLE_HEAD = "##fileformat=VCFv4.2\n#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\tFORMAT\tS1\n"


def _run_files(fmt, text, chain_name="", fasta=None, mapper=None, out_name=None, save_unmapped=True):
    """Запускает перенос и возвращает (stats, {имя файла: текст} — результат и служебные файлы, журнал)."""
    logs = []
    with tempfile.TemporaryDirectory() as tmp:
        src, out = Path(tmp) / f"in.{fmt}", Path(tmp) / (out_name or f"out.{fmt}")
        src.write_text(text, encoding="utf-8")
        engine = app.LiftOverEngine(
            FakeLiftOver(mapper or (lambda chrom, pos: [(chrom, pos, "+")])), fasta, {}, True, save_unmapped,
            logs.append, lambda key, **kw: key + " " + " ".join(f"{k}={v}" for k, v in sorted(kw.items())),
            chain_file=str(Path(tmp) / chain_name) if chain_name else "",
        )
        stats = engine.run(fmt, str(src), str(out))
        files = {}
        for p in Path(tmp).iterdir():
            if p != src:
                data = p.read_bytes()
                files[p.name] = (gzip.decompress(data) if data[:2] == b"\x1f\x8b" else data).decode("utf-8")
    return stats, files, logs


def _data(text):
    return [l for l in text.splitlines() if l and not l.startswith("#")]


class SidecarFileTests(unittest.TestCase):
    """Служебные файлы — в формате входного файла, с его заголовком и тем же сжатием, что у результата."""

    def test_names_keep_format_and_compression(self):
        f = app.sidecar_path
        self.assertEqual(f("/d/x.vcf.gz", "unmapped", "vcf"), "/d/x.unmapped.vcf.gz")
        self.assertEqual(f("x.vcf", "rejected", "vcf"), "x.rejected.vcf")
        self.assertEqual(f("x.g.vcf.bgz", "unmapped", "gvcf"), "x.unmapped.g.vcf.bgz")
        self.assertEqual(f("x.BED", "unmapped", "bed"), "x.unmapped.BED")
        self.assertEqual(f("x.gff3", "unmapped", "gff"), "x.unmapped.gff3")
        self.assertEqual(f("result", "unmapped", "vcf"), "result.unmapped.vcf")
        self.assertEqual(f("result.txt", "unmapped", "bed"), "result.txt.unmapped.bed")

    def test_unmapped_vcf_is_a_vcf_with_the_input_header(self):
        text = (VCF_SAMPLE_HEAD + "chr1\t5\t.\tA\tC\t.\t.\t.\tGT\t0/1\n"
                + "chr2\t7\t.\tG\tT\t.\t.\t.\tGT\t1/1\n")
        stats, files, _ = _run_files("vcf", text, out_name="out.vcf.gz",
                                     mapper=lambda c, p: [(c, p, "+")] if c == "chr1" else None)
        self.assertEqual(set(files), {"out.vcf.gz", "out.unmapped.vcf.gz"})
        unmapped = files["out.unmapped.vcf.gz"]
        self.assertTrue(unmapped.startswith("##fileformat=VCFv4.2\n"))
        self.assertIn("#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\tFORMAT\tS1\n", unmapped)
        self.assertEqual(_data(unmapped), ["chr2\t7\t.\tG\tT\t.\t.\t.\tGT\t1/1"])

    def test_unmapped_maf_keeps_the_column_header(self):
        text = ("#version 2.4\nHugo_Symbol\tChromosome\tStart_Position\tEnd_Position\tReference_Allele\n"
                "GENE\tchr2\t10\t10\tA\n")
        _, files, _ = _run_files("maf", text, mapper=lambda c, p: None)
        self.assertEqual(files["out.unmapped.maf"].splitlines(),
                         ["#version 2.4", "Hugo_Symbol\tChromosome\tStart_Position\tEnd_Position\tReference_Allele",
                          "GENE\tchr2\t10\t10\tA"])


class MultiallelicSwapTests(unittest.TestCase):
    """Новый референс совпал с одним из нескольких ALT: обмен с перенумерацией аллелей."""

    def test_second_alt_becomes_the_new_reference(self):
        fasta = {"chr1": "A" * 9 + "T" + "A" * 10}   # в позиции 10 новой сборки — T (это ALT №2)
        text = VCF_SAMPLE_HEAD + "chr1\t10\t.\tG\tA,T\t.\t.\tAC=3,5;AN=10;AF=0.3,0.5\tGT:AD:PL\t0/2:5,1,4:10,20,30,40,50,60\n"
        stats, files, _ = _run_files("vcf", text, fasta=fasta)
        # REF T, ALT A,G: аллели 0 и 2 поменялись ролями; PL — по генотипам 00,01,11,02,12,22
        self.assertEqual(_data(files["out.vcf"]),
                         ["chr1\t10\t.\tT\tA,G\t.\t.\tAC=3,2;AN=10;AF=0.3,0.2;LIFTOVER_SWAPPED\tGT:AD:PL\t0/2:4,1,5:60,50,30,40,20,10"])
        self.assertEqual((stats["swapped"], stats["rejected"]), (1, 0))

    def test_third_base_is_rejected(self):
        fasta = {"chr1": "A" * 9 + "C" + "A" * 10}   # C нет среди аллелей G, A, T
        text = VCF_SAMPLE_HEAD + "chr1\t10\t.\tG\tA,T\t.\t.\t.\tGT\t1/2\n"
        stats, files, _ = _run_files("vcf", text, fasta=fasta)
        self.assertEqual(_data(files["out.vcf"]), [])
        self.assertEqual(_data(files["out.rejected.vcf"]),
                         ["chr1\t10\t.\tG\tA,T\t.\t.\tLIFTOVER_REJECT_REASON=MismatchedRefAllele\tGT\t1/2"])
        self.assertEqual(stats["rejected"], 1)

    def test_biallelic_swap_is_unchanged(self):
        swap = app.swap_genotypes_and_format
        self.assertEqual(swap("GT:PL:AD", "0/1:0,10,100:3,7"), "0/1:100,10,0:7,3")
        self.assertEqual(swap("GT:PL", "1:50,0"), "0:0,50")          # гаплоидный генотип
        self.assertEqual(swap("GT", "0|1"), "1|0")                   # фазированный: порядок сохраняется
        self.assertEqual(app.swap_info_fields("AC=4;AN=10;AF=0.4"), "AC=6;AN=10;AF=0.6")


class MitoRefCheckTests(unittest.TestCase):
    """Без FASTA записи митохондрии проверяются по встроенной последовательности новой сборки."""

    CHAIN = "hg19ToHg38.over.chain.gz"

    @classmethod
    def setUpClass(cls):
        refs = app.load_mito_references()
        cls.R, cls.Y = refs["rCRS"], refs["Yoruba"]

    def test_alt_that_matches_rcrs_is_swapped(self):
        self.assertEqual((self.Y[751], self.R[749]), ("G", "A"))    # Yoruba 752 G = rCRS 750 A
        text = VCF_SAMPLE_HEAD + "chrM\t752\t.\tG\tA\t.\t.\tAC=1;AN=1\tGT:AD\t1:0,30\n"
        stats, files, logs = _run_files("vcf", text, chain_name=self.CHAIN)
        self.assertEqual(_data(files["out.vcf"]),
                         ["chrM\t750\t.\tA\tG\t.\t.\tAC=0;AN=1;LIFTOVER_SWAPPED\tGT:AD\t0:30,0"])
        self.assertIn("##INFO=<ID=LIFTOVER_SWAPPED,", files["out.vcf"])
        self.assertEqual((stats["swapped"], stats["rejected"]), (1, 0))
        self.assertNotIn("out.rejected.vcf", files)
        self.assertTrue(any(m.startswith("log_mt_ref_swapped count=1") for m in logs), logs)

    def test_record_that_cannot_be_fixed_goes_to_rejected(self):
        text = VCF_SAMPLE_HEAD + "chrM\t752\t.\tG\tC\t.\t.\t.\tGT\t1\n"    # в rCRS там A: ни REF, ни ALT
        stats, files, logs = _run_files("vcf", text, chain_name=self.CHAIN)
        self.assertEqual(_data(files["out.vcf"]), [])
        rejected = files["out.rejected.vcf"]
        self.assertTrue(rejected.startswith("##fileformat=VCFv4.2\n"))
        self.assertIn("##INFO=<ID=LIFTOVER_REJECT_REASON,", rejected)
        self.assertEqual(_data(rejected),     # исходная запись в старых координатах, с причиной
                         ["chrM\t752\t.\tG\tC\t.\t.\tLIFTOVER_REJECT_REASON=MismatchedRefAllele\tGT\t1"])
        self.assertEqual((stats["mapped"], stats["rejected"]), (0, 1))
        self.assertIn("log_mt_ref_rejected count=1 file=out.rejected.vcf", logs)

    def test_insertion_positions_are_unmapped_not_rejected(self):
        text = VCF_SAMPLE_HEAD + f"chrM\t310\t.\t{self.Y[309]}\tT\t.\t.\t.\tGT\t1\n"   # 309.1C: в rCRS её нет
        stats, files, _ = _run_files("vcf", text, chain_name=self.CHAIN)
        self.assertEqual((stats["unmapped"], stats["rejected"]), (1, 0))
        self.assertEqual(len(_data(files["out.unmapped.vcf"])), 1)
        self.assertNotIn("out.rejected.vcf", files)

    def test_matching_and_nuclear_records_are_untouched(self):
        ref = self.Y[3999]
        self.assertEqual(self.R[3998], ref)                 # Yoruba 4000 = rCRS 3999, буквы совпадают
        alt = "A" if ref != "A" else "G"
        text = (VCF_SAMPLE_HEAD + f"chrM\t4000\t.\t{ref}\t{alt}\t.\t.\t.\tGT\t1\n"
                + "chr1\t100\t.\tN\tA\t.\t.\t.\tGT\t1\n")   # ядерные записи без FASTA не проверяются
        stats, files, logs = _run_files("vcf", text, chain_name=self.CHAIN)
        self.assertEqual(sorted(_data(files["out.vcf"])),
                         sorted([f"chrM\t3999\t.\t{ref}\t{alt}\t.\t.\t.\tGT\t1", "chr1\t100\t.\tN\tA\t.\t.\t.\tGT\t1"]))
        self.assertEqual((stats["swapped"], stats["rejected"]), (0, 0))
        self.assertFalse(any(m.startswith("log_mt_ref_") for m in logs), logs)


class GvcfBlockSplitTests(unittest.TestCase):
    """Блок gVCF на митохондрии: образец совпадает со старым референсом в каждой позиции блока, поэтому
    там, где новый референс другой, у образца вариант — блок режется."""

    FMT = "GT:DP:GQ:MIN_DP:PL"

    @classmethod
    def setUpClass(cls):
        refs = app.load_mito_references()
        cls.R, cls.Y = refs["rCRS"], refs["Yoruba"]

    def _block(self, seq, start, end, gt="0/0", pl="0,90,900"):
        return f"chrM\t{start}\t.\t{seq[start - 1]}\t<NON_REF>\t.\t.\tEND={end}\t{self.FMT}\t{gt}:30:90:28:{pl}\n"

    def _run(self, chain, records):
        stats, files, logs = _run_files("vcf", VCF_SAMPLE_HEAD + "".join(records), chain_name=chain)
        return stats, sorted(_data(files["out.vcf"]), key=lambda l: int(l.split("\t")[1])), files["out.vcf"], logs

    def test_block_over_a_substitution_becomes_two_blocks_and_a_variant(self):
        stats, data, text, logs = self._run("hg19ToHg38.over.chain.gz", [self._block(self.Y, 740, 760)])
        self.assertEqual(data, [
            f"chrM\t738\t.\tA\t<NON_REF>\t.\t.\tEND=749;LIFTOVER_BLOCK_SPLIT\t{self.FMT}\t0/0:30:90:28:0,90,900",
            # Yoruba 752 G = rCRS 750 A: у образца G -> вариант A>G, GT 1/1, PL по генотипам 00,01,11,02,12,22
            f"chrM\t750\t.\tA\tG,<NON_REF>\t.\t.\tLIFTOVER_BLOCK_SPLIT\t{self.FMT}\t1/1:30:90:28:900,90,0,900,90,900",
            f"chrM\t751\t.\tA\t<NON_REF>\t.\t.\tEND=758;LIFTOVER_BLOCK_SPLIT\t{self.FMT}\t0/0:30:90:28:0,90,900",
        ])
        self.assertIn("##INFO=<ID=LIFTOVER_BLOCK_SPLIT,", text)
        self.assertEqual((stats["mapped"], stats["split_blocks"], stats["split_sites"], stats["rejected"]), (1, 1, 1, 0))
        self.assertIn("log_mt_block_split blocks=1 sites=1", logs)

    def test_block_starting_at_a_substitution_is_not_rejected(self):
        stats, data, _, _ = self._run("hg19ToHg38.over.chain.gz", [self._block(self.Y, 752, 760)])
        self.assertEqual([l.split("\t")[1:5] for l in data], [["750", ".", "A", "G,<NON_REF>"], ["751", ".", "A", "<NON_REF>"]])
        self.assertEqual(stats["rejected"], 0)

    def test_insertions_and_deletions_become_indel_records(self):
        # Yoruba 300-320 -> rCRS: у образца есть 309.1C и 315.1C, которых нет в rCRS, — вставки
        _, data, _, _ = self._run("hg19ToHg38.over.chain.gz", [self._block(self.Y, 300, 320)])
        self.assertEqual([l.split("\t")[1:5] for l in data], [
            ["300", ".", "A", "<NON_REF>"], ["309", ".", "C", "CC,<NON_REF>"], ["310", ".", "T", "<NON_REF>"],
            ["315", ".", "C", "CC,<NON_REF>"], ["316", ".", "G", "<NON_REF>"]])
        # rCRS 300-320 -> Yoruba: у образца нет этих C — делеции относительно Yoruba
        _, data, _, _ = self._run("hg38ToHg19.over.chain.gz", [self._block(self.R, 300, 320)])
        self.assertEqual([l.split("\t")[1:5] for l in data], [
            ["300", ".", "A", "<NON_REF>"], ["309", ".", "CC", "C,<NON_REF>"], ["311", ".", "T", "<NON_REF>"],
            ["316", ".", "CC", "C,<NON_REF>"], ["318", ".", "G", "<NON_REF>"]])

    def test_rcrs_placeholder_and_chm13_rotation_split_the_block(self):
        _, data, _, _ = self._run("hg19ToHg38.over.chain.gz", [self._block(self.Y, 3100, 3115)])
        self.assertEqual([(l.split("\t")[1], l.split("\t")[7]) for l in data],
                         [("3098", "END=3106;LIFTOVER_BLOCK_SPLIT"), ("3108", "END=3114;LIFTOVER_BLOCK_SPLIT")])
        _, data, _, _ = self._run("hg38ToHs1.over.chain.gz", [self._block(self.R, 570, 580)])
        self.assertEqual([(l.split("\t")[1], l.split("\t")[7]) for l in data],
                         [("1", "END=4;LIFTOVER_BLOCK_SPLIT"), ("16563", "END=16569;LIFTOVER_BLOCK_SPLIT")])

    def test_haploid_block_and_all_sites_record(self):
        _, data, _, _ = self._run("hg19ToHg38.over.chain.gz", [self._block(self.Y, 752, 752, gt="0", pl="0,90")])
        self.assertEqual(data, [f"chrM\t750\t.\tA\tG,<NON_REF>\t.\t.\tLIFTOVER_BLOCK_SPLIT\t{self.FMT}\t1:30:90:28:90,0,90"])
        _, data, _, _ = self._run("hg19ToHg38.over.chain.gz", ["chrM\t752\t.\tG\t.\t.\t.\t.\tGT:AD\t0/0:25\n"])
        self.assertEqual(data, ["chrM\t750\t.\tA\tG\t.\t.\tLIFTOVER_BLOCK_SPLIT\tGT:AD\t1/1:.,25"])

    def test_block_without_differences_is_lifted_unchanged(self):
        stats, data, _, _ = self._run("hg19ToHg38.over.chain.gz", [self._block(self.Y, 4000, 4100)])
        self.assertEqual(data, [f"chrM\t3999\t.\tT\t<NON_REF>\t.\t.\tEND=4099\t{self.FMT}\t0/0:30:90:28:0,90,900"])
        self.assertEqual(stats["split_blocks"], 0)


class IconAssetTests(unittest.TestCase):
    """Файлы значка (их делает packaging/make_icons.py) целы, а сборки ссылаются на существующие файлы."""

    ASSETS = ROOT / "assets"

    def test_png_is_256_pixels(self):
        import struct
        data = (self.ASSETS / "liftoverz.png").read_bytes()
        self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n")
        self.assertEqual(struct.unpack(">II", data[16:24]), (256, 256))

    def test_ico_has_small_and_large_frames(self):
        import struct
        data = (self.ASSETS / "liftoverz.ico").read_bytes()
        _, kind, count = struct.unpack("<HHH", data[:6])
        self.assertEqual(kind, 1)
        sizes = {data[6 + 16 * i] or 256 for i in range(count)}
        self.assertTrue({16, 24, 32, 48, 256} <= sizes, sizes)

    def test_icns_and_svg_are_valid(self):
        import struct
        import xml.etree.ElementTree as ET
        icns = (self.ASSETS / "liftoverz.icns").read_bytes()
        self.assertEqual(icns[:4], b"icns")
        self.assertEqual(struct.unpack(">I", icns[4:8])[0], len(icns))
        root = ET.parse(self.ASSETS / "liftoverz.svg").getroot()
        self.assertEqual(root.get("viewBox"), "0 0 256 256")

    def test_window_icon_is_found(self):
        self.assertEqual(Path(app.find_asset("liftoverz.png")), self.ASSETS / "liftoverz.png")
        self.assertIsNone(app.find_asset("no-such-file.png"))

    def test_build_scripts_reference_existing_assets(self):
        import re
        for script in (".github/workflows/build.yml", "packaging/installer.nsi", "packaging/build_deb.sh"):
            text = (ROOT / script).read_text(encoding="utf-8")
            names = set(re.findall(r"assets[/\\]+(liftoverz\.[a-z]+)", text))
            self.assertTrue(names, script)
            for name in names:
                self.assertTrue((self.ASSETS / name).is_file(), f"{script}: assets/{name}")


class LicenseTests(unittest.TestCase):
    """Тексты лицензий встроены в программу (окно «О программе», --licenses) и в установочные пакеты."""

    LICENSES = ROOT / "licenses"

    def test_documents_are_found_in_order(self):
        docs = app.license_documents()
        labels = [label for label, _ in docs]
        self.assertEqual(labels[:2], ["LICENSE", "licenses/THIRD-PARTY-NOTICES.txt"])
        for needed in ("licenses/Tcl-Tk-LICENSE.txt", "licenses/Apache-2.0.txt", "chains/README.txt"):
            self.assertIn(needed, labels)
        self.assertTrue(any(l.startswith("licenses/Python-") for l in labels))
        self.assertLess(labels.index("chains/README.txt"), labels.index("chains/README.UCSC.hg38.txt"))
        for _label, path in docs:
            self.assertTrue(app.read_license_document(path).strip(), path)

    def test_print_licenses_contains_all_required_notices(self):
        import io
        out = io.StringIO()
        app.print_licenses(out)
        text = out.getvalue()
        for needed in ("Copyright (c) 2026 Pawel Zayakin",                    # LiftOverZ (MIT)
                       "UCSC Chain Files", "Nonprofit Organizations",         # условия UCSC
                       "The Regents of the University of California - All Rights Reserved",
                       "PYTHON SOFTWARE FOUNDATION LICENSE", "Mersenne Twister",
                       "Konstantin Tretyakov", "The Johns Hopkins University", "Donald Stufft",
                       "Philippe Gagné", "George Petasis",
                       "unlimited permission to link or embed compiled bootloader",   # PyInstaller
                       "Apache License", "Scriptics Corporation", "FreeType Project",
                       "UCSC End User License Agreement: chains/UCSC-EULA.pdf (included)"):
            self.assertIn(needed, text)

    def test_print_licenses_without_console_does_nothing(self):
        saved = sys.stdout
        sys.stdout = None            # так выглядит программа Windows без консоли (--noconsole)
        try:
            app.print_licenses()
        finally:
            sys.stdout = saved

    def test_python_license_matches_the_notices(self):
        files = sorted(p.name for p in self.LICENSES.glob("Python-*-LICENSE.txt"))
        self.assertEqual(len(files), 1, files)
        notices = (self.LICENSES / "THIRD-PARTY-NOTICES.txt").read_text(encoding="utf-8")
        self.assertIn(files[0], notices)
        version = files[0][len("Python-"):-len("-LICENSE.txt")]
        workflow = (ROOT / ".github/workflows/build.yml").read_text(encoding="utf-8")
        self.assertIn(f"python-version: '{version}'", workflow)
        text = (self.LICENSES / files[0]).read_text(encoding="utf-8")
        self.assertIn("PYTHON SOFTWARE FOUNDATION LICENSE VERSION 2", text)
        self.assertIn("Licenses and Acknowledgements for Incorporated Software", text)

    def test_readline_and_build_tools_are_left_out_of_every_build(self):
        workflow = (ROOT / ".github/workflows/build.yml").read_text(encoding="utf-8")
        for module in ("readline", "setuptools", "wheel"):
            self.assertIn(f"--exclude-module {module}", workflow)
        builds = [line for line in workflow.splitlines() if "pyinstaller --" in line]
        self.assertGreaterEqual(len(builds), 3)
        for line in builds:
            self.assertIn("$PYI_OPTS", line)
        for data in ("LICENSE${{ matrix.data_sep }}.", "licenses${{ matrix.data_sep }}licenses",
                     "chains${{ matrix.data_sep }}chains"):
            self.assertIn(data, workflow)

    def test_installer_license_page_is_ascii(self):
        (ROOT / "packaging" / "installer-license.txt").read_bytes().decode("ascii")

    def test_locales_have_the_same_keys_and_placeholders(self):
        import json
        import re
        en = json.loads((ROOT / "locales" / "en.json").read_text(encoding="utf-8-sig"))
        for key in ("btn_about", "about_title", "about_ucsc_note", "about_documents", "btn_close"):
            self.assertIn(key, en)
        fields = lambda s: sorted(re.findall(r"\{(\w+)\}", s))
        for path in sorted((ROOT / "locales").glob("*.json")):
            data = json.loads(path.read_text(encoding="utf-8-sig"))
            self.assertEqual(set(data), set(en), path.name)
            for key, value in en.items():
                self.assertEqual(fields(data[key]), fields(value), f"{path.name}: {key}")


class WindowsBuildTests(unittest.TestCase):
    """Программы Windows: собственный загрузчик PyInstaller и ресурс версии (меньше ложных срабатываний антивирусов)."""

    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("make_version_info_tested", ROOT / "packaging" / "make_version_info.py")
        cls.mvi = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.mvi)

    def test_version_tuple(self):
        self.assertEqual(self.mvi.version_tuple("1.0.3"), (1, 0, 3, 0))
        self.assertEqual(self.mvi.version_tuple("1.1"), (1, 1, 0, 0))
        self.assertEqual(self.mvi.version_tuple("2.0.4rc1"), (2, 0, 4, 0))
        self.assertEqual(self.mvi.app_version(), app.__version__)

    def test_version_info_text(self):
        import ast
        for exe in ("LiftOverZ.exe", "LiftOverZ-cli.exe"):
            text = self.mvi.version_info_text(exe, app.__version__)
            ast.parse(text)                                   # PyInstaller читает файл через eval
            self.assertIn(f"StringStruct('ProductVersion', '{app.__version__}')", text)
            self.assertIn(f"StringStruct('OriginalFilename', '{exe}')", text)
            self.assertEqual("command line" in text, "-cli" in exe)
            text.encode("ascii")

    def test_workflow_uses_own_bootloader_and_version_file(self):
        workflow = (ROOT / ".github/workflows/build.yml").read_text(encoding="utf-8")
        self.assertIn("PYINSTALLER_COMPILE_BOOTLOADER=1", workflow)
        self.assertIn("--no-binary pyinstaller", workflow)
        self.assertIn("'install_release' finished successfully", workflow)
        self.assertEqual(workflow.count("version_flag: --version-file version_info.txt"), 2)   # GUI и консоль
        self.assertIn("${{ matrix.version_flag }}", workflow)
        self.assertIn("packaging/make_version_info.py", workflow)


if __name__ == "__main__":
    unittest.main()
