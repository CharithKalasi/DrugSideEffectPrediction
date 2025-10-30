# 🚀 QUICK START GUIDE - Enhanced Model with Visualizations

## What's New? 🎨

Your model now includes:
- ✅ **Confusion Matrix** for top 12 side effects
- ✅ **Training vs Validation Loss** plots
- ✅ **Validation Accuracy** over epochs
- ✅ **Complete Metrics**: F1, Accuracy, Precision, Recall, Hamming Loss
- ✅ **Automated Report Generation**

---

## Step 1: Install Dependencies (One Time Only)

### Option A: Using Conda (Recommended)
```powershell
conda create -n drug-adr python=3.10 -y
conda activate drug-adr
conda install -c conda-forge rdkit -y
pip install torch pandas scikit-learn tqdm joblib matplotlib seaborn
```

### Option B: Using Pip Only
```powershell
pip install torch pandas scikit-learn tqdm joblib matplotlib seaborn rdkit-pypi
```

---

## Step 2: Verify Setup ✅

```powershell
python validate_setup.py
```

**Expected output:**
```
✓ PyTorch installed
✓ RDKit installed
✓ All dependencies installed!
✓ Data files OK!
✓ RDKit working correctly!
```

---

## Step 3: Train the Model 🏋️

```powershell
python model.py
```

**What happens:**
1. Loads data (1105 drugs × 299 side effects)
2. Trains for 20 epochs (~5-10 minutes)
3. Generates all visualizations automatically
4. Saves comprehensive reports

**Expected output:**
```
Using device: cuda
Dataset: 1105 samples, 2048 features, 299 classes
Starting training...
Epoch 1/20: Train Loss = 0.2847, Val Loss = 0.2456, Val F1 = 0.6234...
...
Generating training history plots...
✓ Training history plot saved to plots/training_history.png
✓ Confusion matrices saved to plots/confusion_matrices.png
✓ Metrics comparison saved to plots/metrics_comparison.png
✓ Detailed metrics report saved to plots/detailed_metrics.txt

================================================================================
                         FINAL TEST RESULTS
================================================================================
Micro F1 Score:      0.7245
Macro F1 Score:      0.6834
Micro Precision:     0.7456
Micro Recall:        0.7048
Accuracy:            0.8234
Hamming Loss:        0.0389
================================================================================
```

---

## Step 4: View Results 📊

### View All Results
```powershell
python view_results.py
```

### View Specific Results
```powershell
python view_results.py --metrics      # Show metrics only
python view_results.py --plots        # Open all plots
python view_results.py --report       # Detailed report
```

### Open Plots Manually
```powershell
# Windows
start plots\training_history.png
start plots\confusion_matrices.png
start plots\metrics_comparison.png

# Or open folder
explorer plots
```

---

## Step 5: Make Predictions 🔮

```powershell
# Predict for Aspirin
python predict.py --smiles "CC(=O)OC1=CC=CC=C1C(=O)O"

# Show top 20 predictions
python predict.py --smiles "CC(=O)OC1=CC=CC=C1C(=O)O" --top_k 20
```

**Expected output:**
```
Loading trained model...
Model loaded successfully. Device: cuda
Input SMILES: CC(=O)OC1=CC=CC=C1C(=O)O

Predicted side effects (showing top 10):
--------------------------------------------------------------------------------
  1. Nausea                                      | Prob: 0.8234 | Threshold: 0.4521
  2. Headache                                    | Prob: 0.7891 | Threshold: 0.5012
  3. Dizziness                                   | Prob: 0.7456 | Threshold: 0.4823
  ...
--------------------------------------------------------------------------------
```

---

## 📁 Generated Files

After training, you'll have:

```
checkpoints/
├── final_model.pt              # Trained model
├── best_model.pt               # Best checkpoint
├── thresholds.npy              # Decision thresholds
├── test_metrics.json           # All metrics (JSON)
├── training_history.json       # Training curves data
├── label_names.json            # Side effect names
└── inference_bundle.joblib     # Complete package

plots/
├── training_history.png        # 📈 Training curves
├── confusion_matrices.png      # 🎯 Confusion matrices
├── metrics_comparison.png      # 📊 Metrics bar chart
└── detailed_metrics.txt        # 📝 Text report
```

---

## 🎯 What Each Visualization Shows

### 1. Training History (`training_history.png`)
4 plots in one:
- Top-left: Training vs Validation Loss
- Top-right: Validation F1 Score
- Bottom-left: Validation Accuracy  
- Bottom-right: Validation Hamming Loss

**Look for**: Decreasing loss, increasing F1/Accuracy

### 2. Confusion Matrices (`confusion_matrices.png`)
12 confusion matrices for most common side effects

**Format per matrix:**
```
                Predicted 0  Predicted 1
Actual 0            TN           FP
Actual 1            FN           TP
```

**Look for**: High TP and TN values

### 3. Metrics Comparison (`metrics_comparison.png`)
Bar chart showing:
- Micro F1, Macro F1
- Precision, Recall
- Accuracy

**Look for**: All bars above 0.70

### 4. Detailed Report (`detailed_metrics.txt`)
Text file with:
- Overall metrics summary
- Top 20 side effects by F1 score
- Per-class Precision, Recall, F1, Support

---

## ⚡ Quick Commands

```powershell
# All-in-one helper
python run.py validate       # Check setup
python run.py train          # Train model
python run.py predict "..."  # Predict
python run.py info           # Show info
python run.py examples       # Example SMILES

# Direct commands
python validate_setup.py     # Check setup
python model.py              # Train (with visualizations!)
python view_results.py       # View results
python predict.py --smiles "CC(=O)OC1=CC=CC=C1C(=O)O"
```

---

## 📊 Expected Performance

After 20 epochs, typical results:

| Metric | Expected Value |
|--------|----------------|
| Micro F1 | 0.70 - 0.75 |
| Macro F1 | 0.65 - 0.70 |
| Precision | 0.72 - 0.78 |
| Recall | 0.68 - 0.73 |
| Accuracy | 0.80 - 0.85 |
| Hamming Loss | 0.03 - 0.05 |

---

## 🐛 Troubleshooting

### "Import rdkit could not be resolved"
```powershell
# Use conda (easiest)
conda install -c conda-forge rdkit
# Or pip
pip install rdkit-pypi
```

### "No module named 'matplotlib'"
```powershell
pip install matplotlib seaborn
```

### Training is slow
- Normal on CPU: ~10 minutes
- With GPU: ~3-5 minutes
- Reduce `EPOCHS` or `BATCH_SIZE` if needed

### Plots not showing
- Plots are saved to `plots/` folder
- Open manually: `explorer plots`
- Or use: `python view_results.py --plots`

---

## 🎉 Success Checklist

- [ ] Dependencies installed
- [ ] Validation passed (`python validate_setup.py`)
- [ ] Training completed (`python model.py`)
- [ ] Plots generated in `plots/` folder
- [ ] Metrics look good (F1 > 0.70)
- [ ] Predictions working (`python predict.py --smiles "..."`)

---

## 🔥 Ready to Go!

You have everything you need:
1. ✅ Fixed and enhanced code
2. ✅ Comprehensive visualizations
3. ✅ Detailed metrics tracking
4. ✅ Easy-to-use scripts
5. ✅ Complete documentation

**Just run:**
```powershell
python model.py
```

And watch the magic happen! 🚀✨

---

**Questions?** Check:
- `README.md` - Full documentation
- `VISUALIZATION_UPDATE.md` - Visualization details
- `PROJECT_STATUS.md` - Project status
- `plots/detailed_metrics.txt` - After training

**Last Updated**: October 30, 2025
