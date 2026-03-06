# AI-Powered House Price Predictor 🏠

A professional Real Estate Valuation Engine using **XGBoost Regression** and **Layout-Aware Feature Engineering**.

## ✨ Features
-   **Intelligent Prediction**: Uses 11 distinct features including Room Density (sqft/BHK), Bath Density, and Locality bench-marking.
-   **Property Sensitivity**: Recognizes the premium value of Villas and Independent Houses over Apartments even at the same size.
-   **Dynamic Localities**: Trained on 5,000+ listings across 24 Indian cities.
-   **Modern UI**: Glassmorphism design with real-time neighborhood insights and interactive market charts.
-   **Robust Constraints**: Enforces realistic property rules (e.g., area vs. BHK validation) to prevent unrealistic valuations.

## 🛠️ Tech Stack
-   **Frontend**: React + Vite + Lucide Icons + Recharts
-   **Backend**: Node.js + Express
-   **ML Core**: Python + XGBoost + Scikit-Learn + Joblib

## 🚀 Getting Started

### 1. Model Preparation
```bash
# Clean data and engineer layout features
python clean_data.py

# Train models and select the best one (XGBoost)
python train_model.py
```

### 2. Backend Setup
```bash
cd backend
npm install
npm run start
```

### 3. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

## 📊 Feature Importance
The model prioritizes **Locality Average Price**, **Area**, and **Room Density** to ensure that spacious layouts are valued correctly in the market context.

---
&copy; 2026 AI Real Estate Analytics Platform.
