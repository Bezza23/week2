import pandas as pd
import psycopg2
from psycopg2 import sql
import os

# --- Configuration ---
INPUT_CSV = 'analyzed_reviews_YYYYMMDD_HHMMSS.csv' # UPDATE THIS to your Task 2 output file!

# PostgreSQL Connection Details (Replace with your credentials)
DB_HOST = 'localhost'
DB_NAME = 'bank_reviews'
DB_USER = 'postgres'  # Default user
DB_PASSWORD = 'YOUR_POSTGRES_PASSWORD' # <<< REPLACE THIS!

def insert_data_to_db(df):
    """Connects to PostgreSQL and inserts data into the Reviews table."""
    conn = None
    try:
        # Connect to the PostgreSQL database
        conn = psycopg2.connect(
            host=DB_HOST,
            database=DB_NAME,
            user=DB_USER,
            password=DB_PASSWORD
        )
        cur = conn.cursor()

        # Fetch bank IDs from the Banks table
        cur.execute("SELECT bank_name, bank_id FROM Banks;")
        bank_id_map = {name: id for name, id in cur.fetchall()}

        print(f"Found bank IDs: {bank_id_map}")

        # Prepare the INSERT statement for the Reviews table
        insert_query = """
            INSERT INTO Reviews (
                review_id, bank_id, review_text, rating, review_date, 
                sentiment_label, sentiment_score, source
            ) VALUES (
                %s, %s, %s, %s, %s, %s, %s, %s
            ) ON CONFLICT (review_id) DO NOTHING;
        """
        
        # Iterate over the DataFrame rows and insert
        count = 0
        for index, row in df.iterrows():
            bank_id = bank_id_map.get(row['bank'])
            
            if bank_id is None:
                print(f"Warning: Could not find bank_id for {row['bank']}")
                continue

            data_tuple = (
                row['review_id'],
                bank_id,
                row['review'],
                int(row['rating']),
                row['date'], # Already YYYY-MM-DD format
                row['sentiment_label'],
                float(row['sentiment_score']),
                row['source']
            )
            
            cur.execute(insert_query, data_tuple)
            count += 1
            
        conn.commit()
        print(f"\n✅ Successfully inserted {count} records into the Reviews table.")

        # --- Verification Query (KPI Check) ---
        cur.execute("SELECT b.bank_name, COUNT(r.review_id) FROM Reviews r JOIN Banks b ON r.bank_id = b.bank_id GROUP BY b.bank_name;")
        print("\n--- Verification: Reviews Count Per Bank ---")
        for name, count in cur.fetchall():
            print(f"- {name}: {count} reviews")

        cur.close()

    except (Exception, psycopg2.Error) as error:
        print(f"\n❌ Error while connecting to or inserting into PostgreSQL: {error}")
    finally:
        # Close the connection
        if conn is not None:
            conn.close()

if __name__ == '__main__':
    if not os.path.exists(INPUT_CSV):
        print(f"Error: Input file not found at {INPUT_CSV}. Please update the INPUT_CSV variable.")
    else:
        df = pd.read_csv(INPUT_CSV)
        insert_data_to_db(df)