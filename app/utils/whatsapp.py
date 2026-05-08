import urllib.parse


def build_wa_link(phone: str, message: str) -> str:
    """Build wa.me deep link. Phone must be E.164 without '+'. """
    # Strip non-digits
    clean_phone = "".join(c for c in phone if c.isdigit())
    encoded_msg = urllib.parse.quote(message)
    return f"https://wa.me/{clean_phone}?text={encoded_msg}"
