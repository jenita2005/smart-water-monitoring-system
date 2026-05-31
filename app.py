import streamlit as st
import pandas as pd
import numpy as np
import os
import folium
from streamlit_folium import st_folium
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

# ---------------------------
# App Title
# ---------------------------
st.set_page_config(page_title="Smart Water Monitoring System", layout="wide")
st.title("💧 Smart Water Monitoring System")

# ---------------------------
# Dummy Dataset for ML Model
# ---------------------------
np.random.seed(42)

data = pd.DataFrame({
    "pH": np.random.uniform(6, 9, 200),
    "Turbidity": np.random.uniform(1, 10, 200),
    "TDS": np.random.uniform(200, 1200, 200),
    "Temp": np.random.uniform(10, 40, 200),
    "Label": np.random.choice([0, 1], 200)
})

X = data[["pH", "Turbidity", "TDS", "Temp"]]
y = data["Label"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

model = RandomForestClassifier(random_state=42)
model.fit(X_train, y_train)

accuracy = accuracy_score(y_test, model.predict(X_test))

st.success(f"Model Accuracy: {accuracy * 100:.2f}%")

# ---------------------------
# CSV File
# ---------------------------
LOG_FILE = "water_log.csv"

if not os.path.exists(LOG_FILE):
    pd.DataFrame(
        columns=[
            "pH",
            "Turbidity",
            "TDS",
            "Temperature",
            "Status"
        ]
    ).to_csv(LOG_FILE, index=False)

# ---------------------------
# User Input
# ---------------------------
st.header("Enter Water Parameters")

ph = st.slider("pH Value", 0.0, 14.0, 7.0)
turbidity = st.slider("Turbidity (NTU)", 0.0, 20.0, 5.0)
tds = st.slider("TDS (mg/L)", 0.0, 2000.0, 500.0)
temp = st.slider("Temperature (°C)", 0.0, 50.0, 25.0)

# ---------------------------
# Prediction
# ---------------------------
if st.button("Analyze Water Quality"):

    input_data = pd.DataFrame({
        "pH": [ph],
        "Turbidity": [turbidity],
        "TDS": [tds],
        "Temp": [temp]
    })

    prediction = model.predict(input_data)[0]

    if prediction == 0:
        status = "Safe"
        st.success("✅ Water Quality is SAFE")
    else:
        status = "Unsafe"
        st.error("⚠️ Water Quality is UNSAFE")

    # Save Data
    new_row = pd.DataFrame({
        "pH": [ph],
        "Turbidity": [turbidity],
        "TDS": [tds],
        "Temperature": [temp],
        "Status": [status]
    })

    new_row.to_csv(
        LOG_FILE,
        mode="a",
        header=False,
        index=False
    )

    st.info("Data Saved Successfully")

# ---------------------------
# History
# ---------------------------
st.header("Water Quality History")

history = pd.read_csv(LOG_FILE)

if len(history) > 0:
    st.dataframe(history)
else:
    st.warning("No Records Available")

# ---------------------------
# Map Section
# ---------------------------
st.header("Water Monitoring Map")

m = folium.Map(
    location=[11.0, 79.4],
    zoom_start=6
)

folium.Marker(
    [11.0, 79.4],
    popup="Water Monitoring Location"
).add_to(m)

st_folium(m, width=700, height=450)

# ---------------------------
# Statistics
# ---------------------------
st.header("Statistics")

if len(history) > 0:
    st.bar_chart(history[["pH", "Turbidity", "TDS"]])

st.success("Project Running Successfully")