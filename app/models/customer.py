from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, func
from sqlalchemy.orm import relationship
from app.database import Base


class Customer(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)
    phone = Column(String(20), nullable=False, index=True)
    cafe_id = Column(Integer, ForeignKey("cafes.id"), nullable=False)
    first_visit = Column(DateTime(timezone=True), server_default=func.now())
    last_visit = Column(DateTime(timezone=True), server_default=func.now())
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    cafe = relationship("Cafe", backref="customers")
    messages = relationship("Message", back_populates="customer", cascade="all, delete-orphan")

    __table_args__ = (
        # unique phone per cafe
        __import__("sqlalchemy").UniqueConstraint("phone", "cafe_id", name="uq_customer_phone_cafe"),
    )
