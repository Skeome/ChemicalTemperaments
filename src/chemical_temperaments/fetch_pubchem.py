"""Fetch a compound from PubChem PUG REST, by name or by InChIKey.

Uses only the standard library (urllib), so it works where ``requests``
is not installed. Rate-limited: one request at a time with a pause
between requests. Never invents a structure: a compound PubChem does
not return is reported as not found.
"""

import json
import time
import urllib.parse
import urllib.request
from dataclasses import dataclass
from typing import Optional

PUG_BASE = "https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound"
DEFAULT_PAUSE_SECONDS = 0.2

# Properties returned by PubChem. CanonicalSMILES is the flat structure;
# IsomericSMILES carries stereochemistry where PubChem has it.
PROPERTIES = (
    "CanonicalSMILES,IsomericSMILES,InChI,InChIKey,MolecularFormula,"
    "MolecularWeight,CanonicalSMILES"
)


@dataclass
class FetchResult:
    found: bool
    name: str
    cid: Optional[int] = None
    canonical_smiles: Optional[str] = None
    isomeric_smiles: Optional[str] = None
    inchi: Optional[str] = None
    inchi_key: Optional[str] = None
    molecular_formula: Optional[str] = None
    error: Optional[str] = None


def _get_json(url: str, timeout: int = 30) -> dict:
    req = urllib.request.Request(url, headers={"Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_compound(name: str, by: str = "name", pause_seconds: float = DEFAULT_PAUSE_SECONDS) -> FetchResult:
    """Fetch one compound from PubChem.

    ``by`` is "name" or "inchikey". Returns FetchResult(found=False)
    with an error message when PubChem has no match or the request fails.
    """
    if by not in ("name", "inchikey"):
        raise ValueError("by must be 'name' or 'inchikey'")
    query = urllib.parse.quote(name, safe="")
    url = f"{PUG_BASE}/{by}/{query}/property/{PROPERTIES}/JSON"
    try:
        data = _get_json(url)
        props = data["PropertyTable"]["Properties"][0]
    except Exception as exc:  # noqa: BLE001 - report, do not raise, for batch use
        return FetchResult(found=False, name=name, error=str(exc))
    finally:
        if pause_seconds:
            time.sleep(pause_seconds)
    return FetchResult(
        found=True,
        name=name,
        cid=props.get("CID"),
        canonical_smiles=props.get("CanonicalSMILES"),
        isomeric_smiles=props.get("IsomericSMILES"),
        inchi=props.get("InChI"),
        inchi_key=props.get("InChIKey"),
        molecular_formula=props.get("MolecularFormula"),
    )
