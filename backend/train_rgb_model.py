"""
CropGuard AI — Enhanced Model Training Pipeline
Uses EnhancedFeatureExtractor + TextureFeatureExtractor for multi-class
disease classification with GradientBoosting + cross-validation.
"""

import os
import sys
import numpy as np
from PIL import Image
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.model_selection import cross_val_score, StratifiedKFold
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import classification_report
import joblib

# Add ML directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "services", "ml"))

from services.ml.feature_extractor import EnhancedFeatureExtractor
from services.ml.texture_features import TextureFeatureExtractor
from services.ml.synthetic_data import generate_dataset, DISEASE_TYPES


def extract_enhanced_features(image: Image.Image) -> np.ndarray:
    """Extract combined color + texture features from an image."""
    color_extractor = EnhancedFeatureExtractor()
    texture_extractor = TextureFeatureExtractor()

    color_features = color_extractor.extract_all(image)
    texture_features = texture_extractor.extract_all(image)

    features = np.concatenate([color_features, texture_features])
    nan_mask = np.isnan(features) | np.isinf(features)
    features[nan_mask] = 0
    return features


def extract_batch(images: list) -> np.ndarray:
    """Extract features from a batch of images with progress reporting."""
    features = []
    for i, img in enumerate(images):
        features.append(extract_enhanced_features(img))
        if (i + 1) % 100 == 0:
            print(f"  Extracted features: {i + 1}/{len(images)}")
    return np.array(features)


def train_model(data_dir=None, n_synthetic=500, augment_factor=3):
    """
    Train enhanced multi-class crop disease classifier.

    Uses synthetic drone imagery if no real dataset is provided.
    Compares RandomForest vs GradientBoosting and picks the best.
    """
    print("=" * 60)
    print("CropGuard AI — Enhanced Model Training Pipeline")
    print("6-class disease classification with drone-optimized features")
    print("=" * 60)

    os.makedirs("weights", exist_ok=True)
    save_path = "weights/rgb_model.pkl"

    images = []
    labels = []

    if data_dir and os.path.exists(data_dir):
        print(f"\nLoading real dataset from {data_dir}...")
        for label_idx, label_name in enumerate(DISEASE_TYPES):
            folder_path = os.path.join(data_dir, label_name)
            if not os.path.exists(folder_path):
                continue
            count = 0
            for img_name in os.listdir(folder_path):
                if img_name.lower().endswith(('.png', '.jpg', '.jpeg')):
                    img_path = os.path.join(folder_path, img_name)
                    try:
                        img = Image.open(img_path).convert("RGB")
                        images.append(img)
                        labels.append(label_idx)
                        count += 1
                    except Exception as e:
                        print(f"  Error reading {img_name}: {e}")
            print(f"  {label_name}: {count} images")

    if len(images) < 50:
        print(f"\nGenerating {n_synthetic} synthetic drone field images...")
        syn_images, syn_labels = generate_dataset(
            n_samples=n_synthetic,
            img_size=(224, 224),
            disease_probs=[0.25, 0.15, 0.15, 0.15, 0.15, 0.15],
            augment_factor=augment_factor,
        )
        images.extend(syn_images)
        labels.extend(syn_labels)

    print(f"\nTotal dataset: {len(images)} samples")
    label_counts = np.bincount(np.array(labels), minlength=len(DISEASE_TYPES))
    for i, name in enumerate(DISEASE_TYPES):
        print(f"  {name}: {label_counts[i]} samples")

    if len(images) < 20:
        print("Insufficient data to train! Exiting.")
        return

    # --- Feature extraction ---
    print("\nExtracting enhanced features (color + texture + vegetation indices)...")
    X = extract_batch(images)
    y = np.array(labels)
    print(f"Feature vector dimension: {X.shape[1]}")

    # --- Standardize ---
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # --- Model comparison with cross-validation ---
    candidates = {
        "RandomForest": RandomForestClassifier(
            n_estimators=250,
            max_depth=15,
            min_samples_split=4,
            min_samples_leaf=2,
            class_weight="balanced",
            n_jobs=-1,
            random_state=42,
        ),
        "GradientBoosting": GradientBoostingClassifier(
            n_estimators=200,
            max_depth=6,
            learning_rate=0.08,
            subsample=0.85,
            min_samples_split=4,
            min_samples_leaf=2,
            random_state=42,
        ),
    }

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    best_name = None
    best_score = 0
    best_model = None

    print("\nModel comparison (5-fold cross-validation):")
    for name, model in candidates.items():
        scores = cross_val_score(model, X_scaled, y, cv=cv, scoring="accuracy")
        mean_score = scores.mean()
        print(f"  {name}: {mean_score:.4f} (+/- {scores.std() * 2:.4f})")
        if mean_score > best_score:
            best_score = mean_score
            best_name = name
            best_model = model

    print(f"\n>> Best model: {best_name} ({best_score:.4f})")
    print("Training final model on full dataset...")
    best_model.fit(X_scaled, y)

    train_score = best_model.score(X_scaled, y)
    print(f"Training accuracy: {train_score:.4f}")

    # --- Full classification report ---
    y_pred = best_model.predict(X_scaled)
    print("\nClassification Report:")
    print(classification_report(y, y_pred, target_names=DISEASE_TYPES))

    # --- Save as enhanced model dict ---
    model_data = {
        "model": best_model,
        "scaler": scaler,
        "classes": DISEASE_TYPES,
    }

    joblib.dump(model_data, save_path)
    print(f"Model saved to: {save_path}")

    # Also save to services/weights for compatibility
    alt_dir = os.path.join("services", "weights")
    os.makedirs(alt_dir, exist_ok=True)
    alt_path = os.path.join(alt_dir, "rgb_model.pkl")
    joblib.dump(model_data, alt_path)
    print(f"Model copied to: {alt_path}")

    print("\n" + "=" * 60)
    print("Training Complete!")
    print(f"Best Cross-Validation Accuracy: {best_score:.4f}")
    print(f"Classes: {DISEASE_TYPES}")
    print("=" * 60)


if __name__ == "__main__":
    # Point data_dir to a folder with subfolders: Healthy/, Leaf Blight/, Rust/, etc.
    train_model(data_dir="data/train/", n_synthetic=150, augment_factor=2)
