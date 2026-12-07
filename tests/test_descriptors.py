"""Tests for descriptor computation."""

import pytest

from chemical_temperaments.descriptors import (
    DESCRIPTOR_NAMES,
    compute_descriptors,
    descriptors_for_smiles,
)
from rdkit import Chem


def test_descriptor_names_are_stable():
    assert DESCRIPTOR_NAMES == [
        "MolWT", "LogP", "TPSA", "HBD", "HBA", "RotatableBonds",
        "FractionCSP3", "NumHeteroAtoms", "MolarRefractivity",
        "AromaticRings", "RingCount",
    ]


def test_menthol_descriptors():
    desc = descriptors_for_smiles("CC1CCC(C(C1)O)C(C)C")
    assert desc["MolWT"] == 156.269
    assert desc["HBD"] == 1
    assert desc["HBA"] == 1
    assert desc["AromaticRings"] == 0
    assert desc["RingCount"] == 1
    assert desc["TPSA"] == 20.23


def test_cinnamaldehyde_is_aromatic():
    desc = descriptors_for_smiles("C1=CC=C(C=C1)/C=C/C=O")
    assert desc["AromaticRings"] == 1
    assert desc["HBD"] == 0
    assert desc["HBA"] == 1


def test_unparseable_raises():
    with pytest.raises(ValueError, match="SMILES_PARSE_FAILED"):
        descriptors_for_smiles("not-a-smiles")


def test_compute_descriptors_takes_a_mol():
    mol = Chem.MolFromSmiles("CCO")
    desc = compute_descriptors(mol)
    assert set(desc) == set(DESCRIPTOR_NAMES)
    assert desc["MolWT"] == 46.069
