# Drug Side-Effect Prediction using AI

This project uses deep learning to predict adverse drug reactions (ADRs) from molecular structure (SMILES strings). The model is trained on a multi-label dataset of 1,105 drugs with 299 different side effects.

## 📊 Project Overview

- **Task**: Multi-label classification of drug side effects
- **Input**: Drug molecular structure (SMILES string)
- **Features**: Extended-Connectivity Fingerprints (ECFP, 2048 bits)
- **Model**: Multi-layer Perceptron (MLP) with focal loss for imbalanced classes
- **Dataset**: 1,105 drugs × 299 side effects
- **Performance**: Micro F1-score optimized with per-class threshold tuning

## 🗂️ Project Structure

```
AI Project/
├── model.py                    # Main training script
├── predict.py                  # Inference script for predictions
├── requirements.txt            # Python dependencies
├── README.md                   # This file
│
├── Data/
│   ├── top300_sideeffects_dataset.csv  # Main dataset (CID, SMILES, Drug, side effects)
│   ├── X_ecfp.npy             # Pre-computed ECFP fingerprints (1105 × 2048)
│   └── y_labels.npy           # Multi-label targets (1105 × 299)
│
├── Data Processing/           # ETL pipeline scripts
│   ├── drug_names.csv
│   ├── drug_smiles.csv
│   ├── final_multilabel_ADR_dataset.csv
│   ├── smiles_from_chembl.py
│   ├── pubchem_for_missing.py
│   └── Outliers_removal.py
│
└── checkpoints/               # Model checkpoints (created during training)
    ├── best_model.pt          # Best model based on validation F1
    ├── final_model.pt         # Final trained model
    ├── thresholds.npy         # Per-class decision thresholds
    ├── label_names.json       # Side effect names
    └── inference_bundle.joblib # Complete inference bundle
```

## 🚀 Quick Start

### 1. Environment Setup

**Option A: Using Conda (Recommended for RDKit)**
```powershell
# Create conda environment
conda create -n drug-adr python=3.10 -y
conda activate drug-adr

# Install RDKit
conda install -c conda-forge rdkit -y

# Install PyTorch (CPU version)
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu

# Or for GPU support (if you have CUDA)
# pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# Install other dependencies
pip install -r requirements.txt
```

**Option B: Using pip only**
```powershell
# Create virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
```

### 2. Verify Data

Check that the preprocessed data files exist:
```powershell
# Should show X_ecfp.npy (1105, 2048) and y_labels.npy (1105, 299)
python -c "import numpy as np; X = np.load('X_ecfp.npy'); y = np.load('y_labels.npy'); print(f'X: {X.shape}, y: {y.shape}')"
```

If files don't exist, they will be automatically generated from `top300_sideeffects_dataset.csv` during first training run.

### 3. Train the Model

```powershell
# Basic training (20 epochs, ~5-10 minutes on CPU)
python model.py
```

**Training Configuration** (edit `model.py` to customize):
- Batch size: 32
- Epochs: 20
- Learning rate: 1e-3
- Hidden layers: [1024, 512]
- Dropout: 0.3
- Loss: Multi-label Focal Loss with class weighting

**Expected Output**:
```
Using device: cuda  # or cpu
Dataset: 1105 samples, 2048 features, 299 classes
Starting training...
Epoch 1/20: Train Loss = 0.2847, Val F1 = 0.6234, Val Hamming = 0.0456
...
New best model saved with F1: 0.7123
...
Final Test Results:
Micro F1: 0.7245
Hamming Loss: 0.0389
```

### 4. Make Predictions

Once training is complete, use the inference script:

```powershell
# Predict for Aspirin
python predict.py --smiles "CC(=O)OC1=CC=CC=C1C(=O)O"

# Show top 20 predictions
python predict.py --smiles "CC(=O)OC1=CC=CC=C1C(=O)O" --top_k 20

# Show all predictions above threshold
python predict.py --smiles "CC(=O)OC1=CC=CC=C1C(=O)O" --show_all
```

**Example output**:
```
Loading trained model...
Model loaded successfully. Device: cpu
Number of side effects: 299

Input SMILES: CC(=O)OC1=CC=CC=C1C(=O)O

Predicted side effects (showing top 10):
--------------------------------------------------------------------------------
  1. Nausea                                      | Prob: 0.8234 | Threshold: 0.4521
  2. Headache                                    | Prob: 0.7891 | Threshold: 0.5012
  3. Dizziness                                   | Prob: 0.7456 | Threshold: 0.4823
  4. Abdominal pain                              | Prob: 0.7123 | Threshold: 0.4678
  5. Vomiting                                    | Prob: 0.6892 | Threshold: 0.4892
  ...
--------------------------------------------------------------------------------
Total predicted side effects above threshold: 23
```

## 📈 Model Architecture

```
Input: ECFP fingerprint (2048 bits)
    ↓
Linear(2048 → 1024) + BatchNorm + ReLU + Dropout(0.3)
    ↓
Linear(1024 → 512) + BatchNorm + ReLU + Dropout(0.3)
    ↓
Linear(512 → 299)
    ↓
Sigmoid → Multi-label probabilities (299 side effects)
```

