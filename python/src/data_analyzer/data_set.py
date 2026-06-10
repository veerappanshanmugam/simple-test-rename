"""DataSet - A collection of data points with analysis capabilities."""

import math
import statistics
from datetime import datetime

from .data_point import DataPoint


class DataSet:
    """A collection of data points with analysis capabilities."""

    def __init__(self, name: str = "Unnamed Dataset"):
        self.name = name
        self.data_points: list[DataPoint] = []
        self._cached_stats: dict[str, float] | None = None

    def add_data_point(self, value: float, timestamp: datetime | None = None) -> None:
        """Add a new data point to the dataset."""
        self.data_points.append(DataPoint(value, timestamp))
        self._cached_stats = None  # Invalidate cache

    def add_multiple_values(self, values: list[float]) -> None:
        """Add multiple values as data points."""
        for value in values:
            self.add_data_point(value)

    def get_values(self) -> list[float]:
        """Extract all values from data points."""
        return [dp.value for dp in self.data_points]

    def calculate_statistics(self) -> dict[str, float]:
        """Calculate comprehensive statistics for the dataset."""
        if not self.data_points:
            return {}

        if self._cached_stats is not None:
            return self._cached_stats

        values = self.get_values()

        stats = {
            'count': len(values),
            'mean': statistics.mean(values),
            'median': statistics.median(values),
            'mode': statistics.mode(values) if len(set(values)) < len(values) else values[0],
            'std_dev': statistics.stdev(values) if len(values) > 1 else 0.0,
            'variance': statistics.variance(values) if len(values) > 1 else 0.0,
            'min': min(values),
            'max': max(values),
            'range': max(values) - min(values),
            'sum': sum(values)
        }

        # Calculate percentiles
        sorted_values = sorted(values)
        n = len(sorted_values)
        stats['q1'] = sorted_values[n // 4] if n >= 4 else sorted_values[0]
        stats['q3'] = sorted_values[3 * n // 4] if n >= 4 else sorted_values[-1]
        stats['iqr'] = stats['q3'] - stats['q1']

        self._cached_stats = stats
        return stats

    def detect_outliers(self, method: str = 'iqr') -> list[DataPoint]:
        """Detect outliers using specified method."""
        if method == 'iqr':
            return self._detect_outliers_iqr()
        elif method == 'zscore':
            return self._detect_outliers_zscore()
        else:
            raise ValueError(f"Unknown outlier detection method: {method}")

    def _detect_outliers_iqr(self) -> list[DataPoint]:
        """Detect outliers using IQR method."""
        stats = self.calculate_statistics()
        if not stats:
            return []

        q1, q3 = stats['q1'], stats['q3']
        iqr = stats['iqr']
        lower_bound = q1 - 1.5 * iqr
        upper_bound = q3 + 1.5 * iqr

        return [dp for dp in self.data_points
                if dp.value < lower_bound or dp.value > upper_bound]

    def _detect_outliers_zscore(self, threshold: float = 2.0) -> list[DataPoint]:
        """Detect outliers using Z-score method."""
        stats = self.calculate_statistics()
        if not stats or stats['std_dev'] == 0:
            return []

        mean, std_dev = stats['mean'], stats['std_dev']
        outliers = []

        for dp in self.data_points:
            z_score = abs((dp.value - mean) / std_dev)
            if z_score > threshold:
                outliers.append(dp)

        return outliers

    def filter_by_date_range(self, start_date: datetime, end_date: datetime) -> 'DataSet':
        """Create a new dataset filtered by date range."""
        filtered_dataset = DataSet(f"{self.name} (filtered)")

        for dp in self.data_points:
            if start_date <= dp.timestamp <= end_date:
                filtered_dataset.data_points.append(dp)

        return filtered_dataset

    def transform_values(self, transformation: str) -> 'DataSet':
        """Apply mathematical transformation to values."""
        transformed_dataset = DataSet(f"{self.name} ({transformation})")

        for dp in self.data_points:
            if transformation == 'log':
                if dp.value > 0:
                    new_value = math.log(dp.value)
                    transformed_dataset.add_data_point(new_value, dp.timestamp)
            elif transformation == 'sqrt':
                if dp.value >= 0:
                    new_value = math.sqrt(dp.value)
                    transformed_dataset.add_data_point(new_value, dp.timestamp)
            elif transformation == 'square':
                new_value = dp.value ** 2
                transformed_dataset.add_data_point(new_value, dp.timestamp)
            elif transformation == 'normalize':
                stats = self.calculate_statistics()
                if stats['std_dev'] != 0:
                    new_value = (dp.value - stats['mean']) / stats['std_dev']
                    transformed_dataset.add_data_point(new_value, dp.timestamp)

        return transformed_dataset
