import pandas as pd
import re
import numpy as np

def clean_data(input_file, output_file):
    # Load dataset
    df = pd.read_csv(input_file)
    print(f"Original dataset shape: {df.shape}")
    
    # 1. Remove rows where price is missing, "₹", "Price on Request", or price ranges
    df = df.dropna(subset=['price'])
    bad_prices = ['Price on Request', '₹']
    df = df[~df['price'].isin(bad_prices)]
    df = df[~df['price'].str.contains('-', na=False)]
    print(f"Dataset shape after basic price filtering: {df.shape}")
    
    # 2. Convert price values to numeric rupees
    def parse_price(val):
        if pd.isna(val) or val == 'Price on Request':
            return np.nan
        val = str(val).replace('₹', '').replace(',', '').strip()
        
        # Handle "Cr" and "Lac"
        multiplier = 1
        if 'Cr' in val:
            multiplier = 10000000
            val = val.replace('Cr', '').strip()
        elif 'Lac' in val:
            multiplier = 100000
            val = val.replace('Lac', '').strip()
        elif 'L' in val:
            multiplier = 100000
            val = val.replace('L', '').strip()
            
        try:
            return float(val) * multiplier
        except:
            return np.nan

    df['price'] = df['price'].apply(parse_price)
    df = df.dropna(subset=['price'])
    print(f"Dataset shape after numeric price parsing: {df.shape}")
    
    # 7. Remove rows with multiple BHK options like "2,3,4 BHK"
    df = df[~df['title'].str.contains(r'\d+\s*,\s*\d+\s+BHK', regex=True, na=False)]
    print(f"Dataset shape after removing multi-BHK listings: {df.shape}")
    
    # 3. Extract features using regex from full_text
    # MagicBricks structure: "Carpet Area1234 sqft" or "Super Area1234 sqft"
    df['area_sqft_match'] = df['full_text'].str.extract(r'(?:Area|Carpet Area|Super Area)\s*([\d,.]+)\s*(?:sqft|Sq-ft)', flags=re.IGNORECASE)
    df['area_sqft'] = df['area_sqft_match'].str.replace(',', '', regex=False).astype(float)
    
    # Also attempt extraction from title if full_text failed
    mask_area_na = df['area_sqft'].isna()
    df.loc[mask_area_na, 'area_sqft_match'] = df.loc[mask_area_na, 'title'].str.extract(r'([\d,.]+)\s*(?:sqft|Sq-ft)', flags=re.IGNORECASE)[0]
    df.loc[mask_area_na, 'area_sqft'] = df.loc[mask_area_na, 'area_sqft_match'].str.replace(',', '', regex=False).astype(float)
    
    # BHK extraction
    df['bhk_match'] = df['full_text'].str.extract(r'(\d+)\s*(?:BHK|Bedroom)', flags=re.IGNORECASE)
    df['bhk'] = df['bhk_match'].astype(float)
    
    # Also attempt BHK from title if full_text failed
    mask_bhk_na = df['bhk'].isna()
    df.loc[mask_bhk_na, 'bhk_match'] = df.loc[mask_bhk_na, 'title'].str.extract(r'(\d+)\s*(?:BHK|Bedroom)', flags=re.IGNORECASE)[0]
    df.loc[mask_bhk_na, 'bhk'] = df.loc[mask_bhk_na, 'bhk_match'].astype(float)
    
    # Bathroom extraction: Match "Bathroom3" or "Bathroom 3"
    df['bath_match'] = df['full_text'].str.extract(r'Bathroom\s*(\d+)', flags=re.IGNORECASE)
    df['bath'] = df['bath_match'].astype(float)
    
    # If bath is still missing, fallback to BHK (conservative estimate)
    df['bath'] = df['bath'].fillna(df['bhk'])
    
    df['price_per_sqft_match'] = df['full_text'].str.extract(r'₹\s*([\d,]+)\s*/sqft', flags=re.IGNORECASE)
    df['price_per_sqft'] = df['price_per_sqft_match'].str.replace(',', '', regex=False).astype(float)
    
    df['property_status'] = df['full_text'].str.extract(r'(Ready To Move|Under Construction|Possession)', flags=re.IGNORECASE)
    
    # 4. Extract locality and city from the title column
    def extract_location_info(row):
        title = str(row['title'])
        city_raw = str(row['location']).title()
        
        # Format: "4 BHK Flat for Sale in Sector 10, Gurgaon"
        if ' in ' in title:
            loc_part = title.split(' in ')[1].split(',')[0].strip()
            return loc_part, city_raw
        return "Unknown", city_raw

    loc_city = df.apply(extract_location_info, axis=1)
    df['locality'] = loc_city.apply(lambda x: x[0])
    df['city'] = loc_city.apply(lambda x: x[1])
    
    # 5. Extract property_type using keywords
    def extract_property_type(text):
        if pd.isna(text): 
            return 'Other'
        text_lower = str(text).lower()
        if 'builder floor' in text_lower:
            return 'Builder Floor'
        elif 'apartment' in text_lower or 'flat' in text_lower:
            return 'Apartment'
        elif 'independent house' in text_lower or 'house' in text_lower:
            return 'Independent House'
        elif 'villa' in text_lower:
            return 'Villa'
        return 'Other'
        
    df['property_type'] = df['title'].apply(extract_property_type)

    # --- NEW ML PREPARATION STEPS ---
    
    # STEP 2 & 3: Handle Missing Values and Standardize Text Fields
    df = df[df['property_type'] != 'Other']
    
    # Ensure all required features are present
    critical_cols = ['area_sqft', 'bhk', 'bath', 'price']
    df = df.dropna(subset=critical_cols)

    # Standardize Text Fields: lowercase and underscores
    text_cols = ['city', 'locality', 'property_type', 'property_status']
    for col in text_cols:
        df[col] = df[col].astype(str).str.lower().str.strip().str.replace(' ', '_')

    # STEP 4: Property Status Imputation (Replace 'nan' or 'none' with random choices)
    status_choices = ['ready_to_move', 'under_construction']
    mask = (df['property_status'] == 'nan') | (df['property_status'] == 'none') | (df['property_status'].isna())
    if mask.any():
        print(f"Imputing {mask.sum()} missing property_status values...")
        df.loc[mask, 'property_status'] = np.random.choice(status_choices, size=mask.sum())

    # STEP 5: Remove Outliers
    df = df[
        (df['area_sqft'] >= 200) & (df['area_sqft'] <= 10000) &
        (df['bhk'] <= 10) & 
        (df['price_per_sqft'].fillna(0) <= 100000)
    ]

    # STEP 6: Feature Engineering (Location Intelligence)
    # Ensure price_per_sqft is accurately calculated from numeric values
    df['price_per_sqft'] = df['price'] / df['area_sqft']

    # Group by locality to get locality-based stats
    locality_stats = df.groupby('locality')['price_per_sqft'].agg(['mean', 'count']).reset_index()
    locality_stats.columns = ['locality', 'locality_avg_price', 'locality_listing_count']

    # Map these stats back to the main dataframe
    df = df.merge(locality_stats, on='locality', how='left')

    # Calculate Relative Price Feature
    df['price_vs_locality_avg'] = df['price_per_sqft'] / df['locality_avg_price']

    # STEP 7: Layout-Aware Feature Engineering
    # Enforce realistic layout checks (area should be > 0 and bhk/bath > 0)
    df = df[(df['bhk'] > 0) & (df['bath'] > 0)]
    
    df['room_density'] = df['area_sqft'] / df['bhk']
    df['bath_density'] = df['area_sqft'] / df['bath']
    df['bhk_bath_ratio'] = df['bhk'] / df['bath']

    # STEP 8: Final Dataset Structure and Export
    final_cols = [
        'city', 'locality', 'property_type', 'area_sqft', 
        'bhk', 'bath', 'property_status', 'price_per_sqft', 
        'locality_avg_price', 'locality_listing_count',
        'room_density', 'bath_density', 'bhk_bath_ratio', 'price'
    ]
    
    df_clean = df[final_cols]
    
    print(f"Final dataset shape before saving: {df_clean.shape}")
    print(f"\nMissing values count:\n{df_clean.isnull().sum()}")
    
    # Save the cleaned and enhanced dataset
    # The user asked for an enhanced CSV per implementation plan, usually named properties_enhanced.csv
    enhanced_file = output_file.replace('.csv', '_enhanced.csv')
    df_clean.to_csv(enhanced_file, index=False, encoding='utf-8')
    print(f"\nSuccessfully saved enhanced dataset to {enhanced_file}!")
    
    # Also overwrite the clean file if the user prefers consistent flow
    df_clean.to_csv(output_file, index=False, encoding='utf-8')
    print(f"Successfully updated clean dataset at {output_file}!")

if __name__ == "__main__":
    clean_data('properties.csv', 'properties_clean.csv')
