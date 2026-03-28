# models/test_saved_model.py
import numpy as np
from app.detector_dl import DeepANNDetector
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.detector_dl import DeepANNDetector

d = DeepANNDetector()

# try few cases
cases = [
    {"motion":1,"noise":2000,"light":1500,"phone_present":0},
    {"motion":1,"noise":1200,"light":1500,"phone_present":1},
    {"motion":0,"noise":800,"light":1000,"phone_present":1},
]

for c in cases:
    p = d.predict(c["motion"], c["noise"], c["light"], c["phone_present"])
    print(c, "-> intrusion:", p)
