"""TimeSeriesAnalyzer - Specialized analyzer for time series data."""

import statistics

from .data_set import DataSet


class TimeSeriesAnalyzer:
    """Specialized analyzer for time series data."""

    def __init__(self, dataset: DataSet):
        self.dataset = dataset

    def detect_trend(self) -> str:
        """Detect overall trend in time series."""
        if len(self.dataset.data_points) < 2:
            return "insufficient_data"

        # Sort by timestamp
        sorted_points = sorted(self.dataset.data_points, key=lambda dp: dp.timestamp)
        values = [dp.value for dp in sorted_points]

        # Simple linear trend detection
        n = len(values)
        x_mean = (n - 1) / 2
        y_mean = statistics.mean(values)

        numerator = sum((i - x_mean) * (values[i] - y_mean) for i in range(n))
        denominator = sum((i - x_mean) ** 2 for i in range(n))

        if denominator == 0:
            return "no_trend"

        slope = numerator / denominator

        if slope > 0.1:
            return "increasing"
        elif slope < -0.1:
            return "decreasing"
        else:
            return "stable"

    def find_seasonal_patterns(self, period: int = 7) -> dict[int, float]:
        """Find seasonal patterns with given period."""
        if len(self.dataset.data_points) < period:
            return {}

        # Group by position in period
        period_groups: dict[int, list[float]] = {}
        for i, dp in enumerate(self.dataset.data_points):
            period_pos = i % period
            if period_pos not in period_groups:
                period_groups[period_pos] = []
            period_groups[period_pos].append(dp.value)

        # Calculate average for each position
        period_averages = {}
        for pos, values in period_groups.items():
            period_averages[pos] = statistics.mean(values)

        return period_averages

    def calculate_volatility(self, window_size: int = 30) -> list[float]:
        """Calculate rolling volatility."""
        values = self.dataset.get_values()
        if len(values) < window_size:
            return [statistics.stdev(values)] if len(values) > 1 else [0.0]

        volatilities = []
        for i in range(len(values) - window_size + 1):
            window = values[i:i + window_size]
            volatility = statistics.stdev(window) if len(window) > 1 else 0.0
            volatilities.append(volatility)

        return volatilities
