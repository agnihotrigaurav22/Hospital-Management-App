"""The time on the hospital's clock, wherever the server is."""
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from flask import current_app


def now(utc=None):
    """The hospital's local time, without a zone. Pass a UTC time to convert that instead."""
    moment = utc.replace(tzinfo=timezone.utc) if utc else datetime.now(timezone.utc)
    return moment.astimezone(ZoneInfo(current_app.config['TIMEZONE'])).replace(tzinfo=None)
