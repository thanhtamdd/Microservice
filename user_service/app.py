from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from config import Config
from flask_cors import CORS


app = Flask(__name__)
CORS(app,resources={r"/*": {"origins": "*"}})
app.config.from_object(Config)
db = SQLAlchemy(app)

class User(db.Model):
    __tablename__ = 'users' 
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(255), nullable=False)
    password = db.Column(db.String(255), nullable=False) 

with app.app_context():
    db.create_all()

@app.route('/users', methods=['POST'])
def create_user():
    data = request.get_json()
    if not data.get('username') or not data.get('email') or not data.get('password'):
        return jsonify({"error": "Missing username, email, or password"}), 400
    u = User(username=data['username'], email=data['email'], password=data['password'])
    db.session.add(u)
    db.session.commit()
    return jsonify({"id": u.id, "username": u.username, "email": u.email}), 201


@app.route('/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    u = db.session.get(User, user_id)
    if not u:
        return jsonify({"error": "User not found"}), 404
    return jsonify({"id": u.id, "username": u.username, "email": u.email})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)

