"""
seed.py — Run once to bootstrap DB.
Usage: python seed.py
Creates: 1 café, 1 user, sample customers
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.database import SessionLocal, create_tables
from app.models.cafe import Cafe
from app.models.user import User
from app.models.customer import Customer
from app.utils.security import hash_password
from datetime import datetime, timedelta, timezone


def seed():
    create_tables()
    db = SessionLocal()
    try:
        # Café
        cafe = db.query(Cafe).filter(Cafe.slug == "sunrise-cafe").first()
        if not cafe:
            cafe = Cafe(name="Sunrise Café", slug="sunrise-cafe", phone="+911234567890")
            db.add(cafe)
            db.commit()
            db.refresh(cafe)
            print(f"✅ Café created: {cafe.name} (slug: {cafe.slug})")
        else:
            print(f"ℹ️  Café already exists: {cafe.name}")

        # User
        user = db.query(User).filter(User.email == "admin@sunrise.com").first()
        if not user:
            user = User(
                email="admin@sunrise.com",
                hashed_password=hash_password("admin123"),
                cafe_id=cafe.id,
            )
            db.add(user)
            db.commit()
            print("✅ User created: admin@sunrise.com / admin123")
        else:
            print("ℹ️  User already exists.")

        # Sample customers (at different churn stages)
        samples = [
            ("+919876543210", 2),   # 2 days → no message yet
            ("+919876543211", 4),   # 4 days → stage 1 due
            ("+919876543212", 6),   # 6 days → stage 2 due
            ("+919876543213", 8),   # 8 days → stage 3 due
        ]
        now = datetime.now(timezone.utc)
        for phone, days_ago in samples:
            existing = db.query(Customer).filter(
                Customer.phone == phone, Customer.cafe_id == cafe.id
            ).first()
            if not existing:
                c = Customer(
                    phone=phone,
                    cafe_id=cafe.id,
                    first_visit=now - timedelta(days=days_ago + 5),
                    last_visit=now - timedelta(days=days_ago),
                )
                db.add(c)
        db.commit()
        print("✅ Sample customers created.")

        print("\n🚀 Seed complete!")
        print(f"   QR URL  → /entry/{cafe.entry_secret}/sunrise-cafe")
        print(f"   (encode this full URL into your physical QR code)")
        print(f"   Login   → /auth/login")
        print(f"   Email   → admin@sunrise.com")
        print(f"   Pass    → admin123")

    finally:
        db.close()


if __name__ == "__main__":
    seed()
