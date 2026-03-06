import sys
import json
import joblib
import pandas as pd
import numpy as np
import os

# Load model assets from the current directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def load_assets():
    model = joblib.load(os.path.join(BASE_DIR, 'house_price_model.joblib'))
    locality_le = joblib.load(os.path.join(BASE_DIR, 'locality_encoder.joblib'))
    feature_cols = joblib.load(os.path.join(BASE_DIR, 'model_features.joblib'))
    return model, locality_le, feature_cols

def predict():
    try:
        # Load assets
        model, locality_le, feature_cols = load_assets()
        
        # Read input data from stdin
        input_data = json.loads(sys.stdin.read())
        
        # Create a dataframe for the single input
        # Expected keys: city, locality, property_type, area_sqft, bhk, bath, property_status, price_per_sqft, locality_avg_price, price_vs_locality_avg, locality_listing_count
        df_input = pd.DataFrame([input_data])
        
        # 1. Label Encode Locality
        # Check if locality exists in encoder, if not, handle gracefully (could use a default or nearest)
        try:
            df_input['locality'] = locality_le.transform(df_input['locality'])
        except ValueError:
            # If unknown locality, use a default value (e.g., -1 or median) - though app should prevent this via metadata
            df_input['locality'] = -1

        # 2. One-Hot Encoding for city, property_type, property_status
        # The model was trained with drop_first=True, so we must recreate the exact columns
        categorical_cols = ['city', 'property_type', 'property_status']
        df_input_dummies = pd.get_dummies(df_input, columns=categorical_cols)
        
        # 3. Align features with training set
        # Add missing columns with 0
        for col in feature_cols:
            if col not in df_input_dummies.columns:
                df_input_dummies[col] = 0
                
        # Select and order columns as per training
        X_final = df_input_dummies[feature_cols]
        
        # 4. Predict
        prediction = model.predict(X_final)[0]
        
        # Output result as JSON
        print(json.dumps({"predicted_price": float(prediction)}))
        
    except Exception as e:
        print(json.dumps({"error": str(e)}))

if __name__ == "__main__":
    predict()
