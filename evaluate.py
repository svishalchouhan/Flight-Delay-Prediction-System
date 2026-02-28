import pandas as pd
import joblib
import os
import sys
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score

# Add root directory to python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.db import engine

def evaluate_models():
    """Evaluates Logistic Regression and Random Forest models."""
    print("Loading test data from database...")
    df_test = pd.read_sql("test_set", con=engine)
    
    if df_test.empty:
         print("Test data is empty. Run train.py first.")
         return
         
    X_test = df_test.drop(columns=['is_delayed'])
    y_test = df_test['is_delayed']
    
    models = {
        "Logistic Regression": "models/saved/lr_model.joblib",
        "Random Forest": "models/saved/rf_model.joblib"
    }
    
    for name, path in models.items():
        if not os.path.exists(path):
            print(f"Model {name} not found at {path}")
            continue
            
        print(f"\nEvaluating {name}...")
        model = joblib.load(path)
        
        y_pred = model.predict(X_test)
        y_prob = model.predict_proba(X_test)[:, 1] if hasattr(model, "predict_proba") else None
        
        metrics = {
            "Accuracy": accuracy_score(y_test, y_pred),
            "Precision": precision_score(y_test, y_pred),
            "Recall": recall_score(y_test, y_pred),
            "F1-Score": f1_score(y_test, y_pred)
        }
        
        if y_prob is not None:
             metrics["ROC-AUC"] = roc_auc_score(y_test, y_prob)
             
        for metric, value in metrics.items():
            print(f"  {metric}: {value:.4f}")

if __name__ == "__main__":
    evaluate_models()
