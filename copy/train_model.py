import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from xgboost import XGBRegressor
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error
from sklearn.preprocessing import LabelEncoder
import joblib
import os

def train_and_evaluate():
    # 1. Prepare the Dataset
    file_path = 'properties_enhanced.csv'
    if not os.path.exists(file_path):
        print(f"Error: {file_path} not found.")
        return

    df = pd.read_csv(file_path)
    print(f"Dataset loaded. Shape: {df.shape}")

    # Ensure no missing values in target or critical features
    df = df.dropna()
    print(f"Shape after dropping NaNs: {df.shape}")

    # 2. Encode Categorical Variables
    # City, property_type, and property_status are low-cardinality -> One-Hot
    # Locality is high-cardinality -> Label Encoding
    
    categorical_cols = ['city', 'property_type', 'property_status']
    df_encoded = pd.get_dummies(df, columns=categorical_cols, drop_first=True)
    
    le = LabelEncoder()
    df_encoded['locality'] = le.fit_transform(df_encoded['locality'])
    
    # Save encoders for later inference
    joblib.dump(le, 'locality_encoder.joblib')

    # Features and Target
    X = df_encoded.drop(columns=['price'])
    y = df_encoded['price']

    # 3. Train/Test Split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    print(f"Split completed. Training set: {X_train.shape}, Test set: {X_test.shape}")

    # 4. Train Multiple Models
    models = {
        "Linear Regression": LinearRegression(),
        "Random Forest": RandomForestRegressor(n_estimators=100, random_state=42),
        "XGBoost": XGBRegressor(n_estimators=100, learning_rate=0.1, random_state=42)
    }

    results = []
    trained_models = {}

    print("\nTraining models...")
    for name, model in models.items():
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)
        
        r2 = r2_score(y_test, y_pred)
        mae = mean_absolute_error(y_test, y_pred)
        rmse = np.sqrt(mean_squared_error(y_test, y_pred))
        
        results.append({
            "Model": name,
            "R2 Score": r2,
            "MAE": mae,
            "RMSE": rmse
        })
        trained_models[name] = model
        print(f"{name} trained.")

    # 5. Evaluate Model Performance
    results_df = pd.DataFrame(results)
    print("\nModel Performance Comparison:")
    print(results_df.to_string(index=False))

    # 6. Select the Best Model
    best_model_name = results_df.sort_values(by="R2 Score", ascending=False).iloc[0]["Model"]
    print(f"\nBest Model: {best_model_name}")
    
    best_model = trained_models[best_model_name]

    # 7. Feature Importance Analysis (for tree-based models)
    if best_model_name in ["Random Forest", "XGBoost"]:
        importances = best_model.feature_importances_
        feature_names = X.columns
        importance_df = pd.DataFrame({
            'Feature': feature_names,
            'Importance': importances
        }).sort_values(by='Importance', ascending=False)
        
        print("\nTop 10 Important Features:")
        print(importance_df.head(10).to_string(index=False))

    # 8. Save the Final Selected Model
    model_filename = "house_price_model.joblib"
    joblib.dump(best_model, model_filename)
    print(f"\nSaved best model to {model_filename}")
    
    # Save the feature column names to ensure consistency in prediction
    joblib.dump(X.columns.tolist(), 'model_features.joblib')

if __name__ == "__main__":
    train_and_evaluate()
