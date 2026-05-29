"""
CropGuard AI — Synthetic Drone Field Image Generator

Generates realistic aerial/drone-perspective crop field images for training
the disease detection model. Uses multi-octave noise for natural vegetation
textures, simulated crop rows, soil patches, and lighting variations.

Disease types are manifested as large-scale color patches visible from
aerial perspective, not individual leaf-level symptoms.
"""

import numpy as np
import cv2
from PIL import Image
from typing import List, Tuple, Optional
import random


DISEASE_TYPES = [
    "Healthy",
    "Leaf Blight",
    "Rust",
    "Leaf Spot",
    "Powdery Mildew",
    "Pest Damage",
]

# Disease color profiles as seen from drone altitude
DISEASE_COLOR_PROFILES = {
    "Leaf Blight": {
        "colors": [(160, 120, 50), (140, 100, 45), (180, 130, 60)],
        "blobs": (3, 10),
        "blend": (0.5, 0.85),
    },
    "Rust": {
        "colors": [(190, 130, 50), (200, 140, 45), (175, 120, 55)],
        "blobs": (4, 12),
        "blend": (0.4, 0.75),
    },
    "Leaf Spot": {
        "colors": [(70, 65, 50), (60, 55, 45), (80, 70, 55)],
        "blobs": (8, 25),
        "blend": (0.3, 0.65),
    },
    "Powdery Mildew": {
        "colors": [(200, 200, 190), (210, 210, 200), (190, 195, 185)],
        "blobs": (5, 15),
        "blend": (0.35, 0.70),
    },
    "Pest Damage": {
        "colors": [(130, 110, 60), (100, 90, 50), (110, 95, 55)],
        "blobs": (5, 15),
        "blend": (0.4, 0.80),
    },
}


