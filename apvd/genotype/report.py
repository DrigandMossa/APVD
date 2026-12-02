"""Text and TSV reports for the pigment genotype analysis, plus the example panel file."""

import os
import re
from typing import List

from ..model import PigmentResult, Recommendation
from ..parts.species import SPECIES, WANTS
from ..parts.strategies import STRATEGIES
from ..welfare import welfare_block


def pigment_report(res: PigmentResult, recs: List[Recommendation], want: str = "") -> str:
    title = "Pigment genotype analysis" + (": " + res.animal if res.animal else "")
    lines = [title, "=" * len(title),
             "Species: %s (%s)." % (SPECIES[res.species]["name"], SPECIES[res.species]["build"]),
             "Goal: %s." % (WANTS.get(want, "not stated, so the suggestions start from what the genotype shows")),
             "",
             "Panel", "-" * 5,
             "%-18s %-10s %s" % ("locus", "genotype", "effect")]
    for c in res.calls:
        lines.append("%-18s %-10s %s" % (c.locus, c.genotype, c.effect))
    lines += ["",
              "Predicted phenotype", "-" * 19,
              "Coat:  " + res.coat,
              "Skin:  " + res.skin,
              "Iris:  " + res.iris,
              "Pigment type: %s. Eumelanin: %s. Dilute: %s. White: %s. Blue-eyed: %s."
              % (res.pigment_type, res.eumelanin, "yes" if res.dilute else "no", res.white,
                 "yes" if res.blue_eyed else "no")]
    if res.findings:
        lines += ["", "What this means for a design", "-" * 28]
        lines += ["  - %s. %s" % f for f in res.findings]
    if res.notes:
        lines += ["", "Notes"] + ["  - " + n for n in res.notes]
    if want and all(r.strategy == "model" for r in recs):
        lines += ["", "Nothing in this genotype gives a mechanism for that goal", "-" * 55,
                  "  The panel shows no gene that would be rescued, and no switch that would be thrown, to reach "
                  "'%s' in this animal. What is left is a forced change against a working pathway, which is a "
                  "harder sell and a worse risk than anything above; the only suggestion below is the one that "
                  "needs no animal." % WANTS[want]]
    lines += ["", "Suggested designs (use --design-from-panel N, or the button in the window)", "-" * 72]
    for i, r in enumerate(recs, 1):
        lines += ["  %d. %s: %s, %s compartment [%s]" % (i, r.title, r.gene, r.compartment,
                                                         STRATEGIES[r.strategy]["name"]),
                  "     " + r.reason]
        if r.reversible:
            lines.append("     Reversibility: " + r.reversible)
    lines += ["", "Limits", "-" * 6,
              "  - A panel genotype predicts a phenotype; it does not measure this animal's pigment. Modifiers, "
              "breed background and somatic mosaicism all move the result.",
              "  - Transduction is never uniform, so the honest expectation of any of these designs is a patchy or "
              "roan result, not an even colour.",
              "  - Suggestions follow the mechanism the genotype implies. They are not predictions of outcome, and "
              "listing one is not advice that the work should be done.",
              ""]
    return "\n".join(lines) + "\n" + welfare_block()


def calls_tsv(res: PigmentResult) -> str:
    rows = ["locus\tgene\tgenotype\tstate\trecognised\teffect"]
    rows += ["%s\t%s\t%s\t%s\t%s\t%s" % (c.locus, c.gene, c.genotype, c.state, "yes" if c.known else "no", c.effect)
             for c in res.calls]
    return "\n".join(rows) + "\n"


def write_pigment_files(res: PigmentResult, recs: List[Recommendation], outdir: str, stem: str,
                        want: str = "") -> List[str]:
    os.makedirs(outdir, exist_ok=True)
    stem = re.sub(r"[^\w.-]+", "_", stem).strip("_") or "animal"
    paths = []
    for suffix, text in (("_pigment.txt", pigment_report(res, recs, want)), ("_loci.tsv", calls_tsv(res))):
        path = os.path.join(outdir, stem + suffix)
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        paths.append(path)
    return paths


_EXAMPLE = {
    "dog": [("E (MC1R)", "E/e"), ("K (CBD103)", "ky/ky"), ("A (ASIP)", "at/at"), ("B (TYRP1)", "b/b"),
            ("D (MLPH)", "d/d"), ("M (PMEL)", "m/m"), ("S (MITF)", "S/sp"), ("C (TYR)", "C/C"),
            ("SLC45A2", "N/N")],
    "cat": [("A (ASIP)", "a/a"), ("O (ARHGAP36)", "o/Y"), ("B (TYRP1)", "b/b"), ("C (TYR)", "C/C"),
            ("D (MLPH)", "d/d"), ("W (KIT)", "ws/w"), ("E (MC1R)", "E/E")],
}


def example_panel_text(species: str = "dog") -> str:
    """A synthetic panel for trying the analysis. It is not a real animal's genotype."""
    if species not in _EXAMPLE:
        raise ValueError("Unknown species %r. Choose dog or cat." % species)
    lines = ["# Synthetic example for testing only. This is not a real animal's genotype.",
             "# species: %s" % species, "locus\tgenotype"]
    lines += ["%s\t%s" % row for row in _EXAMPLE[species]]
    return "\n".join(lines) + "\n"
