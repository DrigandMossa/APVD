"""Species libraries: pigmentation loci, their genotypes, and delivery notes.

Each locus maps a genotype to a state key that the analysis uses, plus plain-language
text.  Genotype strings are matched case-insensitively and a dash means "any second
allele", so "Em/-" matches "Em/E", "Em/e" and "Em/Em".
"""

from typing import Dict, List, Optional, Tuple


# locus -> (gene, {genotype: (state, effect text)})
DOG_LOCI: Dict[str, Tuple[str, Dict[str, Tuple[str, str]]]] = {
    "E (MC1R)": ("MC1R", {
        "E/E": ("normal", "MC1R works, so hair melanocytes can make eumelanin."),
        "E/e": ("normal", "MC1R works (carrier of e)."),
        "e/e": ("pheomelanin", "No working MC1R in hair melanocytes, so the coat is red or yellow whatever the A and "
                               "K loci say. Skin, nose and eye-rim pigment are unaffected."),
        "Em/-": ("mask", "Melanistic mask: eumelanin on the muzzle regardless of the rest of the coat."),
        "Eg/-": ("grizzle", "Grizzle/domino: a patterned restriction of eumelanin."),
    }),
    "K (CBD103)": ("CBD103", {
        "KB/KB": ("dominant_black", "Dominant black: CBD103 out-competes agouti, so the coat is solid eumelanin."),
        "KB/ky": ("dominant_black", "Dominant black (one copy is enough)."),
        "kbr/-": ("brindle", "Brindle: eumelanin stripes over a pheomelanin base."),
        "ky/ky": ("agouti_expressed", "Agouti is free to act, so the A locus sets the pattern."),
    }),
    "A (ASIP)": ("ASIP", {
        "ay/-": ("pheomelanin", "Sable/fawn: mostly pheomelanin with eumelanin tipping."),
        "aw/-": ("mixed", "Wolf sable: banded hairs, both pigments in one hair."),
        "at/-": ("points", "Tan points: eumelanin body with pheomelanin points."),
        "a/a": ("eumelanin", "Recessive black: no agouti signal, so eumelanin throughout."),
    }),
    "B (TYRP1)": ("TYRP1", {
        "B/B": ("black", "Eumelanin is black."),
        "B/b": ("black", "Eumelanin is black (carrier of b)."),
        "b/b": ("brown", "Liver/chocolate: TYRP1 is non-functional, so eumelanin is brown in coat, nose leather, "
                         "eye rims and footpads, and the iris is usually amber."),
    }),
    "D (MLPH)": ("MLPH", {
        "D/D": ("normal", "Melanosome transport is normal."),
        "D/d": ("normal", "Normal (carrier of dilute)."),
        "d/d": ("dilute", "Dilute (blue or isabella): MLPH is non-functional, so melanosomes clump instead of being "
                          "handed to the hair. Pigment is made but not delivered, which makes this the most "
                          "rescuable pigment defect in the library. Watch for colour-dilution alopecia."),
    }),
    "M (PMEL)": ("PMEL", {
        "m/m": ("normal", "Not merle."),
        "M/m": ("merle", "Merle: patchy dilution of eumelanin from a PMEL insertion."),
        "M/M": ("double_merle", "Double merle: large white areas with a high rate of deafness and eye defects "
                                "(microphthalmia, iris coloboma). Restoring pigment now does not restore hearing "
                                "or eye structure."),
    }),
    "S (MITF)": ("MITF", {
        "S/S": ("normal", "Solid, no white spotting."),
        "S/sp": ("spotting", "Some white: fewer melanocytes reached parts of the skin during development."),
        "sp/sp": ("extensive_white", "Piebald/extreme white: large areas have no melanocytes at all, so no payload "
                                     "that acts inside a melanocyte can colour them."),
    }),
    "C (TYR)": ("TYR", {
        "C/C": ("normal", "Tyrosinase works."),
        "C/c": ("normal", "Tyrosinase works (carrier)."),
        "c/c": ("albino", "Tyrosinase-negative albinism: no melanin anywhere, blue or pink iris, photophobia. "
                          "Listed for completeness: a TYR variant is not an established cause of albinism in "
                          "dogs, and the documented canine oculocutaneous albinism is the SLC45A2 one below, so "
                          "check which gene the panel actually tested."),
    }),
    "SLC45A2": ("SLC45A2", {
        "N/N": ("normal", "No albinism allele."),
        "N/alb": ("normal", "Carrier of the albinism allele."),
        "alb/alb": ("albino", "Oculocutaneous albinism (the Dobermann Z-factor type): very little melanin, light "
                              "iris, sun sensitivity and a raised skin-tumour rate."),
    }),
    "ALX4 (blue eye)": ("ALX4", {
        "N/N": ("normal", "No ALX4 duplication."),
        "dup/-": ("blue_eye", "ALX4 duplication: blue eyes without white patterning (seen in Siberian Huskies). "
                              "The iris lacks pigment while the coat is normal."),
    }),
}


