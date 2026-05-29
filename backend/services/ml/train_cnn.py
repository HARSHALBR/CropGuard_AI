import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
from torchvision import models
import numpy as np
from PIL import Image
import os
import sys
from typing import List, Tuple, Optional
import random

sys.path.insert(0, os.path.dirname(__file__))

from cnn_model import CropDiseaseCNN
from augmentation import CropDiseaseAugmentation, MixUpAugmentation
from synthetic_data import generate_dataset, DISEASE_TYPES


class CropDiseaseDataset(Dataset):
    def __init__(self, images: List[Image.Image], labels: List[int], transform=None):
        self.images = images
        self.labels = labels
        self.transform = transform

    def __len__(self):
        return len(self.images)

    def __getitem__(self, idx):
        image = self.images[idx]
        label = self.labels[idx]

        if self.transform:
            image = self.transform(image)

        return image, label


class CNNTrainer:
    def __init__(
        self,
        num_classes: int = 6,
        input_size: int = 224,
        batch_size: int = 32,
        num_epochs: int = 10,
        learning_rate: float = 0.001,
        device: str = None,
    ):
        self.num_classes = num_classes
        self.input_size = input_size
        self.batch_size = batch_size
        self.num_epochs = num_epochs
        self.learning_rate = learning_rate

        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        print(f"Using device: {self.device}")

        self.model = CropDiseaseCNN(num_classes=num_classes, pretrained=True)
        self.model.to(self.device)

        self.criterion = nn.CrossEntropyLoss()
        self.optimizer = optim.AdamW(
            self.model.parameters(), lr=learning_rate, weight_decay=0.01
        )

        self.scheduler = optim.lr_scheduler.CosineAnnealingLR(
            self.optimizer, T_max=num_epochs, eta_min=1e-6
        )

        self.augmentation = CropDiseaseAugmentation(input_size=input_size)
        self.mixup = MixUpAugmentation(alpha=0.2)

        self.train_losses = []
        self.val_accuracies = []

    def train_step(
        self, images: torch.Tensor, labels: torch.Tensor, use_mixup: bool = True
    ):
        self.model.train()

        if use_mixup and random.random() < 0.5:
            images, labels_a, labels_b, lam = self.mixup(images, labels)

            outputs = self.model(images)
            loss = lam * self.criterion(outputs, labels_a) + (1 - lam) * self.criterion(
                outputs, labels_b
            )
        else:
            outputs = self.model(images)
            loss = self.criterion(outputs, labels)

        self.optimizer.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(self.model.parameters(), max_norm=1.0)
        self.optimizer.step()

        return loss.item()

    def validate(self, val_loader: DataLoader) -> float:
        self.model.eval()
        correct = 0
        total = 0
        val_loss = 0

        with torch.no_grad():
            for images, labels in val_loader:
                images, labels = images.to(self.device), labels.to(self.device)
                outputs = self.model(images)
                loss = self.criterion(outputs, labels)
                val_loss += loss.item()

                _, predicted = torch.max(outputs.data, 1)
                total += labels.size(0)
                correct += (predicted == labels).sum().item()

        accuracy = 100 * correct / total
        avg_loss = val_loss / len(val_loader)

        return accuracy, avg_loss

    def train(
        self,
        train_images: List[Image.Image],
        train_labels: List[int],
        val_images: Optional[List[Image.Image]] = None,
        val_labels: Optional[List[int]] = None,
        save_path: str = None,
    ):
        if save_path is None:
            ml_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
            save_path = os.path.join(ml_dir, "weights", "cnn_model.pth")

        train_dataset = CropDiseaseDataset(
            train_images,
            train_labels,
            transform=self.augmentation.get_train_transform(),
        )
        train_loader = DataLoader(
            train_dataset,
            batch_size=self.batch_size,
            shuffle=True,
            num_workers=0,
            pin_memory=True,
        )

        val_loader = None
        if val_images and val_labels:
            val_dataset = CropDiseaseDataset(
                val_images, val_labels, transform=self.augmentation.get_val_transform()
            )
            val_loader = DataLoader(
                val_dataset, batch_size=self.batch_size, shuffle=False, num_workers=0
            )

        best_val_acc = 0.0

        print("=" * 60)
        print("CNN Training Started")
        print("=" * 60)

        for epoch in range(self.num_epochs):
            self.model.train()
            epoch_loss = 0
            num_batches = 0

            for batch_idx, (images, labels) in enumerate(train_loader):
                images, labels = images.to(self.device), labels.to(self.device)

                loss = self.train_step(images, labels)
                epoch_loss += loss
                num_batches += 1

                if (batch_idx + 1) % 10 == 0:
                    print(
                        f"Epoch [{epoch + 1}/{self.num_epochs}] "
                        f"Batch [{batch_idx + 1}/{len(train_loader)}] "
                        f"Loss: {loss:.4f}"
                    )

            avg_epoch_loss = epoch_loss / num_batches
            self.train_losses.append(avg_epoch_loss)

            if val_loader:
                val_acc, val_loss = self.validate(val_loader)
                self.val_accuracies.append(val_acc)

                print(f"\nEpoch [{epoch + 1}/{self.num_epochs}]")
                print(f"  Train Loss: {avg_epoch_loss:.4f}")
                print(f"  Val Loss: {val_loss:.4f}")
                print(f"  Val Accuracy: {val_acc:.2f}%")

                if val_acc > best_val_acc:
                    best_val_acc = val_acc
                    self.save_model(save_path)
                    print(f"  -> Best model saved! (Acc: {best_val_acc:.2f}%)")
            else:
                print(
                    f"\nEpoch [{epoch + 1}/{self.num_epochs}] - Loss: {avg_epoch_loss:.4f}"
                )
                if (epoch + 1) % 5 == 0:
                    self.save_model(save_path)

            self.scheduler.step()

        print("\n" + "=" * 60)
        print("Training Complete!")
        print(f"Best Validation Accuracy: {best_val_acc:.2f}%")
        print("=" * 60)

        return best_val_acc

    def save_model(self, path: str):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        torch.save(self.model.state_dict(), path)
        print(f"Model saved to: {path}")

    def load_model(self, path: str):
        self.model.load_state_dict(
            torch.load(path, map_location=self.device, weights_only=True)
        )
        self.model.to(self.device)
        self.model.eval()


def main():
    print("=" * 60)
    print("CNN Training for Crop Disease Detection")
    print("=" * 60)

    print("\nGenerating training data...")
    train_images, train_labels = generate_dataset(
        n_samples=300, img_size=(224, 224), disease_probs=None, augment_factor=2
    )

    print(f"Total training samples: {len(train_images)}")
    print(f"Label distribution: {np.bincount(train_labels)}")

    print("\nSplitting into train/val sets...")
    indices = np.arange(len(train_images))
    np.random.shuffle(indices)

    split = int(0.8 * len(indices))
    train_idx, val_idx = indices[:split], indices[split:]

    train_imgs = [train_images[i] for i in train_idx]
    train_lbls = [train_labels[i] for i in train_idx]
    val_imgs = [train_images[i] for i in val_idx]
    val_lbls = [train_labels[i] for i in val_idx]

    print(f"Train samples: {len(train_imgs)}")
    print(f"Val samples: {len(val_imgs)}")

    trainer = CNNTrainer(
        num_classes=6, input_size=224, batch_size=16, num_epochs=5, learning_rate=0.001
    )

    best_acc = trainer.train(train_imgs, train_lbls, val_imgs, val_lbls)

    print(f"\nFinal Best Accuracy: {best_acc:.2f}%")


if __name__ == "__main__":
    main()
