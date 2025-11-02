from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from config import Config
import requests
from flask_cors import CORS


app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}})
app.config.from_object(Config)
db = SQLAlchemy(app)

class Order(db.Model):
    __tablename__ = 'orders'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, nullable=False)
    product_id = db.Column(db.Integer, nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    total = db.Column(db.Float, nullable=False) 
    status = db.Column(db.String(50), default='created')

with app.app_context():
    db.create_all()

@app.route('/orders', methods=['POST'])
def create_order():
    data = request.get_json()

    # Lấy user
    user_resp = requests.get(f"{Config.USER_SERVICE_URL}/users/{data['user_id']}")
    if user_resp.status_code != 200:
        return jsonify({"error": "User not found"}), 404

    # Lấy product
    product_resp = requests.get(f"{Config.PRODUCT_SERVICE_URL}/products/{data['product_id']}")
    if product_resp.status_code != 200:
        return jsonify({"error": "Product not found"}), 404
    product_data = product_resp.json()

    # Tính total
    total = product_data['price'] * data['quantity']

    # Tạo order với total
    order = Order(
        user_id=data['user_id'],
        product_id=data['product_id'],
        quantity=data['quantity'],
        status='created',
        total=total
    )
    db.session.add(order)
    db.session.commit()

    # Giảm stock sản phẩm
    requests.patch(
        f"{Config.PRODUCT_SERVICE_URL}/products/{data['product_id']}/reduce",
        json={"quantity": data['quantity']}
    )

    return jsonify({"id": order.id, "status": order.status, "total": order.total}), 201


@app.route('/orders/<int:order_id>', methods=['GET'])
def get_order(order_id):
    o = db.session.get(Order, order_id)
    if not o:
        return jsonify({"error": "Order not found"}), 404
    return jsonify({"id": o.id, "user_id": o.user_id, "product_id": o.product_id, "quantity": o.quantity, "status": o.status})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5002, debug=True)

