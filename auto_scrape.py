import pandas as pd
import time
import os
import random
from scrape_magicbricks import scrape_magicbricks

def collect_massive_dataset(target_raw_rows=5500, batch_size=5, max_total_pages=150):
    # A wide list of locations in India to ensure we hit our massive row target quickly
    locations_to_scrape = [
        "New-Delhi", "Bangalore", "Chennai", "Guntur", "Tenali", 
        "Hyderabad", "Pune", "Mumbai", "Kolkata", 
        "Ahmedabad", "Jaipur", "Lucknow", "Chandigarh", "Kochi",
        "Noida", "Gurgaon", "Faridabad", "Ghaziabad", "Thane",
        "Nagpur", "Indore", "Patna", "Bhopal", "Visakhapatnam"
    ]
    
    current_start_page = 1
    
    while current_start_page <= max_total_pages:
        end_page = current_start_page + batch_size - 1
        
        # Shuffle locations to avoid getting blocked by regional rate-limiting
        random.shuffle(locations_to_scrape)
        
        print(f"\n=========================================")
        print(f"Scraping pages {current_start_page} to {end_page} across {len(locations_to_scrape)} Indian cities...")
        print(f"=========================================\n")
        
        # 1. Scrape raw data directly into properties.csv
        scrape_magicbricks(locations_to_scrape, batch_size)  # We just do X pages per location per loop
        
        # 2. Check how much raw data we have
        if os.path.exists('properties.csv'):
            df_raw = pd.read_csv('properties.csv')
            raw_count = len(df_raw)
            print(f"\nCurrently have {raw_count} RAW rows in properties.csv.")
            
            if raw_count >= target_raw_rows:
                print(f"Target of {target_raw_rows} RAW rows reached! Stopping collection phase.")
                break
            else:
                print(f"Need {target_raw_rows - raw_count} more raw rows. Moving to next batch...")
        else:
            print("No data scraped yet. Continuing...")
            
        current_start_page = end_page + 1
        
        # Add a random long delay between massive batches
        sleep_time = random.uniform(8.0, 15.0)
        print(f"Sleeping for {sleep_time:.2f} seconds before next batch...")
        time.sleep(sleep_time)

if __name__ == "__main__":
    if os.path.exists('properties.csv'):
        os.remove('properties.csv')
        print("Deleted old properties.csv to start fresh raw collection.")
    if os.path.exists('properties_clean.csv'):
        os.remove('properties_clean.csv')
        print("Deleted old properties_clean.csv to avoid confusion.")
        
    collect_massive_dataset(target_raw_rows=5500, batch_size=20, max_total_pages=200)
