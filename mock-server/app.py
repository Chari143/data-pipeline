
# Mock Server

import json
import os
from flask import Flask, jsonify, request

app = Flask(__name__)


def load_customers():
    path = os.path.join(os.path.dirname(__file__), 'data', 'customers.json')
    with open(path) as f:
        return json.load(f)


customers = load_customers()


@app.route('/api/health')
def health():
    return jsonify({'status': 'healthy', 'service': 'mock-server'})


@app.route('/api/customers')
def get_customers():
    page = request.args.get('page', 1, type=int)
    limit = request.args.get('limit', 10, type=int)
    
    page = max(1, page)
    limit = max(1, min(100, limit))
    
    start = (page - 1) * limit
    end = start + limit
    
    return jsonify({
        'data': customers[start:end],
        'total': len(customers),
        'page': page,
        'limit': limit
    })


@app.route('/api/customers/<customer_id>')
def get_customer_by_id(customer_id):
    """Get customer by ID"""
    for c in customers:
        if c['customer_id'] == customer_id:
            return jsonify(c)
    return jsonify({'error': 'Customer not found'}), 404


if __name__ == '__main__':
    print("Starting mock server...")
    app.run(host='0.0.0.0', port=5000, debug=True)
