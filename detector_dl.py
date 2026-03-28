# app/detector_dl.py
import numpy as np
import tensorflow as tf
from pathlib import Path
import joblib
from tensorflow.keras.models import load_model

from app.helpers import log   # ← FIXED IMPORT

MODEL_PATH = Path("models/intrusion_ann.h5")
SCALER_PATH = Path("models/scaler.pkl")

class IntrusionDetector:
    def __init__(self, model_path, scaler_path):
        self.model = load_model(model_path)
        self.scaler = joblib.load(scaler_path)
        log("IntrusionDetector initialized")

    def predict(self, data):
        """
        data: numpy array of shape (1, 4)
        return: 1 (intrusion) or 0 (normal)
        """
        scaled_data = self.scaler.transform(data)
        prediction = self.model.predict(scaled_data, verbose=0)
        return int(prediction[0][0] > 0.5)
class DeepANNDetector:
    def __init__(self):
        if not MODEL_PATH.exists():
            raise FileNotFoundError(f"Model not found: {MODEL_PATH}")
        if not SCALER_PATH.exists():
            raise FileNotFoundError(f"Scaler not found: {SCALER_PATH}")

        self.model = load_model(str(MODEL_PATH))
        self.scaler = joblib.load(str(SCALER_PATH))
        log("Deep ANN model & scaler loaded successfully.")

    def predict(self, motion, noise, light, phone_present):
        x = np.array([[motion, noise, light, phone_present]], dtype="float32")
        x_scaled = self.scaler.transform(x)
        prob = float(self.model.predict(x_scaled, verbose=0)[0][0])
        intrusion = 1 if prob >= 0.5 else 0
        return prob, intrusion
    def predict_with_explanation(self, motion, noise, light, phone_present):
        # Base input
        x = np.array([[motion, noise, light, phone_present]])
        x_scaled = self.scaler.transform(x)

        # Base prediction
        base_prob = float(self.model.predict(x_scaled)[0][0])

        # Feature importance using perturbation
        features = ["motion", "noise", "light", "phone_present"]
        importance = {}

        for i, f in enumerate(features):
            x_temp = x.copy()
            x_temp[0][i] += 0.1   # small change
            x_temp_scaled = self.scaler.transform(x_temp)

            new_prob = float(self.model.predict(x_temp_scaled)[0][0])
            importance[f] = abs(new_prob - base_prob)

        return base_prob, importance