CAT_LOCI: Dict[str, Tuple[str, Dict[str, Tuple[str, str]]]] = {
    "A (ASIP)": ("ASIP", {
        "A/A": ("mixed", "Agouti: banded hairs, so the tabby pattern shows."),
        "A/a": ("mixed", "Agouti (carrier of non-agouti)."),
        "a/a": ("eumelanin", "Non-agouti: solid eumelanin, the tabby pattern only visible as ghost markings."),
    }),
    "O (ARHGAP36)": ("ARHGAP36", {
        "o/o": ("normal", "Non-orange female."),
        "o/Y": ("normal", "Non-orange male."),
        "O/O": ("pheomelanin", "Orange female: melanocytes are switched to pheomelanin."),
        "O/Y": ("pheomelanin", "Orange male: melanocytes are switched to pheomelanin. X-linked, which is why most "
                               "orange cats are male."),
        "O/o": ("mosaic", "Tortoiseshell/calico: X-inactivation makes a mosaic of orange and non-orange patches, so "
                          "any treatment lands on a mosaic and the result will be patchy by construction."),
    }),
    "B (TYRP1)": ("TYRP1", {
        "B/B": ("black", "Eumelanin is black."),
        "B/b": ("black", "Eumelanin is black (carrier of chocolate)."),
        "b/b": ("brown", "Chocolate: TYRP1 is non-functional, so eumelanin is brown."),
        "b1/b1": ("cinnamon", "Cinnamon: the weaker TYRP1 allele, a lighter reddish-brown eumelanin. Often "
                              "written b-light; this library accepts bl/bl for the same genotype."),
        "bl/bl": ("cinnamon", "Cinnamon: the weaker TYRP1 allele (the b-light spelling), a lighter reddish-brown "
                              "eumelanin."),
        "b/b1": ("brown", "Chocolate: b is dominant over the cinnamon allele, so eumelanin is brown."),
        "b/bl": ("brown", "Chocolate: b is dominant over the cinnamon allele, so eumelanin is brown."),
    }),
    "C (TYR)": ("TYR", {
        "C/C": ("normal", "Tyrosinase works everywhere."),
        "C/cs": ("normal", "Full colour, carrier of colourpoint."),
        "cs/cs": ("colorpoint", "Colourpoint (Siamese): a temperature-sensitive tyrosinase that only works in the "
                                "cooler extremities, so the body is pale and the points are coloured. The iris is "
                                "blue. A working TYR copy would colour the warm body too, and it would not be "
                                "reversible."),
        "cb/cb": ("sepia", "Burmese/sepia: a partly active tyrosinase, so the whole cat is a muted brown."),
        "cb/cs": ("mink", "Mink: intermediate between sepia and colourpoint."),
        "c/c": ("albino", "Blue-eyed albinism: no tyrosinase activity, no melanin, photophobia."),
    }),
    "D (MLPH)": ("MLPH", {
        "D/D": ("normal", "Melanosome transport is normal."),
        "D/d": ("normal", "Normal (carrier of dilute)."),
        "d/d": ("dilute", "Dilute: black becomes blue and orange becomes cream, because MLPH cannot hand "
                          "melanosomes over. Pigment is made but not delivered, so this is the most rescuable "
                          "pigment defect in the library."),
    }),
    "W (KIT)": ("KIT", {
        "w/w": ("normal", "No white from KIT."),
        "ws/w": ("spotting", "White spotting (bicolour): parts of the skin have no melanocytes."),
        "ws/ws": ("extensive_white", "High white (van-type): large areas have no melanocytes at all."),
        "W/-": ("dominant_white", "Dominant white: the whole coat is white because melanoblasts never arrived, often "
                                  "with one or two blue eyes and a high rate of congenital deafness. There is no "
                                  "melanocyte to transduce in the white areas, and restoring pigment does not "
                                  "restore hearing."),
    }),
    "E (MC1R)": ("MC1R", {
        "E/E": ("normal", "MC1R works."),
        "E/e": ("normal", "MC1R works (carrier of amber)."),
        "e/e": ("pheomelanin", "Amber (Norwegian Forest Cat): no working MC1R, so the coat turns reddish while the "
                               "nose and paw pads stay dark."),
    }),
}


