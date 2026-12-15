from flask import Flask, jsonify, request
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from werkzeug.security import check_password_hash, generate_password_hash

from models import Base, User

app = Flask(__name__)

engine = create_engine("sqlite:///succour.db")
Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)


@app.route("/register", methods=["POST"])
def register():
    data = request.get_json() or {}

    for field in ["name", "phone", "password", "home_area"]:
        if not data.get(field):
            return jsonify({"error": f"{field} is required"}), 400

    session = Session()

    if session.query(User).filter_by(phone=data["phone"]).first():
        session.close()
        return jsonify({"error": "Phone number already registered"}), 409

    user = User(
        name=data["name"],
        phone=data["phone"],
        password_hash=generate_password_hash(data["password"]),
        home_area=data["home_area"],
        location_consent=data.get("location_consent", False),
        emergency_contact_name=data.get("emergency_contact_name"),
        emergency_contact_phone=data.get("emergency_contact_phone"),
    )
    session.add(user)
    session.commit()
    user_id = user.id
    session.close()

    return jsonify({"message": "Registered", "user_id": user_id}), 201


@app.route("/login", methods=["POST"])
def login():
    data = request.get_json() or {}

    if not data.get("phone") or not data.get("password"):
        return jsonify({"error": "Phone and password are required"}), 400

    session = Session()
    user = session.query(User).filter_by(phone=data["phone"]).first()

    if user is None or not check_password_hash(user.password_hash, data["password"]):
        session.close()
        return jsonify({"error": "Wrong phone number or password"}), 401

    user_id = user.id
    name = user.name
    session.close()

    return jsonify({"message": "Logged in", "user_id": user_id, "name": name}), 200


if __name__ == "__main__":
    app.run(debug=True)
