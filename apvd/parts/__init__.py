"""Part libraries: vector elements, pigmentation genes, species loci and strategies.

Lengths are typical values in base pairs and sequences are written as runs of N unless a
verified sequence is supplied, exactly as in the CVD designer this program is built on.
"""

from .elements import (COMPARTMENTS, KINDS, LINKS, MARKERS, MELANOCYTE_SELECTIVE, POLYA,
                       PROMOTERS, RESISTANCE, TAGS, VECTORS)
from .enzymes import RESTRICTION_SITES
from .genes import GENES
from .species import SPECIES, species_loci
from .strategies import STRATEGIES

__all__ = ["COMPARTMENTS", "KINDS", "LINKS", "MARKERS", "MELANOCYTE_SELECTIVE", "POLYA",
           "PROMOTERS", "RESISTANCE", "TAGS", "VECTORS", "RESTRICTION_SITES", "GENES",
           "SPECIES", "species_loci", "STRATEGIES"]
