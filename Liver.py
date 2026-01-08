import streamlit as st
import joblib
import sqlite3
from datetime import datetime
import pandas as pd

# =========================
# Load trained ML model
# =========================
model = joblib.load("disease.pkl")

# =========================
# Map numeric prediction to disease name
# =========================
disease_map = {
    0: "Cirrhosis",
    1: "Fibrosis",
    2: "Hepatitis",
    3: "No Disease",
    4: "Suspected Disease"
}

# =========================
# Database connection
# =========================
conn = sqlite3.connect("disease_predictions.db", check_same_thread=False)
cursor = conn.cursor()

# Create table if not exists
cursor.execute("""
CREATE TABLE IF NOT EXISTS predictions (
    name TEXT,
    age REAL,
    sex REAL,
    albumin REAL,
    alkaline_phosphatase REAL,
    alanine_aminotransferase REAL,
    aspartate_aminotransferase REAL,
    bilirubin REAL,
    cholinesterase REAL,
    cholesterol REAL,
    creatinina REAL,
    gamma_glutamly_transferase REAL,
    prediction TEXT,
    predicted_at TEXT
)
""")
conn.commit()

# =========================
# Prediction function
# =========================
def predict(age, sex, albumin, alkaline_phosphatase,
            alanine_aminotransferase, aspartate_aminotransferase,
            bilirubin, cholinesterase, cholesterol,
            creatinina, gamma_glutamly_transferase):

    result = model.predict([[age, sex, albumin, alkaline_phosphatase,
                             alanine_aminotransferase, aspartate_aminotransferase,
                             bilirubin, cholinesterase, cholesterol,
                             creatinina, gamma_glutamly_transferase]])
    return int(result[0])


st.title("🩺 Liver Disease Prediction System")

Name = st.text_input("Patient Name")
Age = st.text_input("Age")
Sex = st.number_input("Sex (0 = Female, 1 = Male)", min_value=0, max_value=1)
Albumin = st.text_input("Albumin")
Alkaline_Phosphatase = st.text_input("Alkaline Phosphatase")
Alanine_Aminotransferase = st.text_input("Alanine Aminotransferase")
Aspartate_Aminotransferase = st.text_input("Aspartate Aminotransferase")
Bilirubin = st.text_input("Bilirubin")
Cholinesterase = st.text_input("Cholinesterase")
Cholesterol = st.text_input("Cholesterol")
Creatinina = st.text_input("Creatinina")
Gamma_Glutamly_Transferase = st.text_input("Gamma Glutamly Transferase")

# =========================
# Prediction + Save
# =========================
if st.button("Predict & Save"):

    # Validate inputs
    numeric_fields = [Age, Albumin, Alkaline_Phosphatase, Alanine_Aminotransferase,
                      Aspartate_Aminotransferase, Bilirubin, Cholinesterase,
                      Cholesterol, Creatinina, Gamma_Glutamly_Transferase]

    if Name.strip() == "":
        st.warning("⚠️ Please enter patient name")
    elif None in numeric_fields:
        st.warning("⚠️ Please fill all numeric fields correctly")
    else:
        # Make prediction
        prediction_num = predict(Age, Sex, Albumin, Alkaline_Phosphatase,
                                 Alanine_Aminotransferase, Aspartate_Aminotransferase,
                                 Bilirubin, Cholinesterase, Cholesterol,
                                 Creatinina, Gamma_Glutamly_Transferase)

        prediction_name = disease_map.get(prediction_num, "Unknown")
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # Save to database
        cursor.execute("""
        INSERT INTO predictions VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            Name, Age, Sex, Albumin, Alkaline_Phosphatase,
            Alanine_Aminotransferase, Aspartate_Aminotransferase,
            Bilirubin, Cholinesterase, Cholesterol,
            Creatinina, Gamma_Glutamly_Transferase,
            prediction_name, timestamp
        ))
        conn.commit()

        # Display result
        if prediction_num == 3:  # No Disease
            st.success(f"✅ {Name} has {prediction_name}")
        elif prediction_num in [0,1,2]:
            st.error(f"🚨 {Name} has {prediction_name}")
        else:
            st.warning(f"⚠️ {Name} has {prediction_name}")

# =========================
# Show saved predictions
# =========================
if st.checkbox("Show saved predictions"):
    df = pd.read_sql("SELECT * FROM predictions", conn)
    st.dataframe(df)