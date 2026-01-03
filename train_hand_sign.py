"""
Train a machine learning model for hand sign recognition using images from a folder.
The folder name is used as the label for the sign.

Usage:
    python train_hand_sign.py --folder data/nothing --model models/hand_sign_model.joblib
"""

import os
import cv2
import mediapipe as mp
import numpy as np
import argparse
from sklearn import svm
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
import joblib
import json

def extract_landmarks(image_path, hands):
    """Extract hand landmarks from an image using MediaPipe."""
    img = cv2.imread(image_path)
    if img is None:
        return None
    
    # Convert to RGB for MediaPipe
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    
    # Process the image
    results = hands.process(img_rgb)
    
    if not results.multi_hand_landmarks:
        return None
    
    # Use first hand only
    landmarks = results.multi_hand_landmarks[0]
    
    # Extract and normalize coordinates
    coords = [(lm.x, lm.y, lm.z) for lm in landmarks.landmark]
    
    # Normalize coordinates
    xs = [c[0] for c in coords]
    ys = [c[1] for c in coords]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    range_x = max(max_x - min_x, 1e-6)
    range_y = max(max_y - min_y, 1e-6)
    scale = max(range_x, range_y)
    cx = (min_x + max_x) / 2.0
    cy = (min_y + max_y) / 2.0
    
    # Create normalized feature vector
    features = []
    for x, y, z in coords:
        features.extend([(x - cx) / scale, (y - cy) / scale, z])
    
    return features

def collect_data_from_folders(base_folder):
    """Collect data from all class folders."""
    # Initialize MediaPipe Hands
    mp_hands = mp.solutions.hands
    hands = mp_hands.Hands(
        static_image_mode=True,
        max_num_hands=1,
        min_detection_confidence=0.7
    )
    
    # Collect features and labels
    features = []
    labels = []
    
    # Get all subdirectories (class folders)
    class_folders = [d for d in os.listdir(base_folder) 
                    if os.path.isdir(os.path.join(base_folder, d))]
    
    print(f"Found classes: {class_folders}")
    
    for class_folder in class_folders:
        folder_path = os.path.join(base_folder, class_folder)
        label = class_folder.lower()  # Use lowercase for consistency
        
        print(f"\nProcessing class: {label}")
        count = 0
        
        # Process all images in the folder
        for file_name in os.listdir(folder_path):
            if file_name.lower().endswith(('.png', '.jpg', '.jpeg')):
                image_path = os.path.join(folder_path, file_name)
                landmark_features = extract_landmarks(image_path, hands)
                
                if landmark_features is not None:
                    features.append(landmark_features)
                    labels.append(label)
                    count += 1
        
        print(f"Processed {count} images for class '{label}'")
    
    hands.close()
    if len(features) == 0:
        return None, None
    return np.array(features), np.array(labels)

def load_existing_landmarks(csv_path):
    """Load existing landmarks from CSV file."""
    data = np.genfromtxt(csv_path, delimiter=',', skip_header=1)
    with open(csv_path, 'r') as f:
        labels = [line.split(',')[0] for line in f.readlines()[1:]]
    return data[:, 1:], np.array(labels)  # Exclude first column (labels) from features

def main():
    parser = argparse.ArgumentParser(description='Train hand sign recognition model from images.')
    parser.add_argument('--data', default='data', help='Path to the data folder containing class subfolders')
    parser.add_argument('--model', default='models/hand_sign_model', help='Base path to save the trained model')
    args = parser.parse_args()
    
    print(f"Collecting data from {args.data}...")
    X, y = collect_data_from_folders(args.data)
    
    if X is None or len(X) == 0:
        print("No valid hand landmarks found in images!")
        return
        
    print(f"\nTotal samples: {len(X)}")
    print(f"Classes: {sorted(set(y))}")
    
    # Scale features
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X_scaled, y, test_size=0.2, random_state=42
    )
    
    # Train SVM model
    print("Training SVM model...")
    clf = svm.SVC(kernel='rbf', probability=True, C=10.0, gamma='scale')
    clf.fit(X_train, y_train)
    
    # Evaluate model
    y_pred = clf.predict(X_test)
    print("\nModel Performance:")
    print(classification_report(y_test, y_pred))
    
    # Save model and scaler
    model_dir = os.path.dirname(args.model)
    if model_dir:
        os.makedirs(model_dir, exist_ok=True)
    
    model_name = os.path.splitext(args.model)[0]
    joblib.dump(clf, f"{model_name}.joblib")
    joblib.dump(scaler, f"{model_name}_scaler.joblib")
    
    # Save label mapping
    labels = sorted(list(set(y.tolist())))
    with open(f"{model_name}_labels.json", 'w') as f:
        json.dump(labels, f)
    
    print(f"\nModel saved as {model_name}.joblib")
    print(f"Scaler saved as {model_name}_scaler.joblib")
    print(f"Labels saved as {model_name}_labels.json")

if __name__ == '__main__':
    main()