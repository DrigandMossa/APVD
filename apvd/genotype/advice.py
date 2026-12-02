"""Rule-based design suggestions from a pigment genotype and what the user wants changed.

The rules follow the genotype's own mechanism: rescue what is broken, switch what is only
switched, and say plainly when nothing can work.  They are not predictions of outcome, and
a suggestion is not a recommendation that the work should be done.
"""

from typing import List, Optional

from ..model import Config, PigmentResult, Recommendation
from ..parts.species import WANTS
from ..parts.strategies import STRATEGIES


REVERSIBLE_AAV = ("Reversible in the coat: an episomal vector is lost as follicular melanocytes are replaced, so "
                  "the colour returns over one or two hair cycles.")
REVERSIBLE_NEVER = ("Not reversible: an integrating vector in melanocyte stem cells, or any change in post-mitotic "
                    "iris melanocytes, stays for the life of the animal.")
REVERSIBLE_SECRETED = ("Reversible while expression lasts: a secreted antagonist stops acting when expression stops, "
                       "and the next hair grown is the original colour.")


def recommend(res: PigmentResult, want: str = "") -> List[Recommendation]:
    """Rule-based design suggestions for this animal. Clinically defensible designs come first."""
    want = (want or "").strip().lower()
    if want and want not in WANTS:
        raise ValueError("Unknown goal %r. Choose from: %s" % (want, ", ".join(WANTS)))
    recs: List[Recommendation] = []

    def add(strategy: str, gene: str, compartment: str, title: str, reason: str, reversible: str = "",
            promoter: Optional[str] = None) -> None:
        """Record a suggestion. `promoter` overrides the strategy default where the payload
        decides it: a secreted recruiter belongs behind a keratinocyte promoter, and an
        enzyme that works inside the melanosome must never be."""
        if not any(r.strategy == strategy and r.gene == gene and r.compartment == compartment for r in recs):
            recs.append(Recommendation(strategy, gene, compartment,
                                       promoter or STRATEGIES[strategy]["promoter"],
                                       title, reason, reversible))

    wants_darker = want in ("darker", "black", "")
    wants_lighter = want in ("lighter", "red")

    # ---- rescues: something is broken, and supplying it is the mechanism ----
    if res.dilute and want not in ("lighter", "red"):
        add("resc", "MLPH", "coat", "Rescue dilution with MLPH",
            "The panel shows d/d, so melanosomes are made normally and only the hand-over to the hair fails. "
            "Supplying a working MLPH restores full colour without driving melanin synthesis at all, which makes it "
            "the lowest-risk pigment change available for this animal. Colour-dilution alopecia, where it is "
            "present, is a real clinical reason to try it.", REVERSIBLE_AAV)
    if res.eumelanin in ("brown", "cinnamon") and want in ("black", "darker", ""):
        add("resc", "TYRP1", "coat", "Rescue %s eumelanin with TYRP1" % res.eumelanin,
            "The panel shows a non-functional TYRP1, which is why eumelanin is %s rather than black. A working copy "
            "shifts it towards black, and because nose leather, eye rims and footpads use the same enzyme they shift "
            "together." % res.eumelanin, REVERSIBLE_AAV)
    if res.pigment_type == "none":
        # Supply the gene the panel implicates. The other albinism genes are intact in
        # this animal, so supplying one of those would be a design that cannot work.
        gene = res.albino_gene or "TYR"
        add("resc", gene, "skin", "Rescue %s in sun-exposed skin" % gene,
            "This animal makes no melanin, so unpigmented nose leather and eyelid margins carry a real risk of "
            "solar dermatitis and squamous cell carcinoma. %s is the gene this panel implicates, so it is the one "
            "to supply; the other albinism genes are intact here and supplying them would change nothing. "
            "Restoring it in epidermal melanocytes is the one pigment target with a clinical argument behind it. "
            "Sunscreen, shade and a physical barrier are the first-line answer and are far safer." % gene,
            REVERSIBLE_AAV)
        add("iris", gene, "iris", "Rescue %s in the iris (high risk)" % gene,
            "Photophobia in an albino animal comes from an iris that cannot block light. This is the only "
            "defensible reason to touch the iris, and it is still an intraocular injection with a risk of uveitis, "
            "pigment dispersion, glaucoma and sight loss. A tinted contact lens or environmental management carries "
            "none of that risk.", REVERSIBLE_NEVER)

    # ---- switches: nothing is broken, the pathway is just set the other way ----
    if res.pigment_type == "pheomelanin" and wants_darker:
        if res.species == "dog":
            add("eumel", "CBD103", "coat", "Push eumelanin with CBD103",
                "Hair melanocytes here are switched to pheomelanin, not damaged. CBD103 is the dog's own MC1R "
                "agonist (the K locus), out-competes agouti, and its coding sequence is only about 216 bp, so it "
                "fits any vector with room to spare. In an e/e dog the receptor itself is non-functional, so an "
                "agonist has nothing to act on: supply MC1R instead.", REVERSIBLE_AAV)
            add("eumel", "MC1R", "coat", "Replace a non-functional MC1R",
                "If the panel shows e/e, the receptor is the broken part and an agonist cannot work. Supplying a "
                "working MC1R restores the switch and lets the animal's own agouti/defensin balance set the "
                "pattern, which is more physiological than forcing the receptor on.", REVERSIBLE_AAV)
        else:
            add("eumel", "MC1R", "coat", "Replace a non-functional MC1R (amber)",
                "An amber (e/e) cat has a non-functional MC1R, so supplying a working copy restores eumelanin in "
                "the coat. An orange (O) cat is different: the switch is driven by raised ARHGAP36, and knocking "
                "that down is the matching approach.", REVERSIBLE_AAV)
            add("guide", "ARHGAP36", "coat", "Knock down ARHGAP36 (orange)",
                "In an orange cat the pheomelanin switch comes from raised ARHGAP36 expression, so an shRNA against "
                "it is the mechanism-matched way to bring eumelanin back. The gene was only identified in 2025, so "
                "treat this as exploratory and expect to validate the knockdown in cultured melanocytes first.",
                REVERSIBLE_AAV)
    if wants_lighter and res.pigment_type in ("eumelanin", "mixed", "mosaic"):
        add("pheo", "ASIP", "coat", "Lighten with secreted ASIP",
            "ASIP blocks MC1R, so melanocytes keep working and simply make pheomelanin instead of eumelanin. That "
            "is safer than knocking tyrosinase down, because no cell is left making reactive intermediates with no "
            "pigment to put them in, and it is reversible. ASIP also acts on MC4R (appetite) if it reaches the "
            "circulation, so keep the dose local and weigh the animal.", REVERSIBLE_SECRETED)
        add("guide", "TYR", "coat", "Knock tyrosinase down (less preferred)",
            "An shRNA against TYR lightens the coat by starving melanin synthesis. It is listed second because a "
            "melanocyte with partial tyrosinase activity accumulates intermediates, and because the result is "
            "usually patchy. Use it as a research read-out rather than as a way to change an animal.",
            REVERSIBLE_AAV)
    if want == "iris" and res.pigment_type != "none":
        add("iris", "TYR", "iris", "Darken the iris (not recommended)",
            "Iris stromal melanocytes are post-mitotic, so an AAV dose can last for life, and that is exactly the "
            "problem: so does a complication. Intracameral injection risks uveitis, pigment dispersion into the "
            "outflow pathway with secondary glaucoma, cataract and sight loss, and a healthy blue or amber iris is "
            "not a disease. The tool will build it; an ethics committee should not approve it.", REVERSIBLE_NEVER)

    # ---- skin and white ------------------------------------------------
    if want == "skin" or res.white != "none":
        if res.white in ("spotting", "extensive"):
            add("skin", "KITLG", "skin", "Recruit melanocytes into white skin (speculative)",
                "The white areas have no melanocytes, so nothing expressed inside a melanocyte can colour them. A "
                "secreted KIT ligand from basal keratinocytes could draw melanocytes in from the pigmented border, "
                "but there may be no melanoblast reservoir to draw from, KITLG is also a mast-cell growth factor so "
                "expect local inflammation, and raising KIT signalling in melanocytes is an oncogenic risk. Treat "
                "this as a research question, not a treatment.", REVERSIBLE_AAV, promoter="K14")
        if res.pigment_type != "none":
            add("skin", "TYR", "skin", "Raise pigment in melanocyte-bearing skin",
                "Where melanocytes are present but under-pigmented, driving TYR from a melanocyte promoter raises "
                "melanin locally. The indication is solar damage of an unpigmented or thinly pigmented nasal "
                "planum; the end point should be the dermatitis, not the colour.", REVERSIBLE_AAV)

    if want == "brown" and res.eumelanin == "black":
        add("guide", "TYRP1", "coat", "Knock TYRP1 down to make eumelanin brown",
            "Reproducing the b/b phenotype needs the enzyme switched off, not supplied, so a knockdown is the "
            "matching tool. There is no clinical reason for it; it belongs in a research protocol.", REVERSIBLE_AAV)

    # ---- always offer the research route -------------------------------
    add("model", "TYR", "coat", "Test the whole question in cultured melanocytes first",
        "Every suggestion above can be tested on cultured %s melanocytes or a melanoblast line before any animal is "
        "involved: promoter restriction, expression level, pigment change and the proliferation read-out. Doing this "
        "first is what makes the rest defensible, and it is the only item here that needs no animal at all."
        % res.species, "Not applicable: no animal is treated.")
    return recs


def basis_text(res: PigmentResult, rec: Recommendation) -> str:
    where = "%s, " % res.animal if res.animal else ""
    genotypes = ", ".join("%s %s" % (c.locus.split(" (")[0], c.genotype) for c in res.calls if c.known)
    return ("Pigment genotype analysis (%s%s): %s\nPanel: %s.\nPredicted coat: %s\nChosen design: %s (%s, %s "
            "compartment). %s" % (where, res.species, res.summary, genotypes, res.coat, rec.title, rec.gene,
                                  rec.compartment, rec.reason))


def config_from_recommendation(cfg: Config, rec: Recommendation, basis: str,
                               keep_promoter: bool = False, species: Optional[str] = None) -> Config:
    cfg.strategy, cfg.gene, cfg.compartment, cfg.basis = rec.strategy, rec.gene, rec.compartment, basis
    if species:
        cfg.species = species
    if rec.promoter and not keep_promoter:
        cfg.promoter = rec.promoter
    return cfg
