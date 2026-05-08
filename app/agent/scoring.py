from datetime import datetime, timezone
from app.models.customer import Customer


def calculate_churn_score(customer: Customer) -> dict:
    """
    Returns churn score dict:
      - days_since_visit: int
      - churn_risk: 'low' | 'medium' | 'high' | 'critical'
      - score: 0–100
    """
    last_visit = customer.last_visit
    if last_visit.tzinfo is None:
        last_visit = last_visit.replace(tzinfo=timezone.utc)

    days = (datetime.now(timezone.utc) - last_visit).days

    if days < 3:
        risk = "low"
        score = min(days * 10, 29)
    elif days < 5:
        risk = "medium"
        score = 30 + (days - 3) * 10
    elif days < 7:
        risk = "high"
        score = 50 + (days - 5) * 15
    else:
        risk = "critical"
        score = min(80 + (days - 7) * 5, 100)

    return {
        "days_since_visit": days,
        "churn_risk": risk,
        "score": score,
    }
