"""Smoke test using realistic synthetic drone images matching the training distribution."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "services", "ml"))

from PIL import Image
import numpy as np
from services.disease_detector import detect_disease
from services.ml.synthetic_data import DroneFieldGenerator, DISEASE_TYPES

generator = DroneFieldGenerator(img_size=(224, 224), seed=99)

print("=" * 60)
print("CropGuard AI — Detection Pipeline Smoke Test")
print("Testing with realistic drone field images")
print("=" * 60)

for dtype in DISEASE_TYPES:
    img = generator.generate_image(dtype)
    result = detect_disease(np.array(img), img)
    status = "OK" if (dtype == "Healthy") == (result["label"] == "Healthy") else "MISMATCH"
    print(f"\n[{status}] Input: {dtype}")
    print(f"  Predicted: {result['label']} | Disease: {result['disease_type']} | Conf: {result['confidence']} | vNDVI: {result['vegetation_index']}")

print("\n" + "=" * 60)
print("Smoke test complete.")
