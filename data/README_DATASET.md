Dataset layout for custom gestures

Place images in class-named folders under data/images/:

data/
  images/
    HELLO/
      img001.jpg
      img002.jpg
    THANK_YOU/
      sample1.png
      sample2.png

Guidelines
- One gesture per folder; folder name is the label to predict.
- Use 100–300 images per class for better accuracy.
- Ensure varied lighting, backgrounds, and slight rotations.
- Hand should be clearly visible; avoid motion blur.

Build landmarks and train
1) Extract landmarks to CSV:
   python tools/build_landmarks.py --images_dir data/images --out data/landmarks.csv

2) Train SVM model:
   python tools/train_gesture_svm.py --csv data/landmarks.csv --model models/gesture_svm.joblib --scaler models/landmark_scaler.joblib --labels models/labels.json

Run app: if models exist, the app will use them automatically.


