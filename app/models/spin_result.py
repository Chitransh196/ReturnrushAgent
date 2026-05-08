from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, func
from sqlalchemy.orm import relationship
from app.database import Base


class SpinResult(Base):
    __tablename__ = "spin_results"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False)
    cafe_id = Column(Integer, ForeignKey("cafes.id"), nullable=False)
    discount = Column(Integer, nullable=False)
    coupon_code = Column(String(20), nullable=True)
    spun_at = Column(DateTime(timezone=True), server_default=func.now())

    customer = relationship("Customer", backref="spin_results")
