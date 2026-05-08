from sqlalchemy.orm import Session
from app.models.customer import Customer
from app.agent.scoring import calculate_churn_score
from app.agent.message_agent import generate_message
from app.services.message_service import message_exists, insert_pending_message
from typing import Optional


def decide_action(db: Session, customer: Customer) -> Optional[dict]:
    """
    Core agent brain.
    Returns action dict if message should be queued, else None.
    Strict stage logic — each stage sent ONCE, max 3 messages total.
    """
    score_data = calculate_churn_score(customer)
    days = score_data["days_since_visit"]

    # Check stages in reverse priority (highest urgency first)
    if days >= 7 and not message_exists(db, customer.id, stage=3):
        stage = 3
    elif days >= 5 and not message_exists(db, customer.id, stage=2):
        stage = 2
    elif days >= 3 and not message_exists(db, customer.id, stage=1):
        stage = 1
    else:
        return None  # No action needed

    text = generate_message(customer, stage)
    msg = insert_pending_message(db, customer.id, stage, text)

    return {
        "action": "queue_message",
        "customer_id": customer.id,
        "stage": stage,
        "message_id": msg.id,
        "churn_score": score_data,
    }


def run_agent_for_cafe(db: Session, cafe_id: int) -> list[dict]:
    """Run agent over all customers of a cafe. Called by scheduler."""
    from app.models.customer import Customer as C
    customers = db.query(C).filter(C.cafe_id == cafe_id).all()
    results = []
    for customer in customers:
        action = decide_action(db, customer)
        if action:
            results.append(action)
    return results
