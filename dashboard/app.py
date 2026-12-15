"""Streamlit dashboard. Reads the CSV written by raspberry_pi/main.py.
Run from the repository root:  streamlit run dashboard/app.py"""
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import streamlit as st

st.set_page_config(page_title="ECU Diagnostic Dashboard", layout="wide")
st.title("Automotive ECU Diagnostic Dashboard")
path = st.sidebar.text_input("Log file", "ecu_log.csv")
timeout_s = st.sidebar.number_input("CAN timeout (s)", 0.5, 10.0, 1.0)
window = st.sidebar.slider("History (rows)", 50, 2000, 300)


def load(p):
    if not Path(p).exists():
        return None
    try:
        df = pd.read_csv(p)
    except (pd.errors.EmptyDataError, pd.errors.ParserError):
        return None
    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True, errors="coerce")
    return df


def active_faults(df):
    active = {}
    for ev in df["event"].dropna():
        parts = str(ev).split(" ", 2)
        if parts[0] == "RAISED":
            active[parts[1]] = parts[2]
        elif parts[0] == "CLEARED":
            active.pop(parts[1], None)
    return active


@st.fragment(run_every=1)
def live():
    df = load(path)
    if df is None or df.empty:
        st.info("No data yet. Start raspberry_pi/main.py and the ECU or simulator.")
        return
    data = df[df["rpm"].notna()]
    if data.empty:
        st.info("Log has no engine frames yet.")
        return
    last = data.iloc[-1]
    age = (datetime.now(timezone.utc) - last["timestamp"]).total_seconds()
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("RPM", int(last["rpm"]))
    temp = last["temperature_c"]
    c2.metric("Temperature (C)", "n/a" if pd.isna(temp) else f"{temp:.1f}")
    c3.metric("Throttle (%)", int(last["throttle_pct"]))
    c4.metric("CAN status", "OK" if age <= timeout_s else "TIMEOUT")
    faults = active_faults(df)
    if faults:
        for code, text in faults.items():
            st.error(f"{code}: {text}")
    else:
        st.success("No active faults")
    hist = data.tail(window).set_index("timestamp")
    st.line_chart(hist[["rpm"]])
    st.line_chart(hist[["temperature_c", "throttle_pct"]])
    st.download_button("Download CSV", df.to_csv(index=False),
                       "ecu_log.csv", "text/csv")


live()
