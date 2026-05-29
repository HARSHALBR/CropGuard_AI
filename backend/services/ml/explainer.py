import numpy as np
import cv2
from PIL import Image, ImageFilter

def generate_color_heatmap(image: Image.Image, rgb_model, patch_size=64, stride=32):
    """
    Generates a spatial color heatmap for the given drone image using the ML model.
    """
    if rgb_model is None or rgb_model.model is None:
        # Fallback to simple color heuristic
        img_array = np.array(image, dtype=np.float32) / 255.0
        r, g, b = img_array[:, :, 0], img_array[:, :, 1], img_array[:, :, 2]
        disease_prob = np.zeros_like(r)
        disease_prob += np.clip((r - g * 0.9) * 2.0, 0, 0.5)
        disease_prob += np.clip((r + g - b * 2) * 0.3, 0, 0.3)
        dark = (r + g + b) / 3
        disease_prob += np.clip((0.2 - dark) * 2.0, 0, 0.3)
        green_dominance = np.clip((g - (r + b) / 2) * 3.0, 0, 1)
        disease_prob -= green_dominance * 0.5
        disease_prob = np.clip(disease_prob, 0, 1)
        prob_image = Image.fromarray((disease_prob * 255).astype(np.uint8), mode="L")
        prob_image = prob_image.filter(ImageFilter.GaussianBlur(radius=15))
        return np.array(prob_image, dtype=np.float32) / 255.0
        
    width, height = image.size
    
    # To speed up, resize image to max 512x512 for patch extraction
    scale_factor = 1.0
    proc_img = image
    if max(width, height) > 512:
        scale_factor = 512 / max(width, height)
        proc_img = image.resize((int(width * scale_factor), int(height * scale_factor)))
    
    p_w, p_h = proc_img.size
    
    # If the image is smaller than the patch, just return uniform probability matrix
    if p_w < patch_size or p_h < patch_size:
        _, conf = rgb_model.predict(image)
        return np.full((height, width), conf, dtype=np.float32)

    features_list = []
    coords = []
    
    # Sliding window
    for y in range(0, p_h - patch_size + 1, stride):
        for x in range(0, p_w - patch_size + 1, stride):
            patch = proc_img.crop((x, y, x + patch_size, y + patch_size))
            features = rgb_model.extract_features(patch)
            features_list.append(features)
            coords.append((x, y))
            
    if not features_list:
        return np.zeros((height, width), dtype=np.float32)
        
    probabilities = rgb_model.model.predict_proba(features_list)
    diseased_idx = list(rgb_model.model.classes_).index("Diseased") if "Diseased" in getattr(rgb_model.model, "classes_", ["Healthy", "Diseased"]) else 1
    
    proc_heatmap = np.zeros((p_h, p_w), dtype=np.float32)
    proc_counts = np.zeros((p_h, p_w), dtype=np.float32)
    
    for i, (x, y) in enumerate(coords):
        prob = probabilities[i][diseased_idx]
        proc_heatmap[y:y+patch_size, x:x+patch_size] += prob
        proc_counts[y:y+patch_size, x:x+patch_size] += 1
        
    proc_counts[proc_counts == 0] = 1
    proc_heatmap /= proc_counts
    
    # Scale back to original dimensions
    final_heatmap = cv2.resize(proc_heatmap, (width, height))
    
    # Gaussian blur for smoothness
    prob_image = Image.fromarray((final_heatmap * 255).astype(np.uint8), mode="L")
    prob_image = prob_image.filter(ImageFilter.GaussianBlur(radius=15))
    return np.array(prob_image, dtype=np.float32) / 255.0
