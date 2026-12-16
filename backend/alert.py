from models import Alert

ALERT_TYPES = ["Police", "Medical", "Fire", "Domestic Violence"]


def create_alert(session, user, alert_type, latitude=None, longitude=None):
    if alert_type not in ALERT_TYPES:
        raise ValueError("Unknown alert type")

    # location is only saved if the user agreed to share it
    if not user.location_consent:
        latitude = None
        longitude = None

    alert = Alert(
        user_id=user.id,
        type=alert_type,
        latitude=latitude,
        longitude=longitude,
    )
    session.add(alert)
    session.commit()
    return alert


def who_to_alert(alert_type, user):
    # Domestic Violence never goes to neighbours
    if alert_type == "Domestic Violence":
        return ["police", "trusted_contacts"]

    # without location, we cannot tell who is nearby
    if user.location_consent:
        return ["emergency_service", "neighbours"]

    return ["emergency_service", "trusted_contacts"]
