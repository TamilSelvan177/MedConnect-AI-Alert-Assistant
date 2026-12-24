
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Date,
    DateTime,
    ForeignKey
)
from sqlalchemy.orm import relationship
from datetime import datetime

from database.connection import Base


# 1. Accounts Table
class Account(Base):
    __tablename__ = "accounts"

    id = Column(Integer, primary_key=True, index=True)
    account_name = Column(String(150), nullable=False)
    account_type = Column(String(50))
    location = Column(String(150))

    doctors = relationship("Doctor", back_populates="account")


# 2. Doctors Table
class Doctor(Base):
    __tablename__ = "doctors"

    id = Column(Integer, primary_key=True, index=True)
    doctor_name = Column(String(150), nullable=False)
    specialization = Column(String(100))
    email = Column(String(150))
    phone = Column(String(20))

    account_id = Column(Integer, ForeignKey("accounts.id"))

    account = relationship("Account", back_populates="doctors")
    alerts = relationship("Alert", back_populates="doctor")


# 3. Brands Table
class Brand(Base):
    __tablename__ = "brands"

    id = Column(Integer, primary_key=True, index=True)
    brand_name = Column(String(150), nullable=False)
    category = Column(String(100))

    alerts = relationship("Alert", back_populates="brand")


# 4. Alerts Table
class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    alert_code = Column(String(50), unique=True, nullable=False)
    alert_type = Column(String(100), nullable=False)
    description = Column(Text)

    doctor_id = Column(Integer, ForeignKey("doctors.id"))
    brand_id = Column(Integer, ForeignKey("brands.id"))

    alert_date = Column(Date, nullable=False)
    status = Column(String(30), default="Open")

    created_at = Column(DateTime, default=datetime.utcnow)

    doctor = relationship("Doctor", back_populates="alerts")
    brand = relationship("Brand", back_populates="alerts")

    evidence = relationship(
        "Evidence",
        back_populates="alert",
        cascade="all, delete-orphan"
    )


# 5. Evidence Table
class Evidence(Base):
    __tablename__ = "evidence"

    id = Column(Integer, primary_key=True, index=True)
    alert_id = Column(Integer, ForeignKey("alerts.id"))

    evidence_type = Column(String(100))
    description = Column(Text)
    evidence_date = Column(Date)

    alert = relationship("Alert", back_populates="evidence")
