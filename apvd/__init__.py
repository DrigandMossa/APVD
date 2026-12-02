"""Animal Pigmentation Vector Designer (APVD).

Design gene-transfer vectors (AAV, lentivirus or plain plasmid) that change melanin
pigmentation in the coat, the skin (including nose leather and footpads) or the iris of
dogs and cats; read a coat-colour genotype panel, predict the current pigment phenotype,
and get rule-based design suggestions for a wanted colour.  Exports GenBank, FASTA, SVG
and text summaries.  Standard library only (Python 3.8+).

Built on the architecture of the CVD (cancer vector designer) program: the same Config ->
Design builder, the same prebuilt-option ranking, and the same analysis-to-suggestion flow
(there, copy-number segments; here, a pigmentation genotype panel).

Research design tool.  Library elements use typical lengths and are written as runs of N
until verified sequences are supplied.  Producing virus requires institutional biosafety
approval, work in animals requires ethics/IACUC (or equivalent) approval, and a veterinary
product requires regulatory authorisation.  Changing an animal's colour for appearance
alone gives the animal no benefit; see apvd/welfare.py.

    python -m apvd                        open the graphical window
    python -m apvd --wizard               answer text prompts instead
    python -m apvd --list                 show strategies, genes and parts
    python -m apvd --panel panel.tsv      genotype analysis and design suggestions
    python -m apvd --rank ...             ranked, prebuilt vector options for an insert

See README.md for the full option reference.
"""

from .version import __version__

__all__ = ["__version__"]
