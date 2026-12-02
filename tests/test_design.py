"""Design builder and export tests."""

import pytest

from apvd.design.builder import build_design
from apvd.export.fasta import to_fasta
from apvd.export.files import write_outputs
from apvd.export.genbank import to_genbank
from apvd.export.summary import to_summary
from apvd.export.svgmap import to_svg
from apvd.model import Config


def levels(design):
    return {level for level, _text in design.messages}


def texts(design):
    return "\n".join(text for _level, text in design.messages)


def test_aav_default_builds_and_is_consistent():
    d = build_design(Config(species="dog", vector="aav", strategy="eumel", gene="CBD103"))
    assert d.total == len(d.seq)
    assert sum(f.length for f in d.features) == d.total
    assert d.features[0].start == 1
    for a, b in zip(d.features, d.features[1:]):
        assert b.start == a.end + 1
    assert d.features[0].id == "itr5"
    assert any(f.id == "itr3" for f in d.features)
    assert "pAAV-Cf-TYRmin>CBD103" == d.name


def test_cat_name_and_species_tag():
    d = build_design(Config(species="cat", vector="lenti", strategy="resc", gene="MLPH"))
    assert d.name.startswith("pLV-Fc-")
    assert d.species == "cat"


def test_secreted_payload_gets_a_signal_peptide():
    d = build_design(Config(strategy="pheo", gene="ASIP", promoter="K14min"))
    assert any(f.id == "sig" for f in d.features)
    assert "secreted" in texts(d)


def test_keratinocyte_promoter_with_non_secreted_payload_is_an_error():
    d = build_design(Config(strategy="skin", gene="TYR", promoter="K14"))
    assert "error" in levels(d)
    assert "never reach a melanosome" in texts(d)


def test_unrestricted_promoter_warns():
    d = build_design(Config(strategy="resc", gene="MLPH", promoter="CMV"))
    assert "not cell-type restricted" in texts(d)


def test_proliferative_payload_warns_about_melanoma():
    d = build_design(Config(strategy="skin", gene="MITF", promoter="TYRmin"))
    assert "melanoma" in texts(d)


def test_myo5a_does_not_fit_aav():
    d = build_design(Config(vector="aav", strategy="resc", gene="MYO5A"))
    assert "error" in levels(d)
    assert "packaging limit" in texts(d)


def test_small_payload_fits_aav():
    d = build_design(Config(vector="aav", strategy="eumel", gene="CBD103"))
    cassette = sum(f.length for f in d.features if f.in_cassette)
    assert cassette < 4700
    assert "error" not in levels(d)


def test_coat_plus_aav_warns_about_the_hair_cycle():
    d = build_design(Config(vector="aav", compartment="coat", strategy="eumel", gene="CBD103"))
    assert "hair" in texts(d)


def test_iris_warns_about_the_eye():
    d = build_design(Config(vector="aav", strategy="iris", gene="TYR"))
    assert "glaucoma" in texts(d)


def test_cosmetic_purpose_is_flagged():
    d = build_design(Config(purpose="cosmetic", strategy="eumel", gene="CBD103"))
    assert "cosmetic" in texts(d).lower()


def test_guide_builds_a_hairpin():
    d = build_design(Config(strategy="guide", gene="TYR", target="GCACCTGTTAACGCGGATAAA"))
    guide = next(f for f in d.features if f.id == "guide")
    assert guide.length == 21 + 9 + 21
    assert any(f.id == "u6" for f in d.features)


def test_guide_rejects_a_poly_t_target():
    d = build_design(Config(strategy="guide", gene="TYR", target="GCACCTTTTTAACGCGGATAAA"))
    assert "error" in levels(d)


def test_override_replaces_a_placeholder_and_rejects_built_ins():
    d = build_design(Config(strategy="eumel", gene="CBD103", overrides={"prom": "ACGT" * 10}))
    prom = next(f for f in d.features if f.id == "prom")
    assert prom.length == 40 and prom.custom
    with pytest.raises(ValueError):
        build_design(Config(strategy="eumel", gene="CBD103", overrides={"goi": "ACGT"}))
    with pytest.raises(ValueError):
        build_design(Config(strategy="eumel", gene="CBD103", overrides={"nope": "ACGT"}))


def test_unknown_options_raise():
    for bad in (Config(species="ferret"), Config(vector="adeno"), Config(strategy="bleach"),
                Config(compartment="tail"), Config(purpose="fun")):
        with pytest.raises(ValueError):
            build_design(bad)


