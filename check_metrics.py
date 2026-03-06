import pandas as pd
import os

def check_metrics():
    log_file = 'training_results.txt'
    if not os.path.exists(log_file):
        print("Log file not found.")
        return

    with open(log_file, 'r', encoding='utf-16') as f:
        content = f.read()
        
    print("--- MODEL PERFORMANCE ---")
    start = content.find("Model Performance Comparison:")
    end = content.find("Best Model:", start)
    if start != -1 and end != -1:
        print(content[start:end].strip())
        
    print("\n--- TOP 10 FEATURES ---")
    f_start = content.find("Top 10 Important Features:")
    f_end = content.find("Saved best model", f_start)
    if f_start != -1 and f_end != -1:
        print(content[f_start:f_end].strip())

if __name__ == "__main__":
    check_metrics()
