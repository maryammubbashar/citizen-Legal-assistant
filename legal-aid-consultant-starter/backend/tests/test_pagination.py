from datetime import UTC, datetime
from uuid import uuid4

import pytest

from app.services.pagination import decode_cursor, encode_cursor


def test_cursor_round_trip():
    timestamp = datetime(2026, 11, 16, 12, 30, tzinfo=UTC)
    item_id = uuid4()

    assert decode_cursor(encode_cursor(timestamp, item_id)) == (timestamp, item_id)


@pytest.mark.parametrize(
    "cursor",
    [
        "not-a-cursor",
        "eyJ0aW1lc3RhbXAiOiIyMDI2LTAxLTAxVDAwOjAwOjAwIiwiaWQiOiI3M2YyNTJjZC04NjA2LTQ3OTItOGMxMi1hMmJmZTMwMDYzODQifQ",
    ],
)
def test_cursor_rejects_malformed_or_timezone_naive_values(cursor):
    with pytest.raises(ValueError, match="Invalid pagination cursor"):
        decode_cursor(cursor)
