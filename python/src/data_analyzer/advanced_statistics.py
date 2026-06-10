"""AdvancedStatistics - Advanced statistical analysis functions."""

import statistics


class AdvancedStatistics:
    """Advanced statistical analysis functions."""

    @staticmethod
    def calculate_skewness(values: list[float]) -> float:
        """Calculate the skewness of a dataset."""
        if len(values) < 3:
            return 0.0

        n = len(values)
        mean = statistics.mean(values)
        std_dev = statistics.stdev(values)

        if std_dev == 0:
            return 0.0

        skewness = sum(((x - mean) / std_dev) ** 3 for x in values) * n / ((n - 1) * (n - 2))
        return skewness

    @staticmethod
    def calculate_kurtosis(values: list[float]) -> float:
        """Calculate the kurtosis of a dataset."""
        if len(values) < 4:
            return 0.0

        n = len(values)
        mean = statistics.mean(values)
        std_dev = statistics.stdev(values)

        if std_dev == 0:
            return 0.0

        kurtosis = sum(((x - mean) / std_dev) ** 4 for x in values) * n * (n + 1) / ((n - 1) * (n - 2) * (n - 3))
        kurtosis -= 3 * (n - 1) ** 2 / ((n - 2) * (n - 3))
        return kurtosis

    @staticmethod
    def moving_average(values: list[float], window_size: int) -> list[float]:
        """Calculate moving average with specified window size."""
        if window_size <= 0 or window_size > len(values):
            return values.copy()

        moving_avg = []
        for i in range(len(values) - window_size + 1):
            window = values[i:i + window_size]
            moving_avg.append(sum(window) / window_size)

        return moving_avg

    @staticmethod
    def exponential_smoothing(values: list[float], alpha: float = 0.3) -> list[float]:
        """Apply exponential smoothing to the data."""
        if not values or alpha <= 0 or alpha > 1:
            return values.copy()

        smoothed = [values[0]]
        for i in range(1, len(values)):
            smoothed_value = alpha * values[i] + (1 - alpha) * smoothed[i - 1]
            smoothed.append(smoothed_value)

        return smoothed
