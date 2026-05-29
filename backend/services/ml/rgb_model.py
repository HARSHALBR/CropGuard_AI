import os
import sys
import numpy as np
from PIL import Image
from typing import Tuple, List, Optional

sys.path.insert(0, os.path.dirname(__file__))

try:
    import joblib
except ImportError:
    joblib = None


class RGBCropModel:
    def __init__(self, model_path: str = None):
        if model_path is None:
            ml_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
            model_path = os.path.join(ml_dir, "weights", "rgb_model.pkl")
        self.model_path = model_path
        self.model = None
        self.scaler = None
        self.classes: List[str] = ["Healthy", "Diseased"]
        self.is_enhanced = False
        self.load_model()

    def load_model(self):
        if joblib and os.path.exists(self.model_path):
            try:
                data = joblib.load(self.model_path)

                if isinstance(data, dict):
                    self.model = data.get("model")
                    self.scaler = data.get("scaler")
                    self.classes = data.get("classes", self.classes)
                    self.is_enhanced = True
                else:
                    self.model = data
                    self.is_enhanced = False

                print(f"Loaded model with {len(self.classes)} classes: {self.classes}")

            except Exception as e:
                print(f"Failed to load model from {self.model_path}: {e}")
                self.model = None

    def extract_features(self, image: Image.Image) -> np.ndarray:
        if self.is_enhanced:
            return self._extract_enhanced_features(image)
        else:
            return self._extract_basic_features(image)

    def _extract_enhanced_features(self, image: Image.Image) -> np.ndarray:
        try:
            from feature_extractor import EnhancedFeatureExtractor
            from texture_features import TextureFeatureExtractor

            color_extractor = EnhancedFeatureExtractor()
            texture_extractor = TextureFeatureExtractor()

            color_features = color_extractor.extract_all(image)
            texture_features = texture_extractor.extract_all(image)

            features = np.concatenate([color_features, texture_features])

            nan_mask = np.isnan(features) | np.isinf(features)
            features[nan_mask] = 0

            if self.scaler is not None:
                features = self.scaler.transform(features.reshape(1, -1)).flatten()

            return features

        except ImportError as e:
            print(f"Enhanced extractors not available, using basic: {e}")
            return self._extract_basic_features(image)

    def _extract_basic_features(self, image: Image.Image) -> np.ndarray:
        if image.mode != "RGB":
            image = image.convert("RGB")

        img_array = np.array(image, dtype=np.uint8)

        hsv = self._to_hsv(img_array)
        rgb = img_array

        h_hist = self._histogram(hsv[:, :, 0], 16, 0, 180)
        s_hist = self._histogram(hsv[:, :, 1], 16, 0, 256)

        r_mean, r_std = np.mean(rgb[:, :, 0]), np.std(rgb[:, :, 0])
        g_mean, g_std = np.mean(rgb[:, :, 1]), np.std(rgb[:, :, 1])
        b_mean, b_std = np.mean(rgb[:, :, 2]), np.std(rgb[:, :, 2])

        total_pixels = max(1, rgb.shape[0] * rgb.shape[1])

        green_ratio = (
            np.sum(
                (rgb[:, :, 1] > rgb[:, :, 0] * 1.1)
                & (rgb[:, :, 1] > rgb[:, :, 2] * 1.1)
            )
            / total_pixels
        )
        brown_ratio = (
            np.sum(
                (rgb[:, :, 0] > rgb[:, :, 1] * 1.1)
                & (rgb[:, :, 0] > 100)
                & (rgb[:, :, 2] < 150)
            )
            / total_pixels
        )

        features = np.concatenate(
            [
                h_hist,
                s_hist,
                [r_mean, g_mean, b_mean, r_std, g_std, b_std, green_ratio, brown_ratio],
            ]
        )

        return features

    def _to_hsv(self, rgb_img: np.ndarray) -> np.ndarray:
        try:
            import cv2

            return cv2.cvtColor(rgb_img, cv2.COLOR_RGB2HSV)
        except:
            r, g, b = (
                rgb_img[:, :, 0] / 255,
                rgb_img[:, :, 1] / 255,
                rgb_img[:, :, 2] / 255,
            )
            maxc = np.maximum(np.maximum(r, g), b)
            minc = np.minimum(np.minimum(r, g), b)
            v = maxc
            s = (maxc - minc) / (maxc + 1e-8)
            s[maxc == 0] = 0
            h = np.zeros_like(v)
            delta = maxc - minc + 1e-8
            h[maxc == r] = ((g[maxc == r] - b[maxc == r]) / delta) % 6
            h[maxc == g] = (b[maxc == g] - r[maxc == g]) / delta + 2
            h[maxc == b] = (r[maxc == b] - g[maxc == b]) / delta + 4
            h = (h / 6) % 1
            return np.stack([h * 180, s * 255, v * 255], axis=-1)

    def _histogram(
        self, channel: np.ndarray, bins: int, min_val: float, max_val: float
    ) -> np.ndarray:
        hist, _ = np.histogram(channel.flatten(), bins=bins, range=(min_val, max_val))
        return hist / (hist.sum() + 1e-8)

    def predict(self, image: Image.Image) -> Tuple[str, float]:
        if self.model is None:
            return "Model not loaded", 0.0

        features = self.extract_features(image).reshape(1, -1)

        try:
            probabilities = self.model.predict_proba(features)[0]
            pred_idx = int(np.argmax(probabilities))
            conf = float(probabilities[pred_idx])

            if pred_idx < len(self.classes):
                label = self.classes[pred_idx]
            else:
                label = self.classes[0]

            return label, conf
        except Exception as e:
            print(f"Prediction error: {e}")
            return "Error", 0.0

    def predict_multi_class(self, image: Image.Image) -> Tuple[List[str], List[float]]:
        label, confidence = self.predict(image)

        features = self.extract_features(image).reshape(1, -1)

        try:
            probabilities = self.model.predict_proba(features)[0]
            all_labels = []
            all_confidences = []

            for i, prob in enumerate(probabilities):
                if i < len(self.classes):
                    all_labels.append(self.classes[i])
                    all_confidences.append(float(prob))

            return all_labels, all_confidences
        except:
            return [label], [confidence]
