import numpy as np
import cv2
from PIL import Image
from typing import List, Tuple

try:
    from skimage.feature import local_binary_pattern, graycomatrix, graycoprops
    HAS_SKIMAGE = True
except ImportError:
    HAS_SKIMAGE = False


class TextureFeatureExtractor:
    def __init__(self, lbp_radius: int = 3, lbp_points: int = 24):
        self.lbp_radius = lbp_radius
        self.lbp_points = lbp_points
        self.lbp_method = "uniform"

    def extract_all(self, image: Image.Image) -> np.ndarray:
        gray = cv2.cvtColor(np.array(image.convert("RGB")), cv2.COLOR_RGB2GRAY)

        features = []
        features.extend(self._extract_lbp(gray))
        features.extend(self._extract_glcm(gray))
        features.extend(self._extract_hog(gray))

        return np.array(features, dtype=np.float32)

    def _extract_lbp(self, gray: np.ndarray) -> List[float]:
        n_bins = self.lbp_points + 2
        if not HAS_SKIMAGE:
            return [0.0] * n_bins
        lbp = local_binary_pattern(
            gray, self.lbp_points, self.lbp_radius, method=self.lbp_method
        )
        hist, _ = np.histogram(
            lbp.ravel(), bins=n_bins, range=(0, n_bins), density=True
        )
        return list(hist)

    def _extract_glcm(self, gray: np.ndarray) -> List[float]:
        props = ["contrast", "dissimilarity", "homogeneity", "energy", "correlation", "ASM"]
        if not HAS_SKIMAGE:
            return [0.0] * (len(props) * 2)

        gray_uint8 = (gray * 255).astype(np.uint8) if gray.max() <= 1.0 else gray.astype(np.uint8)
        gray_uint8 = np.clip(gray_uint8, 0, 255).astype(np.uint8)

        levels = 16
        gray_scaled = (gray_uint8 // (256 // levels)).astype(np.uint8)

        distances = [1, 2, 3]
        angles = [0, np.pi / 4, np.pi / 2, 3 * np.pi / 4]

        glcm = graycomatrix(
            gray_scaled,
            distances=distances,
            angles=angles,
            levels=levels,
            symmetric=True,
            normed=True,
        )

        features = []
        for prop in props:
            values = graycoprops(glcm, prop)
            features.extend([np.mean(values), np.std(values)])
        return features

    def _extract_hog(self, gray: np.ndarray) -> List[float]:
        win_size = (64, 64)
        cell_size = (8, 8)
        block_size = (16, 16)
        block_stride = (8, 8)
        num_bins = 9
        hog_window = win_size

        hog = cv2.HOGDescriptor(
            _winSize=hog_window,
            _blockSize=block_size,
            _blockStride=block_stride,
            _cellSize=cell_size,
            _nbins=num_bins,
            _derivAperture=1,
            _winSigma=-1,
            _histogramNormType=0,
            _L2HysThreshold=0.2,
            _gammaCorrection=1,
            _nlevels=64,
            _signedGradient=False,
        )

        h, w = gray.shape
        if h < win_size[0] or w < win_size[1]:
            gray_resized = cv2.resize(gray, win_size)
        else:
            gray_resized = gray

        features = hog.compute((gray_resized * 255).astype(np.uint8))

        if features is not None:
            return list(features.flatten()[:81])
        return [0.0] * 81


def extract_texture_batch(images: List[Image.Image]) -> np.ndarray:
    extractor = TextureFeatureExtractor()
    return np.array([extractor.extract_all(img) for img in images])
