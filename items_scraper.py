import requests
import json
from datetime import datetime
import logging
import os
from models.db import db, FlyerItem
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Constants
BASE_URL = "https://dam.flippenterprise.net/flyerkit/publication"
ACCESS_TOKEN = os.getenv("FRESHCO_ACCESS_TOKEN")
LOCALE = "en"

def fetch_flyer_items(merchant_flyer_id):
    """Fetch items for a specific flyer from the API."""
    url = f"{BASE_URL}/{merchant_flyer_id}/products"
    params = {
        "display_type": "all",
        "locale": LOCALE,
        "access_token": ACCESS_TOKEN
    }
    
    logger.info(f"Fetching items for flyer ID: {merchant_flyer_id}")
    logger.debug(f"Request URL: {url}")
    logger.debug(f"Request params: {params}")
    
    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        items = response.json()
        logger.info(f"Successfully fetched {len(items)} items for flyer ID: {merchant_flyer_id}")
        return items
    except requests.exceptions.RequestException as e:
        logger.error(f"Error fetching flyer items: {e}")
        return None

def store_flyer_items(merchant_flyer_id, items):
    """Store flyer items in the database."""
    logger.info(f"Starting to store {len(items)} items for flyer ID: {merchant_flyer_id}")
    
    try:
        for index, item in enumerate(items, 1):
            # Convert date strings to datetime objects
            valid_from = datetime.fromisoformat(item['valid_from_timestamp'].replace('Z', '+00:00'))
            valid_to = datetime.fromisoformat(item['valid_to_timestamp'].replace('Z', '+00:00'))
            
            logger.debug(f"Processing item {index}/{len(items)}: {item['name']}")
            
            # Create new flyer item
            flyer_item = FlyerItem(
                merchant_flyer_id=item.get('flyer_id'),
                name=item['name'],
                sale_story=item.get('sale_story'),
                description=item.get('description'),
                disclaimer_text=item.get('disclaimer_text'),
                valid_from_timestamp=valid_from,
                valid_to_timestamp=valid_to,
                valid_from=item.get('valid_from'),
                valid_to=item.get('valid_to'),
                image_url=item.get('image_url'),
                pre_price_text=item.get('pre_price_text'),
                price_text=item.get('price_text'),
                post_price_text=item.get('post_price_text'),
                item_type=item.get('item_type'),
                page_destination=item.get('page_destination'),
                average_rating=item.get('average_rating'),
                brand=item.get('brand'),
                original_price=item.get('original_price'),
                categories=item.get('categories', [])
            )
            
            db.session.add(flyer_item)
        
        db.session.commit()
        logger.info(f"Successfully stored {len(items)} items for flyer ID: {merchant_flyer_id}")
        return True
    except Exception as e:
        logger.error(f"Error storing flyer items: {e}")
        db.session.rollback()
        return False

def main(merchant_flyer_id):
    """Main function to fetch and store flyer items."""
    logger.info(f"Starting flyer items scraping process for ID: {merchant_flyer_id}")
    
    items = fetch_flyer_items(merchant_flyer_id)
    if not items:
        logger.warning(f"No items found for flyer ID: {merchant_flyer_id}")
        return "No items found for this flyer"
    
    if store_flyer_items(merchant_flyer_id, items):
        logger.info(f"Successfully completed scraping process for flyer ID: {merchant_flyer_id}")
        return "Items successfully stored in database"
    else:
        logger.error(f"Failed to complete scraping process for flyer ID: {merchant_flyer_id}")
        return "Error storing items in database"

if __name__ == "__main__":
    import sys
    if len(sys.argv) != 2:
        logger.error("Usage: python items_scraper.py <merchant_flyer_id>")
        sys.exit(1)
    
    merchant_flyer_id = sys.argv[1]
    result = main(merchant_flyer_id)
    logger.info(f"Final result: {result}")
    print(result) 