# train_ann_evaluate.py

import numpy as np
import tensorflow as tf
from tensorflow.keras import layers, models
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    classification_report,
    roc_curve,
    auc,
)
import matplotlib.pyplot as plt
import os

# -------------------------------------------------
# 1. Generate Synthetic Dataset
# -------------------------------------------------
np.random.seed(42)
tf.random.set_seed(42)

# Features: motion, noise, light, phone_present
X = np.random.rand(5000, 4).astype("float32")
y = ((X[:, 0] > 0.5) & (X[:, 3] < 0.5)).astype("float32")

# Train-test split
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# -------------------------------------------------
# 2. Build Dense Intrusion Model
# -------------------------------------------------
model = models.Sequential([
    layers.Input(shape=(4,)),
    layers.Dense(16, activation="relu"),
    layers.Dense(8, activation="relu"),
    layers.Dense(1, activation="sigmoid")
])

model.compile(
    optimizer="adam",
    loss="binary_crossentropy",
    metrics=["accuracy"]
)

# -------------------------------------------------
# 3. Train Model
# -------------------------------------------------
history = model.fit(X_train, y_train, epochs=8, batch_size=32, verbose=1)

# -------------------------------------------------
# 4. Save Model
# -------------------------------------------------
os.makedirs("models", exist_ok=True)
model.save("models/intrusion_cnn.h5")

# -------------------------------------------------
# 5. Predictions & Metrics
# -------------------------------------------------
y_prob = model.predict(X_test)
y_pred = (y_prob > 0.5).astype("int32")

accuracy = accuracy_score(y_test, y_pred)

print("\n==============================")
print(f"✔ Test Accuracy: {accuracy * 100:.2f}%")
print("==============================\n")

# Precision, Recall, F1 Score
print(classification_report(y_test, y_pred))

# -------------------------------------------------
# 6. Confusion Matrix
# -------------------------------------------------
cm = confusion_matrix(y_test, y_pred)

plt.figure(figsize=(6, 4))
plt.imshow(cm, cmap="Greens")
plt.colorbar()
plt.title("Confusion Matrix")
plt.xlabel("Predicted")
plt.ylabel("Actual")

for i in range(cm.shape[0]):
    for j in range(cm.shape[1]):
        plt.text(j, i, cm[i, j], ha='center', va='center')

plt.tight_layout()
plt.savefig("models/confusion_matrix.png")
plt.close()

print("✔ Saved confusion_matrix.png")

# -------------------------------------------------
# 7. ROC Curve
# -------------------------------------------------
fpr, tpr, _ = roc_curve(y_test, y_prob)
roc_auc = auc(fpr, tpr)

plt.figure(figsize=(6, 4))
plt.plot(fpr, tpr, label=f"AUC = {roc_auc:.2f}")
plt.plot([0, 1], [0, 1], linestyle="--")
plt.title("ROC Curve")
plt.xlabel("False Positive Rate")
plt.ylabel("True Positive Rate")
plt.legend()
plt.tight_layout()
plt.savefig("models/roc_curve.png")
plt.close()

print("✔ Saved roc_curve.png")

# -------------------------------------------------
# 8. Accuracy Graph (Training)
# -------------------------------------------------
plt.figure(figsize=(6, 4))
plt.plot(history.history["accuracy"], label="Train Accuracy")
plt.title("Training Accuracy Over Epochs")
plt.xlabel("Epoch")
plt.ylabel("Accuracy")
plt.legend()
plt.tight_layout()
plt.savefig("models/accuracy_graph.png")
plt.close()

print("✔ Saved accuracy_graph.png")

print("\nAll evaluation graphs saved inside models/ folder!")
