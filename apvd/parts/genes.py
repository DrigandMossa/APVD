"""Gene library: typical ORF length (bp, without the stop codon) and a short note.

Lengths are typical mammalian coding-sequence lengths, rounded, for sizing a cassette.
Use the dog (CanFam) or cat (FelCat) orthologue of the species you are treating: a human
or mouse ORF works in vitro but is a foreign protein in a dog or a cat and can be cleared
by an immune response.
"""

from typing import Dict, Tuple


GENES: Dict[str, Tuple[int, str]] = {
    "Custom": (1000, ""),

    # ---- melanin synthesis (the melanosome enzymes) ----
    "TYR": (1587, "Tyrosinase: the rate-limiting enzyme of melanin synthesis and the gene behind albinism and the "
                  "cat colourpoint (cs) allele. Raising it darkens pigmented cells; it cannot make pigment in a cell "
                  "with no melanosomes."),
    "TYRP1": (1611, "TYRP1: eumelanin is brown instead of black when it is lost (dog b/b liver, cat b chocolate). "
                    "Supplying the working allele shifts brown eumelanin towards black, including nose and eye rims."),
    "DCT": (1557, "DCT (TYRP2, dopachrome tautomerase): a melanosomal enzyme that shifts the pathway towards "
                  "eumelanin and lowers the reactive intermediates."),
    "PMEL": (1983, "PMEL (SILV): builds the fibrillar matrix that melanin is laid down on. The dog merle allele is a "
                   "SINE insertion here. A large ORF for AAV."),
    "OCA2": (2514, "OCA2 (P protein): melanosome acidification; loss gives oculocutaneous albinism type 2 and is a "
                   "main driver of light iris colour. Too large for AAV with most promoters."),
    "SLC45A2": (1590, "SLC45A2 (MATP): melanosome pH; loss causes albinism in dogs (Dobermann Z-factor) and dilutes "
                      "coat and iris in many species."),
    "SLC24A5": (1500, "SLC24A5: melanosome calcium exchange; a major pigment-intensity gene."),
    "MFSD12": (1350, "MFSD12: lowers eumelanin when lost; it acts on cysteine delivery and shifts the "
                     "eumelanin/pheomelanin balance."),

    # ---- the eumelanin / pheomelanin switch (MC1R signalling) ----
    "MC1R": (951, "MC1R: the receptor that switches hair melanocytes to eumelanin. A dog e/e (red/yellow) or cat "
                  "amber (e) animal has a non-functional receptor; supplying the working allele restores the switch. "
                  "A constitutively active variant forces it, which also means permanent cAMP signalling."),
    "POMC": (801, "POMC: cleaved to alpha-MSH, the MC1R agonist. Secreted, so a keratinocyte (K14) promoter can "
                  "drive it and act on neighbouring melanocytes, but it also acts systemically if it leaks."),
    "ASIP": (396, "ASIP (agouti): secreted MC1R antagonist. Raising it switches melanocytes to pheomelanin, which "
                  "lightens black to red/yellow; this is the main 'lighten without killing pigment' payload."),
    "AGRP": (396, "AGRP: ASIP's paralogue, also an MC1R antagonist. Central appetite effects make it a poor choice "
                  "for anything that can reach the circulation."),
    "CBD103": (216, "CBD103 (canine beta-defensin 103, the dog K locus): an MC1R agonist that out-competes ASIP and "
                    "makes dominant black. Small, dog-specific, and the most compact way to push eumelanin."),
    "CORIN": (3126, "CORIN: a protease that modifies agouti signalling; loss darkens. Large ORF."),
    "ARHGAP36": (1641, "ARHGAP36: the sex-linked orange (O) gene in cats, identified in 2025. The orange allele "
                       "raises its expression in melanocytes and shifts them to pheomelanin. Cat-specific; the "
                       "evidence is new, so treat any design around it as exploratory."),

    # ---- melanosome transport (the dilution genes) ----
    "MLPH": (1770, "MLPH (melanophilin): the dog and cat D locus. d/d (blue, isabella, lilac, cream) is a transport "
                   "defect, not a synthesis defect: pigment is made but clumps near the nucleus. Supplying MLPH is "
                   "the cleanest pigment rescue in this library, because the melanocyte is otherwise normal."),
    "RAB27A": (663, "RAB27A: the other melanosome-transport gene; loss gives a dilute coat with immune problems "
                    "(Griscelli type 2 in people). Small ORF."),
    "MYO5A": (5565, "MYO5A: the motor of the same transport step. Too large for AAV and difficult for lentivirus; "
                    "listed so the capacity check can show why."),

    # ---- melanocyte development, survival and migration (white patterning) ----
    "MITF": (1257, "MITF-M: the master melanocyte transcription factor and the dog S (white spotting) locus. It is "
                   "also a melanoma driver. Raising it is the strongest way to force pigment and the riskiest."),
    "KIT": (2928, "KIT: the receptor behind cat dominant white and white spotting (W, ws). A proto-oncogene; raising "
                  "it in melanocytes is an oncogenic risk."),
    "KITLG": (819, "KITLG (SCF, KIT ligand): secreted survival and migration signal for melanocytes. From a K14 "
                   "promoter it recruits and keeps melanocytes in skin that has few. Also a mast-cell growth factor, "
                   "so expect local inflammation."),
    "EDNRB": (1326, "EDNRB: melanoblast migration receptor; loss gives white patterning with megacolon in several "
                    "species."),
    "EDN3": (714, "EDN3: the secreted ligand for EDNRB; it drives melanoblast proliferation and migration. Used from "
                  "a keratinocyte promoter to repopulate unpigmented skin."),
    "SOX10": (1398, "SOX10: melanocyte lineage transcription factor, works with MITF. Also a melanoma dependency."),
    "PAX3": (1437, "PAX3: melanocyte development; mutations give Waardenburg-type white forelock and deafness."),
}


# Payloads that are secreted and therefore get a signal peptide in the cassette, and can
# act on cells that were never transduced (and on the rest of the animal if they leak).
SECRETED = {"POMC", "ASIP", "AGRP", "CBD103", "KITLG", "EDN3"}

# Payloads whose main job is to raise melanocyte proliferation or survival.  Every design
# that uses one gets an oncogenic-risk message.
PROLIFERATIVE = {"MITF", "KIT", "KITLG", "SOX10", "PAX3", "EDN3", "EDNRB"}
