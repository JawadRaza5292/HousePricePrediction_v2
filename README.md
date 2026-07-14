<div align="center">

<img src="https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white"/>
<img src="https://img.shields.io/badge/Flask-2.x-000000?style=for-the-badge&logo=flask&logoColor=white"/>
<img src="https://img.shields.io/badge/Scikit--Learn-ML-F7931E?style=for-the-badge&logo=scikit-learn&logoColor=white"/>
<img src="https://img.shields.io/badge/Pandas-Data-150458?style=for-the-badge&logo=pandas&logoColor=white"/>
<img src="https://img.shields.io/badge/Deployment-Render%20%7C%20Railway-46E3B7?style=for-the-badge"/>

# 🏠 House Price Prediction System

**An AI-powered web application that predicts house prices for Pakistani cities using Machine Learning.**

> Built with Python · Flask · Scikit-Learn · Pandas

[🚀 Live Demo](#deployment) · [📂 Project Structure](#project-structure) · [⚙️ Setup Locally](#setup-locally) · [📊 Features](#features)

</div>

---

## 📌 Overview

The **House Price Prediction System** is a full-stack machine learning web application designed to estimate property prices across major Pakistani cities. Users input property details — such as city, area, bedrooms, bathrooms, amenities, and property type — and the system instantly returns a price prediction in PKR using a pre-trained ML model.

This project covers the complete ML pipeline: data preprocessing, model training, saving/loading via pickle, and deploying as a Flask web service with a modern responsive UI.

---

## ✨ Features

| Feature | Description |
|--------|-------------|
| 🤖 **AI Price Prediction** | Predicts house prices using a trained Scikit-Learn model (`house_price_model.pkl`) |
| 🌆 **Pakistani Cities Support** | Covers major cities with label-encoded city mapping |
| 🏡 **Rich Property Inputs** | City, area (sqft), bedrooms, bathrooms, floors, age, garage, furnishing, solar, backup |
| 📍 **Location Factors** | Road width, distance from city centre, nearby schools, hospitals, markets |
| 🎨 **Modern Responsive UI** | Professional blue gradient design, works on desktop and mobile |
| ✅ **Smart Validation** | Graceful error handling for invalid or missing inputs |
| 🔌 **REST API** | JSON-based `/predict` endpoint, usable from any frontend or tool |
| ☁️ **Cloud Deployment Ready** | Configured for Render and Railway with `gunicorn` |

---

## 🗂️ Project Structure

```
HousePricePrediction_v2/
│
├── app.py                     # Flask backend — routes, prediction logic, encoders
├── train_model.py             # Traditional ML model training script
├── train_ai_model.py          # AI/advanced model training script
├── requirements.txt           # Python dependencies
├── .gitignore
│
├── model/
│   └── house_price_model.pkl  # Pre-trained Scikit-Learn model
│
├── dataset/
│   └── house_data_pakistan.csv  # Training dataset (Pakistani housing data)
│
├── notebook/
│   └── *.ipynb                # Jupyter notebooks for EDA & experiments
│
├── templates/
│   └── index.html             # Main web UI (Jinja2 template)
│
├── static/
│   ├── css/style.css          # Responsive styling
│   └── js/script.js           # AJAX prediction calls & frontend logic
│
└── documents/
    └── *.pdf / *.docx         # Project documentation & report
```

---

## 🧠 ML Model Details

| Item | Detail |
|------|--------|
| **Algorithm** | Scikit-Learn Regression Model |
| **Training Data** | `house_data_pakistan.csv` |
| **Input Features** | 16 features (see below) |
| **Output** | Predicted house price in PKR |
| **Encoding** | `LabelEncoder` for `City` and `Property_Type` |
| **Model File** | `model/house_price_model.pkl` |

### Input Features Used for Prediction

```
City, Area_sqft, Bedrooms, Bathrooms, Floors, Garage, Age,
Furnished, Solar_System, Electricity_Backup, Road_Width,
Distance_City, Nearby_School, Nearby_Hospital, Nearby_Market,
Property_Type
```

---

## ⚙️ Setup Locally

### Prerequisites
- Python 3.10+
- pip

### Steps

**1. Clone the repository**
```bash
git clone https://github.com/JawadRaza5292/HousePricePrediction_v2.git
cd HousePricePrediction_v2
```

**2. Install dependencies**
```bash
pip install -r requirements.txt
```

**3. Run the Flask app**
```bash
python app.py
```

**4. Open in browser**
```
http://127.0.0.1:5000
```

---

## 🌐 API Usage

The `/predict` endpoint accepts both **form data** and **JSON**.

### Request (JSON)
```bash
POST /predict
Content-Type: application/json

{
  "city": "Karachi",
  "area_sqft": 1200,
  "bedrooms": 3,
  "bathrooms": 2,
  "floors": 2,
  "garage": "Yes",
  "age": 5,
  "furnished": "Yes",
  "solar_system": "No",
  "electricity_backup": "Yes",
  "road_width": 30,
  "distance_city": 5,
  "nearby_school": 1,
  "nearby_hospital": 1,
  "nearby_market": 1,
  "property_type": "House"
}
```

### Response
```json
{
  "predicted_price": 12500000.00,
  "formatted_price": "PKR 12,500,000"
}
```

---

## 🚀 Deployment

### Deploy on Render

1. Push this project to GitHub
2. Go to [render.com](https://render.com) → **New Web Service**
3. Connect your GitHub repository
4. Use these settings:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app`
5. Click **Deploy** and open your generated Render URL

### Deploy on Railway

1. Push this project to GitHub
2. Go to [railway.app](https://railway.app) → **New Project** → Connect repo
3. Set start command:
   ```
   gunicorn app:app
   ```
4. Deploy and open the service URL
(https://house-price-prediction-v2.vercel.app/)

## 📸 Screenshots

<img width="1600" height="744" alt="WhatsApp Image 2026-07-09 at 11 33 58 AM" src="https://github.com/user-attachments/assets/254df989-cdc2-417c-881d-7c819c4b83f8" />

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| **Backend** | Python, Flask |
| **ML / AI** | Scikit-Learn, Pandas, Pickle |
| **Frontend** | HTML5, CSS3, JavaScript (AJAX) |
| **Data** | CSV Dataset (Pakistani Housing) |
| **Deployment** | Render / Railway + Gunicorn |

---

## 📁 Languages Used

![Python](https://img.shields.io/badge/Python-39.8%25-3776AB?style=flat-square&logo=python)
![HTML](https://img.shields.io/badge/HTML-32.6%25-E34F26?style=flat-square&logo=html5)
![CSS](https://img.shields.io/badge/CSS-21.0%25-1572B6?style=flat-square&logo=css3)
![JavaScript](https://img.shields.io/badge/JavaScript-6.6%25-F7DF1E?style=flat-square&logo=javascript)

---

## 👨‍💻 Author

**Jawad Raza**
- GitHub: [@JawadRaza5292](https://github.com/JawadRaza5292)

---

## 📄 License

This project is open source and available under the [MIT License](LICENSE).

---

<div align="center">
⭐ If you find this project useful, please give it a star!
</div>