def test_exports(tmp_path):
    d = build_design(Config(strategy="resc", gene="TYRP1"))
    gb, fa, svg, summary = to_genbank(d), to_fasta(d), to_svg(d), to_summary(d)
    assert gb.startswith("LOCUS") and gb.rstrip().endswith("//")
    assert gb.count("/label=") == len(d.features)
    assert fa.startswith(">") and len("".join(fa.splitlines()[1:])) == d.total
    assert svg.startswith("<svg") and svg.rstrip().endswith("</svg>")
    assert "Welfare" in summary
    paths = write_outputs(d, str(tmp_path))
    assert len(paths) == 4
    for p in paths:
        assert p and open(p, encoding="utf-8").read()


# ---- regressions found in the audit ---------------------------------------

def test_skin_strategy_defaults_do_not_produce_an_error():
    """The skin strategy shipped with a keratinocyte promoter and a melanosomal enzyme as
    its defaults, so every fresh skin design opened as a hard error."""
    from apvd.parts.strategies import STRATEGIES
    d = build_design(Config(strategy="skin", gene=STRATEGIES["skin"]["genes"][0]))
    assert "error" not in levels(d)


def test_pasted_secreted_orf_does_not_get_a_second_signal_peptide():
    """A secreted payload's own ORF already carries its native signal peptide; adding the
    library one gave the cassette two in a row, which would not cleave."""
    seq = "ATG" + "GCT" * 130
    d = build_design(Config(strategy="pheo", gene="ASIP", sequence=seq))
    assert not any(f.id == "sig" for f in d.features)
    assert "two signal peptides" in texts(d)


def test_placeholder_secreted_payload_keeps_the_signal_peptide_for_sizing():
    d = build_design(Config(strategy="pheo", gene="ASIP"))
    assert any(f.id == "sig" for f in d.features)
    assert "signal peptide is included" in texts(d)


def test_every_strategy_default_builds_without_an_error():
    from apvd.parts.strategies import STRATEGIES
    for key, S in STRATEGIES.items():
        d = build_design(Config(strategy=key, gene=S["genes"][0],
                                target="GCACCTGTTAACGCGGATAAA" if key == "guide" else ""))
        assert "error" not in levels(d), "%s defaults produce an error: %s" % (key, texts(d))


def test_signal_peptide_placeholder_can_be_overridden():
    """sig is written as N, so it is exactly what --override exists for; it was wrongly
    listed among the elements that carry a built-in sequence."""
    d = build_design(Config(strategy="pheo", gene="ASIP", overrides={"sig": "ATGAAACTGCTG"}))
    sig = next(f for f in d.features if f.id == "sig")
    assert sig.length == 12 and sig.custom


def test_keratinocyte_promoter_with_an_unknown_payload_warns_rather_than_errors():
    """Whether a payload outside the library is secreted cannot be known here, so
    refusing the design outright was wrong."""
    custom = build_design(Config(strategy="skin", gene="MySecretedRecruiter", promoter="K14"))
    assert "error" not in levels(custom)
    assert "cannot be checked here" in texts(custom)
    library = build_design(Config(strategy="skin", gene="TYR", promoter="K14"))
    assert "error" in levels(library)


def test_a_lentiviral_cassette_past_the_packaging_ceiling_is_an_error():
    """The ranking called this unpackageable while the design checks called it merely
    large, so --strict let a vector through that cannot be made."""
    big = "ATG" + "GCT" * 3200
    d = build_design(Config(vector="lenti", strategy="resc", gene="Custom", sequence=big))
    assert "error" in levels(d)
    assert "stops packaging" in texts(d)


def test_capacity_rules_come_from_one_table():
    from apvd.parts.elements import CAPACITY as parts_capacity
    from apvd.ranking.tables import CAPACITY as ranking_capacity
    assert parts_capacity is ranking_capacity


def test_the_design_checks_and_the_ranking_agree_about_what_fits():
    from apvd.ranking import rank_vector_options
    big = "ATG" + "GCT" * 3200
    res = rank_vector_options(Config(strategy="resc", gene="Custom", sequence=big), "coat")
    for option in res.options:
        has_error = any(lv == "error" and ("not package" in tx or "stops packaging" in tx)
                        for lv, tx in option.design.messages)
        assert has_error == (not option.feasible), option.title
