from flask import Flask, jsonify, request
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from werkzeug.security import generate_password_hash, check_password_hash

from notifications import notify_added_contact, notify_trusted_contacts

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
    if "trusted_contacts" in recipients:
        contacts = session.query(TrustedContact).filter_by(user_id=user.id).all()
        notify_trusted_contacts(contacts, data["type"], user.home_area)
    alert_id = alert.id
    session.close()

    return jsonify(
        {"message": "Alert sent", "alert_id": alert_id, "alerting": recipients}
    ), 201
@app.route("/nearby", methods=["GET"])
def nearby_alerts():
    from datetime import datetime, timedelta

    user_id = request.args.get("user_id", type=int)
    lat = request.args.get("lat", type=float)
    lon = request.args.get("lon", type=float)

    if user_id is None or lat is None or lon is None:
        return jsonify({"error": "user_id, lat and lon are required"}), 400

    since = datetime.utcnow() - timedelta(hours=1)

    session = Session()
    alerts = (
        session.query(Alert)
        .filter(Alert.status == "sent")
        .filter(Alert.type != "Domestic Violence")
        .filter(Alert.user_id != user_id)
        .filter(Alert.created_at >= since)
        .all()
    )

    results = []
    for alert in alerts:
        if is_nearby(alert, lat, lon):
            results.append({"alert_id": alert.id, "type": alert.type})
    session.close()

    return jsonify({"alerts": results}), 200
@app.route("/contacts", methods=["POST"])
def add_contact():
    data = request.get_json() or {}

    for field in ["user_id", "name", "phone"]:
        if not data.get(field):
            return jsonify({"error": f"{field} is required"}), 400

    session = Session()
    user = session.get(User, data["user_id"])

    if user is None:
        session.close()
        return jsonify({"error": "User not found"}), 404

    count = session.query(TrustedContact).filter_by(user_id=user.id).count()
    if count >= 5:
        session.close()
        return jsonify({"error": "You can add up to 5 trusted contacts"}), 400

    contact = TrustedContact(
        user_id=user.id,
        name=data["name"],
        phone=data["phone"],
    )
    session.add(contact)
    session.commit()
    contact_id = contact.id
    notify_added_contact(data["name"], data["phone"], user.name
    session.close()

    return jsonify({"message": "Contact added", "contact_id": contact_id}), 201
@app.route("/contacts/<int:contact_id>", methods=["DELETE"])
def remove_contact(contact_id):
    user_id = request.args.get("user_id", type=int)

    if user_id is None:
        return jsonify({"error": "user_id is required"}), 400

    session = Session()
    contact = (
        session.query(TrustedContact)
        .filter_by(id=contact_id, user_id=user_id)
        .first()
    )

    if contact is None:
        session.close()
        return jsonify({"error": "Contact not found"}), 404

    session.delete(contact)
    session.commit()
    session.close()

    return jsonify({"message": "Contact removed"}), 200

if __name__ == "__main__":
    app.run(debug=True)
