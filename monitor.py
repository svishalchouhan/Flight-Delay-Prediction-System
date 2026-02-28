import pandas as pd
import numpy as np
import datetime
from sqlalchemy import create_engine
import os
import sys

# Add root directory to python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.db import engine

def simulate_monitoring():
    """Simulates monitoring data drift and inference logging."""
    print("Simulating inference logging...")
    
    # Let's assume we log prediction inputs and outputs to a DB table 'inference_logs'
    # We will generate some mock logs
    n_logs = 500
    current_time = datetime.datetime.now()
    dates = [current_time - datetime.timedelta(hours=i) for i in range(n_logs)]
    
    airlines = ['AA', 'DL', 'UA', 'WN', 'B6']
    
    logs = pd.DataFrame({
        'timestamp': dates,
        'airline': np.random.choice(airlines, n_logs),
        'distance': np.random.randint(200, 3000, n_logs),
        'predicted_delay_prob': np.random.uniform(0.1, 0.9, n_logs),
    })
    
    logs.to_sql("inference_logs", con=engine, if_exists="replace", index=False)
    print(f"Logged {n_logs} inference requests.")
    
    # Calculate drift (Simulated)
    print("Calculating data drift metrics...")
    # Reference data was mean distance ~ 1600
    ref_mean_dist = 1600
    cur_mean_dist = logs['distance'].mean()
    
    print(f"Reference Mean Distance: {ref_mean_dist}")
    print(f"Current Mean Distance: {cur_mean_dist:.2f}")
    
    if abs(cur_mean_dist - ref_mean_dist) > 200:
         print("ALERT: Data drift detected in feature 'distance'!")
    else:
         print("No significant data drift detected.")

if __name__ == "__main__":
    simulate_monitoring()
