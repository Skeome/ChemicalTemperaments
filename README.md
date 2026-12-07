# ChemicalTemperaments

Can the classical temperaments — Hot, Cold, Wet, Dry — be derived as
emergent qualities from molecular structure?

This repository is a fresh start for that question. It contains a
verified compound database and a small, clean pipeline for verifying
compounds and computing molecular descriptors. It does **not** contain
a temperament model yet.

## The question

Ancient medicine classified plants as hot, cold, wet, or dry by their
effect on the body, not by their physical temperature or moisture.
Capsaicin, for example, was called hot because it makes you feel warm,
not because it is literally hot.

The classical system is a two-dimensional square:

| Element | Qualities |
|---------|-----------|
| Fire    | Hot + Dry |
| Air     | Hot + Wet |
| Water   | Cold + Wet |
| Earth   | Cold + Dry |

Hot, Cold, Wet, and Dry are treated here as principles of behavior —
modes of encounter between a substance and an organism — not as
literal physical properties. The question under test is whether those
qualities can be recovered as emergent properties of molecular
structure, first for organic compounds, and later, if that works,
from the constituent elements, which would allow the same
classification for inorganic compounds.

## Current state

- **Database filled, derivation not started.** The compound database
  in `data/compound-db.csv` is complete for the TCMSP herb list below.
  No temperament model has been fitted, and no temperament predictions
  are in this repository.
- **Compounds: 11,264 unique**, all with SMILES and RDKit descriptors.
- **Herb–compound associations: 33,645**, covering **501 of 502**
  TCMSP herbs.
- **The one unresolved herb is chenxiang.** It has no rows in the
  TCMSP master list, and its TCMSP Latin name (`Linderae Radix`)
  appears erroneous — that is Wuyao, not agarwood. Agarwood is
  *Aquilaria* spp. Nothing was guessed for chenxiang.
- **1,426 InChIKeys were not found in PubChem** at all, mostly
  TCMSP-generated stereoisomers and aglycone fragments. They are
  recorded in `data/herb_compound_map.csv` with an InChIKey and no
  SMILES, and in `data/compound-db_skipped.log`.

### Verification tiers

Not all 11,264 rows are verified to the same strength. The tier is
recorded in the `verificationStatus` column of `compound-db.csv`:

| Tier | Rows |
|------|-----:|
| Fully verified (independent formula matched) | 3,054 |
| Verified, PubChem formula only | 6,356 |
| Verified, PubChem connectivity match only | 1,854 |

The connectivity-match rows are compounds whose TCMSP stereoisomer
InChIKey is not in PubChem; PubChem returned the same connectivity
with a different stereoisomer. They are flagged as such, not presented
as fully verified.

One historical note: Isomenthone in the original file had a typo,
`=0` (zero) instead of `=O` in its SMILES, so it did not parse.
Skyler authorised patching obvious typos when the patched structure
verifies. The patched SMILES parses, RDKit computes formula C10H18O,
which matches, and its descriptors are filled. That rule — patch a
typo only when the patched structure verifies — is the project's rule
going forward.

## Data

| File | Contents |
|------|----------|
| `data/compound-db.csv` | 11,264 unique compounds, one row per compound. Columns: compound name, herb (pinyin), base plant, binomial where known, canonical and isomeric SMILES, InChI, InChIKey, formula, exact mass, PubChem CID, ChEBI / ChemSpider IDs where known, sources, verification status, stereochemistry, and RDKit descriptors. |
| `data/herb_compound_map.csv` | 33,645 herb–compound associations: herb pinyin, herb Latin name, compound name, canonical SMILES, InChIKey, source. A compound that occurs in several herbs appears once in `compound-db.csv` and once per herb here. |
| `data/tcmsp-e_herbs.csv` | The 502-herb TCMSP master list (Chinese name, Latin name, category). |
| `data/compound-db_fill_progress.md` | How the database was filled, batch by batch. |
| `data/compound-db_skipped.log` | Every skipped / excluded entry, with reasons. |

Data sources: TCMSP (Traditional Chinese Medicine Systems
Pharmacology), PubChem, LOTUS, ChEBI, ChemSpider, Dr. Duke's
Database. Temperament ground truth used by the wider project, but
not yet used for a model here: Ramezany et al. 2013
(*J. Drug Delivery Ther.* 3(3), 1–6), Shams Ardekani et al. 2011
(*J. Tradit. Chin. Med.* 31(1), 27–31), and Bartlett's
*The Temper of Herbs*. See `DATA_LICENSES.md` in the previous
repository for third-party terms; third-party data retains its own
terms.

## Install

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

`requirements.txt` lists `rdkit`, `pandas`, `pytest`. The pipeline
itself uses only the standard library plus RDKit and pandas for
fetching; `fetch_pubchem.py` uses `urllib`, not `requests`, so it
works in environments where `requests` is not installed.

RDKit is required. The reference environment used to verify this
repository is RDKit 2026.03.6.

## How to run

Verify a single compound and compute its descriptors:

```bash
python -m chemical_temperaments.build --input data/compound-db.csv --output results/verification_pass.csv
```

That runs the verification gate and descriptor computation over
every row in the input CSV and writes a report. It does **not**
overwrite the input file.

Check the whole database:

```bash
python -m chemical_temperaments.build --input data/compound-db.csv --output results/verification_pass.csv --report results/verification_pass_20261206.md
```

Run the tests:

```bash
pytest
```

## How verification works

`src/chemical_temperaments/verify.py` implements the two-tier gate:

1. The SMILES must parse in RDKit. If it does not parse, the
   compound is excluded.
2. The molecular formula RDKit computes from the SMILES must match
   an independently stated formula for that compound. If it does
   not match, the compound is excluded, never patched — except for
   an obvious typo, which may be patched only when the patched
   structure parses and its computed formula matches.

Descriptors are computed with RDKit in
`src/chemical_temperaments/descriptors.py`: MolWt, LogP, TPSA, HBD,
HBA, RotatableBonds, AromaticRings, FractionCSP3, NumHeteroAtoms,
MolarRefractivity, RingCount.

`src/chemical_temperaments/fetch_pubchem.py` fetches a compound from
PubChem PUG REST by name or by InChIKey, with a pause between
requests. It returns canonical SMILES, isomeric SMILES, InChI,
InChIKey, formula, and PubChem CID, or reports the compound as not
found. It never invents a structure.

## What is NOT in this repository yet

- No temperament model, no fitted coefficients, no predictions.
- No wet/dry labels derived from structure. The TCMSP data used
  here gives hot/cold information; wet/dry must come from Galenic
  ground truth (Ramezany / Ardekani) and has not been fitted yet.
- No inorganic extension. That depends on the organic result first.
- Chenxiang, as noted above.

## Layout

```
ChemicalTemperaments/
  README.md
  requirements.txt
  .gitignore
  .gitattributes
  data/
    compound-db.csv
    herb_compound_map.csv
    tcmsp-e_herbs.csv
    compound-db_fill_progress.md
    compound-db_skipped.log
  src/chemical_temperaments/
    __init__.py
    verify.py
    descriptors.py
    fetch_pubchem.py
    build.py
    cli.py
  tests/
    test_verify.py
    test_descriptors.py
  results/
    verification_pass_20261206.md
```

## License

MIT, see `LICENSE`. Third-party data retains its own terms.
