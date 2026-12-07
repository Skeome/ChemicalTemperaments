# compound-db fill progress — FINAL

Scope: all known compounds per TCMSP-e herb, unique compounds only in
`compound-db.csv`, every herb-compound occurrence in `herb_compound_map.csv`.
No temperament derivation yet — database fill only, as instructed.

- Last batch completed: rescue pass (PubChem connectivity match) + final cleanup
- Herbs fully processed: 501 / 502 (herbs with at least one row in herb_compound_map.csv)
- Total rows in compound-db.csv: 11,264
- Complete rows (SMILES + descriptors): 11,264
- Unique InChIKeys in compound-db.csv: 11,264 (no duplicates)
- Herb-compound associations in herb_compound_map.csv: 33,645
- Map rows with a canonical SMILES: 31,164 (2,481 associations are to
  compounds not found in PubChem — recorded with InChIKey, no SMILES)
- Skipped / excluded entries logged: 1,427 in compound-db_skipped.log
  (1,426 unique InChIKeys still not in PubChem by full key or connectivity
  key, + chenxiang)
- PubChem cache entries: 11,255

## Batches run
- Batch 0: filled descriptors for the 9 existing rows (8 pass; Isomenthone
  failed on a =0 typo, patched 2026-12-06 per Skyler, see below) and processed the 20 stub herbs (17 in the master list)
- Batches 1–5: alphabetical 50-herb batches (remaining-list numbering)
- Batches 6–11: alphabetical 50-herb batches (absolute numbering)
- Missing-herb catch-up (2 × 50): the early batch renumbering shifted after
  each run and skipped 100 herbs (caowu–jinyingzi); re-run explicitly via
  `--only-herbs` — 1,306 further unique compounds added
- Rescue pass: 3,605 unique skipped InChIKeys tried by connectivity key
  (first block + UHFFFAOYSA-N); 1,854 new compounds added, 325 already in
  the db as a PubChem stereoisomer, 2,613 map rows updated, 1,426 still
  not found in PubChem at all

## Verification status in compound-db.csv
- Fully verified (independent formula matched): 3,054
- Verified (PubChem formula only): 6,356
- Verified (PubChem connectivity match; TCMSP stereo InChIKey not in
  PubChem): 1,854
- Verified as stereoisomeric mixture: 0

Random re-verification audit (RDKit formula gate): 0 failures in 40 sampled
rows (and 0 in 30 sampled earlier). No duplicate InChIKeys. All 197
duplicate-canonical-SMILES groups checked earlier are distinct
stereoisomers (distinct isomeric SMILES / InChIKey).

## Skipped / unresolved
- chenxiang — the one herb with no row in herb_compound_map.csv. It has
  zero rows in compound_master.csv and no verified marker. Its TCMSP-e
  LatinName 'Linderae Radix' appears erroneous (Linderae Radix is Wuyao);
  agarwood is Aquilaria spp., >300 compounds in Wang et al. 2018,
  Molecules 23:342. Needs table extraction in a follow-up; nothing guessed.
- 1,426 unique InChIKeys not in PubChem by full key or connectivity key
  (mostly TCMSP-generated stereoisomers / `_qt` aglycone fragments).
  Recorded in herb_compound_map.csv with InChIKey and no SMILES, and in
  compound-db_skipped.log.
- Isomenthone (non-stereospecified mixture), original row 3: SMILES
  `CC1CCC(C(=0)C1)C(C)C` (=0, zero) failed RDKit parsing. Patched
  2026-12-06 per Skyler: =0 -> =O, re-verified with RDKit, formula
  C10H18O matches, descriptors filled. Skyler clarified the no-patch
  rule was Claude's, not his: obvious typos may be patched when the
  patched structure verifies.
- 3 blank stub placeholder rows removed at final cleanup (shi liu,
  dang yao, huang bai — not TCMSP-e herbs; huangbo is covered under its
  own pinyin, with all its compounds).
- sangbaipi has only 1 map row (a verified-batch marker); it has no rows
  in compound_master.csv, so its full compound list is thin in this fill.
  Same caveat applies to waleng (1), nuodaogen (2), houzao (2).

## Notes
- ChEBI / ChemSpider IDs are blank for new rows: not returned by PubChem
  PUG REST bulk properties.
- botanicalBinomial is blank for new TCMSP rows: compound_master does not
  carry a true binomial; basePlant holds the TCMSP Latin drug name.
- compound-db.csv column order and header are unchanged from the original.
- Pipeline: src/fill_compound_db.py (PubChem PUG REST bulk by InChIKey,
  verify_compound.py RDKit gate, descriptor computation) and
  src/rescue_pubchem_connectivity.py (connectivity rescue pass).
  PubChem cache: data/compounds/_pubchem_cache.json (11,255 entries).
