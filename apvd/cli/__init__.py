"""Command-line front end: argument parsing, the ranking mode, the wizard and dispatch."""

from .args import build_parser, config_from_args, print_catalog
from .run import main

__all__ = ["build_parser", "config_from_args", "print_catalog", "main"]
