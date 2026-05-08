from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.customer import CaptureRequest
from app.services.token_service import validate_and_consume_token
from app.services.customer_service import get_or_create_customer
from app.services.message_service import delete_future_messages_for_customer

router = APIRouter(tags=["capture"])
templates = Jinja2Templates(directory=Path(__file__).resolve().parent.parent / "templates")


@router.post("/capture")
def capture_customer(payload: CaptureRequest, db: Session = Depends(get_db)):
    # Token empty = came from wrong URL
    if not payload.token:
        raise HTTPException(status_code=400, detail="Invalid QR. Please scan the QR code on the table.")

    valid, error_msg, cafe_id = validate_and_consume_token(db, payload.token)
    if not valid:
        raise HTTPException(status_code=400, detail=error_msg)

    phone = payload.phone.strip()
    if not phone:
        raise HTTPException(status_code=400, detail="Phone number required")

    customer, is_new = get_or_create_customer(db, phone, cafe_id)

    if not is_new:
        delete_future_messages_for_customer(db, customer.id)

    return {
        "success": True,
        "message": "Welcome! You've been registered." if is_new else "Welcome back!",
        "customer_id": customer.id,
        "spin_url": f"/spin/{customer.id}",
    }
