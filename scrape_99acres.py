from curl_cffi import requests
from bs4 import BeautifulSoup
import pandas as pd
import json
import time
import os

def scrape_99acres(locations, start_page, end_page):
    all_properties = []
    
    # Store visited URLs to avoid infinite loops
    visited_urls = set()
    
    for loc in locations:
        print(f"\n--- Starting extraction for {loc.upper()} (Pages {start_page} to {end_page}) ---")
        
        for page in range(start_page, end_page + 1):
            if page == 1:
                url = f"https://www.99acres.com/property-in-{loc}-ffid"
            else:
                url = f"https://www.99acres.com/property-in-{loc}-ffid-page-{page}"
                
            if url in visited_urls:
                continue
            visited_urls.add(url)
            
            print(f"Fetching {loc.upper()} - Page {page} from {url}...")
            
            # Custom headers to bypass Akamai Bot Management
            headers = {
                'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/15.5 Safari/605.1.15',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.9'
            }
            
            try:
                # Use Safari impersonate to bypass Chrome-specific blocks
                response = requests.get(url, headers=headers, impersonate='safari15_5', timeout=45)
            except Exception as e:
                print(f"Connection error fetching page {page} for {loc}: {e}. Skipping to next page...")
                continue
            
            if response.status_code != 200:
                print(f"Failed to fetch page {page} for {loc}. Status code: {response.status_code}")
                # If a page fails, maybe we hit the end, stop paginating for this city
                break
                
            soup = BeautifulSoup(response.text, "html.parser")
            print(f"Page title: {soup.title.text if soup.title else 'No Title'}")
            
            properties = []
                    
            # Attempt to extract visible property cards
            card_elements = soup.find_all("div", class_=lambda c: c and ("projectTuple__" in c or "srpTuple__" in c or "tuple" in c.lower()))
            card_elements = [c for c in card_elements if len(c.get_text()) > 50]
            
            if not card_elements:
                print(f"No properties found on page {page} for {loc}. Ending pagination for this location.")
                break
                
            page_properties_count = 0
            for idx, card in enumerate(card_elements):
                title = card.find(["h2", "h3"])
                title_text = title.text.strip() if title else ""
                
                price_elem = card.find(string=lambda t: t and ("₹" in t or "Cr" in t or "Lac" in t))
                price_text = price_elem.strip() if price_elem else ""
                
                full_text = card.get_text(separator=" | ", strip=True)
                
                if title_text or price_text:
                    properties.append({
                        "id": len(all_properties) + len(properties) + 1,
                        "location": loc,
                        "page": page,
                        "title": title_text,
                        "price": price_text,
                        "full_text": full_text[:1000] # Limit size
                    })
                    page_properties_count += 1
                    
            print(f"Extracted {page_properties_count} properties from {loc} - Page {page}.")
            all_properties.extend(properties)
            
            # Heavy delays to bypass IP blocks in the same region
            import random
            sleep_time = random.uniform(3.5, 7.5)
            time.sleep(sleep_time)
    
    if all_properties:
        df_new = pd.DataFrame(all_properties)
        
        if os.path.exists("properties.csv"):
            df_old = pd.read_csv("properties.csv")
            # Just append everything. We want massive raw data. We'll drop duplicates later.
            df = pd.concat([df_old, df_new], ignore_index=True).drop_duplicates()
        else:
            df = df_new.drop_duplicates()
            
        df.to_csv("properties.csv", index=False, encoding="utf-8")
        print(f"\nSaved {len(df)} total unique records to properties.csv")
    else:
        print("\nCould not find structured HTML property cards.")

if __name__ == "__main__":
    locations_to_scrape = ["delhi-ncr", "guntur", "hyderabad", "chennai", "kerala", "bangalore"]
    max_pages = 5 # Adjust this to get more or less data per city
    scrape_99acres(locations_to_scrape, max_pages)
