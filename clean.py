import pandas as pd
import os
import sys

# Add root directory to python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.db import engine

def clean_data():
    """Reads raw data, cleans it, and saves processed data."""
    print("Reading raw data from database...")
    df = pd.read_sql("raw_flights", con=engine)
    
    # 1. Remove null delays
    initial_len = len(df)
    df.dropna(subset=['departure_delay', 'arrival_delay'], inplace=True)
    print(f"Removed {initial_len - len(df)} rows with null delays")
    
    # 2. Create target label: is_delayed = 1 if arrival_delay > 15 else 0
    df['is_delayed'] = (df['arrival_delay'] > 15).astype(int)
    
    # We will do categorical encoding in the feature engineering step
    # For now, let's just make sure date is datetime
    df['flight_date'] = pd.to_datetime(df['flight_date'])
    
    # Save processed base data
    df.to_sql("clean_flights", con=engine, if_exists="replace", index=False)
    print(f"Cleaned data successfully stored. Total rows: {len(df)}")

if __name__ == "__main__":
    clean_data()
