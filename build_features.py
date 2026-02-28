import pandas as pd
import os
import sys

# Add root directory to python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.db import engine

def build_features():
    """Generates features for ML model training."""
    print("Reading clean data from database...")
    df = pd.read_sql("clean_flights", con=engine)
    
    # 1. Day of week (0=Monday, 6=Sunday)
    df['flight_date'] = pd.to_datetime(df['flight_date'])
    df['day_of_week'] = df['flight_date'].dt.dayofweek
    
    # 2. Month
    df['month'] = df['flight_date'].dt.month
    
    # 3. Route distance buckets
    # e.g., Short (< 500), Medium (500-1500), Long (> 1500)
    bins = [0, 500, 1500, float('inf')]
    labels = ['Short', 'Medium', 'Long']
    df['distance_bucket'] = pd.cut(df['distance'], bins=bins, labels=labels)
    
    # One-hot encode categorical features (Airline, Distance Bucket, maybe Origin/Dest)
    # We will keep it simple for Level 1 and just encode airline and distance_bucket
    categorical_cols = ['airline', 'distance_bucket']
    df_features = pd.get_dummies(df, columns=categorical_cols, drop_first=True)
    
    # Select columns to keep for the model
    # We'll also drop leakage columns (departure_delay, arrival_delay, weather_delay, etc)
    drop_cols = ['flight_date', 'origin', 'destination', 'departure_delay', 'arrival_delay', 'weather_delay', 'carrier_delay', 'taxi_time']
    df_features.drop(columns=[col for col in drop_cols if col in df_features.columns], inplace=True)
    
    print("Features engineered successfully.")
    
    # Save the feature-engineered dataset
    df_features.to_sql("model_features", con=engine, if_exists="replace", index=False)
    print(f"Stored {len(df_features)} rows to model_features table.")

if __name__ == "__main__":
    build_features()
