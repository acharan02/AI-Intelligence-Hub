
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime


def normalize_date(date_string):

    # Check for missing dates
    if not date_string:
        return None

    # Try parsing RSS date format
    try:
        date_object = parsedate_to_datetime(date_string)

    except (ValueError, TypeError):

        # Try parsing ISO 8601 format
        try:
            date_object = datetime.fromisoformat(date_string)

        except (ValueError, TypeError):
            return None

    # Reject dates without timezone information
    if date_object.tzinfo is None:
        return None

    # Convert date into UTC
    utc_date = date_object.astimezone(timezone.utc)

    # Return standardized ISO 8601 date
    return utc_date.isoformat(timespec="seconds")


# Test the normalization function
if __name__ == "__main__":

    test_dates = [
        "Tue, 01 Dec 2026 16:30:00 GMT",
        "2026-12-01T16:30:00Z",
        "Tue, 01 Dec 2026 08:30:00 -0800",
        "2026-12-01T22:00:00+05:30",
        "2026-12-01T16:30:00",
        "Invalid date",
        ""
    ]

    for date in test_dates:

        print("Original:", repr(date))
        print("Normalized:", normalize_date(date))
        print("-" * 60)
