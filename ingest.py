import pandas as pd
import numpy as np
import os
from sqlalchemy import create_engine
import sys

# Add root directory to python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.db import engine

RAW_DATA_PATH = "data/raw/flights.csv"

def generate_mock_data(n_samples=10000):
    """Generates synthetic flight data mimicking the BTS dataset."""
    np.random.seed(42)
    
    dates = pd.date_range(start='2023-01-01', periods=n_samples, freq='H')
    airlines = ['AA', 'DL', 'UA', 'WN', 'B6']
    airports = ['JFK', 'LAX', 'ORD', 'DFW', 'ATL', 'SFO', 'DEN']
    
    data = {
        'flight_date': dates,
        'airline': np.random.choice(airlines, n_samples),
        'origin': np.random.choice(airports, n_samples),
        'destination': np.random.choice(airports, n_samples),
        'distance': np.random.randint(200, 3000, n_samples),
        'taxi_time': np.random.randint(5, 45, n_samples),
    }
    
    # Introduce correlation between delays
    base_delay = np.random.normal(0, 20, n_samples)
    data['departure_delay'] = np.maximum(0, base_delay + np.random.normal(0, 10, n_samples)).astype(int)
    data['arrival_delay'] = np.maximum(0, base_delay + np.random.normal(5, 10, n_samples)).astype(int)
    
    # Add optional delay causes
    data['weather_delay'] = np.where(data['arrival_delay'] > 30, np.random.randint(0, 30, n_samples), 0)
    data['carrier_delay'] = np.where(data['arrival_delay'] > 15, np.random.randint(0, 15, n_samples), 0)
    
    # Randomly add some nulls to simulate real dirty data
    null_indices = np.random.choice(n_samples, int(n_samples * 0.05), replace=False)
    
    df = pd.DataFrame(data)
    df.loc[null_indices, 'arrival_delay'] = np.nan
    df.loc[null_indices, 'departure_delay'] = np.nan
    
    # Ensure origin != destination
    df.loc[df['origin'] == df['destination'], 'destination'] = np.random.choice(airports)
    
    os.makedirs(os.path.dirname(RAW_DATA_PATH), exist_ok=True)
    df.to_csv(RAW_DATA_PATH, index=False)
    print(f"Generated {n_samples} rows of mock data at {RAW_DATA_PATH}")

def load_to_db():
    """Loads raw data from CSV to PostgreSQL/SQLite."""
    if not os.path.exists(RAW_DATA_PATH):
        print(f"Raw data file {RAW_DATA_PATH} not found. Generating mock data...")
        generate_mock_data()
        
    print(f"Loading {RAW_DATA_PATH} into pandas...")
    df = pd.read_csv(RAW_DATA_PATH)
    
    print("Storing data into SQLite database...")
    # 'append' or 'replace'
    df.to_sql("raw_flights", con=engine, if_exists="replace", index=False)
    print("Data successfully loaded into database.")

if __name__ == "__main__":
    load_to_db()
