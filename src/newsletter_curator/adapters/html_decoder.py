import email
from email import policy


def decode_email_to_html(input_email_bytes: bytes) -> str:
    """Decoded HTML body; ValueError if there's no HTML part."""
    msg = email.message_from_bytes(input_email_bytes, policy=policy.default)
    email_body = msg.get_body(preferencelist=("html",))
    if email_body is None:
        raise ValueError("Email does not contain HTML part")

    decoded_email_html = email_body.get_content()
    if not isinstance(decoded_email_html, str):
        raise TypeError(f"Expected str, got {type(decoded_email_html).__name__}")
    return decoded_email_html
