from datetime import datetime, timezone
from sqlalchemy.orm import Session
from app.models.message import Message
from app.models.customer import Customer


def message_exists(db: Session, customer_id: int, stage: int) -> bool:
    return (
        db.query(Message)
        .filter(Message.customer_id == customer_id, Message.stage == stage)
        .first()
        is not None
    )


def insert_pending_message(db: Session, customer_id: int, stage: int, text: str) -> Message:
    msg = Message(
        customer_id=customer_id,
        message_text=text,
        stage=stage,
        status="pending",
    )
    db.add(msg)
    db.commit()
    db.refresh(msg)
    return msg


def mark_message_sent(db: Session, message_id: int) -> Message | None:
    msg = db.query(Message).filter(Message.id == message_id).first()
    if msg:
        msg.status = "sent"
        msg.sent_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(msg)
    return msg


def get_pending_messages_for_cafe(db: Session, cafe_id: int) -> list[dict]:
    """Join messages → customers filtered by cafe."""
    rows = (
        db.query(Message, Customer)
        .join(Customer, Message.customer_id == Customer.id)
        .filter(Customer.cafe_id == cafe_id)
        .order_by(Message.created_at.desc())
        .all()
    )
    result = []
    for msg, customer in rows:
        result.append(
            {
                "message_id": msg.id,
                "customer_phone": customer.phone,
                "last_visit": customer.last_visit,
                "message_text": msg.message_text,
                "stage": msg.stage,
                "status": msg.status,
                "sent_at": msg.sent_at,
            }
        )
    return result


def delete_future_messages_for_customer(db: Session, customer_id: int) -> None:
    """On revisit: delete pending messages so stage restarts from 1."""
    db.query(Message).filter(
        Message.customer_id == customer_id,
        Message.status == "pending",
    ).delete()
    db.commit()
