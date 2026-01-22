"""Глобальные константы проекта, используемые в разных модулях."""
from datetime import datetime

MIN_LENGTH = 5
MAX_LENGTH = 100
MIN_LENGTH_DESCRIPTION = 10
ZERO = 0
ONE = 1
EXACT_TIME = (datetime.now()).isoformat(timespec='minutes')
