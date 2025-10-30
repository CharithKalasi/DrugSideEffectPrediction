"""
Inference script for drug side-effect prediction.

This script loads a trained model and predicts potential side effects
for a given drug SMILES string.

Usage:
    python predict.py --smiles "CC(=O)OC1=CC=CC=C1C(=O)O"
    python predict.py --smiles "CC(=O)OC1=CC=CC=C1C(=O)O" --top_k 20
"""

import argparse
import os
import json
import numpy as np
import torch
import torch.nn as nn
from typing import List, Tuple
import joblib

# Import fingerprint function from model.py
try:
    from rdkit import Chem
    from rdkit.Chem import AllChem
except ImportError as e:
    print("RDKit not available. Please install: conda install -c conda-forge rdkit")
    raise e


def smiles_to_ecfp_vector(smiles: str, radius: int = 2, n_bits: int = 2048) -> np.ndarray:
    """Convert SMILES to ECFP fingerprint vector."""
    try:
        mol = Chem.MolFromSmiles(smiles)
        if mol is None:
            return np.zeros(n_bits, dtype=np.float32)
        
        # Use Morgan fingerprint
        fp = AllChem.GetMorganFingerprintAsBitVect(mol, radius, nBits=n_bits)
        arr = np.zeros(n_bits, dtype=np.float32)
        for bit in fp.GetOnBits():
            if bit < n_bits:
                arr[bit] = 1.0
        return arr
    except Exception:
        return np.zeros(n_bits, dtype=np.float32)


class MLP_MultiLabel(nn.Module):
    """Multi-label classification model."""
    def __init__(self, input_dim: int, hidden_dims: List[int], output_dim: int, dropout: float = 0.2):
        super().__init__()
        layers = []
        prev = input_dim
        
        for h in hidden_dims:
            layers.extend([
                nn.Linear(prev, h),
                nn.BatchNorm1d(h),
                nn.ReLU(inplace=True),
                nn.Dropout(dropout)
            ])
            prev = h
        
        layers.append(nn.Linear(prev, output_dim))
        self.net = nn.Sequential(*layers)

    def forward(self, x):
        return self.net(x)


def load_model(checkpoint_dir: str = "checkpoints"):
    """Load trained model and metadata."""
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    
    # Load inference bundle
    bundle_path = os.path.join(checkpoint_dir, 'inference_bundle.joblib')
    if not os.path.exists(bundle_path):
        raise FileNotFoundError(f"Inference bundle not found at {bundle_path}. Run training first.")
    
    bundle = joblib.load(bundle_path)
    model_config = bundle['model_config']
    thresholds = bundle['thresholds']
    label_names = bundle['label_names']
    
    # Initialize model
    model = MLP_MultiLabel(
        input_dim=model_config['input_dim'],
        hidden_dims=model_config['hidden_dims'],
        output_dim=model_config['output_dim'],
        dropout=model_config['dropout']
    ).to(device)
    
    # Load weights
    model_path = os.path.join(checkpoint_dir, 'final_model.pt')
    if not os.path.exists(model_path):
        model_path = os.path.join(checkpoint_dir, 'best_model.pt')
        if os.path.exists(model_path):
            checkpoint = torch.load(model_path, map_location=device)
            model.load_state_dict(checkpoint['model_state_dict'])
            print(f"Loaded model from best_model.pt (epoch {checkpoint['epoch']})")
        else:
            raise FileNotFoundError(f"No model checkpoint found in {checkpoint_dir}")
    else:
        model.load_state_dict(torch.load(model_path, map_location=device))
        print(f"Loaded model from final_model.pt")
    
    model.eval()
    
    return model, thresholds, label_names, device


def predict_side_effects(
    smiles: str, 
    model: nn.Module, 
    thresholds: np.ndarray, 
    label_names: List[str], 
    device: torch.device,
    top_k: int = 10,
    n_bits: int = 2048
) -> List[Tuple[str, float, float]]:
    """
    Predict side effects for a given SMILES string.
    
    Args:
        smiles: Drug SMILES string
        model: Trained PyTorch model
        thresholds: Per-class probability thresholds
        label_names: List of side effect names
        device: Device to run inference on
        top_k: Number of top predictions to return
        n_bits: Fingerprint size
        
    Returns:
        List of tuples: (side_effect_name, probability, threshold)
    """
    # Validate SMILES
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        print(f"WARNING: Invalid SMILES string: {smiles}")
        return []
    
    # Convert SMILES to fingerprint
    fp = smiles_to_ecfp_vector(smiles, n_bits=n_bits)
    X = torch.tensor(fp).unsqueeze(0).to(device)
    
    # Get predictions
    with torch.no_grad():
        logits = model(X)
        probs = torch.sigmoid(logits).cpu().numpy().flatten()
    
    # Get predictions above threshold
    predictions = []
    for i, (prob, threshold) in enumerate(zip(probs, thresholds)):
        if prob >= threshold:
            predictions.append((label_names[i], float(prob), float(threshold)))
    
    # Sort by probability (descending)
    predictions.sort(key=lambda x: x[1], reverse=True)
    
    # Return top-k
    return predictions[:top_k]


def main():
    parser = argparse.ArgumentParser(
        description='Predict drug side effects from SMILES string'
    )
    parser.add_argument(
        '--smiles', 
        type=str, 
        required=True,
        help='SMILES string of the drug molecule'
    )
    parser.add_argument(
        '--top_k', 
        type=int, 
        default=10,
        help='Number of top predictions to show (default: 10)'
    )
    parser.add_argument(
        '--checkpoint_dir', 
        type=str, 
        default='checkpoints',
        help='Directory containing model checkpoints (default: checkpoints)'
    )
    parser.add_argument(
        '--show_all',
        action='store_true',
        help='Show all predictions above threshold (ignores --top_k)'
    )
    
    args = parser.parse_args()
    
    # Load model
    print("Loading trained model...")
    model, thresholds, label_names, device = load_model(args.checkpoint_dir)
    print(f"Model loaded successfully. Device: {device}")
    print(f"Number of side effects: {len(label_names)}\n")
    
    # Predict
    print(f"Input SMILES: {args.smiles}")
    
    top_k = None if args.show_all else args.top_k
    predictions = predict_side_effects(
        args.smiles, 
        model, 
        thresholds, 
        label_names, 
        device,
        top_k=top_k if top_k else len(label_names)
    )
    
    if predictions:
        print(f"\nPredicted side effects (showing top {len(predictions)}):")
        print("-" * 80)
        for i, (side_effect, prob, threshold) in enumerate(predictions, 1):
            print(f"{i:3d}. {side_effect:45s} | Prob: {prob:.4f} | Threshold: {threshold:.4f}")
        print("-" * 80)
        print(f"\nTotal predicted side effects above threshold: {len(predictions)}")
    else:
        print("\nNo side effects predicted above threshold.")
        print("This could mean:")
        print("  1. The drug is predicted to be relatively safe")
        print("  2. The SMILES string is invalid")
        print("  3. The model needs more training data for this type of molecule")


if __name__ == "__main__":
    main()
