"""Mode dispatch and the process entry point."""

import os
import sys
from typing import List, Optional

from ..design.builder import build_design
from ..export.files import write_outputs
from ..genotype.advice import basis_text, config_from_recommendation, recommend
from ..genotype.analysis import analyze_pigment
from ..genotype.panel import parse_panel
from ..genotype.report import example_panel_text, pigment_report, write_pigment_files
from ..gui import launch_gui
from ..model import Design, Recommendation
from ..variants import gene_report, run_comparison, write_gene_files
from ..variants.program import CLOSING, genes as vcf_genes
from ..welfare import WELFARE
from .args import build_parser, config_from_args, print_catalog
from .rank import run_ranking, wants_ranking
from .wizard import wizard


def report(d: Design, paths: List[str]) -> None:
    print("\n%s  |  %s  |  %s  |  %s compartment  |  %s bp"
          % (d.name, d.species, d.vector, d.compartment, format(d.total, ",")))
    print("-" * 72)
    for f in d.features:
        print("%-10s %5d..%-6d %6d bp  %s" % (f.id, f.start, f.end, f.length, f.name))
    print("\nDesign checks")
    for level, text in d.messages:
        print("  [%s] %s" % (level, text))
    print("\nFiles written:")
    for p in paths:
        print("  " + p)


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    no_arguments = argv is None and len(sys.argv) == 1
    args = parser.parse_args(argv)
    if args.list:
        print_catalog()
        return 0
    if args.example_panel:
        try:
            with open(args.example_panel, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(example_panel_text(args.species if args.species in ("dog", "cat") else "dog"))
            # the written panel names its own species, so --panel needs no --species
        except OSError as exc:
            print("Error: %s" % exc, file=sys.stderr)
            return 2
        print("Wrote a synthetic example panel to %s. Try: python -m apvd --panel %s"
              % (args.example_panel, args.example_panel))
        return 0
    if args.vcf:
        try:
            species = (args.species or "dog").lower()
            wanted = vcf_genes(species)
            comp = run_comparison(args.vcf, wanted, args.normal_vcf, args.normal_sample, args.affected_sample,
                                  args.vcf_filtered, args.min_depth)
            stem = comp.tumor or os.path.splitext(os.path.basename(args.vcf))[0]
            files = write_gene_files(comp, wanted, args.out, stem, CLOSING)
        except (ValueError, OSError) as exc:
            print("Error: %s" % exc, file=sys.stderr)
            return 2
        print(gene_report(comp, wanted, CLOSING))
        print("Files written:\n  " + "\n  ".join(files))
        return 0
    if args.normal_vcf:
        print("Error: --normal-vcf needs --vcf FILE.", file=sys.stderr)
        return 2
    panel_rec: Optional[Recommendation] = None
    panel_basis = ""
    panel_species = ""
    if args.panel:
        try:
            with open(args.panel, "r", encoding="utf-8", errors="replace") as fh:
                rows, panel_species, animal, notes = parse_panel(fh.read(), args.species or None, args.animal)
            result = analyze_pigment(rows, panel_species, animal, notes)
            recs = recommend(result, args.want)
            if args.design_from_panel is not None and not 1 <= args.design_from_panel <= len(recs):
                raise ValueError("--design-from-panel must be between 1 and %d." % len(recs))
            stem = animal or os.path.splitext(os.path.basename(args.panel))[0]
            files = write_pigment_files(result, recs, args.out, stem, args.want)
        except (ValueError, OSError) as exc:
            print("Error: %s" % exc, file=sys.stderr)
            return 2
        print(pigment_report(result, recs, args.want))
        print("Files written:\n  " + "\n  ".join(files))
        if args.design_from_panel is None:
            return 0
        panel_rec = recs[args.design_from_panel - 1]
        panel_basis = basis_text(result, panel_rec)
        print("\nBuilding the vector for suggestion %d: %s (%s, %s compartment)\n"
              % (args.design_from_panel, panel_rec.title, panel_rec.gene, panel_rec.compartment))
    elif args.design_from_panel is not None:
        print("Error: --design-from-panel needs --panel FILE.", file=sys.stderr)
        return 2
    wizard_mode = args.wizard
    if not wizard_mode and (args.gui or no_arguments):
        status = launch_gui()
        if status == 0 or args.gui:
            return status
        print("Falling back to text prompts.\n", file=sys.stderr)
        wizard_mode = True
    try:
        if wizard_mode:
            cfg, out = wizard()
        else:
            cfg, out = config_from_args(args), args.out
            if panel_rec is not None:
                cfg = config_from_recommendation(cfg, panel_rec, panel_basis, keep_promoter=bool(args.promoter),
                                                 species=panel_species)
            if wants_ranking(args):
                status, cfg = run_ranking(args, cfg, out)
                if status is not None:
                    return status
        design = build_design(cfg)
        paths = write_outputs(design, out)
    except (ValueError, OSError) as exc:
        print("Error: %s" % exc, file=sys.stderr)
        return 2
    except (KeyboardInterrupt, EOFError):
        print("\nCancelled.", file=sys.stderr)
        return 130
    report(design, paths)
    print("\n" + WELFARE)
    if args.strict and any(level == "error" for level, _ in design.messages):
        return 1
    return 0
