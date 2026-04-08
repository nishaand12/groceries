from flask import Blueprint, render_template, request, jsonify
from models.comparison import Comparison
from database import supabase

comparisons_bp = Blueprint('comparisons', __name__)

@comparisons_bp.route('/compare', methods=['GET'])
def compare_prices():
    item_name = request.args.get('item')
    postal_code = request.args.get('postal_code')
    
    if not item_name or not postal_code:
        return jsonify({'error': 'Item name and postal code are required'}), 400
    
    # TODO: Implement price comparison logic
    return render_template('comparisons/results.html')

@comparisons_bp.route('/compare/batch', methods=['POST'])
def batch_compare():
    items = request.json.get('items', [])
    postal_code = request.json.get('postal_code')
    
    if not items or not postal_code:
        return jsonify({'error': 'Items list and postal code are required'}), 400
    
    # TODO: Implement batch price comparison
    return jsonify({'message': 'Batch comparison to be implemented'}) 