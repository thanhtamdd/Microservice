from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from config import Config
from flask_cors import CORS


app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}})
app.config.from_object(Config)
db = SQLAlchemy(app)

class Product(db.Model):
    __tablename__ = 'products'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(255))
    price = db.Column(db.Float, nullable=False)
    stock = db.Column(db.Integer, nullable=False)

with app.app_context():
    db.create_all()

@app.route('/products', methods=['POST'])
def create_product():
    data = request.get_json()
    if not all(k in data for k in ('name','description','price','stock')):
        return jsonify({"error": "Missing name, description, price, or stock"}), 400
    p = Product(name=data['name'], description=data['description'], price=data['price'], stock=data['stock'])
    db.session.add(p)
    db.session.commit()
    return jsonify({"id": p.id, "name": p.name, "stock": p.stock}), 201

@app.route('/products/<int:product_id>', methods=['GET'])
def get_product(product_id):
    p = db.session.get(Product, product_id)
    if not p:
        return jsonify({"error": "Product not found"}), 404
    return jsonify({
        "id": p.id,
        "name": p.name,
        "description": p.description,
        "price": p.price,   # <-- thêm price
        "stock": p.stock
    })


@app.route('/products/<int:product_id>/reduce', methods=['PATCH'])
def reduce_stock(product_id):
    data = request.get_json()
    quantity = data.get('quantity', 1)
    p = db.session.get(Product, product_id)
    if not p or p.stock < quantity:
        return jsonify({"error": "Not enough stock"}), 400
    p.stock -= quantity
    db.session.commit()
    return jsonify({"id": p.id, "stock": p.stock})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=True)

