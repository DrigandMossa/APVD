"""Genotype panel parsing, phenotype prediction and the suggestion rules."""

import pytest

from apvd.genotype.advice import basis_text, recommend
from apvd.genotype.analysis import analyze_pigment
from apvd.genotype.panel import parse_panel
from apvd.genotype.report import example_panel_text, pigment_report, write_pigment_files


def analyse(rows, species="dog"):
    return analyze_pigment(rows, species)


def test_example_panels_round_trip():
    for species in ("dog", "cat"):
        rows, sp, _animal, _notes = parse_panel(example_panel_text(species))
        assert sp == species
        res = analyse(rows, sp)
        assert res.calls and res.coat


def test_species_comes_from_the_file_comment():
    _rows, species, _animal, _notes = parse_panel("# species: cat\nlocus\tgenotype\nD (MLPH)\td/d\n")
    assert species == "cat"


def test_locus_and_genotype_matching_is_forgiving():
    rows, species, _a, _n = parse_panel("locus,genotype\nB,b/b\nMLPH,d/d\nd locus,d/d\n")
    res = analyse(rows, species)
    assert res.eumelanin == "brown"
    assert res.dilute is True
    assert any("more than once" in n for n in res.notes)


def test_flipped_alleles_match():
    res = analyse([("E (MC1R)", "e/E")])
    assert res.calls[0].state == "normal"


def test_unknown_genotype_is_reported_not_guessed():
    res = analyse([("B (TYRP1)", "q/q"), ("D (MLPH)", "d/d")])
    bad = next(c for c in res.calls if c.locus.startswith("B"))
    assert bad.known is False
    assert res.eumelanin == "black"          # the unreadable call does not change the prediction


def test_dog_ee_is_pheomelanin_whatever_the_k_locus_says():
    res = analyse([("E (MC1R)", "e/e"), ("K (CBD103)", "KB/KB")])
    assert res.pigment_type == "pheomelanin"


def test_dog_dominant_black_overrides_agouti():
    res = analyse([("E (MC1R)", "E/E"), ("K (CBD103)", "KB/ky"), ("A (ASIP)", "ay/ay")])
    assert res.pigment_type == "eumelanin"


def test_dog_brown_affects_skin_and_iris_too():
    res = analyse([("B (TYRP1)", "b/b")])
    assert "brown" in res.skin
    assert "amber" in res.iris


def test_cat_orange_and_tortoiseshell():
    assert analyse([("O (ARHGAP36)", "O/Y")], "cat").pigment_type == "pheomelanin"
    res = analyse([("O (ARHGAP36)", "O/o")], "cat")
    assert res.pigment_type == "mosaic"
    assert any("mosaic" in head.lower() or "mosaic" in detail.lower() for head, detail in res.findings)


def test_cat_colorpoint_is_blue_eyed_and_flagged():
    res = analyse([("C (TYR)", "cs/cs")], "cat")
    assert res.blue_eyed is True
    assert any("temperature-sensitive" in detail for _head, detail in res.findings)


def test_albino_has_no_pigment_anywhere():
    res = analyse([("C (TYR)", "c/c")], "cat")
    assert res.pigment_type == "none"
    assert "unpigmented" in res.skin


def test_white_spotting_is_called_out_as_untreatable_from_inside_a_melanocyte():
    res = analyse([("W (KIT)", "W/w")], "cat")
    assert res.white == "extensive"
    assert any("no melanocytes" in head or "no melanocytes" in detail for head, detail in res.findings)


def test_dilute_suggests_mlph_rescue_first():
    res = analyse([("D (MLPH)", "d/d")])
    recs = recommend(res, "undilute")
    assert recs[0].strategy == "resc" and recs[0].gene == "MLPH"
    assert "transport" in recs[0].reason or "hand-over" in recs[0].reason


def test_brown_suggests_tyrp1_when_black_is_wanted():
    recs = recommend(analyse([("B (TYRP1)", "b/b")]), "black")
    assert any(r.gene == "TYRP1" and r.strategy == "resc" for r in recs)


def test_pheomelanin_dog_suggests_cbd103():
    recs = recommend(analyse([("E (MC1R)", "e/e")]), "darker")
    assert any(r.gene == "CBD103" for r in recs)


def test_orange_cat_suggests_arhgap36_knockdown():
    recs = recommend(analyse([("O (ARHGAP36)", "O/Y")], "cat"), "darker")
    assert any(r.gene == "ARHGAP36" and r.strategy == "guide" for r in recs)


def test_lightening_prefers_asip_over_tyr_knockdown():
    recs = recommend(analyse([("A (ASIP)", "a/a")], "cat"), "lighter")
    genes = [r.gene for r in recs]
    assert genes.index("ASIP") < genes.index("TYR")


def test_iris_request_is_offered_but_marked_not_recommended():
    recs = recommend(analyse([("B (TYRP1)", "B/B")]), "iris")
    iris = next(r for r in recs if r.compartment == "iris")
    assert "not recommended" in iris.title.lower()
    assert "glaucoma" in iris.reason


