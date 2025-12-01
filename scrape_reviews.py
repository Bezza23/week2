import pandas as pd
from google_play_scraper import reviews_all
from google_play_scraper import Sort
from datetime import datetime

# --- App IDs for the three banks ---
APP_IDS = {
    "Commercial Bank of Ethiopia (CBE)": 'com.combanketh.mobilebanking',
    "Bank of Abyssinia (BOA)": 'com.boa.boaMobileBanking',
    "Dashen Bank": 'com.cr2.amolelight' # Targeting the app with the 4.1 rating
}

# --- Configuration ---
MIN_REVIEWS_PER_BANK = 400
LANGUAGE = 'en' # Targeting English reviews
COUNTRY = 'us' # Use a general store location for max reach

def scrape_app_reviews(app_name, app_id, count=MIN_REVIEWS_PER_BANK):
    """Scrapes reviews for a single app."""
    print(f"-> Scraping reviews for {app_name} (ID: {app_id}). Target: {count}")
    
    # Use reviews_all for automatic pagination handling
    result = reviews_all(
        app_id,
        sleep_milliseconds=0, 
        lang=LANGUAGE,
        country=COUNTRY,
        sort=Sort.NEWEST, # Get the newest reviews
        filter_score_with=None # Get all 1-5 star reviews
    )

    df = pd.DataFrame(result)
    
    # Ensure we only keep the target number of reviews
    if len(df) > count:
        df = df.head(count)
    
    # Add columns for Bank and Source
    df['bank'] = app_name
    df['source'] = 'Google Play'
    
    print(f"-> Scraped {len(df)} reviews for {app_name}.")
    return df

def preprocess_and_save(all_reviews_df):
    """Performs required preprocessing and saves the final CSV."""
    
    print("\n--- Starting Preprocessing ---")
    
    # 1. Select and Rename Columns
    df_cleaned = all_reviews_df.rename(columns={
        'content': 'review',
        'score': 'rating',
        'at': 'date'
    })
    # Keep only the required columns as per the task: review, rating, date, bank, source
    df_cleaned = df_cleaned[['review', 'rating', 'date', 'bank', 'source']]

    # 2. Normalize Dates (YYYY-MM-DD)
    # Convert datetime object to YYYY-MM-DD string format
    df_cleaned['date'] = df_cleaned['date'].dt.strftime('%Y-%m-%d')

    # 3. Handle Missing Data (Checking for required columns)
    initial_count = len(df_cleaned)
    df_cleaned.dropna(subset=['review', 'rating', 'date'], inplace=True)
    dropped_count = initial_count - len(df_cleaned)
    print(f"-> Dropped {dropped_count} rows with missing essential data.")

    # 4. Remove Duplicates
    df_cleaned.drop_duplicates(subset=['review', 'bank', 'date'], inplace=True)
    
    # --- Data Quality KPI Calculation ---
    total_scraped = len(all_reviews_df)
    final_count = len(df_cleaned)
    error_rate = (total_scraped - final_count) / total_scraped * 100 if total_scraped > 0 else 0
    
    print(f"\n--- Data Quality Report ---")
    print(f"Total Scraped (Initial): {total_scraped}")
    print(f"Final Clean Records: {final_count}")
    print(f"Error/Dropped Rate: {error_rate:.2f}% (Target: <5%)")
    
    # 5. Save as CSV
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"fintech_reviews_{timestamp}.csv"
    
    # NOTE: Since '*.csv' is in .gitignore, this file will not be committed.
    # If the CSV must be delivered via Git, remove '*.csv' from .gitignore.
    df_cleaned.to_csv(filename, index=False)
    print(f"\n✅ Preprocessing complete. Data saved to: **{filename}**")
    
    return filename

if __name__ == "__main__":
    all_reviews = []
    
    for name, app_id in APP_IDS.items():
        app_df = scrape_app_reviews(name, app_id, count=MIN_REVIEWS_PER_BANK)
        all_reviews.append(app_df)
    
    # Combine all DataFrames
    combined_df = pd.concat(all_reviews, ignore_index=True)
    
    # Run preprocessing and save
    preprocess_and_save(combined_df)
    
    print("\n--- Next Step ---")
    print("Run the script: `python scrape_reviews.py`")
    print("Update your README with the methodology and commit your final script and README.")