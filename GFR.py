import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

st.set_page_config(page_title="SGLT2 GFR Projection", layout="wide")

st.title("SGLT2 vs Placebo: eGFR Decline Projection")

st.markdown("""
### What is this?
This is a simple interactive model showing how SGLT2 inhibitors slow eGFR decline compared to placebo.

### What should you do?
- Set a **baseline eGFR**
- Adjust slopes if needed
- Observe time to **eGFR 10 ml/min**

### Key takeaway
Focus on the **delay in reaching eGFR 10**
""")

st.warning("This is a simplified projection model. Real trajectories are non-linear.")

# Sidebar
st.sidebar.header("Inputs")

baseline = st.sidebar.slider("Baseline eGFR", 15, 90, 45)
years = st.sidebar.slider("Years", 5, 50, 30)

acute_dip = st.sidebar.slider("Acute dip (SGLT2)", -10.0, 0.0, -3.0)

sglt2_slope = st.sidebar.number_input("SGLT2 slope", value=-1.3)
placebo_slope = st.sidebar.number_input("Placebo slope", value=-2.75)

threshold = 10

# Generate data
time = np.arange(0, years + 1)

sglt2 = []
for t in time:
    if t == 0:
        val = baseline
    elif t == 1:
        val = baseline + acute_dip + sglt2_slope
    else:
        val = baseline + acute_dip + sglt2_slope * t
    val = max(val, 0)
    sglt2.append(val)

placebo = []
for t in time:
    val = baseline + placebo_slope * t
    val = max(val, 0)
    placebo.append(val)

df = pd.DataFrame({
    "Year": time,
    "SGLT2": sglt2,
    "Placebo": placebo
})

# Time to threshold
def time_to_threshold(arr):
    for i, val in enumerate(arr):
        if val <= threshold:
            return i
    return None


t_sglt2 = time_to_threshold(sglt2)
t_placebo = time_to_threshold(placebo)

# Plot
fig, ax = plt.subplots()

ax.plot(df["Year"], df["SGLT2"], label="SGLT2", linewidth=3)
ax.plot(df["Year"], df["Placebo"], label="Placebo", linewidth=3)

ax.axhline(y=threshold, linestyle='--')

# Axis limits
ax.set_xlim(0, 50)
ax.set_ylim(0, 90)

# Annotation for delay
if t_sglt2 is not None and t_placebo is not None:
    y_arrow = threshold + 5
    ax.annotate(
        '',
        xy=(t_sglt2, y_arrow),
        xytext=(t_placebo, y_arrow),
        arrowprops=dict(arrowstyle='<->', linewidth=2)
    )
    mid = (t_sglt2 + t_placebo) / 2
    ax.text(mid, y_arrow + 2, "Dialysis-free years", ha='center')

ax.set_xlabel("Years")
ax.set_ylabel("eGFR")
ax.set_title("eGFR Trajectory")

ax.legend()

st.pyplot(fig)

# Results
st.subheader("Clinical Interpretation")

if t_sglt2 is not None and t_placebo is not None:
    delay = t_sglt2 - t_placebo

    st.metric("Time to eGFR 10 (SGLT2)", f"{t_sglt2} years")
    st.metric("Time to eGFR 10 (Placebo)", f"{t_placebo} years")
    st.metric("Dialysis-relevant delay", f"{delay} years")

    st.success(f"SGLT2 delays reaching eGFR 10 by ~{delay} years")

else:
    st.info("Threshold not reached within selected time")

st.caption("Model assumes linear decline. Does not account for competing risks.")
