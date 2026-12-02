"""Ranking engine, scoring rules and the CLI."""

import pytest

from apvd.cli.run import main
from apvd.model import Config
from apvd.ranking import (config_for_option, explain_option, options_report, parse_explain,
                          rank_vector_options)


def rank(**kw):
    cfg = Config(**{"strategy": "eumel", "gene": "CBD103", **kw})
    return rank_vector_options(cfg, kw.pop("_compartment", ""))


def test_every_layout_and_vector_is_generated_and_ranked():
    res = rank()
    assert len(res.options) == 6                      # 2 vectors x 3 layouts
    assert [o.rank for o in res.options] == list(range(1, 7))
    assert all(0 <= o.applicability <= 100 for o in res.options)


def test_fitting_options_rank_before_options_that_do_not_fit():
    res = rank_vector_options(Config(strategy="resc", gene="MYO5A"), "coat")
    fits = [o.feasible for o in res.options]
    assert fits == sorted(fits, reverse=True)
    assert all(o.applicability == 0 for o in res.options if not o.feasible)


def test_coat_prefers_lentivirus_and_iris_prefers_aav():
    coat = rank_vector_options(Config(strategy="eumel", gene="CBD103"), "coat")
    assert coat.options[0].vector == "lenti"
    iris = rank_vector_options(Config(strategy="iris", gene="TYR"), "iris")
    assert iris.options[0].vector == "aav"


def test_compartment_is_assumed_from_the_strategy_when_not_given():
    assert rank_vector_options(Config(strategy="iris", gene="TYR")).compartment == "iris"
    assert rank_vector_options(Config(strategy="model", gene="TYR")).compartment == "unspecified"


def test_unspecified_compartment_gives_both_vectors_the_same_points():
    res = rank_vector_options(Config(strategy="model", gene="TYR"))
    points = {o.vector: o.score("compartment").points for o in res.options}
    assert points["aav"] == points["lenti"]


def test_keratinocyte_layout_is_punished_for_a_non_secreted_payload():
    res = rank_vector_options(Config(strategy="skin", gene="TYR"), "skin")
    kerat = next(o for o in res.options if o.arrangement == "kerat")
    mel = next(o for o in res.options if o.arrangement == "melspec" and o.vector == kerat.vector)
    assert kerat.score("expression").points < mel.score("expression").points


def test_keratinocyte_layout_is_fine_for_a_secreted_payload():
    res = rank_vector_options(Config(strategy="pheo", gene="ASIP"), "coat")
    kerat = next(o for o in res.options if o.arrangement == "kerat")
    assert kerat.score("expression").points >= 15


def test_modifications_are_applied_measured_and_explained():
    res = rank_vector_options(Config(strategy="resc", gene="OCA2", purpose="clinical"), "coat")
    aav = next(o for o in res.options if o.vector == "aav")
    assert aav.applied_mods
    assert all(m.change and m.reason for m in aav.mods)
    for m in aav.applied_mods:
        assert isinstance(m.bp, int)
    text = explain_option(res, res.options.index(aav))
    assert "Modifications to option" in text and "WHY IT WAS SUGGESTED" in text


def test_optimize_off_keeps_the_plain_layout():
    on = rank_vector_options(Config(strategy="resc", gene="OCA2", purpose="clinical"), "coat", optimize=True)
    off = rank_vector_options(Config(strategy="resc", gene="OCA2", purpose="clinical"), "coat", optimize=False)
    assert all(not o.mods for o in off.options)
    assert any(a.cassette != b.cassette for a, b in zip(on.options, off.options))


def test_marker_is_removed_for_work_in_an_animal():
    res = rank_vector_options(Config(strategy="model", gene="TYR", marker="EGFP", purpose="clinical"), "coat")
    assert all(o.config.marker == "none" for o in res.options)


def test_pasted_insert_motifs_cost_points_in_lentivirus_only():
    seq = "ATG" + "AATAAA" + "GCT" * 60
    res = rank_vector_options(Config(strategy="resc", gene="Custom", sequence=seq), "coat")
    lenti = next(o for o in res.options if o.vector == "lenti")
    aav = next(o for o in res.options if o.vector == "aav")
    assert lenti.score("insert").points < aav.score("insert").points


def test_reports_mention_welfare_and_the_scoring_rules():
    text = options_report(rank())
    assert "no medical benefit" in text
    assert "How the score works" in text
    assert "Nothing in the score rewards a cosmetic goal" in text


def test_config_for_option_carries_the_basis():
    res = rank()
    cfg = config_for_option(Config(strategy="eumel", gene="CBD103"), res, res.options[0])
    assert cfg.vector == res.options[0].vector
    assert "Vector option #1" in cfg.basis


def test_parse_explain():
    assert parse_explain("all", 3) == [0, 1, 2]
    assert parse_explain("2", 3) == [1]
    for bad in ("0", "4", "x"):
        with pytest.raises(ValueError):
            parse_explain(bad, 3)


# ---- CLI ---------------------------------------------------------------

def test_cli_list_and_version(capsys):
    assert main(["--list"]) == 0
    out = capsys.readouterr().out
    assert "Strategies and their genes" in out and "Dog loci" in out
    with pytest.raises(SystemExit):
        main(["--version"])


def test_cli_builds_files(tmp_path, capsys):
    assert main(["--species", "cat", "--strategy", "resc", "--gene", "MLPH", "--out", str(tmp_path)]) == 0
    out = capsys.readouterr().out
    assert "Design checks" in out and "Files written" in out
    assert len(list(tmp_path.iterdir())) == 4


def test_cli_rank_and_use_option(tmp_path, capsys):
    assert main(["--rank", "--explain", "all", "--gene", "CBD103", "--out", str(tmp_path)]) == 0
    assert "Rank" in capsys.readouterr().out
    assert main(["--use-option", "1", "--gene", "CBD103", "--out", str(tmp_path)]) == 0


def test_cli_panel_to_design(tmp_path, capsys):
    panel = tmp_path / "panel.tsv"
    assert main(["--example-panel", str(panel), "--species", "dog"]) == 0
    assert main(["--panel", str(panel), "--want", "black", "--out", str(tmp_path)]) == 0
    out = capsys.readouterr().out
    assert "Predicted phenotype" in out and "Suggested designs" in out
    assert main(["--panel", str(panel), "--want", "black", "--design-from-panel", "1",
                 "--out", str(tmp_path)]) == 0
    summary = next(p for p in tmp_path.iterdir() if p.suffix == ".txt" and p.name.startswith("pAAV"))
    assert "Design basis" in summary.read_text(encoding="utf-8")


def test_cli_errors_are_reported_not_raised(capsys):
    assert main(["--strategy", "nonsense"]) == 2
    assert "Error" in capsys.readouterr().err
    assert main(["--design-from-panel", "1"]) == 2


def test_cli_strict_fails_on_an_error(tmp_path):
    assert main(["--strategy", "resc", "--gene", "MYO5A", "--vector", "aav", "--strict",
                 "--out", str(tmp_path)]) == 1
