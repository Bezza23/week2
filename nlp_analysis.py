import nltk
nltk.download('stopwords')
nltk.download('punkt')

import pandas as pd
from transformers import pipeline
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from sklearn.feature_extraction.text import TfidfVectorizer
import re
import os
from datetime import datetime

# --- Configuration ---
# NOTE: Replace this with the actual name of your generated CSV file from Task 1
INPUT_CSV = 'fintech_reviews_20251201_115425.csv' 
OUTPUT_CSV = f"analyzed_reviews_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"

# --- 1. Sentiment Analysis Setup ---
# Using the specified DistilBERT model for speed and accuracy
# This model is specifically fine-tuned for sentiment analysis (SST-2)
try:
    sentiment_pipeline = pipeline(
        "sentiment-analysis",
        model="distilbert-base-uncased-finetuned-sst-2-english",
        return_all_scores=True
    )
except Exception as e:
    print(f"Error loading sentiment model: {e}")
    print("Ensure you have transformers and torch installed correctly.")
    sentiment_pipeline = None


def apply_sentiment(text):
    """Applies the sentiment pipeline and extracts label/score."""
    if sentiment_pipeline and pd.notna(text) and text.strip():
        try:
            # The model returns POSITIVE/NEGATIVE
            result = sentiment_pipeline(text)[0]
            
            # Extract the score for the predicted label
            # Result is a list of dicts: [{'label': 'POSITIVE', 'score': 0.99}]
            label = result[0]['label']
            score = result[0]['score']
            
            # Normalize to Positive, Negative, Neutral (We define a high threshold for POS/NEG)
            if label == 'POSITIVE' and score > 0.6:
                return label, score
            elif label == 'NEGATIVE' and score > 0.6:
                return label, score
            else:
                # If score is below threshold, or if we were using a 3-class model
                # we'll label it based on the dominant class but use a lower score for 'Neutral' logic
                return 'NEUTRAL', 0.5 # A placeholder for neutral score
        except Exception as e:
            # print(f"Error processing text: {e}")
            return 'NEUTRAL', 0.0 
    return 'NEUTRAL', 0.0

# --- 2. Thematic Analysis Setup ---
STOP_WORDS = set(stopwords.words('english'))
# Add common app review noise words
APP_NOISE = set(['app', 'mobile', 'bank', 'banking', 'use', 'using', 'good', 'great', 'love', 'nice', 'best', 'time', 'money', 'cbe', 'boa', 'dashen'])
STOP_WORDS.update(APP_NOISE)

def simple_text_cleaning(text):
    """Basic cleaning for TF-IDF/Keyword Extraction."""
    if pd.isna(text) or not isinstance(text, str):
        return ""
    text = text.lower()
    # Remove special characters, numbers, and punctuation
    text = re.sub(r'[^a-z\s]', '', text) 
    # Tokenization and stop word removal
    tokens = [word for word in word_tokenize(text) if word not in STOP_WORDS and len(word) > 2]
    return " ".join(tokens)

def manual_theme_clustering(review_text):
    """
    Rule-based clustering logic for 3-5 high-level themes.
    This logic MUST be documented in your final report.
    """
    text = review_text.lower()
    themes = []

    # Theme 1: Account Access / Security (login, fingerprint, registration)
    if any(keyword in text for keyword in ['login', 'log in', 'password', 'fingerprint', 'pin', 'register', 'locked', 'security']):
        themes.append('Account Access/Security')
    
    # Theme 2: Transaction Performance (slow, transfer, delay, fast, fail)
    if any(keyword in text for keyword in ['transfer', 'send', 'receive', 'slow', 'delay', 'transaction', 'fast', 'hangs', 'takes too long', 'fail']):
        themes.append('Transaction Performance')

    # Theme 3: User Interface & Experience (UI, easy, complex, layout, update)
    if any(keyword in text for keyword in ['ui', 'interface', 'design', 'easy', 'complex', 'layout', 'update', 'friendly', 'user']):
        themes.append('User Interface/UX')

    # Theme 4: Bugs & Reliability (crash, error, bug, working, broken)
    if any(keyword in text for keyword in ['crash', 'error', 'bug', 'buggy', 'stop working', 'broken', 'issue', 'not working', 'fix']):
        themes.append('Bugs/Reliability')
        
    # Theme 5: Customer Support / Service (call, support, help, representative, hotline)
    if any(keyword in text for keyword in ['support', 'help', 'call', 'hotline', 'representative', 'service']):
        themes.append('Customer Support')

    return "; ".join(themes) if themes else 'Other/General'


def main():
    if not os.path.exists(INPUT_CSV):
        print(f"Error: Input file not found at {INPUT_CSV}. Please update the INPUT_CSV variable.")
        return

    # Load data
    df = pd.read_csv(INPUT_CSV)
    df.reset_index(names=['review_id'], inplace=True) # Create a unique ID for the DB

    print(f"Loaded {len(df)} reviews. Starting Sentiment Analysis...")

    # --- Sentiment Analysis ---
    # Apply sentiment analysis and split the result into two new columns
    sentiment_results = df['review'].apply(lambda x: apply_sentiment(x))
    df['sentiment_label'] = sentiment_results.apply(lambda x: x[0])
    df['sentiment_score'] = sentiment_results.apply(lambda x: x[1])

    # --- Preprocessing for Thematic Analysis ---
    df['cleaned_review'] = df['review'].apply(simple_text_cleaning)

    # --- Thematic Analysis (Rule-Based Clustering) ---
    df['identified_themes'] = df['review'].apply(manual_theme_clustering)

    # --- Aggregation and KPIs (Optional, for reporting check) ---
    print("\n--- Aggregated Results by Bank ---")
    bank_summary = df.groupby('bank')['sentiment_label'].value_counts(normalize=True).mul(100).unstack(fill_value=0).round(2)
    print(bank_summary)

    print("\n--- Aggregation by Bank and Rating (Example) ---")
    # Mean sentiment score for 1-star reviews (lower score is better for negative sentiment)
    rating_summary = df[df['rating'] == 1].groupby('bank')['sentiment_score'].mean().round(4)
    print(f"Avg Sentiment Score for 1-star reviews (closer to 1.0 is less negative): \n{rating_summary}")
    
    # --- Keyword Extraction (Optional/Demonstration of TF-IDF) ---
    print("\n--- Example TF-IDF Keyword Extraction for CBE (Top 10) ---")
    cbe_reviews = df[df['bank'] == 'Commercial Bank of Ethiopia (CBE)']['cleaned_review']
    vectorizer = TfidfVectorizer(ngram_range=(1, 2), max_features=500)
    tfidf_matrix = vectorizer.fit_transform(cbe_reviews)
    feature_names = vectorizer.get_feature_names_out()
    
    # Sum TF-IDF scores for each term
    tfidf_scores = tfidf_matrix.sum(axis=0)
    scores_df = pd.DataFrame({'term': feature_names, 'score': tfidf_scores.flatten()})
    top_keywords = scores_df.sort_values(by='score', ascending=False).head(10)
    print(top_keywords)


    # --- Final Save ---
    # Save the required columns + the new analysis columns
    final_cols = ['review_id', 'review', 'rating', 'date', 'bank', 'source', 
                  'sentiment_label', 'sentiment_score', 'identified_themes']
                  
    df[final_cols].to_csv(OUTPUT_CSV, index=False)
    print(f"\n✅ Task 2 Analysis complete. Data saved to: **{OUTPUT_CSV}**")

if __name__ == "__main__":
    main()