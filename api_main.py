from fastapi import FastAPI, HTTPException
import joblib
import pandas as pd
import os
import sys

# Add root directory to python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from api.schemas import PredictionRequest, PredictionResponse

app = FastAPI(title="Flight Delay Prediction API", version="1.0.0")

# Load the best model (Default to Random Forest or XGBoost if available)
MODEL_DIR = "models/saved"
MODEL_PATH = os.path.join(MODEL_DIR, "xgboost_model.joblib")
if not os.path.exists(MODEL_PATH):
    MODEL_PATH = os.path.join(MODEL_DIR, "rf_model.joblib")
if not os.path.exists(MODEL_PATH):
     # Fallback
     MODEL_PATH = os.path.join(MODEL_DIR, "lr_model.joblib")

model = None

@app.on_event("startup")
def load_model():
    global model
    try:
        if os.path.exists(MODEL_PATH):
             model = joblib.load(MODEL_PATH)
             print(f"Loaded model from {MODEL_PATH}")
        else:
             print("No model found. Inference will fail.")
    except Exception as e:
        print(f"Failed to load model: {e}")

@app.get("/health")
def health_check():
    return {"status": "healthy", "model_loaded": model is not None}

@app.post("/predict", response_model=PredictionResponse)
def predict_flight_delay(request: PredictionRequest):
    if model is None:
        raise HTTPException(status_code=503, detail="Model is not loaded")
        
    # Feature Engineering (mimic what we did in build_features.py)
    # distance bucket logic
    if request.distance < 500:
        bucket = "Short"
    elif request.distance < 1500:
        bucket = "Medium"
    else:
        bucket = "Long"
        
    # The model expects one-hot encoded features. We need the exact column order.
    # We will look up the model's expected features from the training pipeline.
    expected_features = getattr(model, "feature_names_in_", None)
    if expected_features is None:
         raise HTTPException(status_code=500, detail="Cannot determine model features")
         
    # Initialize zero dataframe
    input_data = {col: [0] for col in expected_features}
    df = pd.DataFrame(input_data)
    
    # Assign known float/int features
    if 'distance' in df.columns: df['distance'] = [request.distance]
    if 'day_of_week' in df.columns: df['day_of_week'] = [request.day_of_week]
    if 'month' in df.columns: df['month'] = [request.month]
    
    # Assign one-hot features
    airline_col = f"airline_{request.airline}"
    bucket_col = f"distance_bucket_{bucket}"
    
    if airline_col in df.columns: df[airline_col] = [1]
    if bucket_col in df.columns: df[bucket_col] = [1]
    
    # Predict
    prob = model.predict_proba(df)[0][1]
    pred_label = "Delayed" if prob > 0.5 else "On Time"
    
    return PredictionResponse(
        delay_probability=round(prob, 4),
        prediction=pred_label
    )
