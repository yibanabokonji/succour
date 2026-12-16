from math import asin, cos, radians, sin, sqrt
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
    def distance_in_metres(lat1, lon1, lat2, lon2):
    # straight-line distance between two GPS points
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    a = (
        sin((lat2 - lat1) / 2) ** 2
        + cos(lat1) * cos(lat2) * sin((lon2 - lon1) / 2) ** 2
    )
    return 6371000 * 2 * asin(sqrt(a))


def is_nearby(alert, lat, lon, radius=200):
    if alert.latitude is None or alert.longitude is None:
        return False
    return distance_in_metres(alert.latitude, alert.longitude, lat, lon) <= radius
    
    return ["emergency_service", "trusted_contacts"]
