from flask import Flask, jsonify, request
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from werkzeug.security import generate_password_hash, check_password_hash

from alerts import create_alert, who_to_alert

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
        return jsonify({"error": "phone and password are required"}), 400

    session = Session()
    user = session.query(User).filter_by(phone=data["phone"]).first()

    if not user or not check_password_hash(user.password_hash, data["password"]):
        session.close()
        return jsonify({"error": "Invalid phone number or password"}), 401

    user_id = user.id
    name = user.name
    session.close()

    return jsonify({"message": "Logged in", "user_id": user_id, "name": name}), 200

@app.route("/alert", methods=["POST"])
def send_alert():
    data = request.get_json() or {}

    if not data.get("user_id") or not data.get("type"):
        return jsonify({"error": "user_id and type are required"}), 400

    session = Session()
    user = session.get(User, data["user_id"])

    if user is None:
        session.close()
        return jsonify({"error": "User not found"}), 404

    try:
        alert = create_alert(
            session,
            user,
            data["type"],
            data.get("latitude"),
            data.get("longitude"),
        )
    except ValueError as error:
        session.close()
        return jsonify({"error": str(error)}), 400

    recipients = who_to_alert(data["type"], user)
    alert_id = alert.id
    session.close()

    return jsonify(
        {"message": "Alert sent", "alert_id": alert_id, "alerting": recipients}
    ), 201
if __name__ == "__main__":
    app.run(debug=True)
