import pandas as pd
import sqlite3

# Connect to the database file you just created
conn = sqlite3.connect("ecommerce_data.db")

# Run a SQL Query
query = "SELECT * FROM products ORDER BY price DESC"
df = pd.read_sql(query, conn)

# Show the top 5 most expensive laptops
print("--- Data from SQL Database ---")
print(df.head(5))

# Check total count
print(f"\nTotal rows in database: {len(df)}")