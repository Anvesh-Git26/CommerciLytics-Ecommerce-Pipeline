import time
import pandas as pd
import datetime
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
from sqlalchemy import create_engine

# --- CONFIGURATION ---
SEARCH_QUERY = "gaming laptop"
DB_NAME = "ecommerce_data.db"

def get_amazon_data(query):
    """
    Step 1: EXTRACT
    Browses Amazon, searches for a product, and extracts raw data.
    """
    print("--- Starting Extraction ---")
    
    # Setup Chrome to run automatically
    options = webdriver.ChromeOptions()
    # options.add_argument("--headless") # Keep this commented out so you can see the browser!
    
    # This downloads the correct driver for your Chrome version automatically
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    
    # 1. Go to Amazon
    url = f"https://www.amazon.in/s?k={query}"
    print(f"Navigating to: {url}")
    driver.get(url)
    time.sleep(5)  # Wait for the page to load completely

    products = []
    
    # 2. Find all product cards (The 'div' blocks that hold product info)
    items = driver.find_elements(By.XPATH, '//div[@data-component-type="s-search-result"]')
    print(f"Found {len(items)} items. Processing...")

    for item in items:
        try:
            # Get Title
            title = item.find_element(By.TAG_NAME, 'h2').text
            
            # Get Price (We clean the data immediately: remove '₹' and commas)
            try:
                price_element = item.find_element(By.CLASS_NAME, 'a-price-whole')
                price_text = price_element.text.replace(",", "").replace("₹", "")
                price = int(price_text)
            except:
                price = 0 # Handle missing prices gracefully

            # Get Rating
            try:
                rating = item.find_element(By.CLASS_NAME, 'a-icon-alt').get_attribute("innerHTML")
            except:
                rating = "No Rating"

            # Add to list
            products.append({
                "product_name": title,
                "price": price,
                "rating": rating,
                "scraped_at": datetime.datetime.now()
            })
            
        except Exception as e:
            continue # Skip bad items
            
    driver.quit() # Close browser
    
    # Return as a Pandas DataFrame (Table)
    return pd.DataFrame(products)

def load_to_db(df, db_name):
    """
    Step 2: LOAD
    Saves the clean data into a local SQL database.
    """
    if df.empty:
        print("No data found! Check your internet or the scraper code.")
        return

    print(f"--- Loading {len(df)} rows to Database ---")
    
    # Connect to SQLite database
    engine = create_engine(f'sqlite:///{db_name}')
    
    # Save to table 'products'. 'append' means add to existing data.
    df.to_sql('products', con=engine, if_exists='append', index=False)
    print("Success! Data saved to SQL database.")

if __name__ == "__main__":
    # 1. Run Extraction
    df_results = get_amazon_data(SEARCH_QUERY)
    
    # 2. Show Preview
    print("\nPreview of extracted data:")
    print(df_results.head())
    
    # 3. Save to DB
    load_to_db(df_results, DB_NAME)
    