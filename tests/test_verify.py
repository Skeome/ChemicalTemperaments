"""Tests for the verification gate."""

from chemical_temperaments.verify import verify_compound, verify_batch


def test_menthol_passes():
    result = verify_compound("menthol", "CC1CCC(C(C1)O)C(C)C", "C10H20O")
    assert result.passed
    assert result.computed_formula == "C10H20O"
    assert result.descriptors["MolWT"] == 156.269


def test_6_gingerol_passes():
    result = verify_compound(
        "6-gingerol", "CCCCC[C@@H](CC(=O)CCC1=CC(=C(C=C1)O)OC)O", "C17H26O4"
    )
    assert result.passed
    assert result.computed_formula == "C17H26O4"


def test_isomenthone_typo_patch_verifies():
    # Original file had =0 (zero); patched to =O, per Skyler 2026-12-06.
    patched = verify_compound("Isomenthone", "CC1CCC(C(=O)C1)C(C)C", "C10H18O")
    assert patched.passed
    assert patched.computed_formula == "C10H18O"
    unpatched = verify_compound("Isomenthone", "CC1CCC(C(=0)C1)C(C)C", "C10H18O")
    assert not unpatched.passed
    assert unpatched.reason == "SMILES_PARSE_FAILED"


def test_deliberately_wrong_formula_fails():
    # Benzene is C6H6, not C10H20O. A wrong formula must fail, never pass.
    result = verify_compound("benzene", "c1ccccc1", "C10H20O")
    assert not result.passed
    assert "FORMULA_MISMATCH" in result.reason
    assert result.computed_formula == "C6H6"


def test_unparseable_smiles_fails():
    result = verify_compound("bad", "not-a-smiles", "C10H20O")
    assert not result.passed
    assert result.reason == "SMILES_PARSE_FAILED"


def test_blank_expected_formula_fails():
    result = verify_compound("menthol", "CC1CCC(C(C1)O)C(C)C", "")
    assert not result.passed
    assert result.reason == "NO_EXPECTED_FORMULA"


def test_verify_batch_counts():
    passed, failed = verify_batch([
        ("menthol", "CC1CCC(C(C1)O)C(C)C", "C10H20O"),
        ("benzene", "c1ccccc1", "C10H20O"),
    ])
    assert len(passed) == 1
    assert len(failed) == 1
