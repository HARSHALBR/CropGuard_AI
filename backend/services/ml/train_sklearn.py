import numpy as np
import joblib
import os
import sys
from typing import Tuple, List
from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))

from feature_extractor import EnhancedFeatureExtractor
from texture_features import TextureFeatureExtractor
from synthetic_data import generate_dataset, DISEASE_TYPES


class CropDiseaseClassifier:
    def __init__(self):
        self.color_extractor = EnhancedFeatureExtractor()
        self.texture_extractor = TextureFeatureExtractor()
        self.model = None
        self.classes = DISEASE_TYPES
        self.is_trained = False

    def extract_features(self, image: Image.Image) -> np.ndarray:
        color_features = self.color_extractor.extract_all(image)
        texture_features = self.texture_extractor.extract_all(image)

        combined = np.concatenate([color_features, texture_features])

        nan_mask = np.isnan(combined) | np.isinf(combined)
        combined[nan_mask] = 0

        return combined

    def extract_batch_features(self, images: List[Image.Image]) -> np.ndarray:
        return np.array([self.extract_features(img) for img in images])

    def train(
        self, images: List[Image.Image], labels: List[int], save_path: str = None
    ):
        if save_path is None:
            ml_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
            weights_dir = os.path.join(ml_dir, "weights")
            save_path = os.path.join(weights_dir, "rgb_model.pkl")

        print(f"Extracting features from {len(images)} images...")
        features = self.extract_batch_features(images)
        y = np.array(labels)

        print(f"Feature shape: {features.shape}")
        label_counts = np.bincount(y, minlength=len(self.classes))
        for i, name in enumerate(self.classes):
            print(f"  {name}: {label_counts[i]} samples")

        from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
        from sklearn.model_selection import cross_val_score, StratifiedKFold
        from sklearn.preprocessing import StandardScaler

        scaler = StandardScaler()
        features_scaled = scaler.fit_transform(features)

        # Compare two models and pick the best
        candidates = {
            "RandomForest": RandomForestClassifier(
                n_estimators=200,
                max_depth=12,
                min_samples_split=5,
                min_samples_leaf=2,
                class_weight="balanced",
                n_jobs=-1,
                random_state=42,
            ),
            "GradientBoosting": GradientBoostingClassifier(
                n_estimators=150,
                max_depth=5,
                learning_rate=0.1,
                subsample=0.8,
                random_state=42,
            ),
        }

        cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
        best_name = None
        best_score = 0
        best_model = None

        print("\nModel comparison (5-fold cross-validation):")
        for name, model in candidates.items():
            scores = cross_val_score(
                model, features_scaled, y, cv=cv, scoring="accuracy"
            )
            mean_score = scores.mean()
            print(f"  {name}: {mean_score:.4f} (+/- {scores.std() * 2:.4f})")
            if mean_score > best_score:
                best_score = mean_score
                best_name = name
                best_model = model

        print(f"\n>> Best model: {best_name} ({best_score:.4f})")
        print("Training final model on full dataset...")
        best_model.fit(features_scaled, y)

        train_score = best_model.score(features_scaled, y)
        print(f"Training accuracy: {train_score:.4f}")

        model_data = {
            "model": best_model,
            "scaler": scaler,
            "classes": self.classes,
        }

        # Save to primary path
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        joblib.dump(model_data, save_path)
        print(f"Model saved to: {save_path}")

        # Also copy to services/weights for backward compat
        alt_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "weights")
        os.makedirs(alt_dir, exist_ok=True)
        alt_path = os.path.join(alt_dir, "rgb_model.pkl")
        joblib.dump(model_data, alt_path)
        print(f"Model copied to: {alt_path}")

        self.model = best_model
        self.scaler = scaler
        self.is_trained = True

        return best_score

    def predict(self, image: Image.Image) -> Tuple[str, float]:
        if not self.is_trained and self.model is None:
            return "Model not loaded", 0.0

        features = self.extract_features(image).reshape(1, -1)
        features = (
            self.model[0].transform(features)
            if hasattr(self.model[0], "transform")
            else features
        )

        proba = self.model.predict_proba(features)[0]
        pred_idx = np.argmax(proba)

        label = self.classes[pred_idx]
        confidence = float(proba[pred_idx])

        return label, confidence

    def predict_batch(self, images: List[Image.Image]) -> Tuple[List[str], List[float]]:
        features = self.extract_batch_features(images)

        if hasattr(self.model, "predict_proba"):
            probas = self.model.predict_proba(features)
            pred_indices = np.argmax(probas, axis=1)
            confidences = [float(p[i]) for i, p in zip(pred_indices, probas)]
        else:
            pred_indices = self.model.predict(features)
            confidences = [0.8] * len(pred_indices)

        labels = [self.classes[i] for i in pred_indices]

        return labels, confidences


def main():
    print("=" * 60)
    print("CropGuard AI — Enhanced Model Training")
    print("Drone-optimized features + multi-class classification")
    print("=" * 60)

    classifier = CropDiseaseClassifier()

    print("\nGenerating realistic drone field images...")
    images, labels = generate_dataset(
        n_samples=300,
        img_size=(224, 224),
        disease_probs=[0.25, 0.15, 0.15, 0.15, 0.15, 0.15],
        augment_factor=2,
    )
    print(f"Total dataset: {len(images)} samples")

    accuracy = classifier.train(images, labels)

    print("\n" + "=" * 60)
    print("Training Complete!")
    print(f"Best Cross-Validation Accuracy: {accuracy:.4f}")
    print(f"Classes: {DISEASE_TYPES}")
    print("=" * 60)


if __name__ == "__main__":
    main()