class DroneFieldGenerator:
    """Generates realistic aerial/drone-view crop field images."""

    def __init__(
        self, img_size: Tuple[int, int] = (224, 224), seed: Optional[int] = None
    ):
        self.h, self.w = img_size
        if seed is not None:
            random.seed(seed)
            np.random.seed(seed)

    def _perlin_like_noise(self, scale: int = 32, octaves: int = 4) -> np.ndarray:
        """Generate smooth multi-octave noise for natural textures."""
        noise = np.zeros((self.h, self.w), dtype=np.float32)
        for i in range(octaves):
            freq = max(2, scale // (2**i))
            weight = 0.5**i
            base = np.random.randn(freq, freq).astype(np.float32)
            upscaled = cv2.resize(
                base, (self.w, self.h), interpolation=cv2.INTER_CUBIC
            )
            noise += upscaled * weight
        noise = (noise - noise.min()) / (noise.max() - noise.min() + 1e-8)
        return noise

    def _make_crop_rows(self) -> np.ndarray:
        """Create subtle parallel crop row pattern visible from drone altitude."""
        angle_rad = np.radians(random.uniform(-20, 20))
        spacing = random.randint(6, 18)

        y_coords, x_coords = np.mgrid[0 : self.h, 0 : self.w]
        rotated = x_coords * np.cos(angle_rad) + y_coords * np.sin(angle_rad)
        row_pattern = (np.sin(2 * np.pi * rotated / spacing) + 1) / 2

        row_pattern = cv2.GaussianBlur(
            row_pattern.astype(np.float32), (5, 5), 1.5
        )

        # Add slight irregularity
        noise = self._perlin_like_noise(scale=16, octaves=2)
        row_pattern = row_pattern * 0.7 + noise * 0.3
        return row_pattern.clip(0, 1)

    def _lighting_gradient(self) -> np.ndarray:
        """Simulate lighting variation from sun angle across the field."""
        angle = random.uniform(0, 2 * np.pi)
        strength = random.uniform(0.05, 0.20)

        y_coords, x_coords = np.mgrid[0 : self.h, 0 : self.w]
        y_norm = y_coords / self.h
        x_norm = x_coords / self.w

        gradient = np.cos(angle) * x_norm + np.sin(angle) * y_norm
        gradient = (gradient - gradient.min()) / (
            gradient.max() - gradient.min() + 1e-8
        )
        return (1.0 - strength + gradient * 2 * strength).astype(np.float32)

    def _cloud_shadow(self) -> np.ndarray:
        """Generate occasional cloud shadow patches."""
        if random.random() > 0.4:
            return np.ones((self.h, self.w), dtype=np.float32)

        shadow = np.ones((self.h, self.w), dtype=np.float32)
        for _ in range(random.randint(1, 3)):
            cx = random.randint(0, self.w)
            cy = random.randint(0, self.h)
            rx = random.randint(40, 120)
            ry = random.randint(30, 100)

            y, x = np.ogrid[: self.h, : self.w]
            ellipse = ((x - cx) / (rx + 1e-8)) ** 2 + (
                (y - cy) / (ry + 1e-8)
            ) ** 2
            cloud_mask = np.exp(-ellipse * 2)
            shadow -= cloud_mask * random.uniform(0.15, 0.30)
        return shadow.clip(0.6, 1.0)

    def _generate_disease_blobs(self, profile: dict) -> np.ndarray:
        """Create natural, blob-shaped disease regions using multi-scale noise."""
        mask = np.zeros((self.h, self.w), dtype=np.float32)
        n_blobs = random.randint(*profile["blobs"])

        for _ in range(n_blobs):
            cx = random.randint(int(self.w * 0.1), int(self.w * 0.9))
            cy = random.randint(int(self.h * 0.1), int(self.h * 0.9))
            rx = random.randint(15, 60)
            ry = random.randint(15, 60)

            y, x = np.ogrid[: self.h, : self.w]
            dist = ((x - cx) / (rx + 1e-8)) ** 2 + ((y - cy) / (ry + 1e-8)) ** 2

            # Organic shape via noise distortion
            noise = self._perlin_like_noise(scale=8, octaves=2)
            dist_warped = dist + noise * 0.5

            blob = np.exp(-dist_warped * 1.5)
            intensity = random.uniform(*profile["blend"])
            mask += blob * intensity
        return mask.clip(0, 1)

    # ------------------------------------------------------------------
    # Public generators
    # ------------------------------------------------------------------
    def generate_healthy(self) -> Image.Image:
        """Generate a realistic healthy crop field viewed from a drone."""
        noise_g = self._perlin_like_noise(scale=32, octaves=4)
        noise_r = self._perlin_like_noise(scale=24, octaves=3)
        noise_b = self._perlin_like_noise(scale=28, octaves=3)

        base_green = random.randint(100, 170)
        green_range = random.randint(40, 80)

        g = base_green + noise_g * green_range
        r = (base_green * 0.45) + noise_r * (green_range * 0.5)
        b = (base_green * 0.30) + noise_b * (green_range * 0.4)

        # Crop row effect
        rows = self._make_crop_rows()
        veg = 0.7 + rows * 0.3

        soil_r = random.randint(130, 170)
        soil_g = random.randint(100, 130)
        soil_b = random.randint(60, 90)
        inv = 1 - veg

        r = r * veg + soil_r * inv * 0.3
        g = g * veg + soil_g * inv * 0.3
        b = b * veg + soil_b * inv * 0.3

        lighting = self._lighting_gradient() * self._cloud_shadow()
        r *= lighting
        g *= lighting
        b *= lighting

        # Camera sensor noise
        nl = random.uniform(2, 6)
        r += np.random.randn(self.h, self.w) * nl
        g += np.random.randn(self.h, self.w) * nl
        b += np.random.randn(self.h, self.w) * nl

        return Image.fromarray(
            np.stack([r, g, b], axis=-1).clip(0, 255).astype(np.uint8)
        )

    def generate_diseased(self, disease_type: str) -> Image.Image:
        """Generate a diseased crop field with realistic disease patches."""
        base = np.array(self.generate_healthy(), dtype=np.float32)
        profile = DISEASE_COLOR_PROFILES[disease_type]
        disease_mask = self._generate_disease_blobs(profile)

        dc = np.array(random.choice(profile["colors"]), dtype=np.float32)
        cn = self._perlin_like_noise(scale=16, octaves=2)

        disease_layer = np.stack(
            [dc[0] + (cn - 0.5) * 30, dc[1] + (cn - 0.5) * 25, dc[2] + (cn - 0.5) * 20],
            axis=-1,
        )

        m3 = disease_mask[:, :, np.newaxis]
        result = base * (1 - m3) + disease_layer * m3

        edge_noise = np.random.randn(self.h, self.w) * 3
        result[:, :, 0] += edge_noise * disease_mask
        result[:, :, 1] += edge_noise * disease_mask * 0.5

        return Image.fromarray(result.clip(0, 255).astype(np.uint8))

    def generate_image(self, disease_type: str = "Healthy") -> Image.Image:
        if disease_type == "Healthy":
            return self.generate_healthy()
        return self.generate_diseased(disease_type)

    def augment(self, image: Image.Image, count: int = 3) -> List[Image.Image]:
        """Apply drone-appropriate augmentations."""
        augmented = []
        img = np.array(image)

        for _ in range(count):
            aug = img.copy()
            augs = random.sample(
                ["flip", "rotate", "brightness", "contrast", "noise", "blur", "hue_shift"],
                k=random.randint(2, 4),
            )
            for t in augs:
                if t == "flip":
                    aug = cv2.flip(aug, random.choice([-1, 0, 1]))
                elif t == "rotate":
                    angle = random.uniform(-30, 30)
                    M = cv2.getRotationMatrix2D(
                        (self.w / 2, self.h / 2), angle, 1
                    )
                    aug = cv2.warpAffine(
                        aug, M, (self.w, self.h), borderMode=cv2.BORDER_REFLECT
                    )
                elif t == "brightness":
                    f = random.uniform(0.7, 1.3)
                    aug = np.clip(aug.astype(np.float32) * f, 0, 255).astype(
                        np.uint8
                    )
                elif t == "contrast":
                    f = random.uniform(0.7, 1.4)
                    m = aug.mean()
                    aug = np.clip(
                        (aug.astype(np.float32) - m) * f + m, 0, 255
                    ).astype(np.uint8)
                elif t == "noise":
                    n = np.random.randint(-15, 15, aug.shape, dtype=np.int16)
                    aug = np.clip(aug.astype(np.int16) + n, 0, 255).astype(
                        np.uint8
                    )
                elif t == "blur":
                    k = random.choice([3, 5])
                    aug = cv2.GaussianBlur(aug, (k, k), 0)
                elif t == "hue_shift":
                    hsv = cv2.cvtColor(aug, cv2.COLOR_RGB2HSV)
                    hsv[:, :, 0] = (
                        hsv[:, :, 0].astype(np.int16) + random.randint(-10, 10)
                    ) % 180
                    aug = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB)
            augmented.append(Image.fromarray(aug))
        return augmented


