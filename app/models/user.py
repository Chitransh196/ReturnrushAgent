from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, func
from sqlalchemy.orm import relationship
from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    cafe_id = Column(Integer, ForeignKey("cafes.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    cafe = relationship("Cafe", backref="users")
