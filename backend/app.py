from flask import Flask, jsonify, request
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from werkzeug.security import generate_password_hash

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


if __name__ == "__main__":
    app.run(debug=True)
