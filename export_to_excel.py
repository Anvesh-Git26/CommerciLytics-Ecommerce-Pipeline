import pandas as pd
import sqlite3

# Connect to the database
conn = sqlite3.connect("ecommerce_data.db")

# Read the data
df = pd.read_sql("SELECT * FROM products", conn)

# Save to Excel
df.to_excel("market_data.xlsx", index=False)
print("Success! 'market_data.xlsx' has been created.")