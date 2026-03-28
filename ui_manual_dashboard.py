import streamlit as st
import numpy as np
from detector_dl import IntrusionDetector
import streamlit.components.v1 as components

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Manual Intrusion Detection with XAI",
    layout="centered"
)

# ---------------- LOAD AI MODEL ----------------
@st.cache_resource
def load_model():
    return IntrusionDetector(
        model_path="models/intrusion_ann.h5",
        scaler_path="models/scaler.pkl"
    )

detector = load_model()

# ---------------- AI EXPLANATION (XAI) ----------------
def ai_explanation(motion, sound, light, phone):
    reasons = []

    if motion == 1:
        reasons.append("motion was detected in the monitored area")

    if sound > 70:
        reasons.append("sound level was unusually high")

    if light < 200:
        reasons.append("light intensity was abnormally low")

    if phone == 0:
        reasons.append("authorized phone was not present")

    if reasons:
        return "Intrusion detected because " + ", ".join(reasons) + "."
    else:
        return "All sensor readings are within normal range, indicating safe activity."

# ---------------- UI ----------------
st.title("🔐 Manual Intrusion Detection Dashboard (XAI Enabled)")
st.write(
    "This dashboard allows manual entry of sensor data and provides "
    "AI-based intrusion detection with human-readable explanations."
)

st.divider()

# ---------------- MANUAL SENSOR INPUTS ----------------
motion = st.selectbox("Motion Detected (0 = No, 1 = Yes)", [0, 1])
sound = st.slider("Sound Level", 0, 100, 40)
light = st.slider("Light Intensity", 0, 1000, 400)
phone = st.selectbox("Authorized Phone Present (0 = No, 1 = Yes)", [0, 1])

st.divider()

# ---------------- PREDICTION & ALERT ----------------
if st.button("🚨 Check Intrusion"):
    input_data = np.array([[motion, sound, light, phone]])
    result = detector.predict(input_data)

    explanation = ai_explanation(motion, sound, light, phone)

    if result == 1:
        st.error("🚨 INTRUSION DETECTED!")
        st.info("🧠 AI Explanation")
        st.write(explanation)

        # Browser popup alert
        components.html(
            """
            <script>
                alert("🚨 INTRUSION DETECTED! Please check the AI explanation on the dashboard.");
            </script>
            """,
            height=0,
        )
    else:
        st.success("✅ Normal Activity Detected")
        st.info("🧠 AI Explanation")
        st.write(explanation)



#Normal
'''
Motion = 0
Sound = 20
Light = 600
Phone = 1
'''
#Intrusion
'''
Motion = 1
Sound = 90
Light = 100
Phone = 0
'''