-- Create Banks Table
CREATE TABLE Banks (
    bank_id SERIAL PRIMARY KEY,
    bank_name VARCHAR(100) UNIQUE NOT NULL,
    app_name VARCHAR(100)
);

-- Create Reviews Table
CREATE TABLE Reviews (
    review_id INTEGER PRIMARY KEY,
    bank_id INTEGER REFERENCES Banks(bank_id) NOT NULL,
    review_text TEXT NOT NULL,
    rating INTEGER NOT NULL CHECK (rating BETWEEN 1 AND 5),
    review_date DATE NOT NULL,
    sentiment_label VARCHAR(20),
    sentiment_score NUMERIC(5, 4),
    source VARCHAR(50)
);

-- Insert Bank Data
INSERT INTO Banks (bank_name, app_name) VALUES
    ('Commercial Bank of Ethiopia (CBE)', 'Commercial Bank of Ethiopia Mobile Banking'),
    ('Bank of Abyssinia (BOA)', 'BoA Mobile'),
    ('Dashen Bank', 'Dashen Mobile');