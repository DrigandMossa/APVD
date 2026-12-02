"""Pigmentation strategies: the genes they offer, their defaults and their guidance.

`cosmetic_only` marks a strategy with no veterinary indication behind it: the designer
still builds it, but the welfare messages say so and the ranking gives it nothing.
"""


STRATEGIES = {
    "eumel": dict(name="Switch to eumelanin (darken)",
                  genes=["CBD103", "MC1R", "POMC", "TYR", "DCT", "Custom"],
                  promoter="TYRmin", marker="none", compartment="coat", cosmetic_only=True,
                  tip="Pushes MC1R signalling so melanocytes make black/brown eumelanin instead of red/yellow "
                      "pheomelanin. CBD103 (dog) is the most compact agonist; MC1R replacement only works in an "
                      "animal whose own receptor is broken (dog e/e, cat amber). Continuous cAMP signalling in "
                      "melanocytes is a long-term risk, so plan a tumour read-out."),
    "pheo": dict(name="Switch to pheomelanin (lighten to red or yellow)",
                 genes=["ASIP", "AGRP", "Custom"],
                 promoter="K14min", marker="none", compartment="coat", cosmetic_only=True,
                 tip="Secreted ASIP blocks MC1R, so melanocytes keep working but make pheomelanin. It lightens "
                     "without killing pigment cells, which is safer than knocking tyrosinase down. ASIP and AGRP "
                     "also act on MC4R in the brain if they reach the circulation, so keep the dose local and watch "
                     "body weight."),
    "resc": dict(name="Rescue a pigment-gene loss",
                 genes=["MLPH", "TYRP1", "TYR", "SLC45A2", "OCA2", "RAB27A", "SLC24A5", "Custom"],
                 promoter="TYR", marker="none", compartment="coat", cosmetic_only=False,
                 tip="Supplies the working copy of the gene the animal lacks: MLPH for dilute (d/d), TYRP1 for "
                     "brown/chocolate (b/b), TYR or SLC45A2 for albinism. Dilute rescue is the cleanest case, "
                     "because the melanocyte is normal apart from the transport step. Match the orthologue to the "
                     "species or expect an immune response to the new protein."),
    "skin": dict(name="Pigment unpigmented skin, nose leather or footpads",
                 genes=["TYR", "KITLG", "EDN3", "POMC", "MITF", "Custom"],
                 promoter="TYRmin", marker="none", compartment="skin", cosmetic_only=False,
                 tip="The one group with a real veterinary indication: an unpigmented nasal planum that keeps "
                     "getting solar dermatitis, or depigmented skin with sun damage. If melanocytes are present "
                     "but quiet, drive TYR in them; if the area never had melanocytes (piebald, dominant white), "
                     "no melanocyte payload can work and you need a secreted recruiter (KITLG, EDN3) from "
                     "keratinocytes, which is far more speculative and inflammatory. The default promoter is the "
                     "melanocyte one, because the default payload acts inside the melanocyte; switch to K14 or "
                     "K14min only together with a secreted payload."),
    "iris": dict(name="Darken the iris",
                 genes=["TYR", "OCA2", "TYRP1", "DCT", "Custom"],
                 promoter="TYRmin", marker="none", compartment="iris", cosmetic_only=True,
                 tip="Iris stromal melanocytes are post-mitotic, so AAV expression there can last for life; that is "
                     "the attraction and the problem. Intracameral injection risks uveitis, pigment dispersion into "
                     "the outflow pathway with glaucoma, and sight loss. Only defensible when hypopigmentation "
                     "itself causes photophobia or ocular disease."),
    "guide": dict(name="Knock down or edit a pigment gene",
                  genes=["TYR", "ASIP", "TYRP1", "MC1R", "ARHGAP36", "MLPH", "Custom"],
                  promoter="EF1a", marker="Puro", compartment="coat", cosmetic_only=True,
                  tip="U6-driven shRNA (knock down) or sgRNA (edit). Knocking TYR down lightens the coat; knocking "
                      "ASIP down darkens it. Editing is permanent and off-target edits in a companion animal cannot "
                      "be undone, so shRNA is the safer research tool."),
    "model": dict(name="Pigmentation research model (research use)",
                  genes=["TYR", "MITF", "MLPH", "TYRP1", "ASIP", "KITLG", "SOX10", "Custom"],
                  promoter="EF1a", marker="Puro", compartment="coat", cosmetic_only=False,
                  tip="Expression in cultured melanocytes or melanoblasts, or in a laboratory animal protocol, to "
                      "study the pathway rather than to change an owned animal. This is not a therapeutic design."),
}


# Strategies that are aimed at a clinical problem rather than appearance.
CLINICAL = {"resc", "skin"}
