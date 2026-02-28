import pandas as pd
import numpy as np
import os
import sys
import joblib
import mlflow
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, roc_auc_score
from xgboost import XGBClassifier

# Add root directory to python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.db import engine

# Setup MLflow
mlflow.set_tracking_uri("sqlite:///mlflow.db")
mlflow.set_experiment("flight_delay_prediction")

def train_and_log():
    """Trains models and tracks them using MLflow."""
    print("Reading features from database...")
    df = pd.read_sql("model_features", con=engine)
    
    X = df.drop(columns=['is_delayed'])
    y = df['is_delayed']
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    models = {
        "RandomForest": RandomForestClassifier(n_estimators=100, max_depth=10, random_state=42, n_jobs=-1),
        "XGBoost": XGBClassifier(n_estimators=100, max_depth=6, learning_rate=0.1, random_state=42, use_label_encoder=False, eval_metric="logloss")
    }
    
    best_model_name = None
    best_auc = 0
    os.makedirs("models/saved", exist_ok=True)
    
    for name, model in models.items():
        with mlflow.start_run(run_name=name):
            print(f"Training {name}...")
            model.fit(X_train, y_train)
            
            y_pred = model.predict(X_test)
            y_prob = model.predict_proba(X_test)[:, 1]
            
            accuracy = accuracy_score(y_test, y_pred)
            auc = roc_auc_score(y_test, y_prob)
            
            print(f"{name} AUC: {auc:.4f}, Accuracy: {accuracy:.4f}")
            
            # Log params
            if name == "RandomForest":
                mlflow.log_params({"n_estimators": 100, "max_depth": 10})
            else:
                mlflow.log_params({"n_estimators": 100, "max_depth": 6, "learning_rate": 0.1})
                
            # Log metrics
            mlflow.log_metrics({"accuracy": accuracy, "roc_auc": auc})
            
            # Log model
            if name == "XGBoost":
                mlflow.xgboost.log_model(model, "model")
            else:
                mlflow.sklearn.log_model(model, "model")
            
            model_path = f"models/saved/{name.lower()}_model.joblib"
            joblib.dump(model, model_path)
            
            if auc > best_auc:
                best_auc = auc
                best_model_name = name
                
    print(f"\nBest Model: {best_model_name} with AUC: {best_auc:.4f}")

if __name__ == "__main__":
    train_and_log()
