import pandas as pd
import numpy as np
import os
import sys
import joblib
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier

# Add root directory to python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.db import engine

def train_models():
    """Trains Logistic Regression and Random Forest models."""
    print("Reading features from database...")
    df = pd.read_sql("model_features", con=engine)
    
    X = df.drop(columns=['is_delayed'])
    y = df['is_delayed']
    
    print("Splitting dataset...")
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    print("Training Logistic Regression...")
    lr_model = LogisticRegression(max_iter=1000, random_state=42)
    lr_model.fit(X_train, y_train)
    
    print("Training Random Forest...")
    rf_model = RandomForestClassifier(n_estimators=50, random_state=42, n_jobs=-1)
    rf_model.fit(X_train, y_train)
    
    os.makedirs("models/saved", exist_ok=True)
    joblib.dump(lr_model, "models/saved/lr_model.joblib")
    joblib.dump(rf_model, "models/saved/rf_model.joblib")
    
    # Save test set for evaluation script
    X_test['is_delayed'] = y_test
    X_test.to_sql("test_set", con=engine, if_exists="replace", index=False)
    
    print("Models trained and saved to models/saved/")

if __name__ == "__main__":
    train_models()
