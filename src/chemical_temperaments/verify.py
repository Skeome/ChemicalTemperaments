"""Two-tier verification gate for compounds.

Tier 1: the SMILES must parse in RDKit.
Tier 2: the molecular formula RDKit computes from the SMILES must match
an independently stated formula for that compound.

Mismatches are excluded, never patched -- except for an obvious typo,
which may be patched only when the patched structure parses and its
computed formula matches. That exception was authorised by Skyler on
2026-12-06, after the Isomenthone case: the original SMILES
``CC1CCC(C(=0)C1)C(C)C`` (``=0``, zero) did not parse; patching it to
``=O`` parses and RDKit computes C10H18O, which matches the stated
formula. The patch, and the verification, are recorded in the notes
for that row, not silently applied.
"""

from dataclasses import dataclass
from typing import Optional

from rdkit import Chem
from rdkit.Chem import Descriptors, rdMolDescriptors


@dataclass
class VerificationResult:
    name: str
    smiles: str
    passed: bool
    computed_formula: Optional[str]
    expected_formula: Optional[str]
    reason: str
    descriptors: Optional[dict] = None


def compute_formula(smiles: str) -> Optional[str]:
    """Return the RDKit-computed molecular formula, or None if unparseable."""
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return None
    return rdMolDescriptors.CalcMolFormula(Chem.AddHs(mol))


def verify_compound(name: str, smiles: str, expected_formula: str) -> VerificationResult:
    """Verify one compound against an independently stated formula.

    ``expected_formula`` must come from a source independent of the
    SMILES itself (a published formula, a vendor sheet, a PubChem
    listing), or the check is circular. A blank expected formula
    cannot pass Tier 2.
    """
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return VerificationResult(
            name=name, smiles=smiles, passed=False,
            computed_formula=None, expected_formula=expected_formula,
            reason="SMILES_PARSE_FAILED",
        )
    computed = rdMolDescriptors.CalcMolFormula(Chem.AddHs(mol))
    if not expected_formula or not expected_formula.strip():
        return VerificationResult(
            name=name, smiles=smiles, passed=False,
            computed_formula=computed, expected_formula=expected_formula,
            reason="NO_EXPECTED_FORMULA",
        )
    if computed != expected_formula.strip():
        return VerificationResult(
            name=name, smiles=smiles, passed=False,
            computed_formula=computed, expected_formula=expected_formula,
            reason=f"FORMULA_MISMATCH: computed={computed} expected={expected_formula.strip()}",
        )
    from .descriptors import compute_descriptors

    return VerificationResult(
        name=name, smiles=smiles, passed=True,
        computed_formula=computed, expected_formula=expected_formula.strip(),
        reason="OK", descriptors=compute_descriptors(mol),
    )


def verify_batch(entries):
    """Verify an iterable of (name, smiles, expected_formula).

    Returns (passed, failed) lists of VerificationResult.
    """
    passed, failed = [], []
    for name, smiles, expected_formula in entries:
        result = verify_compound(name, smiles, expected_formula)
        (passed if result.passed else failed).append(result)
    return passed, failed
