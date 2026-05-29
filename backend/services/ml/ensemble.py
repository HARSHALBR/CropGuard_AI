import numpy as np
import torch
import torch.nn.functional as F
from PIL import Image
from typing import List, Tuple, Optional, Dict
import os
import joblib
import sys

sys.path.insert(0, os.path.dirname(__file__))

from rgb_model import RGBCropModel
from cnn_model import CNNInferenceWrapper
from augmentation import CropDiseaseAugmentation


class EnsembleClassifier:
    def __init__(
        self,
        sklearn_model_path: str = None,
        cnn_model_path: str = None,
        sklearn_weight: float = 0.4,
        cnn_weight: float = 0.6,
        device: str = None,
    ):
        self.sklearn_weight = sklearn_weight
        self.cnn_weight = cnn_weight

        if sklearn_model_path is None:
            ml_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
            sklearn_model_path = os.path.join(ml_dir, "weights", "rgb_model.pkl")

        if cnn_model_path is None:
            ml_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
            cnn_model_path = os.path.join(ml_dir, "weights", "cnn_model.pth")

        self.sklearn_model = RGBCropModel(sklearn_model_path)

        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.cnn_model = CNNInferenceWrapper(cnn_model_path, self.device)

        self.augmentation = CropDiseaseAugmentation(input_size=224)

        self.classes = [
            "Healthy",
            "Leaf Blight",
            "Rust",
            "Leaf Spot",
            "Powdery Mildew",
            "Pest Damage",
        ]

        self.is_available = {
            "sklearn": self.sklearn_model.model is not None,
            "cnn": self.cnn_model.model is not None,
        }

    def predict(self, image: Image.Image) -> Tuple[str, float, Dict]:
        sklearn_proba = np.zeros(len(self.classes))
        cnn_proba = np.zeros(len(self.classes))

        if self.is_available["sklearn"]:
            sklearn_label, sklearn_conf = self.sklearn_model.predict(image)
            sklearn_idx = (
                self.classes.index(sklearn_label)
                if sklearn_label in self.classes
                else 0
            )
            sklearn_proba[sklearn_idx] = sklearn_conf

        if self.is_available["cnn"]:
            transform = self.augmentation.get_val_transform()
            img_tensor = transform(image).unsqueeze(0)

            cnn_label, cnn_conf = self.cnn_model.predict(img_tensor)
            cnn_idx = self.classes.index(cnn_label) if cnn_label in self.classes else 0
            cnn_proba[cnn_idx] = cnn_conf

        total_weight = 0
        combined_proba = np.zeros(len(self.classes))

        if self.is_available["sklearn"]:
            combined_proba += self.sklearn_weight * sklearn_proba
            total_weight += self.sklearn_weight

        if self.is_available["cnn"]:
            combined_proba += self.cnn_weight * cnn_proba
            total_weight += self.cnn_weight

        if total_weight > 0:
            combined_proba /= total_weight

        pred_idx = int(np.argmax(combined_proba))
        confidence = float(combined_proba[pred_idx])
        label = self.classes[pred_idx]

        details = {
            "sklearn": {
                "available": self.is_available["sklearn"],
                "proba": sklearn_proba.tolist()
                if self.is_available["sklearn"]
                else None,
            },
            "cnn": {
                "available": self.is_available["cnn"],
                "proba": cnn_proba.tolist() if self.is_available["cnn"] else None,
            },
            "ensemble_weight": {"sklearn": self.sklearn_weight, "cnn": self.cnn_weight},
        }

        return label, confidence, details

    def predict_all_classes(self, image: Image.Image) -> Tuple[List[str], List[float]]:
        _, _, details = self.predict(image)

        sklearn_proba = np.zeros(len(self.classes))
        cnn_proba = np.zeros(len(self.classes))

        if details["sklearn"]["available"] and details["sklearn"]["proba"]:
            sklearn_proba = np.array(details["sklearn"]["proba"])

        if details["cnn"]["available"] and details["cnn"]["proba"]:
            cnn_proba = np.array(details["cnn"]["proba"])

        total_weight = 0
        combined_proba = np.zeros(len(self.classes))

        if details["sklearn"]["available"]:
            combined_proba += self.sklearn_weight * sklearn_proba
            total_weight += self.sklearn_weight

        if details["cnn"]["available"]:
            combined_proba += self.cnn_weight * cnn_proba
            total_weight += self.cnn_weight

        if total_weight > 0:
            combined_proba /= total_weight

        sorted_indices = np.argsort(combined_proba)[::-1]
        labels = [self.classes[i] for i in sorted_indices]
        confidences = [float(combined_proba[i]) for i in sorted_indices]

        return labels, confidences

    def predict_batch(self, images: List[Image.Image]) -> List[Tuple[str, float]]:
        results = []
        for image in images:
            label, conf, _ = self.predict(image)
            results.append((label, conf))
        return results


class ModelManager:
    def __init__(self, weights_dir: str = None):
        if weights_dir is None:
            ml_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
            weights_dir = os.path.join(ml_dir, "weights")

        self.weights_dir = weights_dir
        self.sklearn_path = os.path.join(weights_dir, "rgb_model.pkl")
        self.cnn_path = os.path.join(weights_dir, "cnn_model.pth")

        self._models = {}

    def get_ensemble(self) -> EnsembleClassifier:
        return EnsembleClassifier(
            sklearn_model_path=self.sklearn_path,
            cnn_model_path=self.cnn_path,
            sklearn_weight=0.4,
            cnn_weight=0.6,
        )

    def get_sklearn_only(self) -> RGBCropModel:
        if "sklearn" not in self._models:
            self._models["sklearn"] = RGBCropModel(self.sklearn_path)
        return self._models["sklearn"]

    def get_cnn_only(self) -> CNNInferenceWrapper:
        if "cnn" not in self._models:
            self._models["cnn"] = CNNInferenceWrapper(self.cnn_path)
        return self._models["cnn"]

    def model_status(self) -> Dict:
        return {
            "sklearn_available": os.path.exists(self.sklearn_path),
            "cnn_available": os.path.exists(self.cnn_path),
            "sklearn_path": self.sklearn_path,
            "cnn_path": self.cnn_path,
        }
