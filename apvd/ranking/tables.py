"""Fixed tables behind the ranking: capacities, criteria weights, layouts and the rule text."""

# Capacity lives in the part library, because the design checks use it too: one source,
# so a cassette cannot be "fine" to the builder and unpackageable to the ranking.
from ..parts.elements import CAPACITY, LENTI_HARD_LIMIT          # noqa: F401  (re-exported)


RANKED_VECTORS = ["aav", "lenti"]

VECTOR_SHORT = {"aav": "AAV", "lenti": "Lenti"}

VECTOR_LABEL = {"aav": "AAV", "lenti": "Lentivirus"}

COMPARTMENT_CHOICES = ["Not specified", "Coat", "Skin", "Iris"]

# Strategies whose target compartment is fixed by what they do, so the ranking assumes it.
COMPARTMENT_BY_STRATEGY = {"skin": "skin", "iris": "iris", "eumel": "coat", "pheo": "coat", "resc": "coat"}

CRITERIA = [("capacity", "Packaging capacity", 30), ("compartment", "Target compartment", 25),
            ("expression", "Cell-type restriction and strength", 20),
            ("insert", "Insert vs vector genome", 15), ("safety", "Vector safety profile", 10)]

HOW_SCORES_WORK = ("How the score works: packaging capacity 30 + target compartment 25 + cell-type restriction and "
                   "strength 20 + insert vs vector genome 15 + vector safety profile 10 = 100. Options that exceed "
                   "their vector's capacity score 0 and rank after those that fit, closest fit first. Ties keep the "
                   "layouts in a fixed order (melanocyte-restricted, full melanocyte, keratinocyte, strong, compact), "
                   "then the smaller cassette, then the vector name. Each option is a complete prebuilt vector that "
                   "has already been modified where the part library allows (see its Modifications), and the scores "
                   "are for the modified vector. The scores rank the options generated here against each other using "
                   "these rules; a high score means the best fit among them, not a prediction of titer, of how much "
                   "pigment you will get, or of whether the work should be done at all. Nothing in the score rewards "
                   "a cosmetic goal.")

ARRANGEMENTS = {
    "melspec": dict(label="compact melanocyte promoter", promoter="TYRmin", wpre=True),
    "melfull": dict(label="full tyrosinase promoter/enhancer", promoter="TYR", wpre=True),
    "kerat": dict(label="keratinocyte promoter, secreted payload", promoter="K14min", wpre=True),
    "strong": dict(label="strong constitutive promoter", promoter="EF1a", wpre=True),
    "compact": dict(label="compact constitutive promoter, no WPRE", promoter="EFS", wpre=False),
    "standard": dict(label="U6 hairpin cassette", promoter=None, wpre=None),
}

ARRANGEMENT_ORDER = ["melspec", "melfull", "kerat", "strong", "compact", "standard"]

ARRANGEMENTS_BY_STRATEGY = {
    "eumel": ["melspec", "melfull", "compact"],
    "pheo": ["kerat", "melspec", "compact"],
    "resc": ["melfull", "melspec", "compact"],
    "skin": ["melspec", "kerat", "compact"],
    "iris": ["melspec", "melfull", "compact"],
    "model": ["strong", "compact"],
    "guide": ["standard"],
}

STRENGTH_WORD = {1: "weak", 2: "moderate", 3: "strong"}

PROMOTER_TRAITS = {
    "TYR": dict(strength=3, melanocyte=True, keratinocyte=False),
    "TYRmin": dict(strength=2, melanocyte=True, keratinocyte=False),
    "TYRP1": dict(strength=2, melanocyte=True, keratinocyte=False),
    "DCT": dict(strength=2, melanocyte=True, keratinocyte=False),
    "MITF-M": dict(strength=2, melanocyte=True, keratinocyte=False),
    "K14": dict(strength=3, melanocyte=False, keratinocyte=True),
    "K14min": dict(strength=2, melanocyte=False, keratinocyte=True),
    "EF1a": dict(strength=3, melanocyte=False, keratinocyte=False),
    "EFS": dict(strength=2, melanocyte=False, keratinocyte=False),
    "CMV": dict(strength=3, melanocyte=False, keratinocyte=False),
    "CAG": dict(strength=3, melanocyte=False, keratinocyte=False),
    "PGK": dict(strength=2, melanocyte=False, keratinocyte=False),
    "UbC": dict(strength=2, melanocyte=False, keratinocyte=False),
}

