"""Welfare, ethics and regulatory text.

Pigmentation has no life-threatening disease to treat in most of the cases this tool
covers, so the reason for the work matters more than usual.  Every report, summary and
window in APVD carries this text, and the ranking never awards points for a purely
cosmetic goal.
"""

from typing import List, Tuple


BIOSAFETY = ("Research design tool. Producing virus requires institutional biosafety approval, work in animals "
             "requires ethics/IACUC (or equivalent) approval, and a veterinary product requires regulatory "
             "authorisation.")

WELFARE = ("Changing an animal's colour for appearance alone gives the animal no medical benefit, and every "
           "procedure here (injection, anaesthesia or sedation, repeat dosing) carries risk that the animal "
           "cannot consent to. Appearance is not a clinical indication.")

PURPOSES = {
    "research": "Laboratory research in an approved animal protocol. The pigment change is the read-out, not a "
                "product.",
    "clinical": "A veterinary indication where pigment itself is the problem: an unpigmented nasal planum with "
                "solar dermatitis or squamous cell carcinoma risk, depigmented skin after injury or "
                "immune-mediated depigmentation, or iris/fundus hypopigmentation causing photophobia.",
    "cosmetic": "Appearance only, with no benefit to the animal. Not scored, not recommended, and in most "
                "jurisdictions not an approvable indication.",
}

PURPOSE_CHOICES = ["research", "clinical", "cosmetic"]


SPECIFIC: List[Tuple[str, str]] = [
    ("Melanocytes and cancer risk",
     "Forcing the melanin pathway means driving proliferation and survival signalling in melanocytes. MITF, KIT, "
     "KITLG and SOX10 are melanoma drivers; raising them, or raising MC1R/cAMP signalling for a long time, is an "
     "oncogenic risk. Dogs and cats both get melanoma, and oral and nail-bed melanoma in dogs is aggressive. "
     "Any design that raises a melanocyte survival or proliferation factor needs a tumour read-out, not just a "
     "colour one."),
    ("Pigment chemistry is not inert",
     "Melanin synthesis makes reactive quinone intermediates. Forcing tyrosinase activity in cells that are not set "
     "up for it (keratinocytes, iris stroma) can be cytotoxic; melanin granules in the wrong compartment are not "
     "cleared well."),
    ("The eye is a one-way door",
     "Intracameral or intrastromal injection into the iris risks uveitis, glaucoma (pigment dispersion blocking the "
     "outflow pathway), corneal damage and sight loss. Iris pigment cells are post-mitotic and long-lived, so a "
     "change there is effectively permanent and a complication is permanent too. Pigment-dispersion glaucoma is a "
     "known risk of cosmetic iris procedures in humans."),
    ("Coat change is not permanent unless stem cells are hit",
     "Hair colour comes from follicular melanocytes that are replaced from melanocyte stem cells at every hair "
     "cycle. A non-integrating vector in differentiated bulb melanocytes changes the hairs growing now and is lost "
     "at the next telogen. Reaching the stem cell is what makes the change last, and that is also what makes it "
     "irreversible."),
    ("Patchiness is the normal outcome",
     "Transduction is never uniform, so the honest expectation is a mottled or roan result, not a clean colour. "
     "Do not plan around an even coat."),
    ("Shedding and germline",
     "Vector shedding (skin, saliva, urine) and the small chance of germline transmission matter in an owned animal "
     "that lives with people and may be bred. Shedding studies and neutering status belong in the protocol."),
    ("Deafness and eye defects travel with white and merle",
     "In both species the pathways that make white patterning (MITF in dogs, KIT in cats) and merle (PMEL in dogs) "
     "also affect the inner ear and the eye. Restoring pigment after development does not restore hearing, and "
     "pushing these pathways is not a treatment for the deafness that came with them."),
    ("Identity and traceability",
     "Coat colour and markings are used to identify animals, on microchip records, passports, insurance and "
     "pedigrees. Changing them has paperwork and fraud implications; record the change."),
]


def purpose_messages(purpose: str, strategy_cosmetic_only: bool) -> List[Tuple[str, str]]:
    """Design-check messages for the stated purpose of the work."""
    msgs: List[Tuple[str, str]] = []
    if purpose == "cosmetic":
        msgs.append(("warn", "Purpose is recorded as cosmetic. " + WELFARE +
                     " This tool will still build the vector, but no part of the ranking rewards a cosmetic goal, "
                     "and an ethics committee is unlikely to approve one."))
    elif purpose == "clinical":
        msgs.append(("info", "Purpose is recorded as a veterinary indication. State the indication in the protocol "
                             "(for example solar dermatitis of an unpigmented nasal planum) and define the clinical "
                             "end point, not the colour, as the primary outcome."))
    else:
        msgs.append(("info", "Purpose is recorded as research. Keep the colour change as a read-out and include a "
                             "tumour and inflammation read-out alongside it."))
    if strategy_cosmetic_only:
        msgs.append(("warn", "This strategy has no veterinary indication behind it: it exists to change how the "
                             "animal looks. " + WELFARE))
    return msgs


def welfare_block() -> str:
    lines = ["Welfare, ethics and safety", "-" * 26, WELFARE, "", BIOSAFETY, ""]
    for head, detail in SPECIFIC:
        lines += ["  - %s: %s" % (head, detail)]
    return "\n".join(lines) + "\n"
