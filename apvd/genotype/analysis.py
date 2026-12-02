"""Turn panel genotypes into a predicted pigment phenotype, compartment by compartment.

The rules follow published coat-colour genetics for the dog and the cat.  They describe
what the genotype is expected to look like; they are not a measurement, and a real animal
can carry modifiers that are not on any panel.
"""

from typing import Dict, List, Optional, Tuple

from ..model import LocusCall, PigmentResult
from ..parts.species import SPECIES, match_genotype, match_locus, species_loci


def _state(calls: List[LocusCall], locus: str) -> Optional[str]:
    """The state called at one locus, by its short name ('B') or its full key.

    Both spellings have to work: most callers pass the short name, but a locus whose
    short name is not a single letter is easier to read in full, and comparing only the
    stripped prefix silently missed those.
    """
    want = locus.strip().lower()
    for c in calls:
        key = c.locus.lower()
        if want in (key, key.split(" (")[0]):
            return c.state
    return None


def analyze_pigment(rows: List[Tuple[str, str]], species: str, animal: str = "",
                    notes: Optional[List[str]] = None) -> PigmentResult:
    """Build a PigmentResult from (locus, genotype) rows."""
    if species not in SPECIES:
        raise ValueError("Unknown species %r. Choose dog or cat." % species)
    loci = species_loci(species)
    notes = list(notes or [])
    calls: List[LocusCall] = []
    seen: Dict[str, bool] = {}
    for raw_locus, raw_geno in rows:
        key = match_locus(species, raw_locus)
        if key is None:
            notes.append("Locus %r is not in the %s library and was ignored. Known loci: %s."
                         % (raw_locus, species, ", ".join(loci)))
            continue
        if key in seen:
            notes.append("Locus %s appears more than once; the first row was used." % key)
            continue
        seen[key] = True
        gene = loci[key][0]
        hit = match_genotype(species, key, raw_geno)
        if hit is None:
            calls.append(LocusCall(key, gene, raw_geno.strip(), "Genotype not recognised for this locus; known "
                                   "genotypes: %s." % ", ".join(loci[key][1]), "unknown", False))
            notes.append("Genotype %r at %s was not recognised, so it does not affect the prediction."
                         % (raw_geno.strip(), key))
            continue
        lib, state, effect = hit
        calls.append(LocusCall(key, gene, lib, effect, state, True))
    if not calls:
        raise ValueError("No locus in the panel matched the %s library. Known loci: %s." % (species, ", ".join(loci)))

    findings: List[Tuple[str, str]] = []
    for c in calls:
        if c.known and c.state not in ("normal",):
            findings.append(("%s = %s" % (c.locus, c.genotype), c.effect))

    tyr = _state(calls, "C") or "normal"
    slc45a2 = _state(calls, "SLC45A2") or "normal"
    albino = "albino" in (tyr, slc45a2)
    # Which gene is broken decides what a rescue should supply: a TYR-albino animal has
    # intact SLC45A2 and the other way round, so naming the wrong one is a design that
    # cannot work.
    albino_gene = "TYR" if tyr == "albino" else ("SLC45A2" if slc45a2 == "albino" else "")
    dilute = _state(calls, "D") == "dilute"
    eumelanin = {"brown": "brown", "cinnamon": "cinnamon"}.get(_state(calls, "B") or "black", "black")

    # which pigment the hair melanocytes make
    if species == "dog":
        e, k, a = _state(calls, "E"), _state(calls, "K"), _state(calls, "A")
        if e == "pheomelanin":
            ptype = "pheomelanin"
        elif k in ("dominant_black",):
            ptype = "eumelanin"
        elif k == "brindle":
            ptype = "mixed"
        elif a in ("pheomelanin",):
            ptype = "pheomelanin"
        elif a in ("points", "mixed"):
            # tan points is eumelanin on the body with pheomelanin points, and a banded
            # hair carries both: either way the coat holds both pigments.
            ptype = "mixed"
        elif a == "eumelanin":
            ptype = "eumelanin"
        else:
            ptype = "eumelanin"
        white = {"spotting": "spotting", "extensive_white": "extensive"}.get(_state(calls, "S") or "", "none")
        merle = _state(calls, "M")
        blue_eyed = albino or merle == "double_merle" or _state(calls, "ALX4 (blue eye)") == "blue_eye"
    else:
        o, a, e = _state(calls, "O"), _state(calls, "A"), _state(calls, "E")
        if o == "pheomelanin" or e == "pheomelanin":
            ptype = "pheomelanin"
        elif o == "mosaic":
            ptype = "mosaic"
        elif a == "eumelanin":
            ptype = "eumelanin"
        elif a == "mixed":
            ptype = "mixed"
        else:
            ptype = "eumelanin"
        w = _state(calls, "W")
        white = {"spotting": "spotting", "extensive_white": "extensive", "dominant_white": "extensive"}.get(w or "",
                                                                                                            "none")
        merle = None
        blue_eyed = albino or w == "dominant_white" or tyr in ("colorpoint",)

    if albino:
        ptype = "none"

    # ---- compartment descriptions --------------------------------------
    pigment_word = {"eumelanin": "%s eumelanin" % eumelanin, "pheomelanin": "red or yellow pheomelanin",
                    "mixed": "both pigments (banded or patterned hairs), eumelanin part %s" % eumelanin,
                    "mosaic": "a mosaic of orange and %s patches" % eumelanin,
                    "none": "no melanin"}[ptype]
    coat = pigment_word
    if dilute and ptype != "none":
        coat += ", diluted (melanosomes are made but not handed to the hair)"
    if white != "none":
        coat += ", with %s white where no melanocytes are present" % ("some" if white == "spotting" else "extensive")
    if merle in ("merle", "double_merle"):
        coat += ", merle patterning"
    if tyr == "colorpoint":
        coat += ", restricted to the cool extremities (colourpoint)"
    elif tyr == "sepia":
        coat += ", muted overall (sepia)"
    elif tyr == "mink":
        coat += ", intermediate (mink)"

    if albino:
        skin = "unpigmented: nose leather, eye rims and footpads are pink, with sun sensitivity"
    elif eumelanin == "brown":
        skin = "brown nose leather, eye rims and footpads (TYRP1), not black"
    elif eumelanin == "cinnamon":
        skin = "light reddish-brown nose leather and footpads"
    else:
        skin = "normally pigmented nose leather, eye rims and footpads"
    if dilute and not albino:
        skin += "; dilute animals have correspondingly lighter skin pigment"
    if white in ("spotting", "extensive") and not albino:
        skin += "; unpigmented skin under the white areas has no melanocytes at all and is the part at risk of "\
                "solar damage"

    if albino:
        iris = "pale blue or pink, with photophobia"
    elif blue_eyed:
        iris = "blue (no iris stromal melanin), from the white or colourpoint genotype rather than from the coat"
    elif merle in ("merle", "double_merle"):
        iris = ("often blue or partly blue: merle removes iris pigment patchily, so one eye, both, or part of "
                "one can be blue")
    elif eumelanin == "brown":
        iris = "usually amber or light brown, because the same TYRP1 loss lightens iris melanin"
    elif dilute:
        iris = "usually lighter than a full-colour animal of the same breed"
    else:
        iris = "pigmented (usually brown)"

    # ---- findings that point at a design -------------------------------
    if dilute:
        findings.append(("Dilute is a transport defect, not a synthesis defect",
                         "The melanocyte makes normal pigment and only the hand-over to the hair fails, so "
                         "restoring MLPH restores colour without driving the synthesis pathway. This is the most "
                         "defensible pigment rescue in the library."))
    if eumelanin in ("brown", "cinnamon"):
        findings.append(("Eumelanin is %s because TYRP1 is not working" % eumelanin,
                         "Supplying a working TYRP1 shifts eumelanin towards black in coat, nose leather, eye rims "
                         "and footpads together, because they all use the same enzyme."))
    if ptype == "pheomelanin":
        findings.append(("Hair melanocytes are switched to pheomelanin",
                         "Nothing is broken in the melanin machinery: the switch is set to red/yellow. An MC1R "
                         "agonist (CBD103 in the dog) or a working MC1R where the receptor is the broken part will "
                         "move it to eumelanin. Skin and nose pigment are already eumelanin and will not change."))
    if ptype == "mosaic":
        findings.append(("Tortoiseshell: the coat is already a mosaic",
                         "X-inactivation makes the orange and non-orange patches, so any treatment lands on a "
                         "mosaic and the result will be patchy by construction. Do not plan for an even colour."))
    if white != "none":
        findings.append(("White areas have no melanocytes",
                         "No payload that works inside a melanocyte can colour skin or hair that has no melanocyte. "
                         "Only a secreted recruiter (KITLG, EDN3) from keratinocytes could, and that is speculative "
                         "and inflammatory. If this animal is white-patterned or dominant white, check its hearing "
                         "before anything else."))
    if albino:
        findings.append(("No melanin anywhere, from %s" % albino_gene,
                         "Every compartment is affected, and the eye is the one with a medical problem "
                         "(photophobia, light-induced retinal stress) rather than the coat. A rescue has to supply "
                         "%s, the gene this panel implicates: the other albinism genes are intact in this animal, "
                         "so supplying one of those would change nothing. Restoring pigment in sun-exposed skin is "
                         "a sun-protection argument; the iris and retina are a different and much harder target."
                         % albino_gene))
    if tyr == "colorpoint":
        findings.append(("Colourpoint tyrosinase is temperature-sensitive, not absent",
                         "A constitutive working TYR copy would pigment the warm body too and remove the pattern "
                         "permanently. There is no clinical reason to do it."))
    if merle == "double_merle":
        findings.append(("Double merle: deafness and eye defects are likely",
                         "These are developmental and are not reversed by restoring pigment now. Hearing and "
                         "ophthalmic assessment come before any pigment work."))

    return PigmentResult(animal=animal, species=species, calls=calls, coat=coat, skin=skin, iris=iris,
                         pigment_type=ptype, eumelanin=eumelanin if ptype != "none" else "none", dilute=dilute,
                         albino_gene=albino_gene, white=white, blue_eyed=bool(blue_eyed),
                         findings=findings, notes=notes)
