# Flight Delay Prediction System

End-to-End ML System for Flight Delay Prediction spanning Data Engineering, ML Modeling, MLOps, CI/CD, Containerization, and Cloud Deployment.

## Project Structure
- `core/`: Database connections
- `data/`: Raw and processed dataset directory
- `etl/`: Data ingestion (`ingest.py`) and cleaning (`clean.py`)
- `features/`: Feature engineering (`build_features.py`)
- `models/`: Training and evaluation scripts (`train.py`, `evaluate.py`, `train_mlflow.py`)
- `api/`: FastAPI inference interface
- `deployment/`: Cloud Run scripts and monitoring utilities
- `.github/workflows/`: CI/CD automation

## Setup Instructions

### 1. Local Environment Setup
```bash
python -m venv venv
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate

pip install -r requirements.txt
```

### 2. Run ETL Pipeline
The ETL pipeline will generate mock BTS data and load it into a local SQLite database (`flight_delay.db`).
```bash
python etl/ingest.py
python etl/clean.py
python features/build_features.py
```

### 3. Model Training
Train Level 1 models (Logistic Regression, Random Forest):
```bash
python models/train.py
python models/evaluate.py
```

Train Level 2 models with MLflow tracking (XGBoost vs Random Forest):
```bash
python models/train_mlflow.py
# View tracking UI:
mlflow ui --backend-store-uri sqlite:///mlflow.db
```

### 4. API Inference
Run the FastAPI server:
```bash
uvicorn api.main:app --reload
```
Test the endpoint via Swagger UI at `http://127.0.0.1:8000/docs`

### 5. Dockerization & Deployment
Build the Docker Image:
```bash
docker build -t flight-delay-api .
docker run -p 8000:8000 flight-delay-api
```

Deploy to GCP Cloud Run using the `deployment/deploy_gcp.sh` script.