def test_every_suggestion_set_ends_with_the_cell_culture_route():
    recs = recommend(analyse([("D (MLPH)", "d/d")]), "")
    assert recs[-1].strategy == "model"


def test_unknown_goal_raises():
    with pytest.raises(ValueError):
        recommend(analyse([("D (MLPH)", "d/d")]), "purple")


def test_no_matching_locus_raises():
    with pytest.raises(ValueError):
        analyse([("Nonsense", "x/x")])


def test_report_and_files(tmp_path):
    res = analyse([("B (TYRP1)", "b/b"), ("D (MLPH)", "d/d")])
    recs = recommend(res, "black")
    text = pigment_report(res, recs, "black")
    assert "Predicted phenotype" in text and "Welfare" in text
    assert "Suggested designs" in text
    paths = write_pigment_files(res, recs, str(tmp_path), "fido", "black")
    assert len(paths) == 2 and all(open(p, encoding="utf-8").read() for p in paths)
    assert "Chosen design" in basis_text(res, recs[0])


def test_multi_animal_panel_needs_a_choice():
    text = "animal,locus,genotype\nfido,D (MLPH),d/d\nrex,D (MLPH),D/D\n"
    with pytest.raises(ValueError):
        parse_panel(text)
    rows, _sp, animal, _notes = parse_panel(text, animal="rex")
    assert animal == "rex" and rows == [("D (MLPH)", "D/D")]


# ---- regressions found in the audit ---------------------------------------

def test_alx4_duplication_gives_blue_eyes():
    """_state compared only the stripped prefix, so a locus key with a parenthesis
    ('ALX4 (blue eye)') never matched and the blue eyes were silently dropped."""
    res = analyse([("ALX4 (blue eye)", "dup/N")])
    assert res.calls[0].state == "blue_eye"
    assert res.blue_eyed is True
    assert "blue" in res.iris


def test_locus_state_lookup_accepts_short_and_full_keys():
    res = analyse([("B (TYRP1)", "b/b"), ("SLC45A2", "N/N")])
    assert res.eumelanin == "brown"          # matched by the short name 'B'
    assert res.pigment_type != "none"        # SLC45A2 matched by its full key


def test_single_merle_iris_is_reported_as_possibly_blue():
    res = analyse([("M (PMEL)", "M/m")])
    assert "blue" in res.iris


def test_cat_cinnamon_accepts_the_b_light_spelling():
    assert analyse([("B (TYRP1)", "bl/bl")], "cat").eumelanin == "cinnamon"
    assert analyse([("B (TYRP1)", "b1/b1")], "cat").eumelanin == "cinnamon"
    # b is dominant over the cinnamon allele, either spelling, either order
    for genotype in ("b/bl", "bl/b", "b/b1"):
        assert analyse([("B (TYRP1)", genotype)], "cat").eumelanin == "brown"


def test_secreted_recruiter_is_suggested_behind_a_keratinocyte_promoter():
    """A secreted payload is the only thing a keratinocyte promoter is good for, and an
    enzyme that acts inside the melanosome must not be put behind one."""
    recs = recommend(analyse([("W (KIT)", "ws/w")], "cat"), "skin")
    kitlg = next(r for r in recs if r.gene == "KITLG")
    tyr = next(r for r in recs if r.gene == "TYR" and r.strategy == "skin")
    assert kitlg.promoter == "K14"
    assert tyr.promoter == "TYRmin"


def test_albinism_rescue_names_the_gene_the_panel_implicates():
    """A TYR-albino animal has intact SLC45A2 and the other way round, so a rescue that
    supplies the wrong one is a design that cannot work."""
    tyr = analyse([("C (TYR)", "c/c")])
    slc = analyse([("SLC45A2", "alb/alb")])
    assert tyr.albino_gene == "TYR" and slc.albino_gene == "SLC45A2"
    assert {r.gene for r in recommend(tyr, "") if r.strategy in ("resc", "iris")} == {"TYR"}
    assert {r.gene for r in recommend(slc, "") if r.strategy in ("resc", "iris")} == {"SLC45A2"}
    assert "SLC45A2" in next(r for r in recommend(slc, "") if r.strategy == "resc").reason


def test_a_goal_with_no_mechanism_is_said_so_plainly():
    res = analyse([("D (MLPH)", "D/D")])
    recs = recommend(res, "undilute")
    assert [r.strategy for r in recs] == ["model"]
    report = pigment_report(res, recs, "undilute")
    assert "no mechanism for that goal" in report or "gives a mechanism" in report


def test_a_goal_with_a_mechanism_does_not_claim_otherwise():
    res = analyse([("D (MLPH)", "d/d")])
    report = pigment_report(res, recommend(res, "undilute"), "undilute")
    assert "mechanism for that goal" not in report


def test_the_ranking_validates_species_against_the_library():
    import pytest as _pytest
    from apvd.model import Config
    from apvd.parts.species import SPECIES
    from apvd.ranking import rank_vector_options
    for species in SPECIES:
        assert rank_vector_options(Config(species=species, strategy="eumel", gene="CBD103")).species == species
    with _pytest.raises(ValueError):
        rank_vector_options(Config(species="ferret", strategy="eumel", gene="CBD103"))
