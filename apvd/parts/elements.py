"""Vector element catalogue: promoters, markers, tags, linkers and their lengths.

Lengths are typical values in base pairs.  Elements without a built-in sequence are
written as runs of N until the user supplies a verified sequence.
"""


VECTORS = ["aav", "lenti", "plasmid"]

# Packaging capacity, in base pairs of cassette between the ITRs or LTRs. The design
# checks and the ranking both read these, so the two cannot drift apart and disagree
# about whether a cassette packages.
CAPACITY = {"aav": (4700, "about 4.7 kb between the ITRs"),
            "lenti": (8000, "about 8 kb between the LTRs; titer falls as inserts grow")}
AAV_TIGHT = 4400          # under the limit but close enough to be worth saying so
LENTI_HARD_LIMIT = 1.25   # past this multiple of the LTR ceiling, it will not package

COMPARTMENTS = ["coat", "skin", "iris"]

COMPARTMENT_LABEL = {"coat": "coat (hair follicle melanocytes)",
                     "skin": "skin, nose leather and footpads (epidermal melanocytes)",
                     "iris": "iris (stromal melanocytes)"}

# Promoters.  The melanocyte- and keratinocyte-restricted ones are the point of this
# library: a pigment gene under CMV or EF1a is expressed in every transduced cell type.
PROMOTERS = {"CMV": 508, "EF1a": 1178, "EFS": 212, "CAG": 1733, "PGK": 516, "UbC": 1220,
             "TYR": 2200, "TYRmin": 270, "TYRP1": 1900, "DCT": 1500, "MITF-M": 1100,
             "K14": 2100, "K14min": 700}

# Promoters whose activity is restricted to pigment cells, and the ones restricted to
# keratinocytes (useful for the skin compartment, where the keratinocyte is the partner
# cell that receives melanosomes, not the cell that makes pigment).
MELANOCYTE_SELECTIVE = {"TYR", "TYRmin", "TYRP1", "DCT", "MITF-M"}
KERATINOCYTE_SELECTIVE = {"K14", "K14min"}

PROMOTER_NOTES = {
    "TYR": "Tyrosinase promoter/enhancer: melanocyte-restricted and the usual choice, but large.",
    "TYRmin": "Minimal tyrosinase promoter: melanocyte-restricted and small enough for AAV, at some cost in strength.",
    "TYRP1": "TYRP1 promoter: melanocyte-restricted, active in differentiated melanocytes.",
    "DCT": "DCT (dopachrome tautomerase) promoter: active in melanoblasts as well as mature melanocytes.",
    "MITF-M": "Melanocyte-specific MITF-M promoter: melanocyte-restricted; MITF itself is a melanoma driver, so "
              "use it to drive a payload, not to raise MITF.",
    "K14": "Keratin 14 promoter: basal keratinocytes, not melanocytes. For payloads that act on neighbouring "
           "melanocytes (KITLG, EDN3, POMC).",
    "K14min": "Shortened keratin 14 promoter for AAV.",
    "CMV": "Strong but not cell-type restricted, and it silences over weeks in skin.",
    "EF1a": "Strong and durable in most cell types, not restricted.",
    "EFS": "Short intron-less EF1a core: moderate strength, not restricted, saves about 1 kb.",
    "CAG": "Very strong, not restricted, large.",
    "PGK": "Moderate, not restricted.",
    "UbC": "Moderate and durable, not restricted.",
}

MARKERS = {"none": 0, "EGFP": 720, "mCherry": 711, "Puro": 600, "Neo": 795,
           "Blast": 399, "Hygro": 1026}
POLYA = {"bGH": 225, "SV40": 122, "none": 0}
WPRE_SHORT_LEN = 247          # shortened WPRE ("WPRE3"), Choi et al. 2014, Mol Brain 7:17
RESISTANCE = {"AmpR": 861, "KanR": 816}
TAGS = {"none": "",
        "FLAG3": "GACTACAAAGACCATGACGGTGATTATAAAGATCATGACATCGACTACAAGGATGACGATGACAAG",
        "HA": "TACCCATACGATGTTCCAGATTACGCT",
        "Myc": "GAACAAAAACTCATCTCAGAAGAGGATCTG",
        "His6": "CATCACCATCACCATCAC"}
LINKS = {"P2A": 0, "IRES": 580, "separate PGK promoter": 516}
P2A_SEQ = "GGAAGCGGAGCTACTAACTTCAGCCTGCTGAAGCAGGCTGGAGACGTGGAGGAGAACCCTGGACCT"
SGRNA_SCAFFOLD = "GTTTTAGAGCTAGAAATAGCAAGTTAAAATAAGGCTAGTCCGTTATCAACTTGAAAAAGTGGCACCGAGTCGGTGC"
SHRNA_LOOP = "TTCAAGAGA"

# Signal peptide used when a secreted payload (POMC/alpha-MSH, ASIP, KITLG, EDN3) is built.
SIGNAL_PEPTIDE_LEN = 69


# element kind -> (SVG colour, GenBank feature key)
KINDS = {
    "ltr": ("#6b7f90", "LTR"), "itr": ("#6b7f90", "repeat_region"),
    "pack": ("#9b7bd8", "misc_feature"), "promoter": ("#e8a317", "promoter"),
    "cds": ("#1fa971", "CDS"), "tag": ("#18a5b8", "misc_feature"),
    "marker": ("#e0483f", "CDS"), "reg": ("#7a63d1", "misc_feature"),
    "polya": ("#8497a5", "polyA_signal"), "ori": ("#a7b5c0", "rep_origin"),
    "bact": ("#d6479a", "CDS"), "link": ("#3b82d6", "misc_feature"),
    "stop": ("#c0392b", "misc_feature"), "guide": ("#e56b2f", "misc_feature"),
}
# These elements get their sequence from the insert options (goi, guide) or from the
# built-in library (the rest), so --override cannot apply to them. The signal peptide is
# deliberately NOT here: it is written as N, so it is exactly the kind of placeholder a
# verified sequence should replace.
BUILT_IN_IDS = {"goi", "guide", "kozak", "stop", "tag", "p2a", "term"}
