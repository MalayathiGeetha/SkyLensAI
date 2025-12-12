<h1 align="center">🌌 SkyLens AI — Vision-Powered Real Estate Intelligence 🏙️</h1> <p align="center"> 🛰️ Satellite AI | 🧠 ML Price Prediction | 🏘️ Real Estate Analytics | 🔥 Explainable Heatmaps <br> 🚀 Bangalore Property Valuation using Deep Learning + Computer Vision + ML </p>
🔍 About SkyLens AI

SkyLens AI is an advanced vision-driven property valuation system that predicts real estate prices using:

🛰️ Satellite Imagery

🚗 Street-Level View Analysis

🌳 Infrastructure & Environmental Scoring

🤖 Machine Learning Regression Models

🔥 Explainable AI Heatmaps

It delivers instant, reliable, and explainable property valuations specifically optimized for Bangalore real estate.

💡 What SkyLens AI Does

🧠 Predicts accurate property prices in Lakhs

🛰️ Analyzes images using MobileNetV2 + DeepLabV3

📊 Learns pricing patterns using XGBoost + RandomForest

🌿 Computes infra scores: greenery, roads, density, pollution, water

🔥 Generates heatmaps showing which image regions influence prediction

📈 Shows future projections: 1-year & 5-year price growth

🛠️ Tech Stack
🚀 Frontend

React + TypeScript

Vite

TailwindCSS

ShadCN UI

Zustand

Framer Motion

🧠 Backend

FastAPI

Python

MobileNetV2

DeepLabV3

XGBoost

RandomForest

GradCAM heatmap generator

🌍 External Services

OpenStreetMap Tiles

ArcGIS World Imagery

📐 System Architecture Overview

SkyLens AI works through a powerful, multi-stage pipeline:

1️⃣ User Input + Location Data (BHK, area, property type, locality)
2️⃣ Satellite + Street Images Fetched Automatically
3️⃣ Deep Learning Models Extract Features
4️⃣ XGBoost + RandomForest Predict Final Price
5️⃣ Heatmaps Explain How Vision Influences Valuation

🚀 How to Run the Project
1️⃣ Clone the Repository
git clone https://github.com/YOUR_USERNAME/SkyLensAI.git
cd SkyLensAI

2️⃣ Start Backend (FastAPI)
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000


Backend will run at:

http://127.0.0.1:8000

3️⃣ Start Frontend (React)
cd frontend
npm install
npm run dev


Frontend runs at:

http://localhost:8080

📡 Sample API Call (cURL)
curl -X POST http://127.0.0.1:8000/estimate \
-H "Content-Type: application/json" \
-d '{"locality":"Indiranagar","area_sqft":1500,"bhk":3,"bath":2,"age_years":4,"property_type":"Apartment"}'

🌟 Features in Detail

🧭 Location Intelligence

🧱 Building Density & Layout Insights

🌫️ Pollution & Noise Score Calculation

🌱 Green Cover Estimation

🧠 Explainable ML Predictions

📊 Interactive Frontend Dashboard

🔮 Future Price Forecasting

📷 Three Image Modes: Satellite, Street, Heatmap





<h2 align="center">✨ Thank You for Exploring SkyLens AI ✨</h2> <p align="center">Transforming Real Estate with AI, Vision & Intelligence.</p>
