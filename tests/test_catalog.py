"""Tests for FAILURE_MODES.md catalog parsing."""

from reasoning_checker.catalog import load_default_catalog


def test_loads_all_41_failure_modes() -> None:
    cat = load_default_catalog()
    assert len(cat) == 41
    ids = {m.id for m in cat.all()}
    expected = {f"F{i:02d}" for i in range(1, 42)}
    assert ids == expected


def test_layer_distribution_and_search() -> None:
    cat = load_default_catalog()
    assert len(cat.by_layer("discovery")) == 11
    assert len(cat.by_layer("verification")) == 16
    assert len(cat.by_layer("structural")) == 9
    assert len(cat.by_layer("aggregation")) == 5

    hits = cat.search("leakage")
    assert any(m.id == "F17" for m in hits)

    prompt = cat.format_for_prompt(layers=["verification"])
    assert "F15" in prompt
    assert "F34" not in prompt
