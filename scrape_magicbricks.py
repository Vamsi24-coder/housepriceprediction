import time
import pandas as pd
import os
from curl_cffi import requests
from bs4 import BeautifulSoup

def scrape_magicbricks(locations, max_pages_per_location=10):
    all_properties = []
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36',
    }

    for loc in locations:
        print(f"\n--- Starting MagicBricks extraction for {loc.upper()} ---")
        
        for page in range(1, max_pages_per_location + 1):
            url = f"https://www.magicbricks.com/property-for-sale/residential-real-estate?bedroom=1,2,3,4,5&proptype=Multistorey-Apartment,Builder-Floor-Apartment,Penthouse,Studio-Apartment,Residential-House,Villa&cityName={loc}&page={page}"
            
            print(f"Fetching {loc.upper()} - Page {page}...")
            
            try:
                response = requests.get(url, headers=headers, impersonate='chrome110', timeout=30)
            except Exception as e:
                print(f"Connection error fetching page {page} for {loc}: {e}")
                continue
                
            if response.status_code != 200:
                print(f"Failed to fetch {loc} page {page}. Status code: {response.status_code}")
                continue
                
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find property cards. MagicBricks uses 'mb-srp__list'
            property_cards = soup.find_all('div', class_='mb-srp__list')
            
            if not property_cards:
                print(f"No properties found on {loc} page {page}. Trying next page just in case.")
                continue
                
            page_count = 0
            for card in property_cards:
                try:
                    # Title / Name
                    title_elem = card.find('h2', class_='mb-srp__card--title')
                    title = title_elem.text.strip() if title_elem else ""
                    
                    # Price
                    price_elem = card.find('div', class_='mb-srp__card__price--amount')
                    price = price_elem.text.strip() if price_elem else ""
                    
                    # Get extensive descriptive text for information extraction later
                    full_text = card.text.strip()
                    
                    all_properties.append({
                        "location": loc,
                        "title": title,
                        "price": price,
                        "full_text": full_text[:1000]
                    })
                    page_count += 1
                    
                except Exception as e:
                    print(f"Error parsing card: {e}")
            
            print(f"Extracted {page_count} properties from {loc} - Page {page}.")
            # Polite wait
            time.sleep(2)
            
        # Move the save block INSIDE the location loop so it saves eagerly per city
        if all_properties:
            df_new = pd.DataFrame(all_properties)
            if os.path.exists("properties.csv"):
                df_old = pd.read_csv("properties.csv")
                df = pd.concat([df_old, df_new], ignore_index=True).drop_duplicates()
            else:
                df = df_new.drop_duplicates()
                
            df.to_csv("properties.csv", index=False, encoding="utf-8")
            print(f"\nSaved properties from {loc}. Total unique records in properties.csv: {len(df)}")
            all_properties.clear() # Clear memory for the next city

if __name__ == "__main__":
    locations = ["Chennai", "Bangalore", "Hyderabad", "Delhi", "Pune", "Mumbai"]
    scrape_magicbricks(locations, max_pages_per_location=5)
