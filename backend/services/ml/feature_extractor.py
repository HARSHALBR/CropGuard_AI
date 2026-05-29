import numpy as np
import cv2
from PIL import Image
from typing import List, Tuple


class EnhancedFeatureExtractor:
    def __init__(self, hist_bins: int = 32):
        self.hist_bins = hist_bins

    def extract_all(self, image: Image.Image) -> np.ndarray:
        img_array = np.array(image.convert("RGB"), dtype=np.float32)

        features = []
        features.extend(self._extract_rgb_stats(img_array))
        features.extend(self._extract_hsv_stats(img_array))
        features.extend(self._extract_lab_stats(img_array))
        features.extend(self._extract_color_histograms(img_array))
        features.extend(self._extract_color_ratios(img_array))
        features.extend(self._extract_vegetation_indices(img_array))
        features.extend(self._extract_spatial_features(img_array))
        features.extend(self._extract_edge_features(img_array))
        features.extend(self._extract_canopy_heterogeneity(img_array))

        return np.array(features, dtype=np.float32)

    def _extract_rgb_stats(self, img: np.ndarray) -> List[float]:
        stats = []
        for ch in range(3):
            channel = img[:, :, ch] / 255.0
            stats.extend(
                [
                    np.mean(channel),
                    np.std(channel),
                    np.percentile(channel, 25),
                    np.percentile(channel, 50),
                    np.percentile(channel, 75),
                    np.min(channel),
                    np.max(channel),
                ]
            )
        return stats

    def _extract_hsv_stats(self, img: np.ndarray) -> List[float]:
        img_uint8 = img.astype(np.uint8)
        hsv = cv2.cvtColor(img_uint8, cv2.COLOR_RGB2HSV)
        hsv_float = hsv.astype(np.float32)
        hsv_float[:, :, 0] /= 180.0
        hsv_float[:, :, 1:] /= 255.0

        stats = []
        for ch in range(3):
            channel = hsv_float[:, :, ch]
            stats.extend(
                [
                    np.mean(channel),
                    np.std(channel),
                    np.percentile(channel, 25),
                    np.percentile(channel, 75),
                ]
            )
        return stats

    def _extract_lab_stats(self, img: np.ndarray) -> List[float]:
        img_uint8 = img.astype(np.uint8)
        lab = cv2.cvtColor(img_uint8, cv2.COLOR_RGB2LAB)
        lab_float = lab.astype(np.float32)
        lab_float[:, :, 0] /= 255.0
        lab_float[:, :, 1:] = (lab_float[:, :, 1:] - 128) / 128

        stats = []
        for ch in range(3):
            channel = lab_float[:, :, ch]
            stats.extend(
                [
                    np.mean(channel),
                    np.std(channel),
                ]
            )
        return stats

    def _extract_color_histograms(self, img: np.ndarray) -> List[float]:
        img_uint8 = img.astype(np.uint8)
        hsv = cv2.cvtColor(img_uint8, cv2.COLOR_RGB2HSV)

        hist_features = []
        for ch in range(3):
            hist = cv2.calcHist([img_uint8], [ch], None, [self.hist_bins], [0, 256])
            hist = hist.flatten() / (hist.sum() + 1e-8)
            hist_features.extend(hist)

        for ch in range(3):
            if ch == 0:
                hist = cv2.calcHist([hsv], [ch], None, [self.hist_bins], [0, 180])
            else:
                hist = cv2.calcHist([hsv], [ch], None, [self.hist_bins], [0, 256])
            hist = hist.flatten() / (hist.sum() + 1e-8)
            hist_features.extend(hist)

        return hist_features

    def _extract_color_ratios(self, img: np.ndarray) -> List[float]:
        rgb = img / 255.0
        r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
        total = r + g + b + 1e-8

        ratios = []
        ratios.append(np.mean(r / total))
        ratios.append(np.mean(g / total))
        ratios.append(np.mean(b / total))

        healthy_mask = (g > r * 1.1) & (g > b * 1.1) & (g > 0.25)
        ratios.append(np.sum(healthy_mask) / healthy_mask.size)

        brown_mask = (r > g * 0.9) & (r > 0.3) & (g > 0.15) & (b < 0.4)
        ratios.append(np.sum(brown_mask) / brown_mask.size)

        dark_mask = (r < 0.2) & (g < 0.2) & (b < 0.2)
        ratios.append(np.sum(dark_mask) / dark_mask.size)

        light_mask = (r > 0.8) & (g > 0.8) & (b > 0.8)
        ratios.append(np.sum(light_mask) / light_mask.size)

        yellow_mask = (r > 0.5) & (g > 0.4) & (b < 0.3)
        ratios.append(np.sum(yellow_mask) / yellow_mask.size)

        orange_mask = (r > 0.6) & (g > 0.2) & (g < 0.5) & (b < 0.3)
        ratios.append(np.sum(orange_mask) / orange_mask.size)

        ratios.append(ratios[3] / (ratios[4] + ratios[5] + ratios[6] + 1e-8))

        return ratios

    def _extract_vegetation_indices(self, img: np.ndarray) -> List[float]:
        rgb = img / 255.0
        r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]

        indices = []

        # vNDVI (visible NDVI)
        ndvi = (g - r) / (g + r + 1e-8)
        indices.extend([np.mean(ndvi), np.std(ndvi)])

        # GLI (Green Leaf Index)
        green_idx = (2 * g - r - b) / (2 * g + r + b + 1e-8)
        indices.extend([np.mean(green_idx), np.std(green_idx)])

        # MGRVI (Modified Green-Red Vegetation Index)
        mgrvi = (g**2 - r**2) / (g**2 + r**2 + 1e-8)
        indices.extend([np.mean(mgrvi), np.std(mgrvi)])

        # VARI (Visible Atmospherically Resistant Index)
        vari = (g - r) / (g + r - b + 1e-8)
        indices.extend([np.mean(vari), np.std(vari)])

        # ExG (Excess Green Index — chromatic)
        total = r + g + b + 1e-8
        exg = 2 * (g / total) - (r / total) - (b / total)
        indices.extend([np.mean(exg), np.std(exg)])

        # TGI (Triangular Greenness Index)
        tgi = g - 0.39 * r - 0.61 * b
        indices.extend([np.mean(tgi), np.std(tgi)])

        return indices

    def _extract_spatial_features(self, img: np.ndarray) -> List[float]:
        gray = cv2.cvtColor(img.astype(np.uint8), cv2.COLOR_RGB2GRAY) / 255.0

        h, w = gray.shape
        center_r, center_c = h // 2, w // 2

        quadrants = [
            gray[:center_r, :center_c],
            gray[:center_r, center_c:],
            gray[center_r:, :center_c],
            gray[center_r:, center_c:],
        ]

        features = []
        for q in quadrants:
            features.extend([np.mean(q), np.std(q)])

        return features

    def _extract_edge_features(self, img: np.ndarray) -> List[float]:
        gray = cv2.cvtColor(img.astype(np.uint8), cv2.COLOR_RGB2GRAY)

        laplacian = cv2.Laplacian(gray, cv2.CV_64F)
        canny = cv2.Canny(gray, 50, 150)

        features = [
            np.mean(np.abs(laplacian)),
            np.std(laplacian),
            np.sum(canny > 0) / canny.size,
        ]

        return features

    def _extract_canopy_heterogeneity(self, img: np.ndarray) -> List[float]:
        """Measure spatial uniformity of vegetation — key for drone imagery."""
        gray = cv2.cvtColor(img.astype(np.uint8), cv2.COLOR_RGB2GRAY) / 255.0
        features = []

        # Local variance at multiple scales
        for ks in [8, 16, 32]:
            safe_ks = min(ks, min(gray.shape) - 1)
            if safe_ks < 2:
                features.extend([0.0, 0.0])
                continue
            local_mean = cv2.blur(gray, (safe_ks, safe_ks))
            local_var = cv2.blur((gray - local_mean) ** 2, (safe_ks, safe_ks))
            features.extend([float(np.mean(local_var)), float(np.std(local_var))])

        # Green-channel homogeneity
        g_ch = img[:, :, 1].astype(np.float32) / 255.0
        g_mean = cv2.blur(g_ch, (16, 16))
        g_var = cv2.blur((g_ch - g_mean) ** 2, (16, 16))
        features.append(float(np.mean(g_var)))

        # Canopy gap ratio (very dark pixels = gaps / soil)
        canopy_gaps = float(np.sum(gray < 0.15) / gray.size)
        features.append(canopy_gaps)

        return features


def extract_batch(images: List[Image.Image]) -> np.ndarray:
    extractor = EnhancedFeatureExtractor()
    return np.array([extractor.extract_all(img) for img in images])
