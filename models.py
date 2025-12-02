
from datetime import datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Column,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    Index,
)
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


class Member(Base):
    __tablename__ = "members"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    email = Column(String(120), unique=True, nullable=False)
    date_of_birth = Column(Date, nullable=True)
    gender = Column(String(10), nullable=True)
    phone = Column(String(20), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    goals = relationship("FitnessGoal", back_populates="member", cascade="all, delete-orphan")
    metrics = relationship("HealthMetric", back_populates="member", cascade="all, delete-orphan")
    class_registrations = relationship("ClassRegistration", back_populates="member", cascade="all, delete-orphan")
    invoices = relationship("Invoice", back_populates="member", cascade="all, delete-orphan")
    pt_sessions = relationship("PTSession", back_populates="member", cascade="all, delete-orphan")


class Trainer(Base):
    __tablename__ = "trainers"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    email = Column(String(120), unique=True, nullable=False)
    phone = Column(String(20), nullable=True)
    specialty = Column(String(100), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    availabilities = relationship("TrainerAvailability", back_populates="trainer", cascade="all, delete-orphan")
    classes = relationship("FitnessClass", back_populates="trainer")
    pt_sessions = relationship("PTSession", back_populates="trainer", cascade="all, delete-orphan")


class AdminStaff(Base):
    __tablename__ = "admin_staff"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    email = Column(String(120), unique=True, nullable=False)
    role = Column(String(50), nullable=True)


class FitnessGoal(Base):
    __tablename__ = "fitness_goals"

    id = Column(Integer, primary_key=True)
    member_id = Column(Integer, ForeignKey("members.id", ondelete="CASCADE"), nullable=False)
    description = Column(String(255), nullable=False)
    target_weight = Column(Float, nullable=True)
    target_body_fat = Column(Float, nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    member = relationship("Member", back_populates="goals")


class HealthMetric(Base):
    __tablename__ = "health_metrics"

    id = Column(Integer, primary_key=True)
    member_id = Column(Integer, ForeignKey("members.id", ondelete="CASCADE"), nullable=False)
    recorded_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    weight = Column(Float, nullable=True)
    heart_rate = Column(Integer, nullable=True)
    notes = Column(Text, nullable=True)

    member = relationship("Member", back_populates="metrics")


class Room(Base):
    __tablename__ = "rooms"

    id = Column(Integer, primary_key=True)
    name = Column(String(50), nullable=False, unique=True)
    capacity = Column(Integer, nullable=False)
    location = Column(String(100), nullable=True)

    equipments = relationship("Equipment", back_populates="room", cascade="all, delete-orphan")
    classes = relationship("FitnessClass", back_populates="room")


class Equipment(Base):
    __tablename__ = "equipment"

    id = Column(Integer, primary_key=True)
    room_id = Column(Integer, ForeignKey("rooms.id", ondelete="SET NULL"))
    name = Column(String(100), nullable=False)
    status = Column(String(20), nullable=False, default="OK")
    last_maintenance = Column(Date, nullable=True)

    room = relationship("Room", back_populates="equipments")
    issues = relationship("EquipmentIssue", back_populates="equipment", cascade="all, delete-orphan")


class EquipmentIssue(Base):
    __tablename__ = "equipment_issues"

    id = Column(Integer, primary_key=True)
    equipment_id = Column(Integer, ForeignKey("equipment.id", ondelete="CASCADE"), nullable=False)
    reported_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    description = Column(Text, nullable=False)
    status = Column(String(20), nullable=False, default="OPEN")

    equipment = relationship("Equipment", back_populates="issues")


class FitnessClass(Base):
    __tablename__ = "fitness_classes"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    trainer_id = Column(Integer, ForeignKey("trainers.id", ondelete="SET NULL"))
    room_id = Column(Integer, ForeignKey("rooms.id", ondelete="SET NULL"))
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=False)
    capacity = Column(Integer, nullable=False)

    trainer = relationship("Trainer", back_populates="classes")
    room = relationship("Room", back_populates="classes")
    registrations = relationship("ClassRegistration", back_populates="fitness_class", cascade="all, delete-orphan")

    __table_args__ = (
        CheckConstraint("end_time > start_time", name="ck_class_time_valid"),
    )

Index("idx_fitnessclass_start_time", FitnessClass.start_time)


class ClassRegistration(Base):
    __tablename__ = "class_registrations"

    id = Column(Integer, primary_key=True)
    member_id = Column(Integer, ForeignKey("members.id", ondelete="CASCADE"), nullable=False)
    class_id = Column(Integer, ForeignKey("fitness_classes.id", ondelete="CASCADE"), nullable=False)
    registered_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    member = relationship("Member", back_populates="class_registrations")
    fitness_class = relationship("FitnessClass", back_populates="registrations")

    __table_args__ = (
        UniqueConstraint("member_id", "class_id", name="uq_member_class"),
    )


class TrainerAvailability(Base):
    __tablename__ = "trainer_availabilities"

    id = Column(Integer, primary_key=True)
    trainer_id = Column(Integer, ForeignKey("trainers.id", ondelete="CASCADE"), nullable=False)
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=False)

    trainer = relationship("Trainer", back_populates="availabilities")

    __table_args__ = (
        CheckConstraint("end_time > start_time", name="ck_availability_time_valid"),
    )


class PTSession(Base):
    __tablename__ = "pt_sessions"

    id = Column(Integer, primary_key=True)
    member_id = Column(Integer, ForeignKey("members.id", ondelete="CASCADE"), nullable=False)
    trainer_id = Column(Integer, ForeignKey("trainers.id", ondelete="CASCADE"), nullable=False)
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=False)
    notes = Column(Text, nullable=True)

    member = relationship("Member", back_populates="pt_sessions")
    trainer = relationship("Trainer", back_populates="pt_sessions")

    __table_args__ = (
        CheckConstraint("end_time > start_time", name="ck_ptsession_time_valid"),
    )


class Invoice(Base):
    __tablename__ = "invoices"

    id = Column(Integer, primary_key=True)
    member_id = Column(Integer, ForeignKey("members.id", ondelete="CASCADE"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    total_amount = Column(Numeric(10, 2), nullable=False)
    status = Column(String(20), nullable=False, default="PENDING")

    member = relationship("Member", back_populates="invoices")
    lines = relationship("InvoiceLine", back_populates="invoice", cascade="all, delete-orphan")
    payments = relationship("Payment", back_populates="invoice", cascade="all, delete-orphan")


class InvoiceLine(Base):
    __tablename__ = "invoice_lines"

    id = Column(Integer, primary_key=True)
    invoice_id = Column(Integer, ForeignKey("invoices.id", ondelete="CASCADE"), nullable=False)
    description = Column(String(255), nullable=False)
    amount = Column(Numeric(10, 2), nullable=False)

    invoice = relationship("Invoice", back_populates="lines")


class Payment(Base):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True)
    invoice_id = Column(Integer, ForeignKey("invoices.id", ondelete="CASCADE"), nullable=False)
    paid_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    amount = Column(Numeric(10, 2), nullable=False)
    method = Column(String(20), nullable=False)

    invoice = relationship("Invoice", back_populates="payments")
