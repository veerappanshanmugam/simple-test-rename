import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from datetime import datetime, timedelta

from data_analyzer import DataSet, TimeSeriesAnalyzer


def make_ts_dataset(values: list[float], base: datetime | None = None) -> DataSet:
    """Build a DataSet with one data point per day for each value."""
    if base is None:
        base = datetime(2024, 1, 1)
    ds = DataSet("ts_test")
    for i, v in enumerate(values):
        ds.add_data_point(v, base + timedelta(days=i))
    return ds


class TestDetectTrend:
    def test_increasing_series(self):
        # Clear upward slope — values grow by 10 each step, slope >> 0.1
        ds = make_ts_dataset([10.0, 20.0, 30.0, 40.0, 50.0])
        analyzer = TimeSeriesAnalyzer(ds)
        assert analyzer.detect_trend() == "increasing"

    def test_decreasing_series(self):
        # Clear downward slope
        ds = make_ts_dataset([50.0, 40.0, 30.0, 20.0, 10.0])
        analyzer = TimeSeriesAnalyzer(ds)
        assert analyzer.detect_trend() == "decreasing"

    def test_flat_series_returns_stable(self):
        # All identical values → slope == 0
        ds = make_ts_dataset([5.0, 5.0, 5.0, 5.0, 5.0])
        analyzer = TimeSeriesAnalyzer(ds)
        assert analyzer.detect_trend() == "stable"

    def test_single_point_returns_insufficient_data(self):
        ds = make_ts_dataset([42.0])
        analyzer = TimeSeriesAnalyzer(ds)
        assert analyzer.detect_trend() == "insufficient_data"

    def test_two_increasing_points(self):
        ds = make_ts_dataset([1.0, 100.0])
        analyzer = TimeSeriesAnalyzer(ds)
        assert analyzer.detect_trend() == "increasing"

    def test_two_decreasing_points(self):
        ds = make_ts_dataset([100.0, 1.0])
        analyzer = TimeSeriesAnalyzer(ds)
        assert analyzer.detect_trend() == "decreasing"

    def test_returns_string(self):
        ds = make_ts_dataset([1.0, 2.0, 3.0])
        analyzer = TimeSeriesAnalyzer(ds)
        result = analyzer.detect_trend()
        assert isinstance(result, str)