**Key Features**:
- **Multi-label Focal Loss**: Handles class imbalance (some side effects are rare)
- **Positive class weighting**: Up-weights rare side effects
- **Per-class threshold tuning**: Each side effect gets optimal decision threshold
- **Mixed precision training**: Faster training with AMP (if GPU available)
- **Learning rate scheduling**: ReduceLROnPlateau based on validation F1

## 📊 Dataset Information

- **Source**: `top300_sideeffects_dataset.csv`
- **Samples**: 1,105 drugs
- **Features**: 2,048-bit ECFP (Morgan fingerprint, radius=2)
- **Labels**: 299 side effects (multi-label, binary)
- **Class balance**: Highly imbalanced
  - Min positives per class: 107
  - Max positives per class: 945
  - Mean positives per class: 263.3

## 🔧 Advanced Usage

### Custom Training Configuration

Edit `model.py` to customize hyperparameters:

```python
# Training hyperparams
BATCH_SIZE = 64        # Increase if you have more GPU memory
EPOCHS = 50            # More epochs for better convergence
LR = 5e-4              # Lower learning rate for fine-tuning
WEIGHT_DECAY = 1e-4    # Stronger regularization

# Model architecture
HIDDEN_DIMS = [2048, 1024, 512]  # Deeper network
DROPOUT = 0.4          # Higher dropout for regularization

# Class weighting
POS_WEIGHT_MAX = 20.0  # Allow higher weights for rare classes
```

### Using the Model Programmatically

```python
import torch
import joblib
from predict import load_model, predict_side_effects

# Load model
model, thresholds, label_names, device = load_model('checkpoints')

# Predict for a SMILES string
smiles = "CC(=O)OC1=CC=CC=C1C(=O)O"  # Aspirin
predictions = predict_side_effects(
    smiles, model, thresholds, label_names, device, top_k=10
)

# Process predictions
for side_effect, prob, threshold in predictions:
    print(f"{side_effect}: {prob:.3f}")
```

### Re-generating Fingerprints from CSV

If you need to regenerate `X_ecfp.npy` and `y_labels.npy`:

```powershell
# Delete existing files
Remove-Item X_ecfp.npy, y_labels.npy

# Run training (will regenerate them)
python model.py
```

## 📁 Data Processing Pipeline

The `Data Processing/` folder contains scripts for building the dataset from raw sources:

1. **`smiles_from_chembl.py`**: Query ChEMBL for canonical SMILES
2. **`pubchem_for_missing.py`**: Backfill missing SMILES from PubChem
3. **`Outliers_removal.py`**: Apply manual corrections to ADR dataset

See [`.github/copilot-instructions.md`](.github/copilot-instructions.md) for detailed pipeline documentation.

## 🎯 Performance Metrics

The model is evaluated using:

- **Micro F1-score**: Overall classification performance across all labels
- **Hamming Loss**: Fraction of wrong labels (lower is better)
- **Per-class threshold tuning**: Optimizes F1 for each side effect independently

**Typical Results** (after 20 epochs):
- Validation F1: 0.70-0.75
- Test F1: 0.70-0.75
- Hamming Loss: 0.03-0.05

## 🐛 Troubleshooting

### RDKit Import Error
```powershell
# Install RDKit via conda (recommended)
conda install -c conda-forge rdkit
```

### CUDA Out of Memory
```python
# Reduce batch size in model.py
BATCH_SIZE = 16  # or even 8
```

### Poor Predictions
- Train for more epochs (increase `EPOCHS`)
- Check if SMILES string is valid
- Some molecules may be out of distribution

### Files Not Found
```powershell
# Ensure you're in the project root
cd "d:\Career\Projects\AI Project"

# Check files exist
ls *.csv, *.npy
```

## 📚 References

- **ECFP Fingerprints**: Rogers, D., & Hahn, M. (2010). Extended-connectivity fingerprints. *Journal of chemical information and modeling*, 50(5), 742-754.
- **Focal Loss**: Lin, T. Y., et al. (2017). Focal loss for dense object detection. *ICCV*.
- **RDKit**: Open-source cheminformatics toolkit - https://www.rdkit.org/

## 📝 Citation

If you use this code, please cite:
```
Drug Side-Effect Prediction using Deep Learning
AI Project, 2025
```

## 🤝 Contributing

Suggestions for improvement:
- [ ] Add more sophisticated models (Transformers, Graph Neural Networks)
- [ ] Implement cross-validation for more robust evaluation
- [ ] Add SHAP/attention visualization for interpretability
- [ ] Integrate with external databases (DrugBank, SIDER)
- [ ] Build web interface for predictions

## 📄 License

This project is for educational and research purposes.

---

**Author**: AI Project Team  
**Last Updated**: October 30, 2025  
**Python Version**: 3.10+  
**PyTorch Version**: 2.0+
