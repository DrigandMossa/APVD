"""The genes apvd uses, and what the variant comparison can and cannot do with them."""

from typing import Dict

from ..parts.species import species_loci


def genes(species: str = "dog") -> Dict[str, str]:
    """Each pigmentation gene in the species' panel, with its locus name."""
    return {gene: "%s locus" % key.split(" (")[0] for key, (gene, _table) in species_loci(species).items()}


CLOSING = ("\nWhat this does for a design: apvd reads a genotype panel of named alleles (for example E/e), not "
           "individual variants. The library holds no definition of which variant makes each named allele, so a "
           "VCF variant cannot be turned into a panel genotype here. Look up each variant listed above for your "
           "breed, enter the resulting genotype in the panel, and run --panel. The comparison itself is for "
           "seeing what differs between the healthy and the affected sample.")
