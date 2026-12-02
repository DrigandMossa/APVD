"""Generate, modify, score and rank complete prebuilt vector options for an insert."""

from .engine import rank_vector_options
from .explain import (basis_for_option, compare_line, config_for_option, explain_option,
                      explain_option_parts, fit_text, modification_parts, options_report,
                      options_table, parse_explain, ranking_summary, write_options_report)
from .model import CriterionScore, InsertProfile, Modification, RankingResult, VectorOption
from .scoring import parse_compartment, profile_insert
from .tables import COMPARTMENT_CHOICES, HOW_SCORES_WORK, VECTOR_LABEL, VECTOR_SHORT

__all__ = ["rank_vector_options", "basis_for_option", "compare_line", "config_for_option",
           "explain_option", "explain_option_parts", "fit_text", "modification_parts",
           "options_report", "options_table", "parse_explain", "ranking_summary",
           "write_options_report", "CriterionScore", "InsertProfile", "Modification",
           "RankingResult", "VectorOption", "parse_compartment", "profile_insert",
           "COMPARTMENT_CHOICES", "HOW_SCORES_WORK", "VECTOR_LABEL", "VECTOR_SHORT"]
