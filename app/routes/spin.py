import random
import string
from pathlib import Path
from datetime import datetime, timezone, timedelta, date
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi import Request
from sqlalchemy import func
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.spin_result import SpinResult
from app.models.customer import Customer

router = APIRouter(tags=["spin"])
templates = Jinja2Templates(directory=Path(__file__).resolve().parent.parent / "templates")

SEGMENTS = [
    {"label": "5% OFF",  "discount": 5,  "weight": 40, "color": "#f59e0b"},
    {"label": "10% OFF", "discount": 10, "weight": 30, "color": "#10b981"},
    {"label": "5% OFF",  "discount": 5,  "weight": 15, "color": "#f59e0b"},
    {"label": "15% OFF", "discount": 15, "weight": 10, "color": "#8b5cf6"},
    {"label": "10% OFF", "discount": 10, "weight": 4,  "color": "#10b981"},
    {"label": "50% OFF", "discount": 50, "weight": 1,  "color": "#ef4444"},
]


def fifty_given_today(db: Session, cafe_id: int) -> bool:
    today = date.today()
    return db.query(SpinResult).filter(
        SpinResult.cafe_id == cafe_id,
        SpinResult.discount == 50,
        func.date(SpinResult.spun_at) == today,
    ).first() is not None


def generate_code(discount: int) -> str:
    suffix = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
    return f"SPIN{discount}-{suffix}"


def pick_discount(db: Session, cafe_id: int) -> int:
    segments = SEGMENTS.copy()
    if fifty_given_today(db, cafe_id):
        segments = [
            {**s, "discount": 5, "label": "5% OFF", "weight": 1}
            if s["discount"] == 50 else s
            for s in segments
        ]
    weights = [s["weight"] for s in segments]
    return random.choices(segments, weights=weights, k=1)[0]["discount"]


@router.get("/spin/{customer_id}", response_class=HTMLResponse)
def spin_page(customer_id: int, request: Request, db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    already_spun = db.query(SpinResult).filter(
        SpinResult.customer_id == customer_id,
        SpinResult.spun_at >= datetime.now(timezone.utc) - timedelta(hours=12),
    ).order_by(SpinResult.spun_at.desc()).first()

    return templates.TemplateResponse("spin.html", {
        "request": request,
        "customer_id": customer_id,
        "already_spun": already_spun,
    })


@router.post("/spin/{customer_id}")
def do_spin(customer_id: int, db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    # Block double spin within 12 hours
    recent = db.query(SpinResult).filter(
        SpinResult.customer_id == customer_id,
        SpinResult.spun_at >= datetime.now(timezone.utc) - timedelta(hours=12),
    ).first()
    if recent:
        raise HTTPException(status_code=400, detail="Already spun! Scan QR again on next visit.")

    discount = pick_discount(db, customer.cafe_id)
    code = generate_code(discount)

    result = SpinResult(
        customer_id=customer_id,
        cafe_id=customer.cafe_id,
        discount=discount,
        coupon_code=code,
    )
    db.add(result)
    db.commit()

    return {"discount": discount, "label": f"{discount}% OFF", "code": code}
