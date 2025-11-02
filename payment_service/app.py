from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from config import Config
import requests
from flask_cors import CORS


app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}})
app.config.from_object(Config)
db = SQLAlchemy(app)

class Payment(db.Model):
    __tablename__ = 'payments'
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, nullable=False)
    amount = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(50), default='pending')

with app.app_context():
    db.create_all()

@app.route('/payments', methods=['POST'])
def create_payment():
    data = request.get_json()
    order_resp = requests.get(f"{Config.ORDER_SERVICE_URL}/orders/{data['order_id']}")
    if order_resp.status_code != 200:
        return jsonify({"error": "Order not found"}), 404
    payment = Payment(order_id=data['order_id'], amount=data['amount'], status='paid')
    db.session.add(payment)
    db.session.commit()
    return jsonify({"id": payment.id, "order_id": payment.order_id, "status": payment.status}), 201
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5003, debug=True)

