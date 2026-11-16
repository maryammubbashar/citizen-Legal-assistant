import base64
import binascii
import json
from datetime import datetime
from uuid import UUID


def encode_cursor(timestamp: datetime, item_id: UUID) -> str:
    payload = json.dumps(
        {"timestamp": timestamp.isoformat(), "id": str(item_id)}
    ).encode()
    return base64.urlsafe_b64encode(payload).decode().rstrip("=")


def decode_cursor(cursor: str) -> tuple[datetime, UUID]:
    try:
        padded = cursor + "=" * (-len(cursor) % 4)
        payload = json.loads(base64.urlsafe_b64decode(padded).decode())
        timestamp = datetime.fromisoformat(payload["timestamp"])
        if timestamp.tzinfo is None or timestamp.utcoffset() is None:
            raise ValueError("Cursor timestamp must include a timezone.")
        return timestamp, UUID(payload["id"])
    except (
        ValueError,
        KeyError,
        TypeError,
        binascii.Error,
        json.JSONDecodeError,
        UnicodeDecodeError,
    ) as exc:
        raise ValueError("Invalid pagination cursor.") from exc
