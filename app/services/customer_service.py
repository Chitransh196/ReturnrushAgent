from datetime import datetime, timezone
from sqlalchemy.orm import Session
from app.models.customer import Customer


def get_or_create_customer(db: Session, phone: str, cafe_id: int) -> tuple[Customer, bool]:
    """
    Returns (customer, is_new).
    If existing: update last_visit.
    """
    customer = (
        db.query(Customer)
        .filter(Customer.phone == phone, Customer.cafe_id == cafe_id)
        .first()
    )
    if customer:
        customer.last_visit = datetime.now(timezone.utc)
        db.commit()
        db.refresh(customer)
        return customer, False
    else:
        customer = Customer(phone=phone, cafe_id=cafe_id)
        db.add(customer)
        db.commit()
        db.refresh(customer)
        return customer, True


def get_all_customers_for_cafe(db: Session, cafe_id: int) -> list[Customer]:
    return db.query(Customer).filter(Customer.cafe_id == cafe_id).all()
