from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class PaymentTransactions(Base):
    __tablename__ = "payment_transactions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    booking_id = Column(Integer)
    amount = Column(Float)
    payment_status = Column(String, nullable=True)
    gateway_txn_id = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ServiceBookings(Base):
    __tablename__ = "service_bookings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    customer_user_id = Column(Integer)
    garage_id = Column(Integer, nullable=True)
    rider_user_id = Column(Integer, nullable=True)
    driver_user_id = Column(Integer, nullable=True)
    service_category = Column(String, nullable=True)
    booking_status = Column(String, nullable=True)
    scheduled_start_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    total_amount = Column(Float, nullable=True)
    payment_status = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ServiceGarages(Base):
    __tablename__ = "service_garages"

    id = Column(Integer, primary_key=True, autoincrement=True)
    owner_user_id = Column(Integer)
    garage_name = Column(String)
    location_lat = Column(Float, nullable=True)
    location_long = Column(Float, nullable=True)
    address_text = Column(String, nullable=True)
    services_json = Column(String, nullable=True)
    pricing_json = Column(String, nullable=True)
    trust_score = Column(Integer, nullable=True)
    qr_code_url = Column(String, nullable=True)
    rating_avg = Column(Float, nullable=True)
    is_verified = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SupportComplaints(Base):
    __tablename__ = "support_complaints"

    id = Column(Integer, primary_key=True, autoincrement=True)
    booking_id = Column(Integer, nullable=True)
    reporter_user_id = Column(Integer)
    complaint_text = Column(String)
    severity_level = Column(String, nullable=True)
    resolution_status = Column(String, nullable=True)
    admin_notes = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    resolved_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SystemAuditLogs(Base):
    __tablename__ = "system_audit_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    actor_user_id = Column(Integer, nullable=True)
    action_type = Column(String)
    entity_type = Column(String)
    entity_id = Column(Integer, nullable=True)
    changes_json = Column(String, nullable=True)
    ip_address = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserProfiles(Base):
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    full_name = Column(String)
    phone_number = Column(String, nullable=True)
    role_type = Column(String)
    trust_score = Column(Integer, nullable=True)
    face_id_hash = Column(String, nullable=True)
    kyc_status = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class VehicleInspections(Base):
    __tablename__ = "vehicle_inspections"

    id = Column(Integer, primary_key=True, autoincrement=True)
    booking_id = Column(Integer)
    driver_user_id = Column(Integer)
    inspection_type = Column(String)
    photos_json = Column(String, nullable=True)
    condition_flags_json = Column(String, nullable=True)
    is_damage_reported = Column(Integer, nullable=True)
    is_insurance_triggered = Column(Integer, nullable=True)
    notes_text = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