# ------------------------------------------------------------------
# Public API
# ------------------------------------------------------------------
def generate_dataset(
    n_samples: int = 300,
    img_size: Tuple[int, int] = (224, 224),
    disease_probs: Optional[List[float]] = None,
    augment_factor: int = 2,
) -> Tuple[List[Image.Image], List[int]]:
    """Generate a complete training dataset of drone field images."""
    if disease_probs is None:
        disease_probs = [0.25, 0.15, 0.15, 0.15, 0.15, 0.15]

    generator = DroneFieldGenerator(img_size=img_size)
    images: List[Image.Image] = []
    labels: List[int] = []

    for i in range(n_samples):
        label_idx = random.choices(
            range(len(DISEASE_TYPES)), weights=disease_probs
        )[0]
        img = generator.generate_image(DISEASE_TYPES[label_idx])
        images.append(img)
        labels.append(label_idx)
        if (i + 1) % 50 == 0:
            print(f"  Generated {i + 1}/{n_samples} base images...")

    if augment_factor > 0:
        print(f"  Augmenting {len(images)} images (x{augment_factor})...")
        aug_images: List[Image.Image] = []
        aug_labels: List[int] = []
        for img, label in zip(images, labels):
            aug_batch = generator.augment(img, count=augment_factor)
            aug_images.extend(aug_batch)
            aug_labels.extend([label] * len(aug_batch))
        images.extend(aug_images)
        labels.extend(aug_labels)

    print(f"  Dataset ready: {len(images)} total images")
    return images, labels
