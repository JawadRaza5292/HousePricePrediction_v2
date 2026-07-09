# House Price Prediction System

A complete Flask-based web application that predicts house prices for Pakistani cities using a pre-trained machine learning model from the file model/house_price_model.pkl.

## Features
- Responsive modern UI with a professional blue gradient design
- Form inputs for city, size, bedrooms, bathrooms, age, amenities, and property type
- Predict endpoint at /predict
- Graceful validation for invalid or incomplete input
- Ready for GitHub portfolio use and deployment on Render or Railway

## Setup locally
1. Clone or open the project folder.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Start the app:
   ```bash
   python app.py
   ```
4. Open your browser at:
   ```text
   http://127.0.0.1:5000
   ```

## Deployment on Render
1. Push the project to GitHub.
2. Create a new Web Service on Render.
3. Connect the repository and use these settings:
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `gunicorn app:app`
4. Deploy and open the generated Render URL.

## Deployment on Railway
1. Push the project to GitHub.
2. Create a new Railway project and connect the repository.
3. Set the start command to:
   ```bash
   gunicorn app:app
   ```
4. Deploy the service.

## Project structure
- app.py: Flask backend and prediction logic
- templates/index.html: Landing page UI
- static/css/style.css: Responsive styling
- static/js/script.js: Frontend interaction and AJAX prediction
- model/house_price_model.pkl: Pre-trained house price model


<img width="1600" height="744" alt="WhatsApp Image 2026-07-09 at 11 34 00 AM" src="https://github.com/user-attachments/assets/86bbf505-6c1c-481c-b287-72ff0603ba14" />
