"""
Renewable Energy Availability Prediction
A data-driven dashboard for PV + piezoelectric source measurements.

Run:
    pip install -r requirements.txt
    streamlit run app.py

This app works with uploaded CSV data or clearly labelled illustrative sample data.
It does not connect to ESP32 hardware by itself.
"""
import io
import numpy as np
import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt

st.set_page_config(page_title="Renewable Energy Availability", page_icon="⚡", layout="wide")
st.title("⚡ Renewable Energy Availability Prediction")
st.caption("Hybrid Solar PV + Piezoelectric Energy Generation and Storage")

REQUIRED = ["timestamp", "pv_voltage_v", "pv_current_a", "piezo_voltage_v",
            "piezo_current_a", "battery_voltage_v", "battery_soc_pct", "load_power_w"]

def sample_data():
    ts = pd.date_range("2026-11-01 08:00", periods=12, freq="1h")
    pv_v = np.array([16.2, 17.1, 18.0, 18.4, 18.2, 17.8, 17.0, 15.8, 13.2, 9.5, 4.0, 0.5])
    pv_i = np.array([0.55, 0.85, 1.10, 1.35, 1.50, 1.45, 1.25, 0.95, 0.55, 0.20, 0.03, 0.0])
    pz_v = np.array([2.1, 2.6, 3.0, 3.4, 2.8, 3.2, 2.5, 3.1, 2.4, 2.8, 2.2, 2.0])
    pz_i = np.array([0.02, 0.03, 0.03, 0.04, 0.03, 0.04, 0.02, 0.03, 0.02, 0.03, 0.02, 0.02])
    batt_v = np.linspace(12.0, 12.6, 12)
    soc = np.linspace(58, 76, 12)
    load = np.full(12, 3.0)
    return pd.DataFrame({
        "timestamp": ts, "pv_voltage_v": pv_v, "pv_current_a": pv_i,
        "piezo_voltage_v": pz_v, "piezo_current_a": pz_i,
        "battery_voltage_v": batt_v, "battery_soc_pct": soc, "load_power_w": load,
        "footstep_count": [80, 95, 120, 150, 130, 160, 110, 145, 100, 90, 75, 60]
    })

def prepare(df):
    df = df.copy()
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise ValueError("Missing required columns: " + ", ".join(missing))
    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
    for col in REQUIRED[1:]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.dropna(subset=REQUIRED).sort_values("timestamp").reset_index(drop=True)
    if len(df) < 2:
        raise ValueError("At least two valid time records are required.")
    df["pv_power_w"] = df["pv_voltage_v"] * df["pv_current_a"]
    df["piezo_power_w"] = df["piezo_voltage_v"] * df["piezo_current_a"]
    df["gross_source_power_w"] = df["pv_power_w"] + df["piezo_power_w"]
    # Energy estimate uses actual timestamp spacing; output is Wh.
    hours = df["timestamp"].diff().dt.total_seconds().fillna(0) / 3600.0
    df["source_energy_wh"] = (df["gross_source_power_w"] * hours).cumsum()
    return df

st.sidebar.header("Data source")
mode = st.sidebar.radio("Choose input", ["Use illustrative sample data", "Upload CSV"])
if mode == "Upload CSV":
    uploaded = st.sidebar.file_uploader("Upload measurements CSV", type=["csv"])
    if uploaded is None:
        st.info("Upload a CSV to begin. Required columns are listed below.")
        st.code(", ".join(REQUIRED))
        st.stop()
    raw = pd.read_csv(uploaded)
    data_label = "Uploaded dataset"
else:
    raw = sample_data()
    data_label = "Illustrative sample data — not measured hardware results"

try:
    df = prepare(raw)
except Exception as exc:
    st.error(str(exc))
    st.stop()

st.warning(data_label)
latest = df.iloc[-1]
c1, c2, c3, c4 = st.columns(4)
c1.metric("Latest PV power", f"{latest.pv_power_w:.2f} W")
c2.metric("Latest piezo power", f"{latest.piezo_power_w:.3f} W")
c3.metric("Battery SOC", f"{latest.battery_soc_pct:.1f}%")
c4.metric("Estimated cumulative source energy", f"{latest.source_energy_wh:.2f} Wh")

st.subheader("Power generation")
fig, ax = plt.subplots()
ax.plot(df["timestamp"], df["pv_power_w"], marker="o", label="Solar PV")
ax.plot(df["timestamp"], df["piezo_power_w"], marker="o", label="Piezoelectric")
ax.plot(df["timestamp"], df["gross_source_power_w"], linestyle="--", label="Combined (before losses)")
ax.set_ylabel("Power (W)")
ax.set_xlabel("Time")
ax.legend()
ax.grid(True, alpha=0.3)
fig.autofmt_xdate()
st.pyplot(fig, use_container_width=True)
plt.close(fig)

left, right = st.columns(2)
with left:
    st.subheader("Battery state of charge")
    fig2, ax2 = plt.subplots()
    ax2.plot(df["timestamp"], df["battery_soc_pct"], marker="o")
    ax2.set_ylabel("SOC (%)")
    ax2.set_xlabel("Time")
    ax2.grid(True, alpha=0.3)
    fig2.autofmt_xdate()
    st.pyplot(fig2, use_container_width=True)
    plt.close(fig2)
with right:
    st.subheader("Source energy estimate")
    st.metric("Cumulative gross source energy", f"{latest.source_energy_wh:.3f} Wh")
    st.caption("Calculated from sampled source power and timestamp intervals. Converter, rectifier and storage losses are not deducted.")

st.subheader("Near-term availability estimate")
window = st.selectbox("Prediction window", ["Next record interval", "Next 1 hour", "Next 15 minutes"])
n = len(df)
recent = df.tail(min(3, n))
baseline_power = float(recent["gross_source_power_w"].mean())
if window == "Next 15 minutes":
    horizon_h = 0.25
elif window == "Next 1 hour":
    horizon_h = 1.0
else:
    diffs = df["timestamp"].diff().dt.total_seconds().dropna()
    horizon_h = float(diffs.median() / 3600) if len(diffs) else 1.0
predicted_wh = max(0.0, baseline_power * horizon_h)
st.metric("Baseline estimated source energy", f"{predicted_wh:.4f} Wh")
st.caption("Baseline method: mean combined source power over the latest up to three records × selected horizon. This is a simple estimate, not a validated forecasting model.")

st.subheader("Measurement table")
st.dataframe(df, use_container_width=True)
csv_bytes = df.to_csv(index=False).encode("utf-8")
st.download_button("Download processed data CSV", data=csv_bytes,
                   file_name="renewable_energy_processed.csv", mime="text/csv")

with st.expander("CSV format and interpretation"):
    st.write("Required fields:")
    st.code(", ".join(REQUIRED))
    st.write("Optional field: footstep_count. Use consistent units and timestamps. The app calculates P = V × I for each source.")
    st.write("Do not interpret illustrative sample data as experimental results. For real deployment, calibrate sensors and validate the prediction against held-out measurements.")
