"""Dataclasses shared across the designer and the genotype analysis."""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple


@dataclass
class Config:
    species: str = "dog"          # dog or cat
    vector: str = "aav"
    strategy: str = "eumel"
    compartment: str = ""         # coat, skin or iris; empty means the strategy's own default
    purpose: str = "research"     # research, clinical or cosmetic (see welfare.py)
    gene: str = ""
    variant: str = ""
    sequence: str = ""            # insert ORF (text, FASTA allowed)
    promoter: Optional[str] = None
    marker: Optional[str] = None
    link: str = "P2A"
    tag: str = "none"
    polya: Optional[str] = None
    resistance: str = "AmpR"
    wpre: Optional[bool] = None
    wpre_short: bool = False      # 247 bp WPRE3 instead of the 589 bp WPRE (saves space in AAV)
    kozak: bool = True
    guide_type: str = "shRNA"
    target: str = ""              # shRNA sense strand or sgRNA protospacer
    name: str = ""
    overrides: Dict[str, str] = field(default_factory=dict)
    basis: str = ""               # why this design was chosen; shown in the summary


@dataclass
class Feature:
    id: str
    name: str
    kind: str
    length: int
    seq: Optional[str] = None
    in_cassette: bool = False
    custom: bool = False
    start: int = 0
    end: int = 0


@dataclass
class Design:
    name: str
    species: str
    vector: str
    strategy: str
    compartment: str
    features: List[Feature]
    seq: str
    messages: List[Tuple[str, str]]   # (level, text); level: error / warn / info
    basis: str = ""

    @property
    def total(self) -> int:
        return len(self.seq)


# ---- genotype analysis ------------------------------------------------------

@dataclass
class LocusCall:
    """One locus from the panel, after it has been matched to the species library."""
    locus: str                # library key, for example "B (TYRP1)"
    gene: str
    genotype: str             # as given, normalised
    effect: str               # what this genotype does to pigment
    state: str                # library state key, for example "brown" or "dilute"
    known: bool               # False when the genotype could not be matched


@dataclass
class PigmentResult:
    """The predicted pigment phenotype of one animal, by compartment."""
    animal: str
    species: str
    calls: List[LocusCall]
    coat: str                 # plain-language description per compartment
    skin: str
    iris: str
    pigment_type: str         # eumelanin, pheomelanin, mixed or none
    eumelanin: str            # black, brown, cinnamon or none
    dilute: bool
    albino_gene: str          # the gene the panel implicates in albinism, "" if none
    white: str                # none, spotting or extensive
    blue_eyed: bool
    findings: List[Tuple[str, str]]   # (headline, detail)
    notes: List[str]

    @property
    def summary(self) -> str:
        return "%s: coat %s; skin %s; iris %s." % (self.species, self.coat, self.skin, self.iris)


@dataclass
class Recommendation:
    strategy: str
    gene: str
    compartment: str
    promoter: Optional[str]
    title: str
    reason: str
    reversible: str = ""      # how (and whether) the change wears off
