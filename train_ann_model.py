# models/train_ann_model.py
"""
Train a Deep ANN (MLP) for intrusion detection on synthetic sensor data.
Outputs:
 - models/intrusion_ann.h5   (Keras model)
 - models/scaler.pkl         (sklearn StandardScaler for inputs)
"""
import numpy as np
import tensorflow as tf
from tensorflow.keras import layers, models, callbacks
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import classification_report, accuracy_score
import joblib
import os
import random

# reproducibility
SEED = 42
np.random.seed(SEED)
tf.random.set_seed(SEED)
random.seed(SEED)
os.makedirs("models", exist_ok=True)

# -------------------------
# 1) Create synthetic dataset
# -------------------------
# features: motion, noise, light, phone_present
N = 20000
motion = np.random.binomial(1, 0.3, size=(N, 1))  # motion 0/1 (30% motion)
noise = np.random.randint(500, 3000, size=(N, 1)).astype("float32")
light = np.random.randint(200, 3000, size=(N, 1)).astype("float32")
phone = np.random.binomial(1, 0.6, size=(N, 1))  # phone present often

X = np.hstack([motion, noise, light, phone]).astype("float32")

# Label rule (same logic as your system): intrusion when motion==1 and phone==0
y = ((X[:, 0] == 1) & (X[:, 3] == 0)).astype("float32")

# Add some randomness to labels (simulate sensor noise) but keep mostly rule-based
noise_flip_idx = np.random.choice(N, size=int(0.02 * N), replace=False)
y[noise_flip_idx] = 1 - y[noise_flip_idx]

# -------------------------
# 2) Train / Test split + scaling
# -------------------------
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.15, random_state=SEED, stratify=y
)

scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# Save scaler
joblib.dump(scaler, "models/scaler.pkl")

# -------------------------
# 3) Define deep ANN model
# -------------------------
def build_model(input_dim=4):
    model = models.Sequential([
        layers.Input(shape=(input_dim,)),
        layers.Dense(64, activation="relu"),
        layers.BatchNormalization(),
        layers.Dropout(0.3),
        layers.Dense(32, activation="relu"),
        layers.Dropout(0.2),
        layers.Dense(1, activation="sigmoid")
    ])
    model.compile(optimizer="adam", loss="binary_crossentropy", metrics=["accuracy"])
    return model

model = build_model(4)
model.summary()

# -------------------------
# 4) Train
# -------------------------
es = callbacks.EarlyStopping(monitor="val_loss", patience=5, restore_best_weights=True)
history = model.fit(
    X_train_scaled, y_train,
    validation_split=0.1,
    epochs=100,
    batch_size=64,
    callbacks=[es],
    verbose=2
)

# -------------------------
# 5) Evaluate & Save
# -------------------------
y_pred_prob = model.predict(X_test_scaled).ravel()
y_pred = (y_pred_prob >= 0.5).astype("int32")

acc = accuracy_score(y_test, y_pred)
print(f"\nTest Accuracy: {acc*100:.2f}%\n")
print("Classification Report:")
print(classification_report(y_test, y_pred))

# Save model
model_path = "models/intrusion_ann.h5"
model.save(model_path)
print(f"Saved model to {model_path}")
print("Saved scaler to models/scaler.pkl")
