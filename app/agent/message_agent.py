from app.models.customer import Customer


def generate_message(customer: Customer, stage: int) -> str:
    """Generate stage-appropriate retention message."""
    phone_last4 = customer.phone[-4:] if len(customer.phone) >= 4 else customer.phone

    templates = {
        1: (
            f"Hey! ☕ We noticed it's been a few days since your last visit. "
            f"We miss you! Come back and enjoy your favourite brew. "
            f"We'd love to see you again soon. 😊"
        ),
        2: (
            f"Hi there! 🎁 It's been a while and we have a special offer just for you — "
            f"show this message for a FREE upgrade on your next drink order. "
            f"Valid this week only. Don't miss out! ☕"
        ),
        3: (
            f"🚨 Last chance! We haven't seen you in over a week and we really miss you. "
            f"Come in TODAY and get 20% off your order — just show this message. "
            f"Offer expires soon. We hope to see you! ❤️"
        ),
    }
    return templates.get(stage, "We miss you! Come visit us soon. ☕")
