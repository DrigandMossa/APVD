"""Argument parsing, the parts catalogue listing, and Config construction."""

import argparse
import os
from typing import Optional

from ..model import Config
from ..parts.elements import COMPARTMENTS, LINKS, MARKERS, POLYA, PROMOTERS, RESISTANCE, TAGS, VECTORS
from ..parts.species import SPECIES, WANTS, species_loci
from ..parts.strategies import STRATEGIES
from ..version import __version__
from ..welfare import PURPOSE_CHOICES, PURPOSES


def read_seq_arg(value: Optional[str]) -> str:
    """A path to a text/FASTA file, or the sequence itself."""
    if not value:
        return ""
    if os.path.isfile(value):
        with open(value, "r", encoding="utf-8", errors="replace") as fh:
            return fh.read()
    return value


def print_catalog() -> None:
    print("Species:      " + ", ".join(SPECIES))
    print("Vectors:      " + ", ".join(VECTORS))
    print("Compartments: " + ", ".join(COMPARTMENTS))
    print("\nPurpose (--purpose):")
    for k, v in PURPOSES.items():
        print("  %-9s %s" % (k, v))
    print("\nStrategies and their genes:")
    for k, v in STRATEGIES.items():
        print("  %-6s %s%s" % (k, v["name"], "   [appearance only]" if v["cosmetic_only"] else ""))
        print("         genes: %s" % ", ".join(v["genes"]))
        print("         default compartment: %s, default promoter: %s" % (v["compartment"], v["promoter"]))
        print("         %s" % v["tip"])
    for label, opts in (("Promoters", PROMOTERS), ("Markers", MARKERS), ("Linkers", LINKS), ("Tags", TAGS),
                        ("PolyA", POLYA), ("Bacterial selection", RESISTANCE)):
        print("%s: %s" % (label, ", ".join(opts)))
    print("\nGoals for the genotype analysis (--want): " + ", ".join("%s (%s)" % (k, v) for k, v in WANTS.items()))
    for sp in SPECIES:
        print("\n%s loci:" % sp.capitalize())
        for locus, (gene, table) in species_loci(sp).items():
            print("  %-18s %-10s %s" % (locus, gene, ", ".join(table)))


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="apvd", description="Animal pigmentation gene-transfer vector designer (dog and cat; coat, skin "
                                 "and iris).",
        epilog="Run with no arguments to open the graphical window. Use --list to see the available parts.")
    p.add_argument("--gui", action="store_true", help="open the graphical window (the default with no arguments)")
    p.add_argument("--wizard", action="store_true", help="answer text prompts instead of using the window")
    p.add_argument("--list", action="store_true", help="list species, strategies, genes, loci and parts, then exit")
    p.add_argument("--species", default="", help="dog or cat (default: dog, or the species named in --panel)")
    p.add_argument("--vector", default="aav", help="aav, lenti or plasmid (default: aav)")
    p.add_argument("--strategy", default="eumel",
                   help="eumel, pheo, resc, skin, iris, guide or model (default: eumel)")
    p.add_argument("--compartment", default="",
                   help="coat, skin or iris (default: the strategy's own compartment)")
    p.add_argument("--purpose", default="research", help="research, clinical or cosmetic (default: research)")
    p.add_argument("--gene", default="", help="payload gene name (library entry or any custom name)")
    p.add_argument("--variant", default="", help="variant label, for example a constitutively active MC1R")
    p.add_argument("--seq", default="", help="insert ORF as a file path or a sequence")
    p.add_argument("--promoter", help="promoter (default depends on strategy)")
    p.add_argument("--marker", help="reporter or selection marker (default depends on strategy)")
    p.add_argument("--link", default="P2A", help="how the marker is linked: P2A, IRES or 'separate PGK promoter'")
    p.add_argument("--tag", default="none", help="C-terminal tag")
    p.add_argument("--polya", help="polyadenylation signal: bGH, SV40 or none")
    p.add_argument("--resistance", default="AmpR", help="bacterial selection: AmpR or KanR")
    p.add_argument("--no-wpre", action="store_true", help="leave out WPRE")
    p.add_argument("--wpre", action="store_true", help="force WPRE on (default: on except for plasmid)")
    p.add_argument("--no-kozak", action="store_true", help="leave out the Kozak sequence")
    p.add_argument("--short-wpre", action="store_true",
                   help="use the 247 bp short WPRE instead of the 589 bp WPRE (saves space in AAV)")
    p.add_argument("--guide-type", default="shRNA", help="shRNA or sgRNA (knockdown strategy)")
    p.add_argument("--target", default="", help="shRNA sense strand or sgRNA protospacer (no PAM), or a file path")
    p.add_argument("--override", action="append", default=[], metavar="ID=SEQ",
                   help="replace a placeholder element with a verified sequence or file (repeatable)")
    p.add_argument("--panel", metavar="FILE", help="pigmentation genotype panel to analyse")
    p.add_argument("--vcf", default="", metavar="FILE",
                   help="compare a VCF (plain or .gz): a two-sample file with a healthy and an affected sample, or "
                        "one sample. Reports differences in the pigmentation genes of --species and exits")
    p.add_argument("--normal-vcf", default="", metavar="FILE", help="healthy-sample VCF, when it is a separate file")
    p.add_argument("--normal-sample", default="", help="name of the healthy sample column in the VCF")
    p.add_argument("--affected-sample", "--tumor-sample", "--tumour-sample", dest="affected_sample", default="",
                   help="name of the affected-sample column in the VCF")
    p.add_argument("--vcf-filtered", action="store_true", help="also use sites that did not PASS the caller's filters")
    p.add_argument("--min-depth", type=int, default=10,
                   help="reads needed in the healthy sample to call a variant absent there (default: 10)")
    p.add_argument("--animal", help="animal name, when the panel holds more than one")
    p.add_argument("--want", default="",
                   help="what to change: darker, black, brown, red, lighter, undilute, skin or iris")
    p.add_argument("--design-from-panel", type=int, nargs="?", const=1, metavar="N",
                   help="after the analysis, build the vector for suggestion N (default 1)")
    p.add_argument("--example-panel", metavar="FILE", help="write a synthetic example panel and exit")
    p.add_argument("--rank", action="store_true",
                   help="generate and rank vector options for the insert, print the ranking and write a report")
    p.add_argument("--explain", metavar="N|all",
                   help="print why ranked option N (or all) was suggested and how it compares; implies --rank")
    p.add_argument("--use-option", type=int, metavar="N",
                   help="build the vector for ranked option N; implies --rank")
    p.add_argument("--no-optimize", action="store_true",
                   help="rank the plain layouts without the suggested modifications")
    p.add_argument("--export-options", action="store_true",
                   help="with --rank, also write every prebuilt option (GenBank, FASTA, map, summary) to a folder")
    p.add_argument("--name", default="", help="vector name (default: generated)")
    p.add_argument("--out", default=".", help="output folder (default: current folder)")
    p.add_argument("--strict", action="store_true", help="exit with status 1 if any design check reports an error")
    p.add_argument("--version", action="version", version="%(prog)s " + __version__)
    return p


def config_from_args(a: argparse.Namespace) -> Config:
    overrides = {}
    for item in a.override:
        if "=" not in item:
            raise ValueError("--override needs ID=SEQUENCE, got %r" % item)
        key, val = item.split("=", 1)
        overrides[key.strip()] = read_seq_arg(val.strip())
    if a.purpose not in PURPOSE_CHOICES:
        raise ValueError("--purpose must be one of: %s" % ", ".join(PURPOSE_CHOICES))
    wpre = True if a.wpre else (False if a.no_wpre else None)
    return Config(species=a.species or "dog", vector=a.vector, strategy=a.strategy, compartment=a.compartment,
                  purpose=a.purpose, gene=a.gene, variant=a.variant, sequence=read_seq_arg(a.seq),
                  promoter=a.promoter, marker=a.marker, link=a.link, tag=a.tag, polya=a.polya,
                  resistance=a.resistance, wpre=wpre, wpre_short=a.short_wpre, kozak=not a.no_kozak,
                  guide_type=a.guide_type, target=read_seq_arg(a.target), name=a.name, overrides=overrides)
