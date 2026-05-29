import torch
import torch.nn as nn
import torch.nn.functional as F
from torchvision import models
from typing import Tuple, List, Optional


class CropDiseaseCNN(nn.Module):
    def __init__(self, num_classes: int = 6, pretrained: bool = True):
        super(CropDiseaseCNN, self).__init__()

        self.backbone = models.mobilenet_v2(
            weights=models.MobileNet_V2_Weights.IMAGENET1K_V1 if pretrained else None
        )

        in_features = self.backbone.classifier[1].in_features
        self.backbone.classifier = nn.Sequential(
            nn.Dropout(p=0.3),
            nn.Linear(in_features, 256),
            nn.ReLU(),
            nn.Dropout(p=0.2),
            nn.Linear(256, num_classes),
        )

        self.num_classes = num_classes
        self.classes = [
            "Healthy",
            "Leaf Blight",
            "Rust",
            "Leaf Spot",
            "Powdery Mildew",
            "Pest Damage",
        ][:num_classes]

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.backbone(x)

    def predict(self, x: torch.Tensor) -> Tuple[List[str], List[float]]:
        self.eval()
        with torch.no_grad():
            logits = self.forward(x)
            probabilities = F.softmax(logits, dim=1)
            confidences, predicted = torch.max(probabilities, 1)

            labels = [self.classes[i] for i in predicted.cpu().numpy()]
            confs = confidences.cpu().numpy().tolist()

        return labels, confs


class CropDiseaseCNNLite(nn.Module):
    def __init__(self, num_classes: int = 6, input_size: int = 224):
        super(CropDiseaseCNNLite, self).__init__()

        self.conv1 = nn.Conv2d(3, 32, kernel_size=3, padding=1)
        self.bn1 = nn.BatchNorm2d(32)
        self.conv2 = nn.Conv2d(32, 64, kernel_size=3, padding=1)
        self.bn2 = nn.BatchNorm2d(64)
        self.conv3 = nn.Conv2d(64, 128, kernel_size=3, padding=1)
        self.bn3 = nn.BatchNorm2d(128)
        self.conv4 = nn.Conv2d(128, 256, kernel_size=3, padding=1)
        self.bn4 = nn.BatchNorm2d(256)

        self.pool = nn.MaxPool2d(2, 2)
        self.global_pool = nn.AdaptiveAvgPool2d((1, 1))

        feature_size = 256
        self.fc1 = nn.Linear(feature_size, 128)
        self.fc2 = nn.Linear(128, num_classes)

        self.dropout = nn.Dropout(0.5)
        self.num_classes = num_classes
        self.input_size = input_size

        self.classes = [
            "Healthy",
            "Leaf Blight",
            "Rust",
            "Leaf Spot",
            "Powdery Mildew",
            "Pest Damage",
        ][:num_classes]

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x = self.pool(F.relu(self.bn1(self.conv1(x))))
        x = self.pool(F.relu(self.bn2(self.conv2(x))))
        x = self.pool(F.relu(self.bn3(self.conv3(x))))
        x = self.pool(F.relu(self.bn4(self.conv4(x))))

        x = self.global_pool(x)
        x = torch.flatten(x, 1)

        x = F.relu(self.fc1(x))
        x = self.dropout(x)
        x = self.fc2(x)

        return x

    def predict(self, x: torch.Tensor) -> Tuple[List[str], List[float]]:
        self.eval()
        with torch.no_grad():
            logits = self.forward(x)
            probabilities = F.softmax(logits, dim=1)
            confidences, predicted = torch.max(probabilities, 1)

            labels = [self.classes[i] for i in predicted.cpu().numpy()]
            confs = confidences.cpu().numpy().tolist()

        return labels, confs


class CNNInferenceWrapper:
    def __init__(self, model_path: str = None, device: str = None):
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.model = None
        self.model_path = model_path
        self.classes = [
            "Healthy",
            "Leaf Blight",
            "Rust",
            "Leaf Spot",
            "Powdery Mildew",
            "Pest Damage",
        ]

        if model_path:
            self.load_model(model_path)

    def load_model(self, model_path: str):
        try:
            self.model = CropDiseaseCNN(num_classes=6, pretrained=False)
            state_dict = torch.load(
                model_path, map_location=self.device, weights_only=True
            )
            self.model.load_state_dict(state_dict)
            self.model.to(self.device)
            self.model.eval()
            print(f"CNN model loaded from {model_path}")
        except Exception as e:
            print(f"Failed to load CNN model: {e}")
            self.model = None

    def predict(self, image_tensor: torch.Tensor) -> Tuple[str, float]:
        if self.model is None:
            return "Model not loaded", 0.0

        self.model.eval()
        image_tensor = image_tensor.to(self.device)

        with torch.no_grad():
            logits = self.model(image_tensor)
            probabilities = F.softmax(logits, dim=1)
            confidence, predicted = torch.max(probabilities, 1)

            label = self.classes[predicted.item()]
            conf = confidence.item()

        return label, conf

    def predict_batch(
        self, image_tensors: torch.Tensor
    ) -> Tuple[List[str], List[float]]:
        if self.model is None:
            return ["Model not loaded"] * len(image_tensors), [0.0] * len(image_tensors)

        self.model.eval()
        image_tensors = image_tensors.to(self.device)

        with torch.no_grad():
            logits = self.model(image_tensors)
            probabilities = F.softmax(logits, dim=1)
            confidences, predicted = torch.max(probabilities, 1)

            labels = [self.classes[i] for i in predicted.cpu().numpy()]
            confs = confidences.cpu().numpy().tolist()

        return labels, confs
