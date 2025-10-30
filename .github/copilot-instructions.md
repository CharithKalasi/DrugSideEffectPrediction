<!-- .github/copilot-instructions.md -->
# Quick orientation for AI coding agents

This repository is a small Python data-processing project for building a drug SMILES / adverse-drug-reaction (ADR) dataset. The guidance below highlights concrete patterns, filenames, and workflows so an AI agent can be productive immediately.

Keep this short and actionable — reference files are given so suggestions can use real examples.

## Big picture
- Purpose: populate canonical SMILES for drugs and produce a multi-label ADR dataset (CSV-based ETL). Primary artifacts are CSVs in the repository root (e.g. `drug_names.csv`, `drug_smiles.csv`, `final_multilabel_ADR_dataset.csv`).
- Main data flow (linear):
  - `drug_names.csv` --(smiles_from_chembl.py)--> `drug_smiles.csv`
  - `drug_smiles.csv` --(pubchem_for_missing.py)--> `drug_smiles_completed.csv`
  - `final_multilabel_ADR_dataset.csv` + `freqDb.csv` --(Outliers_removal.py)--> `final_multilabel_ADR_dataset_updated.csv`

## Key scripts and how they are used (examples)
- `smiles_from_chembl.py` — queries ChEMBL for canonical SMILES. Expects `drug_names.csv` with a `drug_name` column. Produces `drug_smiles.csv` with columns: `drug_id, drug_name, smiles, smiles_source, chembl_id, notes`.
  - Run: `python smiles_from_chembl.py`
  - Note: uses `requests`, `pandas`. It sets `notes` to `ok` / `not_found` / `error:...`.

- `pubchem_for_missing.py` — backfills missing SMILES from PubChem. Reads `drug_smiles.csv` and writes `drug_smiles_completed.csv`.
  - Run: `python pubchem_for_missing.py`
  - Note: treats `smiles` empty/`not_found` as missing; updates `smiles_source` to `pubchem` when found.

- `Outliers_removal.py` — applies manual corrections listed in `freqDb.csv` to `final_multilabel_ADR_dataset.csv` (zeroes out flagged CID × side-effect cells). Writes `final_multilabel_ADR_dataset_updated.csv`.
  - Run: `python Outliers_removal.py`
  - Expect `freqDb.csv` to contain `CID` and `side_effect_name` columns; `final_multilabel_ADR_dataset.csv` must contain a `CID` column and columns named for side effects.

## Project-specific conventions and patterns
- All scripts use relative paths to CSVs in repository root. Do not rename files unless you update every script that references them.
- Output filenames follow a small set of suffix conventions: `_completed.csv`, `_updated.csv`. New steps should follow this pattern.
- Columns and status values are canonical and significant: e.g. `notes` values include `ok`, `not_found`, `error:...`; `smiles_source` is used to indicate provenance (e.g. `pref_name__iexact`, `molecule_synonyms__icontains`, `pubchem`). Use these exact tokens when writing code that consumes results.
- Defensive parsing: scripts commonly use `dtype=str` when reading CSVs to avoid NaN/float coercion (see `smiles_from_chembl.py`). Follow that when modifying data-loading logic.

## External integrations and rate-limits
- Two HTTP API integrations are used: ChEMBL (`https://www.ebi.ac.uk/chembl/api/...`) and PubChem REST API. Scripts include constants like `SLEEP_BETWEEN_REQUESTS`, `REQUEST_TIMEOUT`, `MAX_RETRIES` and simple backoff. Preserve or respect these constants when adding new network calls to avoid ratelimiting.

## Error/exception handling style
- The codebase favors: catch exceptions, record an explanation in the `notes` column, and continue processing (not aborting the whole run). When adding changes, maintain this non-fatal behavior for long-running ETL scripts.

## Dependencies & runtime
- Python scripts expect a standard Python 3 environment with these packages (explicit): `pandas`, `requests`, `tqdm`. Pin versions if creating a `requirements.txt`.
- There is no repository-level test or build system. Run scripts directly from the repository root.

## Safety checks and small examples to reference
- Before mutating dataset-wide CSVs, scripts typically:
  - load CSV with `dtype=str` (avoid dtype surprises),
  - normalize names with `.strip()` and simple guards,
  - update specific columns and write to a new file (never overwrite original source file in-place).

- Example check (Outliers_removal pattern): ensure the `side_effect_name` value actually exists in the target dataset's columns before setting values to `0`.

## What AI agents should do (concrete, non-goal advice)
- When proposing code changes, reference specific files (the small list above) and prefer non-breaking edits: add new scripts or new output files rather than overwriting primary inputs.
- Use the repository's CSV names and `notes`/`smiles_source` tokens in tests and examples.
- If suggesting network retries or rate-limit behavior, follow existing constants and backoff values; point to `smiles_from_chembl.py` and `pubchem_for_missing.py` as canonical examples.

## Files to inspect first when context is needed
- `smiles_from_chembl.py` — canonical ChEMBL integration patterns
- `pubchem_for_missing.py` — PubChem lookup & polite-rate usage
- `Outliers_removal.py` — how dataset corrections are applied
- `drug_names.csv`, `drug_smiles.csv`, `drug_smiles_found.csv`, `drug_smiles_completed.csv`, `final_multilabel_ADR_dataset.csv`, `freqDb.csv` — canonical inputs/outputs

---
If any section is unclear or you want additional examples (unit tests, suggested `requirements.txt`, or a small runner script), tell me which part to expand and I'll iterate.
