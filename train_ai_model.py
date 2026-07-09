# ==========================================
# House Price Prediction System Version 2.0
# AI Model Training
# ==========================================

import os
import pickle
import pandas as pd

from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score, mean_absolute_error

print("=" * 60)
print("House Price Prediction AI Model")
print("=" * 60)

# Load Dataset
df = pd.read_csv("dataset/house_data_pakistan.csv")

print("\nDataset Loaded Successfully!")

# Encode Categorical Columns
city_encoder = LabelEncoder()
property_encoder = LabelEncoder()

df["City"] = city_encoder.fit_transform(df["City"])
df["Property_Type"] = property_encoder.fit_transform(df["Property_Type"])

print("Encoding Completed Successfully!")

# Features and Target
X = df.drop(["House_ID", "House_Price"], axis=1)
y = df["House_Price"]

# Split Dataset
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42
)

print("\nTraining Records :", len(X_train))
print("Testing Records  :", len(X_test))

# Train Model
model = LinearRegression()

model.fit(X_train, y_train)

print("\nModel Trained Successfully!")

# Prediction
predictions = model.predict(X_test)

# Accuracy
r2 = r2_score(y_test, predictions)
mae = mean_absolute_error(y_test, predictions)

print("\nModel Performance")
print("-" * 30)
print("R² Score :", round(r2, 4))
print("MAE      :", round(mae, 2))

# Save Model
os.makedirs("model", exist_ok=True)

with open("model/house_price_model.pkl", "wb") as file:
    pickle.dump(model, file)

print("\n===================================")
print("Model Saved Successfully!")
print("Location: model/house_price_model.pkl")
print("===================================")