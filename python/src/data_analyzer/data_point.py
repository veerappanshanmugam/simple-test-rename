"""DataPoint - A single data point with value and timestamp."""

from datetime import datetime


class DataPoint:
    """Represents a single data point with value and timestamp."""

    def __init__(self, value: float, timestamp: datetime | None = None):
        self.value = value
        self.timestamp = timestamp or datetime.now()

    def __repr__(self) -> str:
        return f"DataPoint(value={self.value}, timestamp={self.timestamp})"

    def __lt__(self, other) -> bool:
        return self.value < other.value
