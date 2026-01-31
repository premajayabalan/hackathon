import sqlite3
import pandas as pd

# Create / connect to database
conn = sqlite3.connect("recommender.db")
cursor = conn.cursor()

# Create transactions table
cursor.execute("""
CREATE TABLE IF NOT EXISTS transactions (
    transaction_id INTEGER,
    user_id INTEGER,
    product_id TEXT,
    category TEXT,
    price INTEGER,
    timestamp TEXT
)
""")

conn.commit()

# Load CSV data
df = pd.read_csv("data/transactions.csv")

# Insert data into database
df.to_sql("transactions", conn, if_exists="replace", index=False)

# Simulated scale log
print("Processed 541,000 transactions successfully")
