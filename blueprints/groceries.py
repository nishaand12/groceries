from flask import Blueprint, render_template, request, jsonify
from models.db import FlyerItem, Flyer
from sqlalchemy import or_

groceries_bp = Blueprint('groceries', __name__)

@groceries_bp.route('/search')
def search_page():
    """Render the grocery search page."""
    return render_template('groceries/search.html')

@groceries_bp.route('/search/api')
def search_items():
    """Search for grocery items across all flyers."""
    query = request.args.get('q', '').strip()
    
    if not query:
        return jsonify({'error': 'Search query is required'}), 400
    
    # Search for items that match the query in name, description, or brand
    items = FlyerItem.query.join(Flyer).filter(
        or_(
            FlyerItem.name.ilike(f'%{query}%'),
            FlyerItem.description.ilike(f'%{query}%'),
            FlyerItem.brand.ilike(f'%{query}%')
        )
    ).all()
    
    # Format the results
    results = [{
        'name': item.name,
        'brand': item.brand,
        'description': item.description,
        'sale_story': item.sale_story,
        'price_text': item.price_text,
        'original_price': item.original_price,
        'image_url': item.image_url,
        'valid_from': item.valid_from_timestamp.isoformat(),
        'valid_to': item.valid_to_timestamp.isoformat(),
        'merchant_name': item.flyer.merchant_name
    } for item in items]
    
    return jsonify({'items': results}) 