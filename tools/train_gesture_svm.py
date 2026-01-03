"""
Train an SVM classifier on landmarks CSV and save model, scaler, and label map.

Usage:
  python tools/train_gesture_svm.py --csv data/landmarks.csv --model models/gesture_svm.joblib --scaler models/landmark_scaler.joblib --labels models/labels.json
"""

import argparse
import json
import os
import numpy as np
from sklearn import svm
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
import joblib

def load_csv(csv_path):
    import csv
    X, y = [], []
    with open(csv_path, 'r') as f:
        reader = csv.reader(f)
        header = next(reader)
        for row in reader:
            y.append(row[0])
            X.append([float(v) for v in row[1:]])
    return np.array(X, dtype=np.float32), np.array(y)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--csv', required=True)
    ap.add_argument('--model', required=True)
    ap.add_argument('--scaler', required=True)
    ap.add_argument('--labels', required=True)
    args = ap.parse_args()

    X, y = load_csv(args.csv)
    scaler = StandardScaler()
    Xs = scaler.fit_transform(X)

    Xtr, Xte, ytr, yte = train_test_split(Xs, y, test_size=0.2, random_state=42, stratify=y)
    clf = svm.SVC(kernel='rbf', probability=True, C=10.0, gamma='scale')
    clf.fit(Xtr, ytr)
    ypred = clf.predict(Xte)
    print(classification_report(yte, ypred))

    os.makedirs(os.path.dirname(args.model), exist_ok=True)
    joblib.dump(clf, args.model)
    joblib.dump(scaler, args.scaler)
    labels = sorted(list(set(y.tolist())))
    with open(args.labels, 'w') as f:
        json.dump(labels, f)
    print('Saved:', args.model, args.scaler, args.labels)

if __name__ == '__main__':
    main()


