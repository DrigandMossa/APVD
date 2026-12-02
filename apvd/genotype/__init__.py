"""Pigmentation genotype panel: parsing, phenotype prediction and design suggestions.

This is the analysis half of the program, in the same place the CVD designer keeps its
copy-number analysis: read measured data about the animal, say what it means, and turn
that into design suggestions the designer can be set to.
"""

from .advice import basis_text, config_from_recommendation, recommend
from .analysis import analyze_pigment
from .panel import parse_panel
from .report import example_panel_text, pigment_report, write_pigment_files

__all__ = ["basis_text", "config_from_recommendation", "recommend", "analyze_pigment",
           "parse_panel", "example_panel_text", "pigment_report", "write_pigment_files"]
