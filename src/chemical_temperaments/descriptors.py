"""RDKit molecular descriptors.

One function, one place where descriptor definitions live, so a
descriptor is never redefined differently in two scripts.
"""

from rdkit import Chem
from rdkit.Chem import Descriptors, rdMolDescriptors

_CORE = {
    "MolWT": Descriptors.MolWt,
    "LogP": Descriptors.MolLogP,
    "TPSA": Descriptors.TPSA,
    "HBD": Descriptors.NumHDonors,
    "HBA": Descriptors.NumHAcceptors,
    "RotatableBonds": Descriptors.NumRotatableBonds,
    "FractionCSP3": Descriptors.FractionCSP3,
    "NumHeteroAtoms": Descriptors.NumHeteroatoms,
    "MolarRefractivity": Descriptors.MolMR,
}

_RINGS = {
    "AromaticRings": rdMolDescriptors.CalcNumAromaticRings,
    "RingCount": rdMolDescriptors.CalcNumRings,
}

DESCRIPTOR_NAMES = list(_CORE) + list(_RINGS)


def compute_descriptors(mol) -> dict:
    """Compute all descriptors for an already-parsed RDKit mol."""
    out = {name: round(func(mol), 3) for name, func in _CORE.items()}
    out.update({name: func(mol) for name, func in _RINGS.items()})
    return out


def descriptors_for_smiles(smiles: str) -> dict:
    """Compute descriptors for a SMILES string. Raises ValueError if it does not parse."""
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        raise ValueError(f"SMILES_PARSE_FAILED: {smiles!r}")
    return compute_descriptors(mol)
