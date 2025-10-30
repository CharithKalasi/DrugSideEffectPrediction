#!/usr/bin/env python3
"""
fetch_smiles_chembl.py
Reads /mnt/data/drug_names.csv (expects columns: drug_id, drug_name)
Queries ChEMBL REST API for canonical SMILES for each name.
Saves results to /mnt/data/drug_smiles.csv with columns:
    drug_id, drug_name, smiles, smiles_source, chembl_id, notes
Shows progress percentage and ETA.
"""

import csv
import time
import requests
import pandas as pd
from urllib.parse import quote_plus
from datetime import datetime, timedelta

INPUT_PATH = r"drug_names.csv"
OUTPUT_PATH = r"drug_smiles.csv"
CHembl_BASE = "https://www.ebi.ac.uk/chembl/api/data/molecule"

# Config
REQUEST_TIMEOUT = 10
SLEEP_BETWEEN_REQUESTS = 0.5
MAX_RETRIES = 3
RETRY_BACKOFF = 1.5


def safe_get(url, params=None):
    """GET with retry/backoff, returns response.json() or None."""
    delay = 1.0
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            resp = requests.get(url, params=params, timeout=REQUEST_TIMEOUT)
            resp.raise_for_status()
            return resp.json()
        except requests.RequestException as e:
            if attempt == MAX_RETRIES:
                raise
            time.sleep(delay)
            delay *= RETRY_BACKOFF


def query_chembl_by_pref_name(name):
    params = {"pref_name__iexact": name, "format": "json"}
    return safe_get(CHembl_BASE, params=params)


def query_chembl_by_synonym(name):
    params = {"molecule_synonyms__icontains": name, "format": "json"}
    return safe_get(CHembl_BASE, params=params)


def extract_smiles_from_molecule_entry(mol_entry):
    ms = mol_entry.get("molecule_structures")
    if not ms:
        return None
    return ms.get("canonical_smiles")


def find_smiles_for_name(name):
    """Try multiple ChEMBL queries and return (smiles, source, note)."""
    # 1) Try exact preferred name
    try:
        j = query_chembl_by_pref_name(name)
        if j and j.get("molecules"):
            for mol in j["molecules"]:
                s = extract_smiles_from_molecule_entry(mol)
                if s:
                    return s, "pref_name__iexact", mol.get("molecule_chembl_id")
    except Exception:
        pass

    time.sleep(SLEEP_BETWEEN_REQUESTS)

    # 2) Try synonym match
    try:
        j = query_chembl_by_synonym(name)
        if j and j.get("molecules"):
            for mol in j["molecules"]:
                s = extract_smiles_from_molecule_entry(mol)
                if s:
                    return s, "molecule_synonyms__icontains", mol.get("molecule_chembl_id")
    except Exception:
        pass

    # 3) Fallback search
    try:
        search_url = "https://www.ebi.ac.uk/chembl/api/data/molecule/search"
        params = {"q": name, "format": "json"}
        j = safe_get(search_url, params=params)
        if j and j.get("molecules"):
            for mol in j["molecules"]:
                s = extract_smiles_from_molecule_entry(mol)
                if s:
                    return s, "search_q", mol.get("molecule_chembl_id")
    except Exception:
        pass

    return None, None, "not_found"


def normalize_name(n):
    if pd.isna(n):
        return ""
    return str(n).strip()


def main():
    print("Loading input:", INPUT_PATH)
    df = pd.read_csv(INPUT_PATH, dtype=str)

    if "drug_name" not in df.columns and "name" in df.columns:
        df = df.rename(columns={"name": "drug_name"})
    if "drug_name" not in df.columns:
        raise SystemExit("Input CSV must contain a 'drug_name' column (or 'name').")

    df["smiles"] = ""
    df["smiles_source"] = ""
    df["chembl_id"] = ""
    df["notes"] = ""

    total = len(df)
    print(f"Processing {total} entries...\n")

    start_time = datetime.now()

    for idx, row in df.iterrows():
        drug_name = normalize_name(row["drug_name"])
        if not drug_name:
            df.at[idx, "notes"] = "empty_name"
            continue

        try:
            smiles, source, chembl_id_or_note = find_smiles_for_name(drug_name)
        except Exception as e:
            df.at[idx, "notes"] = f"error:{str(e)}"
            continue

        if smiles:
            df.at[idx, "smiles"] = smiles
            df.at[idx, "smiles_source"] = source
            df.at[idx, "chembl_id"] = chembl_id_or_note or ""
            df.at[idx, "notes"] = "ok"
        else:
            df.at[idx, "notes"] = chembl_id_or_note or "not_found"

        # Progress display
        completed = idx + 1
        pct = (completed / total) * 100
        elapsed = (datetime.now() - start_time).total_seconds()
        avg_time = elapsed / completed
        remaining_time = avg_time * (total - completed)
        eta = datetime.now() + timedelta(seconds=remaining_time)
        print(
        f"[{completed}/{total}] {pct:6.2f}% | {drug_name:<25} | ETA: {eta.strftime('%H:%M:%S')}"
        )

        time.sleep(SLEEP_BETWEEN_REQUESTS)

    print("\n\n✅ Completed.")
    df.to_csv(OUTPUT_PATH, index=False)
    print("Results saved to:", OUTPUT_PATH)


if __name__ == "__main__":
    main()
