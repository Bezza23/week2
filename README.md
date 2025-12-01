# Customer Experience Analytics for Fintech Apps

## Project Overview

This project is the second week's challenge for the Omega Consultancy Data Engineering program. The objective is to analyze customer satisfaction and pain points for three major Ethiopian mobile banking applications—Commercial Bank of Ethiopia (CBE), Bank of Abyssinia (BOA), and Dashen Bank—by scraping, processing, analyzing, and visualizing user reviews from the Google Play Store.

The final deliverables will include a PostgreSQL database containing the cleaned review data, an NLP-based sentiment and thematic analysis, and a comprehensive report with actionable recommendations for the banking clients.

## Execution

To replicate the data collection:

#### 1. Setup Environment: Create and activate a Python virtual environment (venv).

#### 2. Install Dependencies:

```bash
pip install -r requirements.txt
```

#### 3. Run Scraper: Execute the main script:
```bash
python scrape_reviews.py
```

## Folder Structure 

```bash
fintech-app-reviews/
├── .gitignore                # Files/folders to ignore (venv, *.csv, *.db, etc.)
├── README.md                 # Project overview and Task 1 methodology
├── requirements.txt          # Python dependencies (pandas, google-play-scraper, etc.)
├── venv/                     # Python virtual environment (ignored by Git)
│
├── task_1_data_collection/
│   └── scrape_reviews.py     # Main script for scraping and initial preprocessing
│
└── data/
    ├── fintech_reviews_20251201_103000.csv  # Cleaned, raw data from Task 1 (Timestamped)
```
