"""Design assembly: turn a Config into a Design with elements, a sequence and checks."""

from .builder import build_design
from .checks import check_insert

__all__ = ["build_design", "check_insert"]
