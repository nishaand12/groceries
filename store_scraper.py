import requests
import time
from datetime import datetime
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models.db import db, Store
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Constants
PUBLICATIONS_URL = "https://dam.flippenterprise.net/flyerkit/publications/walmartcanada"
STORE_URL = "https://dam.flippenterprise.net/flyerkit/store/walmartcanada"
ACCESS_TOKEN = os.getenv("WALMART_ACCESS_TOKEN")
LOCALE = "en"
MERCHANT_NAME = "Walmart"

def get_valid_store_codes():
    """Fetch valid store codes by checking publications endpoint."""
    valid_codes = []
    
    for store_code in range(1000,2000):
         # Freshco done 8925-8976, 3000-4000
         # Walmart done 1000-2000
        try:
            # Add delay to avoid rate limiting
            time.sleep(0.1)
            
            params = {
                "locale": LOCALE,
                "access_token": ACCESS_TOKEN,
                "show_storefronts": "true",
                "store_code": store_code
            }
            
            response = requests.get(PUBLICATIONS_URL, params=params)
            response.raise_for_status()
            data = response.json()
            
            # Check if response contains an ID
            if isinstance(data, list) and len(data) > 0 and "id" in data[0]:
                valid_codes.append(store_code)
                print(f"Found valid store code: {store_code}")
                
        except requests.exceptions.RequestException as e:
            print(f"Error checking store code {store_code}: {str(e)}")
            continue
            
    return valid_codes

def get_store_details(store_code):
    """Fetch store details from store endpoint."""
    try:
        params = {
            "locale": LOCALE,
            "access_token": ACCESS_TOKEN,
            "store_code": store_code
        }
        
        response = requests.get(STORE_URL, params=params)
        response.raise_for_status()
        return response.json()
        
    except requests.exceptions.RequestException as e:
        print(f"Error fetching details for store {store_code}: {str(e)}")
        return None

def store_in_database(store_data):
    """Store store data in the database."""
    try:
        print("Store data received:", store_data)
        
        # Convert store ID to string and ensure it's not empty
        merchant_id = str(store_data.get("id", ""))
        if not merchant_id:
            print("Warning: Empty merchant_id, skipping store")
            return
            
        # Create a new store record
        store = Store(
            merchant_id=merchant_id,
            merchant_name=MERCHANT_NAME,
            merchant_store_code=str(store_data.get("merchant_store_code", "")),
            name=store_data.get("name", ""),
            address=store_data.get("address", ""),
            postal_code=store_data.get("postal_code", ""),
            province=store_data.get("province", ""),
            city=store_data.get("city", "")
        )
        
        # Print the store object before saving
        print("Store object to be saved:", store.__dict__)
        
        # Add to database using SQLAlchemy session
        db.session.add(store)
        db.session.commit()
        print(f"Successfully stored store: {store_data.get('name')}")
        
    except Exception as e:
        import traceback
        print(f"Error storing store in database: {str(e)}")
        print("Full traceback:")
        print(traceback.format_exc())
        db.session.rollback()

def main():
    # Get valid store codes
    print("Fetching valid store codes...")
    valid_codes = get_valid_store_codes()
    print(f"Found {len(valid_codes)} valid store codes")
    
    # Process each valid store
    for store_code in valid_codes:
        print(f"Processing store code: {store_code}")
        store_data = get_store_details(store_code)
        
        if store_data:
            store_in_database(store_data)

if __name__ == "__main__":
    main() 