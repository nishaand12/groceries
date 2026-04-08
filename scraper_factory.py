import requests
from datetime import datetime
from models.db import db, Store, Flyer, FlyerItem
from sqlalchemy.exc import IntegrityError
import logging
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Constants
LOCALE = "en"

logger = logging.getLogger(__name__)

class ScraperFactory:
    @staticmethod
    def get_scraper(merchant_name):
        if merchant_name.lower() == 'freshco':
            return {
                'publications_url': "https://dam.flippenterprise.net/flyerkit/publications/Freshco",
                'access_token': os.getenv("FRESHCO_ACCESS_TOKEN")
            }
        elif merchant_name.lower() == 'walmart canada':
            return {
                'publications_url': "https://dam.flippenterprise.net/flyerkit/publications/walmartcanada",
                'access_token': os.getenv("WALMART_ACCESS_TOKEN")
            }
        else:
            raise ValueError(f"Unsupported merchant: {merchant_name}")

def fetch_flyer_data(merchant_store_code, merchant_name):
    """Fetch flyer data for a specific store code and merchant."""
    scraper_config = ScraperFactory.get_scraper(merchant_name)
    
    params = {
        "locale": LOCALE,
        "access_token": scraper_config['access_token'],
        "show_storefronts": "true",
        "store_code": merchant_store_code
    }
    
    try:
        response = requests.get(scraper_config['publications_url'], params=params)
        response.raise_for_status()
        data = response.json()
        
        if not data:
            return None, "No flyer found for this store"
            
        # Get the first (most recent) flyer
        flyer_data = data[0]
        return flyer_data, None
        
    except requests.exceptions.RequestException as e:
        return None, f"Error fetching flyer data: {str(e)}"
    except Exception as e:
        return None, f"Unexpected error: {str(e)}"

def store_flyer_data(flyer_data):
    """Store flyer data in the database."""
    try:
        # Create new flyer
        flyer = Flyer(
            merchant_flyer_id=str(flyer_data.get('id')),
            flyer_run_id=flyer_data.get('flyer_run_id'),
            valid_from=datetime.fromisoformat(flyer_data['valid_from'].replace('Z', '+00:00')),
            valid_to=datetime.fromisoformat(flyer_data['valid_to'].replace('Z', '+00:00')),
            available_from=datetime.fromisoformat(flyer_data.get('available_from', '').replace('Z', '+00:00')) if flyer_data.get('available_from') else None,
            available_to=datetime.fromisoformat(flyer_data.get('available_to', '').replace('Z', '+00:00')) if flyer_data.get('available_to') else None,
            locale=flyer_data.get('locale'),
            pdf_url=flyer_data.get('pdf_url'),
            postal_code=flyer_data.get('postal_code'),
            merchant_name=flyer_data.get('merchant_name'),
            merchant_logo_url=flyer_data.get('merchant_logo_url'),
            deep_link=flyer_data.get('deep_link'),
            flyer_type_id=flyer_data.get('flyer_type_id'),
            store_id=None  # Set store_id to None since it's now nullable
        )
        
        db.session.add(flyer)
        db.session.commit()
        return True
    except Exception as e:
        logger.error(f"Error storing flyer data: {e}")
        db.session.rollback()
        return False

def main(merchant_store_code, merchant_name):
    """Main function to fetch and store flyer data."""
    logger.info(f"Starting flyer scraping process for store code: {merchant_store_code} (merchant: {merchant_name})")
    
    flyer_data, error = fetch_flyer_data(merchant_store_code, merchant_name)
    if error:
        logger.warning(f"Error fetching flyer data: {error}")
        return {"message": error, "merchant_flyer_id": None}
    
    if not flyer_data:
        logger.warning(f"No flyer found for store code: {merchant_store_code}")
        return {"message": "No flyer found for this store", "merchant_flyer_id": None}
    
    if store_flyer_data(flyer_data):
        logger.info(f"Successfully completed scraping process for store code: {merchant_store_code}")
        return {"message": "Flyer successfully stored in database", "merchant_flyer_id": str(flyer_data.get('id'))}
    else:
        logger.error(f"Failed to complete scraping process for store code: {merchant_store_code}")
        return {"message": "Error storing flyer in database", "merchant_flyer_id": None}

if __name__ == "__main__":
    import sys
    if len(sys.argv) != 3:
        print("Usage: python scraper_factory.py <merchant_store_code> <merchant_name>")
        sys.exit(1)
        
    merchant_store_code = sys.argv[1]
    merchant_name = sys.argv[2]
    result = main(merchant_store_code, merchant_name)
    print(result) 