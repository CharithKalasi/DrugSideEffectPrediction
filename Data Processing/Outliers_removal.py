import pandas as pd
from tqdm import tqdm

# Load your CSV files
final_df = pd.read_csv("final_multilabel_ADR_dataset.csv")
freq_df = pd.read_csv("freqDb.csv")

# Clean column names
final_df.columns = final_df.columns.str.strip()
freq_df.columns = freq_df.columns.str.strip()

# Track progress
updates = 0
total = len(freq_df)


print(f"Processing {total} records...\n")

for _, row in tqdm(freq_df.iterrows(), total=total, desc="Updating"):
    cid = row['CID']
    side_effect = row['side_effect_name']

    # Only proceed if the side effect exists as a column
    if side_effect in final_df.columns:
        # Set the corresponding entries to 0 where CID matches
        mask = final_df['CID'] == cid
        before = final_df.loc[mask, side_effect].sum()  # count how many 1s
        final_df.loc[mask, side_effect] = 0
        after = final_df.loc[mask, side_effect].sum()
        updates += int(before - after)

print(f"\n✅ Update complete: {updates} cells set to 0 across {total} CID–side effect pairs.")
    

# Save updated dataset
final_df.to_csv("final_multilabel_ADR_dataset_updated.csv", index=False)
print("💾 Saved as 'final_multilabel_ADR_dataset_updated.csv'")
