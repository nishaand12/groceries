from flask import Blueprint, render_template, request, jsonify, redirect, url_for
from models.db import Store, Flyer, FlyerItem
from models.schemas import flyer_schema, flyer_item_display_schema
from database import supabase
from scraper_factory import fetch_flyer_data, main as scrape_flyer
from items_scraper_factory import main as scrape_items

stores_bp = Blueprint('stores', __name__)

@stores_bp.route('/')
def home():
    """Render the homepage."""
    return render_template('home.html')

@stores_bp.route('/stores', methods=['GET'])
def list_stores():
    # TODO: Implement store listing with pagination
    return render_template('stores/list.html')

@stores_bp.route('/stores/search', methods=['GET'])
def search_stores():
    query = request.args.get('q', '').strip()
    merchant = request.args.get('merchant', '').strip()
    
    if not query:
        return jsonify({'error': 'Search query is required'}), 400
    
    # Build the base query
    base_query = Store.query.filter(
        (Store.postal_code.ilike(f'%{query}%')) | 
        (Store.name.ilike(f'%{query}%'))
    )
    
    # Add merchant filter if specified
    if merchant:
        base_query = base_query.filter(Store.merchant_name == merchant)
    
    # Execute the query
    stores = base_query.all()
    
    results = [{
        'id': store.id,
        'name': store.name,
        'postal_code': store.postal_code,
        'address': store.address,
        'city': store.city,
        'province': store.province,
        'merchant_store_code': store.merchant_store_code,
        'merchant_name': store.merchant_name
    } for store in stores]
    
    return jsonify(results)

@stores_bp.route('/stores/<store_id>', methods=['GET'])
def get_store(store_id):
    store = Store.get_by_id(store_id)
    if not store:
        return jsonify({'error': 'Store not found'}), 404
    
    return jsonify({
        'id': store.id,
        'name': store.name,
        'postal_code': store.postal_code,
        'address': store.address,
        'city': store.city,
        'province': store.province,
        'merchant_store_code': store.merchant_store_code,
        'merchant_name': store.merchant_name
    })

@stores_bp.route('/stores/<merchant_store_code>/flyer', methods=['GET'])
def get_store_flyer(merchant_store_code):
    """Fetch and store flyer data for a specific store."""
    # Get store to determine merchant
    store = Store.query.filter_by(merchant_store_code=merchant_store_code).first()
    if not store:
        return jsonify({'error': 'Store not found'}), 404
    
    # First get the current flyer data without storing it
    flyer_data, error = fetch_flyer_data(merchant_store_code, store.merchant_name)
    
    if error:
        return jsonify({'error': error}), 404
    
    if not flyer_data:
        return jsonify({'error': 'No flyer available'}), 404
    
    # Get the flyer ID from the data
    flyer_id = str(flyer_data.get('id'))
    if not flyer_id:
        return jsonify({'error': 'No flyer ID available'}), 404
    
    # Check if we already have this flyer in the database
    existing_flyer = Flyer.get_by_merchant_id(flyer_id)
    if existing_flyer:
        # We have this flyer, return its items
        return jsonify({
            'message': 'Using existing flyer data',
            'status': 'completed',
            'flyer': flyer_schema.dump(existing_flyer),
            'store_code': merchant_store_code
        })
    
    # We don't have this flyer, fetch and store it
    flyer_result = scrape_flyer(merchant_store_code, store.merchant_name)
    if not flyer_result.get('merchant_flyer_id'):
        return jsonify({'error': 'Failed to store flyer data'}), 500
    
    # Fetch and store items
    items_result = scrape_items(flyer_result['merchant_flyer_id'])
    
    return jsonify({
        'message': 'Successfully fetched new flyer and items',
        'status': 'completed',
        'flyer': flyer_result,
        'items': items_result,
        'store_code': merchant_store_code
    })

@stores_bp.route('/stores/<merchant_store_code>/flyer/items', methods=['GET'])
def get_flyer_items(merchant_store_code):
    """Display key information about items in a flyer."""
    # Get store to determine merchant
    store = Store.query.filter_by(merchant_store_code=merchant_store_code).first()
    if not store:
        return jsonify({'error': 'Store not found'}), 404
    
    # First get the current flyer data without storing it
    flyer_data, error = fetch_flyer_data(merchant_store_code, store.merchant_name)
    
    if error:
        return jsonify({'error': error}), 404
    
    if not flyer_data:
        return jsonify({'error': 'No flyer available'}), 404
    
    # Get the flyer ID from the data
    flyer_id = str(flyer_data.get('id'))
    if not flyer_id:
        return jsonify({'error': 'No flyer ID available'}), 404
    
    # Get all items for this flyer
    items = FlyerItem.query.filter_by(merchant_flyer_id=flyer_id).all()
    
    if not items:
        return jsonify({
            'message': 'No items found for this flyer',
            'merchant_flyer_id': flyer_id
        })
    
    # Serialize items with only the specified fields
    return jsonify({
        'message': 'Items retrieved successfully',
        'merchant_flyer_id': flyer_id,
        'items': flyer_item_display_schema.dump(items)
    })

@stores_bp.route('/stores/<merchant_store_code>/flyer/items/view', methods=['GET'])
@stores_bp.route('/flyer/items/view', methods=['GET'])
def view_flyer_items(merchant_store_code=None):
    """Render a template displaying flyer items."""
    # Get merchant_store_code from URL parameter or query parameter
    if not merchant_store_code:
        merchant_store_code = request.args.get('merchant_store_code')
        if not merchant_store_code:
            return redirect(url_for('stores.home'))
    
    # Get store to determine merchant
    store = Store.query.filter_by(merchant_store_code=merchant_store_code).first()
    if not store:
        return redirect(url_for('stores.home'))
    
    # First get the current flyer data without storing it
    flyer_data, error = fetch_flyer_data(merchant_store_code, store.merchant_name)
    
    if error or not flyer_data:
        return render_template('stores/flyer_items.html', 
                             items=None, 
                             error=error or 'No flyer available',
                             merchant_store_code=merchant_store_code)
    
    # Get the flyer ID from the data
    flyer_id = str(flyer_data.get('id'))
    if not flyer_id:
        return render_template('stores/flyer_items.html', 
                             items=None, 
                             error='No flyer ID available',
                             merchant_store_code=merchant_store_code)
    
    # Get all items for this flyer
    items = FlyerItem.query.filter_by(merchant_flyer_id=flyer_id).all()
    
    # Get store information for the header
    store = Store.query.filter_by(merchant_store_code=merchant_store_code).first()
    
    return render_template('stores/flyer_items.html', 
                         items=items,
                         store=store,
                         flyer_data=flyer_data,
                         merchant_store_code=merchant_store_code) 