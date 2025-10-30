#!/usr/bin/env python3
"""
backfill_smiles_pubchem.py
Reads the ChEMBL result file (drug_smiles.csv).
Finds missing SMILES using PubChem API.
Saves combined results to drug_smiles_completed.csv.
"""

import time
import requests
import pandas as pd

INPUT_PATH = r"drug_smiles.csv"
OUTPUT_PATH = r"drug_smiles_completed.csv"

REQUEST_TIMEOUT = 10
SLEEP_BETWEEN_REQUESTS = 0.4  # polite delay


def fetch_pubchem_smiles(drug_name):
    """Query PubChem for canonical SMILES by name."""
    try:
        url = f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{drug_name}/property/CanonicalSMILES/JSON"
        resp = requests.get(url, timeout=REQUEST_TIMEOUT)
        if resp.status_code == 200:
            data = resp.json()
            props = data.get("PropertyTable", {}).get("Properties", [])
            if props:
                return props[0].get("CanonicalSMILES")
    except Exception:
        pass
    return None


def main():
    print("Loading:", INPUT_PATH)
    df = pd.read_csv(INPUT_PATH, dtype=str)

    # Identify missing rows
    missing_mask = (df["smiles"].isna()) | (df["smiles"] == "") | (df["notes"].str.contains("not_found", case=False, na=False))
    missing_df = df[missing_mask]
    total_missing = len(missing_df)

    print(f"Found {total_missing} entries without SMILES — querying PubChem...")

    for idx in missing_df.index:
        name = str(df.at[idx, "drug_name"]).strip()
        if not name:
            continue
        smiles = fetch_pubchem_smiles(name)
        if smiles:
            df.at[idx, "smiles"] = smiles
            df.at[idx, "smiles_source"] = "pubchem"
            df.at[idx, "notes"] = "ok"
            print(f"[OK] {name} -> {smiles[:50]}...")
        else:
            print(f"[MISS] {name}")
        time.sleep(SLEEP_BETWEEN_REQUESTS)

    df.to_csv(OUTPUT_PATH, index=False)
    print("\n✅ Done. Combined results saved to:", OUTPUT_PATH)


if __name__ == "__main__":
    main()