# compartment -> (what makes the pigment, how it is reached, how long it lasts)
DELIVERY = {
    "coat": ("Hair-bulb melanocytes, refilled from melanocyte stem cells in the bulge at every hair cycle.",
             "Intradermal injection into the target patch, or a microneedle array; anagen skin takes up far more "
             "than telogen skin, so time it to the hair cycle (and remember cats and dogs cycle regionally).",
             "A non-integrating vector colours the hairs growing now and is lost at the next cycle. A lasting change "
             "needs the stem cell, and that also makes it irreversible."),
    "skin": ("Epidermal melanocytes in the basal layer, which hand melanosomes to keratinocytes.",
             "Intradermal injection; nose leather and footpads are small, well-defined targets and are the usual "
             "clinical ones (solar damage of an unpigmented nasal planum).",
             "Basal melanocytes turn over slowly, so an episomal vector can hold for months; the pigment itself is "
             "carried away as the epidermis sheds and has to be replaced continuously."),
    "iris": ("Iris stromal melanocytes (and the posterior epithelium), which are post-mitotic and long-lived.",
             "Intracameral or intrastromal injection under general anaesthesia, by an ophthalmologist.",
             "Post-mitotic cells keep an episome, so one dose can last for the life of the animal. That also means "
             "a complication lasts for the life of the animal: uveitis, pigment dispersion into the outflow pathway "
             "and glaucoma, cataract, or loss of sight."),
}


SPECIES: Dict[str, Dict[str, object]] = {
    "dog": dict(name="Dog (Canis familiaris)", loci=DOG_LOCI, build="CanFam4",
                note="Dog coat colour is set mainly by the E (MC1R), K (CBD103) and A (ASIP) loci deciding which "
                     "pigment is made, then B (TYRP1) and D (MLPH) deciding what that pigment looks like."),
    "cat": dict(name="Cat (Felis catus)", loci=CAT_LOCI, build="FelCat9",
                note="Cat coat colour is set mainly by O (ARHGAP36, X-linked) and A (ASIP) deciding which pigment is "
                     "made, then B (TYRP1), C (TYR) and D (MLPH) deciding what it looks like."),
}


# What the user wants to change.  The advice rules key off these.
WANTS = {
    "darker": "Darker: more eumelanin",
    "black": "Black eumelanin",
    "brown": "Brown eumelanin",
    "red": "Red or yellow (pheomelanin)",
    "lighter": "Lighter overall",
    "undilute": "Full colour instead of dilute",
    "skin": "Pigment in unpigmented skin, nose leather or footpads",
    "iris": "Darker iris",
}

WANT_CHOICES = list(WANTS)


def species_loci(species: str) -> Dict[str, Tuple[str, Dict[str, Tuple[str, str]]]]:
    if species not in SPECIES:
        raise ValueError("Unknown species %r. Choose from: %s" % (species, ", ".join(SPECIES)))
    return SPECIES[species]["loci"]          # type: ignore[return-value]


def match_locus(species: str, name: str) -> Optional[str]:
    """Find a library locus from a panel label: 'B', 'b locus', 'TYRP1' and 'B (TYRP1)' all match."""
    loci = species_loci(species)
    text = name.strip().lower().replace("locus", "").replace("_", " ").strip()
    text = text.rstrip(":").strip()
    for key, (gene, _g) in loci.items():
        short = key.split(" (")[0].lower()
        if text in (key.lower(), short, gene.lower()):
            return key
    for key, (gene, _g) in loci.items():
        if text and (text in key.lower() or text in gene.lower()):
            return key
    return None


def match_genotype(species: str, locus: str, genotype: str) -> Optional[Tuple[str, str, str]]:
    """Return (library genotype, state, effect) for a genotype string, or None.

    Allele case carries the meaning in coat-colour genetics ('B/B' is not 'b/b'), so
    matching is case-sensitive.  A case-insensitive match is accepted only as a last
    resort, and only when it is unambiguous.
    """
    _gene, table = species_loci(species)[locus]
    raw = genotype.strip().replace(" ", "")
    if not raw:
        return None
    candidates = [raw]
    parts = raw.split("/")
    if len(parts) == 2 and parts[0] != parts[1]:
        candidates.append("%s/%s" % (parts[1], parts[0]))     # e/E for E/e
    for form in candidates:                                   # exact, case-sensitive
        if form in table:
            state, effect = table[form]
            return form, state, effect
    for form in candidates:                                   # '/-' means any second allele
        first = form.split("/")[0]
        key = first + "/-"
        if key in table:
            state, effect = table[key]
            return key, state, effect
    lowered = [k for k in table if k.lower() == raw.lower()]
    if len(lowered) == 1:
        key = lowered[0]
        state, effect = table[key]
        return key, state, effect
    return None


def locus_genotypes(species: str, locus: str) -> List[str]:
    return list(species_loci(species)[locus][1])
