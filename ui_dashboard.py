import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path
from cryptography.fernet import Fernet
import json
import os
from dotenv import load_dotenv
import shap
from tensorflow.keras.models import load_model
import joblib

# -------------------------------------------------
# LOAD ENV VARIABLES
# -------------------------------------------------
load_dotenv()

st.set_page_config(page_title="Mini Security System Dashboard", layout="wide")

st.markdown(
    "<h1 style='font-size:40px;'>🔐 Mini Security System – Dashboard</h1>",
    unsafe_allow_html=True,
)

# -------------------------------------------------
# FILES & KEYS
# -------------------------------------------------
LOG_FILE = Path("logs/secure_logs.csv")
FERNET_KEY = os.getenv("FERNET_KEY")

if not FERNET_KEY:
    st.error("❌ Missing FERNET_KEY in .env. Cannot decrypt logs.")
    st.stop()

fernet = Fernet(FERNET_KEY.encode())

# -------------------------------------------------
# DECRYPT FUNCTION
# -------------------------------------------------
def decrypt_payload(token):
    try:
        raw = fernet.decrypt(token.encode())
        return json.loads(raw.decode())
    except Exception:
        return None

# -------------------------------------------------
# LOAD CSV
# -------------------------------------------------
if not LOG_FILE.exists() or LOG_FILE.stat().st_size == 0:
    st.warning("⏳ Waiting for sensor data…")
    st.stop()

df = pd.read_csv(LOG_FILE)

records = []
for _, row in df.iterrows():
    dec = decrypt_payload(row["encrypted_payload"])
    if dec:
        dec["timestamp"] = row["timestamp"]
        dec["intrusion"] = int(row["intrusion"])
        dec["probability"] = float(row["probability"])
        records.append(dec)

df_dec = pd.DataFrame(records)

if df_dec.empty:
    st.warning("⚠ No valid decrypted sensor data found.")
    st.stop()

df_dec["timestamp"] = pd.to_datetime(df_dec["timestamp"])

# -------------------------------------------------
# SUMMARY CARDS
# -------------------------------------------------
total = len(df_dec)
intrusions = int(df_dec["intrusion"].sum())
normal = total - intrusions

c1, c2, c3 = st.columns(3)
c1.metric("📊 Total Events", total)
c2.metric("🚨 Intrusions", intrusions)
c3.metric("✅ Normal Events", normal)

# -------------------------------------------------
# 🚨 ALWAYS-VISIBLE ALERT (🔥 REQUIRED MODIFICATION)
# -------------------------------------------------
if intrusions > 0:
    st.error(f"🚨 INTRUSION ALERT! {intrusions} event(s) detected!")
    st.toast("🚨 Intrusion Detected!", icon="🚨")
else:
    # At least one alert even when system is safe
    st.warning("⚠️ Security System Active – Monitoring in Progress")

# -------------------------------------------------
# REAL-TIME SENSOR GRAPH
# -------------------------------------------------
st.subheader("📈 Real-Time Sensor Chart")

df_plot = df_dec.tail(100)

fig = px.line(
    df_plot,
    x="timestamp",
    y=["motion", "noise", "light", "phone_present"],
    labels={"value": "Sensor Value", "variable": "Sensor"},
    title="Sensor Activity Over Time"
)

intrusion_rows = df_plot[df_plot["intrusion"] == 1]
if not intrusion_rows.empty:
    fig.add_scatter(
        x=intrusion_rows["timestamp"],
        y=intrusion_rows["noise"],
        mode="markers",
        marker=dict(color="red", size=12, symbol="x"),
        name="Intrusion"
    )

st.plotly_chart(fig, use_container_width=True)

# -------------------------------------------------
# AI PROBABILITY GRAPH
# -------------------------------------------------
st.subheader("🤖 AI Intrusion Probability Over Time")

fig_prob = px.line(
    df_dec,
    x="timestamp",
    y="probability",
    title="AI Intrusion Prediction (0–1)",
    labels={"probability": "AI Intrusion Risk"},
)

st.plotly_chart(fig_prob, use_container_width=True)

st.subheader("🧠 Explainable AI – Feature Importance")

latest = df_dec.tail(1)

if "explanation" in latest.columns:
    explanation = latest.iloc[0]["explanation"]

    if isinstance(explanation, dict):
        exp_df = pd.DataFrame(
            explanation.items(),
            columns=["Feature", "Importance"]
        ).sort_values("Importance", ascending=False)

        st.bar_chart(exp_df.set_index("Feature"))

        # Human readable explanation
        top_feature = exp_df.iloc[0]["Feature"]
        st.info(f"🔍 Intrusion decision mainly influenced by **{top_feature}**")
else:
    st.warning("Explainable AI data not available")


# -------------------------------------------------
# INTRUSION TABLE
# -------------------------------------------------
st.subheader("🚨 Intrusion Events")

if intrusions > 0:
    st.dataframe(
        df_dec[df_dec["intrusion"] == 1],
        use_container_width=True
    )
else:
    st.success("🎉 No intrusions detected yet!")

# -------------------------------------------------
# RAW DECRYPTED LOGS
# -------------------------------------------------
with st.expander("🗂 Raw Logs (Decrypted)"):
    st.dataframe(df_dec, use_container_width=True)