# strategy -> (restriction need 0-2, strength need 1-3, why)
STRATEGY_NEEDS = {
    "eumel": (2, 2, "Forcing eumelanin means raising melanocortin signalling, which is only wanted inside pigment "
                    "cells; moderate expression is enough because the switch is a threshold, not a dose."),
    "pheo": (2, 2, "A secreted MC1R antagonist should be made in skin and nowhere else, because the same peptide "
                   "family acts on appetite receptors if it reaches the circulation."),
    "resc": (2, 3, "A rescue has to make enough of the missing protein inside the melanocyte to restore the step, so "
                   "it needs both restriction and strength."),
    "skin": (2, 2, "Expression should stay in the skin compartment being treated; a pigment enzyme loose in "
                   "fibroblasts makes reactive intermediates and no pigment."),
    "iris": (2, 2, "An intraocular dose should express in iris pigment cells only. Expression in the trabecular "
                   "meshwork or the lens is how cosmetic iris procedures cause glaucoma and cataract."),
    "model": (0, 3, "A research model needs strong, reliable expression in culture; cell-type restriction is not "
                    "needed and often gets in the way."),
}

COMPARTMENT_FIT = {
    "coat": {
        "lenti": (25, "survives the hair cycle",
                  "Hair colour is remade at every hair cycle from melanocyte stem cells. Lentivirus integrates, so "
                  "a transduced stem cell passes the payload to the melanocytes it makes and the colour change "
                  "holds. That is also what makes it irreversible."),
        "aav": (10, "episome lost at the next cycle",
                "AAV stays episomal, so it colours the hairs growing now and is diluted out as follicular "
                "melanocytes are replaced. Reversible, which can be an advantage, but expect fading over one or two "
                "hair cycles.")},
    "skin": {
        "lenti": (21, "holds in basal melanocytes",
                  "Basal melanocytes divide slowly; integration keeps the payload in the daughter cells, so skin "
                  "and nose-leather pigment holds for longer."),
        "aav": (17, "months, then fades",
                "Basal melanocytes turn over slowly, so an episome can hold for months. Repeat dosing is possible "
                "but anti-capsid antibodies after the first dose usually block it.")},
    "iris": {
        "aav": (25, "post-mitotic cells keep the episome",
                "Iris stromal melanocytes do not divide, so an episomal AAV genome is not diluted and one dose can "
                "last for the life of the animal. AAV is also the only one of the two with a real intraocular "
                "safety record."),
        "lenti": (9, "integrates with no benefit",
                  "There is no dividing cell to keep up with in the iris, so integration adds permanent "
                  "insertional-mutagenesis risk for nothing. Intraocular lentivirus also raises more inflammation.")},
    "unspecified": {
        "aav": (17, "not specified", "No target compartment is set, so both vectors get the same points here. "
                                     "Choose coat, skin or iris to separate them."),
        "lenti": (17, "not specified", "No target compartment is set, so both vectors get the same points here. "
                                       "Choose coat, skin or iris to separate them.")},
}

SAFETY = {"aav": (10, "mostly episomal", "AAV genomes mostly stay as episomes and rarely integrate, so the "
                                         "insertional-mutagenesis risk is low."),
          "lenti": (5, "integrates in a melanocyte", "Lentivirus integrates into the host genome. A "
                                                     "self-inactivating (dU3) LTR, which this design uses, lowers "
                                                     "but does not remove the insertional-mutagenesis risk, and here "
                                                     "that risk sits in the melanocyte lineage, which is the lineage "
                                                     "that becomes melanoma.")}

VECTOR_NOTES = {
    "aav": ["Capsid choice decides which skin or eye cells are reached; AAV1, AAV6 and AAV8 are the usual starting "
            "points for skin, AAV2 and AAV8 for the anterior segment. None of that is modelled here.",
            "Pre-existing anti-AAV antibodies are common in dogs and cats and can block a first dose; they almost "
            "always block a second one, so plan for one shot per capsid.",
            "Self-complementary AAV roughly halves the capacity (not modelled here)."],
    "lenti": ["Production needs packaging plasmids and biosafety approval.",
              "Integration sites cannot be controlled, so an integrating vector in a companion animal needs a "
              "long follow-up plan, not just a colour photograph.",
              "Vector shedding matters in an animal that lives with people; include shedding sampling."],
}

WPRE_NOTE = ("In a published AAV comparison, the 247 bp short WPRE kept about 83% of the full element's expression "
             "(a difference the authors did not find significant), so a little enhancement is traded for space "
             "(Choi et al. 2014, Mol Brain 7:17; neuron data, so skin and iris may differ).")
