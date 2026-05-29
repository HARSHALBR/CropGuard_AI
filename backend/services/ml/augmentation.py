import torch
import torchvision.transforms as transforms
from torchvision.transforms import functional as TF
from PIL import Image, ImageEnhance, ImageFilter
import random
import numpy as np
from typing import List, Tuple, Callable


class CropDiseaseAugmentation:
    def __init__(self, input_size: int = 224, augmentation_prob: float = 0.5):
        self.input_size = input_size
        self.augmentation_prob = augmentation_prob

        self.train_transform = transforms.Compose(
            [
                transforms.Resize((input_size + 32, input_size + 32)),
                transforms.RandomCrop(input_size),
                transforms.RandomHorizontalFlip(p=0.5),
                transforms.RandomVerticalFlip(p=0.3),
                transforms.RandomRotation(degrees=30),
                ColorJitterTransform(),
                transforms.ToTensor(),
                transforms.Normalize(
                    mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]
                ),
                RandomErasingTransform(),
            ]
        )

        self.val_transform = transforms.Compose(
            [
                transforms.Resize((input_size, input_size)),
                transforms.ToTensor(),
                transforms.Normalize(
                    mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]
                ),
            ]
        )

    def get_train_transform(self) -> Callable:
        return self.train_transform

    def get_val_transform(self) -> Callable:
        return self.val_transform


class ColorJitterTransform:
    def __init__(
        self,
        brightness: float = 0.3,
        contrast: float = 0.3,
        saturation: float = 0.3,
        hue: float = 0.1,
    ):
        self.brightness = brightness
        self.contrast = contrast
        self.saturation = saturation
        self.hue = hue

    def __call__(self, img: Image.Image) -> Image.Image:
        if random.random() < 0.5:
            brightness_factor = random.uniform(1 - self.brightness, 1 + self.brightness)
            img = ImageEnhance.Brightness(img).enhance(brightness_factor)

        if random.random() < 0.5:
            contrast_factor = random.uniform(1 - self.contrast, 1 + self.contrast)
            img = ImageEnhance.Contrast(img).enhance(contrast_factor)

        if random.random() < 0.5:
            saturation_factor = random.uniform(1 - self.saturation, 1 + self.saturation)
            img = ImageEnhance.Color(img).enhance(saturation_factor)

        return img


class RandomErasingTransform:
    def __init__(
        self,
        p: float = 0.3,
        scale: Tuple[float, float] = (0.02, 0.15),
        ratio: Tuple[float, float] = (0.3, 3.3),
    ):
        self.p = p
        self.scale = scale
        self.ratio = ratio

    def __call__(self, tensor: torch.Tensor) -> torch.Tensor:
        if random.random() > self.p:
            return tensor

        c, h, w = tensor.shape
        area = h * w

        for _ in range(10):
            target_area = random.uniform(self.scale[0], self.scale[1]) * area
            aspect_ratio = random.uniform(self.ratio[0], self.ratio[1])

            h_erase = int(round(np.sqrt(target_area * aspect_ratio)))
            w_erase = int(round(np.sqrt(target_area / aspect_ratio)))

            if h_erase < h and w_erase < w:
                i = random.randint(0, h - h_erase)
                j = random.randint(0, w - w_erase)

                tensor = tensor.clone()
                tensor[:, i : i + h_erase, j : j + w_erase] = (
                    torch.randn(c, h_erase, w_erase) * 0.5
                )
                return tensor

        return tensor


class MixUpAugmentation:
    def __init__(self, alpha: float = 0.2):
        self.alpha = alpha

    def __call__(
        self, images: torch.Tensor, labels: torch.Tensor
    ) -> Tuple[torch.Tensor, torch.Tensor, torch.Tensor, torch.Tensor]:
        if self.alpha > 0:
            lam = np.random.beta(self.alpha, self.alpha)
        else:
            lam = 1

        batch_size = images.size(0)
        index = torch.randperm(batch_size).to(images.device)

        mixed_images = lam * images + (1 - lam) * images[index]

        return mixed_images, labels, labels[index], lam


class CutMixAugmentation:
    def __init__(self, alpha: float = 1.0):
        self.alpha = alpha

    def __call__(
        self, images: torch.Tensor, labels: torch.Tensor
    ) -> Tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        if self.alpha > 0:
            lam = np.random.beta(self.alpha, self.alpha)
        else:
            lam = 1

        batch_size, c, h, w = images.size()
        index = torch.randperm(batch_size).to(images.device)

        cut_ratio = np.sqrt(1.0 - lam)
        cut_h = int(h * cut_ratio)
        cut_w = int(w * cut_ratio)

        cx = np.random.randint(w)
        cy = np.random.randint(h)

        x1 = np.clip(cx - cut_w // 2, 0, w)
        x2 = np.clip(cx + cut_w // 2, 0, w)
        y1 = np.clip(cy - cut_h // 2, 0, h)
        y2 = np.clip(cy + cut_h // 2, 0, h)

        mixed_images = images.clone()
        mixed_images[:, :, y1:y2, x1:x2] = images[index, :, y1:y2, x1:x2]

        lam = 1 - ((x2 - x1) * (y2 - y1) / (h * w))

        return mixed_images, labels, labels[index], lam


class GaussianBlur:
    def __init__(self, p: float = 0.3, radius_range: Tuple[float, float] = (0.1, 2.0)):
        self.p = p
        self.radius_range = radius_range

    def __call__(self, img: Image.Image) -> Image.Image:
        if random.random() < self.p:
            radius = random.uniform(*self.radius_range)
            img = img.filter(ImageFilter.GaussianBlur(radius=radius))
        return img


class Solarization:
    def __init__(self, p: float = 0.2, threshold: int = 128):
        self.p = p
        self.threshold = threshold

    def __call__(self, img: Image.Image) -> Image.Image:
        if random.random() < self.p:
            img_array = np.array(img)
            img_array = np.where(img_array > self.threshold, 255 - img_array, img_array)
            img = Image.fromarray(img_array.astype(np.uint8))
        return img
