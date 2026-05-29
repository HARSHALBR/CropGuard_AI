# ML Model Improvements Plan - CropGuard AI

## Overview
Hybrid approach: Improve sklearn model with enhanced features first, then add CNN as enhancement.

## Phase 1: Enhanced Sklearn Model (High Priority)

### 1.1 Create Enhanced Feature Extractor
**File**: ackend/services/ml/feature_extractor.py

**Features to extract**:
- RGB statistics (mean, std, percentiles for each channel)
- HSV statistics (Hue, Saturation, Value)
- LAB color space statistics
- Color histograms (RGB + HSV, 32 bins each = 192 features)
- Color ratios (healthy green, brown, dark spots, light, yellow, orange)
- Vegetation indices (NDVI, Green Index, visible-NDVI, MGRVI)
- Spatial features (quadrant analysis, center vs border)
- Edge features (Sobel, Laplacian, Canny)

**Estimated features**: ~250 features per image

### 1.2 Create Texture Features Module
**File**: ackend/services/ml/texture_features.py

**Texture descriptors**:
- Local Binary Patterns (LBP) - rotation-invariant
- Gray-Level Co-occurrence Matrix (GLCM) - contrast, correlation, energy, homogeneity
- HOG (Histogram of Oriented Gradients)

### 1.3 Create Synthetic Data Generator
**File**: ackend/services/ml/synthetic_data.py

**Purpose**: Generate synthetic training samples to augment limited real data

**Methods**:
- Color augmentation (hue shifts, saturation changes)
- Add artificial disease patterns (brown spots, yellow patches)
- Blend healthy/diseased regions
- Generate labels: Healthy, Leaf Blight, Rust, Leaf Spot, Powdery Mildew, Pest Damage

### 1.4 Create Training Script
**File**: ackend/services/ml/train_sklearn.py

**Pipeline**:
1. Load/generate training data
2. Extract features using EnhancedFeatureExtractor
3. Train ensemble classifier (RandomForest + GradientBoosting + SVM)
4. Cross-validation (5-fold)
5. Hyperparameter tuning
6. Save best model as gb_model.pkl

### 1.5 Update RGB Model
**File**: ackend/services/ml/rgb_model.py

**Changes**:
- Import EnhancedFeatureExtractor instead of simple features
- Add texture features to prediction pipeline
- Support for multi-class classification
- Better confidence calibration

## Phase 2: CNN Enhancement

### 2.1 Create CNN Model
**File**: ackend/services/ml/cnn_model.py

**Architecture**: MobileNetV2 or ResNet18 with custom classification head
- Input: 224x224 RGB
- Output: 6 classes (5 diseases + healthy)

### 2.2 Data Augmentation
**File**: ackend/services/ml/augmentation.py

### 2.3 Training Script
**File**: ackend/services/ml/train_cnn.py

### 2.4 Ensemble Model
**File**: ackend/services/ml/ensemble.py

## Files to Create

`
backend/services/ml/
+-- feature_extractor.py
+-- texture_features.py
+-- synthetic_data.py
+-- train_sklearn.py
+-- cnn_model.py
+-- augmentation.py
+-- train_cnn.py
+-- ensemble.py
`

## Implementation Order

1. feature_extractor.py - Core feature extraction
2. texture_features.py - Add texture analysis
3. synthetic_data.py - Generate training data
4. train_sklearn.py - Train improved model
5. rgb_model.py - Update model loading
6. cnn_model.py - CNN architecture
7. augmentation.py - Data augmentation
8. train_cnn.py - Train CNN
9. ensemble.py - Combine models

## Success Metrics

| Metric | Target |
|--------|--------|
| Accuracy (sklearn) | >85% |
| Accuracy (CNN) | >92% |
| Ensemble accuracy | >95% |
| Inference time | <500ms |

