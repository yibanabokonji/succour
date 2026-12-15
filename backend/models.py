from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import declarative_base

Base = declarative_base()


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    phone = Column(String, unique=True, nullable=False)
    password_hash = Column(String, nullable=False)  # scrambled, never plain text
    home_area = Column(String, nullable=False)
    location_consent = Column(Boolean, default=False)
    emergency_contact_name = Column(String)
    emergency_contact_phone = Column(String)


class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    type = Column(String, nullable=False)  # Police, Medical, Fire, Domestic Violence
    latitude = Column(Float)  # empty if the user did not share location
    longitude = Column(Float)
    status = Column(String, default="sent")  # sent, cancelled, safe
    created_at = Column(DateTime, default=datetime.utcnow)


class TrustedContact(Base):
    __tablename__ = "trusted_contacts"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String, nullable=False)
    phone = Column(String, nullable=False)
    status = Column(String, default="pending")  # pending, accepted, declined
