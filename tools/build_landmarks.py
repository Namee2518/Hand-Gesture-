"""
Extract MediaPipe Hands landmarks from labeled image folders into a CSV.

Usage:
  python tools/build_landmarks.py --images_dir data/images --out data/landmarks.csv
"""

import os
import csv
import argparse
import cv2
import mediapipe as mp

def iter_images(images_dir, flat_label=None):
    # Case 1: labeled subfolders
    has_subdirs = any(os.path.isdir(os.path.join(images_dir, d)) for d in os.listdir(images_dir))
    if has_subdirs and flat_label is None:
        for label in sorted(os.listdir(images_dir)):
            class_dir = os.path.join(images_dir, label)
            if not os.path.isdir(class_dir):
                continue
            for fname in os.listdir(class_dir):
                if fname.lower().endswith((".jpg", ".jpeg", ".png")):
                    yield label, os.path.join(class_dir, fname)
        return
    # Case 2: flat folder, use provided label or folder name
    label = flat_label or os.path.basename(os.path.normpath(images_dir))
    for fname in os.listdir(images_dir):
        if fname.lower().endswith((".jpg", ".jpeg", ".png")):
            yield label, os.path.join(images_dir, fname)

def _normalize_landmarks_array(coords):
    # coords: list of (x,y,z) tuples length 21
    xs = [c[0] for c in coords]
    ys = [c[1] for c in coords]
    zs = [c[2] for c in coords]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    # scale to unit box to reduce camera distance effects
    range_x = max(max_x - min_x, 1e-6)
    range_y = max(max_y - min_y, 1e-6)
    scale = max(range_x, range_y)
    cx = (min_x + max_x) / 2.0
    cy = (min_y + max_y) / 2.0
    norm = []
    for x, y, z in coords:
        nx = (x - cx) / scale
        ny = (y - cy) / scale
        nz = z  # keep z as-is
        norm.extend([nx, ny, nz])
    return norm

def extract_landmarks(image_path, hands):
    img = cv2.imread(image_path)
    if img is None:
        return None
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    res = hands.process(img_rgb)
    if not res.multi_hand_landmarks:
        return None
    # Use first hand only
    lm = res.multi_hand_landmarks[0].landmark
    coords = [(p.x, p.y, p.z) for p in lm]
    return _normalize_landmarks_array(coords)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--images_dir', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--flat_label', required=False, default=None, help='Label to use when images are directly in images_dir')
    args = ap.parse_args()

    mp_hands = mp.solutions.hands
    hands = mp_hands.Hands(static_image_mode=True, max_num_hands=1,
                           min_detection_confidence=0.6)

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, 'w', newline='') as f:
        writer = csv.writer(f)
        header = ['label'] + [f'f{i}' for i in range(21*3)]
        writer.writerow(header)

        count = 0
        for label, path in iter_images(args.images_dir, flat_label=args.flat_label):
            row = extract_landmarks(path, hands)
            if row is None:
                continue
            writer.writerow([label] + row)
            count += 1
        print(f'Wrote {count} samples to {args.out}')

if __name__ == '__main__':
    main()


