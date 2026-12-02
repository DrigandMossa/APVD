"""Assemble a Design from a Config: element layout, overrides and design checks."""

import re
from typing import List, Tuple

from ..model import Config, Design, Feature
from ..parts.elements import (AAV_TIGHT, BUILT_IN_IDS, CAPACITY, COMPARTMENTS, COMPARTMENT_LABEL,
                              KERATINOCYTE_SELECTIVE, LENTI_HARD_LIMIT,
                              LINKS, MARKERS, MELANOCYTE_SELECTIVE, P2A_SEQ, POLYA, PROMOTERS,
                              PROMOTER_NOTES, RESISTANCE, SGRNA_SCAFFOLD, SHRNA_LOOP,
                              SIGNAL_PEPTIDE_LEN, TAGS, VECTORS, WPRE_SHORT_LEN)
from ..parts.genes import GENES, PROLIFERATIVE, SECRETED
from ..parts.species import DELIVERY, SPECIES
from ..parts.strategies import STRATEGIES
from ..seqops import clean_sequence, gc_percent, pick, revcomp
from ..welfare import PURPOSE_CHOICES, purpose_messages
from .checks import check_insert


SPECIES_TAG = {"dog": "Cf", "cat": "Fc"}


def build_design(cfg: Config) -> Design:
    species = pick(cfg.species, SPECIES, "species")
    vector = pick(cfg.vector, VECTORS, "vector")
    strat_key = pick(cfg.strategy, STRATEGIES, "strategy")
    S = STRATEGIES[strat_key]
    purpose = pick(cfg.purpose, PURPOSE_CHOICES, "purpose")
    compartment = pick(cfg.compartment or S["compartment"], COMPARTMENTS, "compartment")
    is_guide = strat_key == "guide"

    prom = pick(cfg.promoter or S["promoter"], PROMOTERS, "promoter")
    marker = pick(cfg.marker or S["marker"], MARKERS, "marker")
    link = "separate PGK promoter" if is_guide else pick(cfg.link, LINKS, "link")
    tag = "none" if is_guide else pick(cfg.tag, TAGS, "tag")
    polya = pick(cfg.polya or ("bGH" if vector == "plasmid" else "SV40"), POLYA, "polyadenylation signal")
    res = pick(cfg.resistance, RESISTANCE, "bacterial selection")
    wpre = cfg.wpre if cfg.wpre is not None else vector != "plasmid"
    sgrna = pick(cfg.guide_type, ["shRNA", "sgRNA"], "guide type") == "sgRNA"

    gene_in = (cfg.gene or "").strip()
    lib_name = next((g for g in GENES if g.lower() == gene_in.lower()), None)
    gene_info = GENES[lib_name] if lib_name and lib_name != "Custom" else GENES["Custom"]
    gene = lib_name if lib_name and lib_name != "Custom" else (gene_in or ("Target" if is_guide else "Transgene"))
    if cfg.variant and not is_guide:
        gene += " " + cfg.variant.strip()
    secreted = (lib_name in SECRETED) and not is_guide

    insert, bad = (("", 0) if is_guide else clean_sequence(cfg.sequence))
    target = clean_sequence(cfg.target)[0].replace("N", "") if is_guide else ""
    msgs: List[Tuple[str, str]] = []

    feats: List[Feature] = []
    cassette = False

    def add(fid, name, kind, length, seq=None):
        feats.append(Feature(fid, name, kind, length, seq, cassette))

    if vector == "lenti":
        add("ltr5", "5' LTR", "ltr", 634)
        add("psi", "Psi packaging signal", "pack", 124)
        add("rre", "RRE", "pack", 234)
        add("cppt", "cPPT/CTS", "pack", 118)
    if vector == "aav":
        add("itr5", "5' ITR", "itr", 145)
    cassette = True

    p2a = marker != "none" and link == "P2A" and not is_guide
    if is_guide:
        add("u6", "U6 promoter", "promoter", 241)
    else:
        add("prom", prom + " promoter", "promoter", PROMOTERS[prom])
        if cfg.kozak:
            add("kozak", "Kozak", "reg", 6, "GCCACC")

    if is_guide:
        n = target or "N" * (20 if sgrna else 21)
        hairpin = n + SGRNA_SCAFFOLD if sgrna else n + SHRNA_LOOP + revcomp(n)
        add("guide", gene + (" sgRNA" if sgrna else " shRNA"), "guide", len(hairpin), hairpin)
        add("term", "Pol III terminator", "polya", 6, "TTTTTT")
    else:
        if secreted and not insert:
            add("sig", "Signal peptide (secreted payload)", "tag", SIGNAL_PEPTIDE_LEN)
        add("goi", gene, "cds", len(insert) or gene_info[0], insert or None)

    if tag != "none":
        add("tag", tag + " tag", "tag", len(TAGS[tag]), TAGS[tag])
    if not p2a and not is_guide:
        add("stop", "Stop (TAA)", "stop", 3, "TAA")
    if marker != "none" and not is_guide:
        if link == "P2A":
            add("p2a", "P2A", "link", 66, P2A_SEQ)
        if link == "IRES":
            add("ires", "IRES (EMCV)", "link", 580)
        add("mark", marker, "marker", MARKERS[marker])
        if p2a:
            add("stop", "Stop (TAA)", "stop", 3, "TAA")
    if wpre and not is_guide:
        if cfg.wpre_short:
            add("wpre", "WPRE3 (short)", "reg", WPRE_SHORT_LEN)
        else:
            add("wpre", "WPRE", "reg", 589)
    if polya != "none" and not is_guide:
        add("pa", polya + " polyA", "polya", POLYA[polya])
    if marker != "none" and link.startswith("separate"):
        add("pgk", "PGK promoter", "promoter", 516)
        add("mark2", marker + " (PGK)", "marker", MARKERS[marker])
    cassette = False
    if vector == "lenti":
        add("ltr3", "3' dU3 LTR", "ltr", 234)
    if vector == "aav":
        add("itr3", "3' ITR", "itr", 145)
    if vector != "plasmid":
        add("f1", "f1 ori", "ori", 429)
    add("res", res, "bact", RESISTANCE[res])
    add("ori", "pUC ori", "ori", 589)

    # user overrides (verified sequences for placeholder elements)
    ids = {f.id for f in feats}
    for fid, raw in cfg.overrides.items():
        if fid in BUILT_IN_IDS:
            raise ValueError("Element %r takes its sequence from --seq, --target or the built-in library; "
                             "it cannot be overridden." % fid)
        if fid not in ids:
            raise ValueError("No element with id %r in this design. Ids in this design: %s"
                             % (fid, ", ".join(sorted(ids - BUILT_IN_IDS))))
        s, _ = clean_sequence(raw)
        if not s:
            raise ValueError("Override for %r contains no A, C, G, T or N." % fid)
        f = next(f for f in feats if f.id == fid)
        f.seq, f.length, f.custom = s, len(s), True

    pos, parts = 1, []
    for f in feats:
        if not f.seq:
            f.seq = "N" * f.length
        f.start, f.end = pos, pos + f.length - 1
        pos += f.length
        parts.append(f.seq)
    seq = "".join(parts)

    # ---- design checks -------------------------------------------------
    if not is_guide and not insert:
        msgs.append(("warn", "No sequence supplied, so a %s bp placeholder (typical length) is used for %s."
                     % (format(gene_info[0], ","), gene)))
    if bad:
        msgs.append(("warn", "%d non-nucleotide character(s) were removed from the insert sequence." % bad))
    if not is_guide and insert:
        check_insert(msgs, insert, "Insert", vector)
    if not is_guide and gene_info[1]:
        msgs.append(("info", gene_info[1]))

    # species
    if not is_guide and lib_name and lib_name != "Custom":
        msgs.append(("warn", "Use the %s orthologue of %s (%s). A human or mouse coding sequence makes a foreign "
                             "protein that the animal's immune system can clear, which looks like a failed design."
                     % (species, lib_name, SPECIES[species]["build"])))

    # compartment: what makes the pigment, how it is reached, how long it lasts
    source, route, duration = DELIVERY[compartment]
    msgs.append(("info", "Target: %s. %s" % (COMPARTMENT_LABEL[compartment], source)))
    msgs.append(("info", "Delivery: %s" % route))
    msgs.append(("info", "How long it lasts: %s" % duration))
    if compartment == "coat" and vector == "aav":
        msgs.append(("warn", "AAV is episomal, so in the coat it colours the hairs growing now and is diluted out as "
                             "follicular melanocytes are replaced. Expect the change to fade over one or two hair "
                             "cycles unless you reach the melanocyte stem cell."))
    if compartment == "iris":
        msgs.append(("warn", "Intracameral or intrastromal injection carries a real risk of uveitis, pigment "
                             "dispersion with secondary glaucoma, cataract and sight loss, and the change is "
                             "effectively permanent because iris melanocytes do not divide."))
    if compartment == "skin" and prom in MELANOCYTE_SELECTIVE:
        msgs.append(("info", "A melanocyte promoter only works where melanocytes already are. For skin that never "
                             "had melanocytes (piebald, dominant white, a scar), nothing expressed inside a "
                             "melanocyte can help; a keratinocyte promoter with a secreted recruiter is the only "
                             "route, and it is speculative."))

    # promoter selectivity
    if not is_guide:
        msgs.append(("info", "%s: %s" % (prom, PROMOTER_NOTES.get(prom, ""))))
        if prom not in MELANOCYTE_SELECTIVE and prom not in KERATINOCYTE_SELECTIVE:
            msgs.append(("warn", "%s is not cell-type restricted, so the payload is also made in fibroblasts, "
                                 "endothelium and immune cells that the vector reaches. For a pigment gene that "
                                 "means ectopic melanin synthesis and reactive intermediates in cells with no "
                                 "melanosomes. Prefer TYR, TYRmin, TYRP1, DCT or MITF-M." % prom))
        if prom in KERATINOCYTE_SELECTIVE and not secreted:
            known = bool(lib_name) and lib_name != "Custom"
            if known:
                msgs.append(("error", "%s is a keratinocyte promoter, but %s is not a secreted payload, so it would "
                                      "be made in the wrong cell and never reach a melanosome. Use a melanocyte "
                                      "promoter, or a secreted payload (POMC, ASIP, CBD103, KITLG, EDN3)."
                             % (prom, gene)))
            else:
                msgs.append(("warn", "%s is a keratinocyte promoter, and %s is not in the library, so whether it is "
                                     "secreted cannot be checked here. This only works if your payload carries a "
                                     "signal peptide and acts on neighbouring melanocytes from outside; a protein "
                                     "that has to reach a melanosome will be made in the wrong cell."
                             % (prom, gene)))

    # payload-specific risk
    if secreted and not insert:
        msgs.append(("info", "No sequence was pasted, so a %d bp signal peptide is included in the cassette for "
                             "sizing, because %s has to be secreted to work. Remove that element if the sequence "
                             "you supply already carries its own." % (SIGNAL_PEPTIDE_LEN, gene)))
    if secreted and insert:
        msgs.append(("warn", "%s is secreted, and the pasted sequence is assumed to carry its own signal peptide, "
                             "so none was added: two signal peptides in a row would not cleave correctly. Check "
                             "that yours has one, because a secreted payload without it stays inside the cell and "
                             "does nothing." % gene))
    if secreted:
        msgs.append(("info", "%s is secreted, so it acts on melanocytes that were never transduced. That spreads the "
                             "effect past the injected patch and, if it reaches the circulation, past the skin: ASIP "
                             "and AGRP also act on MC4R (appetite, body weight), and POMC-derived peptides act on "
                             "other melanocortin receptors." % gene))
    if lib_name in PROLIFERATIVE:
        msgs.append(("warn", "%s raises melanocyte proliferation or survival signalling and is implicated in "
                             "melanoma. Dogs and cats both get melanoma. Include a tumour read-out and a stopping "
                             "rule, and prefer a transient vector over an integrating one." % lib_name))
    if strat_key == "eumel" and lib_name in ("MC1R", "CBD103", "POMC"):
        msgs.append(("info", "Forcing MC1R signalling only darkens a melanocyte that can still make melanin. In an "
                             "albino (TYR or SLC45A2 loss) or in dilute (MLPH loss) there is nothing to switch, so "
                             "use the rescue strategy instead."))
    if strat_key == "resc" and lib_name == "MLPH":
        msgs.append(("info", "Dilute rescue is the cleanest case in this library: the melanocyte makes normal "
                             "pigment and only the hand-over step fails, so restoring MLPH restores colour without "
                             "driving the synthesis pathway at all."))
    if strat_key == "resc" and lib_name == "TYR" and species == "cat":
        msgs.append(("warn", "In a colourpoint (cs/cs) cat the tyrosinase is temperature-sensitive, not absent. A "
                             "constitutive working copy would pigment the warm body as well as the points, removing "
                             "the pattern permanently. There is no clinical reason to do this."))
    if is_guide:
        if not target:
            msgs.append(("warn", "No target sequence supplied, so an N-filled placeholder is used."))
        else:
            if sgrna and len(target) != 20:
                msgs.append(("warn", "sgRNA protospacers are usually 20 nt (yours: %d)." % len(target)))
            if not sgrna and not 19 <= len(target) <= 25:
                msgs.append(("warn", "shRNA sense strands are usually 19 to 25 nt (yours: %d)." % len(target)))
            if "TTTT" in target:
                msgs.append(("error", "The target contains TTTT, which ends Pol III transcription early. "
                                      "Choose another site."))
            if not sgrna and not 30 <= gc_percent(target) <= 60:
                msgs.append(("warn", "Target GC content is %d%%. Most shRNA designs aim for 30 to 55%%."
                             % gc_percent(target)))
            if target[0] != "G":
                msgs.append(("info", "U6 transcribes best from a 5' G. Consider adding one to the 5' end."))
        if sgrna:
            msgs.append(("info", "This vector carries the sgRNA only. Pair it with Cas9 (SaCas9 fits AAV)."))
            msgs.append(("warn", "Editing is permanent. An off-target edit in an owned animal cannot be undone, and "
                                 "a germline edit would be passed on. shRNA knockdown is the reversible option."))
    if strat_key == "model":
        msgs.append(("info", "Research use only: pathway expression for cultured cells or an approved laboratory "
                             "animal protocol. This is not a design for an owned animal."))
    if p2a:
        msgs.append(("info", "P2A selected: keep the insert (and tag) in frame with P2A and the reporter."))
    if marker != "none" and purpose != "research":
        msgs.append(("warn", "A fluorescent or antibiotic-selection marker is a foreign protein. It belongs in a "
                             "research construct, not in anything given to an owned animal."))

    # capacity
    if vector != "plasmid":
        cas = sum(f.length for f in feats if f.in_cassette)
        n = format(cas, ",")
        limit, limit_text = CAPACITY[vector]
        if vector == "aav":
            if cas > limit:
                msgs.append(("error", "Cassette between the ITRs is %s bp, above the %s bp AAV packaging limit "
                                      "(%s), so it will not package." % (n, format(limit, ","), limit_text)))
            elif cas > AAV_TIGHT:
                msgs.append(("warn", "Cassette between the ITRs is %s bp, close to the %s bp AAV limit (%s)."
                             % (n, format(limit, ","), limit_text)))
            else:
                msgs.append(("info", "Cassette between the ITRs: %s bp (limit %s)." % (n, limit_text)))
        else:
            hard = int(limit * LENTI_HARD_LIMIT)
            if cas > hard:
                msgs.append(("error", "Insert region between the LTRs is %s bp, past the roughly %s bp ceiling at "
                                      "which a lentiviral genome stops packaging, so this will not make usable "
                                      "vector. Split the cargo or shrink the promoter."
                             % (n, format(hard, ","))))
            elif cas > limit:
                msgs.append(("warn", "Insert region between the LTRs is %s bp, above the usual %s bp ceiling (%s); "
                                     "expect a much lower titer." % (n, format(limit, ","), limit_text)))
            else:
                msgs.append(("info", "Insert region between the LTRs: %s bp (%s)." % (n, limit_text)))
        if vector == "lenti":
            msgs.append(("info", "Lentiviral vectors integrate. This design uses a self-inactivating (dU3) 3' LTR, "
                                 "which lowers but does not remove the insertional-mutagenesis risk, and in a "
                                 "melanocyte that risk sits in a cell lineage that can become melanoma."))

    msgs.extend(purpose_messages(purpose, bool(S["cosmetic_only"])))
    msgs.sort(key=lambda m: ("error", "warn", "info").index(m[0]))

    prefix = {"lenti": "pLV", "aav": "pAAV", "plasmid": "pEx"}[vector]
    tagpart = "-" + tag if tag != "none" else ""
    markpart = ""
    if marker != "none":
        markpart = "-%s-%s" % ({"P2A": "P2A", "IRES": "IRES"}.get(link, "PGK"), marker)
    lead = ("sg" if sgrna else "sh") if is_guide else ""
    short = re.sub(r"\s+", "_", re.sub(r"\s*\([^)]*\)", "", gene).strip())
    auto = "%s-%s-%s>%s%s%s%s" % (prefix, SPECIES_TAG[species], "U6" if is_guide else prom, lead, short,
                                  tagpart, markpart)
    return Design(cfg.name.strip() or auto, species, vector, strat_key, compartment, feats, seq, msgs, cfg.basis)
