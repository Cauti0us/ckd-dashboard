import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import joblib
import sys
from pathlib import Path

st.set_page_config(page_title="CKD AI Dashboard", page_icon="🏥", layout="wide")

BASE_DIR = Path(__file__).resolve().parent

@st.cache_resource
def load_assets():
    model = joblib.load(BASE_DIR / 'ckd_xgboost_model.pkl')
    imputer = joblib.load(BASE_DIR / 'ckd_imputer.pkl')
    scaler = joblib.load(BASE_DIR / 'ckd_scaler.pkl')
    config = joblib.load(BASE_DIR / 'ckd_ui_config.pkl')
    return model, imputer, scaler, config

try:
    model, imputer, scaler, config = load_assets()
except Exception as e:
    st.error("Asset load failed. Ensure the 4 .pkl files are in the same folder as app.py.")
    st.error(f"Error: {e}")
    st.stop()
    sys.exit(1)

if not isinstance(config, dict):
    st.error("Invalid UI config format. Rebuild ckd_ui_config.pkl.")
    st.stop()
    sys.exit(1)

try:
    top_features = config['top_features']
    mins = config['mins']
    maxs = config['maxs']
    medians = config['medians']
    all_columns = config['columns']
except KeyError as e:
    st.error(f"UI config missing key: {e}")
    st.stop()
    sys.exit(1)

st.title("CKD AI Prediction Dashboard")
st.markdown("Real-time CKD risk assessment using clinical data.")
st.divider()

st.sidebar.header("Input Patient Lab Values")
st.sidebar.markdown("*Top 5 features selected automatically*")

input_data = {f: medians[f] for f in all_columns}
for f in top_features:
    input_data[f] = st.sidebar.slider(
        f,
        min_value=float(mins[f]),
        max_value=float(maxs[f]),
        value=float(medians[f]),
        step=float((maxs[f] - mins[f]) / 100) if maxs[f] > mins[f] else 0.1
    )

input_df = pd.DataFrame([input_data])[all_columns]
input_scaled = scaler.transform(input_df)
prediction = model.predict(input_scaled)[0]
prob = model.predict_proba(input_scaled)[0][1]

col1, col2 = st.columns([1, 1.2])

with col1:
    st.subheader("Risk Assessment")
    if prediction == 1:
        st.error("High risk detected")
        st.metric(label="Risk Probability", value=f"{prob*100:.1f}%")
        st.markdown("Recommend clinical follow-up.")
    else:
        st.success("Low risk detected")
        st.metric(label="Health Probability", value=f"{(1-prob)*100:.1f}%")

    st.markdown("---")
    st.markdown("**Model details**")
    st.info("XGBoost model trained on clinical data with bootstrap validation.")

with col2:
    st.subheader("Patient Feature Radar")
    radar_values = [(input_data[f] - mins[f]) / (maxs[f] - mins[f] + 1e-9) for f in top_features]
    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=[0.2] * len(top_features), theta=top_features, fill='toself', name='Baseline', line_color='#2ca02c', opacity=0.5
    ))
    fig.add_trace(go.Scatterpolar(
        r=radar_values, theta=top_features, fill='toself', name='Patient Values', line_color='#d62728'
    ))
    fig.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 1])),
        showlegend=True,
        margin=dict(l=40, r=40, t=40, b=40)
    )
    st.plotly_chart(fig, use_container_width=True)