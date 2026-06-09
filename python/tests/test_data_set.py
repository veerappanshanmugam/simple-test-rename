"""Tests for DataPoint and DataSet classes."""

import math
from datetime import datetime, timedelta

import pytest

from data_analyzer import DataPoint, DataSet


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def empty_dataset():
    """An empty DataSet."""
    return DataSet("empty")


@pytest.fixture
def small_dataset():
    """A DataSet with a handful of known values."""
    ds = DataSet("small")
    ds.add_multiple_values([10, 20, 30, 40, 50])
    return ds


@pytest.fixture
def dataset_with_outliers():
    """A DataSet containing clear outliers."""
    ds = DataSet("outliers")
    values = [10, 12, 11, 13, 12, 14, 10, 100, -50]
    ds.add_multiple_values(values)
    return ds


@pytest.fixture
def dated_dataset():
    """A DataSet with explicit timestamps spanning several days."""
    ds = DataSet("dated")
    base = datetime(2024, 1, 1)
    for i in range(10):
        ds.add_data_point(float(i), base + timedelta(days=i))
    return ds


# ===========================================================================
# DataPoint tests
# ===========================================================================


class TestDataPoint:
    """Tests for the DataPoint class."""

    def test_construction_with_value_only(self):
        dp = DataPoint(42.0)
        assert dp.value == 42.0
        assert isinstance(dp.timestamp, datetime)

    def test_construction_with_timestamp(self):
        ts = datetime(2024, 6, 15, 12, 0, 0)
        dp = DataPoint(3.14, timestamp=ts)
        assert dp.value == 3.14
        assert dp.timestamp == ts

    def test_repr(self):
        ts = datetime(2024, 1, 1, 0, 0, 0)
        dp = DataPoint(5.0, timestamp=ts)
        r = repr(dp)
        assert "DataPoint" in r
        assert "5.0" in r

    def test_lt_comparison(self):
        a = DataPoint(1.0)
        b = DataPoint(2.0)
        assert a < b
        assert not b < a

    def test_lt_equal_values(self):
        a = DataPoint(5.0)
        b = DataPoint(5.0)
        assert not a < b
        assert not b < a


# ===========================================================================
# DataSet tests
# ===========================================================================


class TestDataSetBasics:
    """Basic DataSet operations."""

    def test_add_data_point(self, empty_dataset):
        empty_dataset.add_data_point(10.0)
        assert len(empty_dataset.data_points) == 1
        assert empty_dataset.data_points[0].value == 10.0

    def test_add_data_point_invalidates_cache(self, small_dataset):
        # Force cache to be populated
        small_dataset.calculate_statistics()
        assert small_dataset._cached_stats is not None
        # Adding a point should invalidate
        small_dataset.add_data_point(60.0)
        assert small_dataset._cached_stats is None

    def test_add_multiple_values(self, empty_dataset):
        empty_dataset.add_multiple_values([1, 2, 3, 4, 5])
        assert len(empty_dataset.data_points) == 5

    def test_get_values(self, small_dataset):
        assert small_dataset.get_values() == [10, 20, 30, 40, 50]


class TestDataSetStatistics:
    """Statistics calculation tests."""

    def test_statistics_empty_dataset(self, empty_dataset):
        assert empty_dataset.calculate_statistics() == {}

    def test_statistics_single_value(self):
        ds = DataSet("single")
        ds.add_data_point(7.0)
        stats = ds.calculate_statistics()
        assert stats["count"] == 1
        assert stats["mean"] == pytest.approx(7.0)
        assert stats["median"] == pytest.approx(7.0)
        assert stats["std_dev"] == pytest.approx(0.0)
        assert stats["variance"] == pytest.approx(0.0)
        assert stats["min"] == pytest.approx(7.0)
        assert stats["max"] == pytest.approx(7.0)
        assert stats["range"] == pytest.approx(0.0)
        assert stats["sum"] == pytest.approx(7.0)

    def test_statistics_known_values(self, small_dataset):
        stats = small_dataset.calculate_statistics()
        assert stats["count"] == 5
        assert stats["mean"] == pytest.approx(30.0)
        assert stats["median"] == pytest.approx(30.0)
        assert stats["min"] == pytest.approx(10.0)
        assert stats["max"] == pytest.approx(50.0)
        assert stats["range"] == pytest.approx(40.0)
        assert stats["sum"] == pytest.approx(150.0)
        # q1, q3, iqr
        assert "q1" in stats
        assert "q3" in stats
        assert "iqr" in stats
        assert stats["iqr"] == pytest.approx(stats["q3"] - stats["q1"])

    def test_statistics_caching(self, small_dataset):
        first = small_dataset.calculate_statistics()
        second = small_dataset.calculate_statistics()
        assert first is second  # exact same dict object from cache

    def test_statistics_variance_and_stddev(self):
        ds = DataSet("var")
        ds.add_multiple_values([2, 4, 4, 4, 5, 5, 7, 9])
        stats = ds.calculate_statistics()
        import statistics as stdlib_stats
        assert stats["std_dev"] == pytest.approx(stdlib_stats.stdev([2, 4, 4, 4, 5, 5, 7, 9]))
        assert stats["variance"] == pytest.approx(stdlib_stats.variance([2, 4, 4, 4, 5, 5, 7, 9]))


class TestDataSetOutliers:
    """Outlier detection tests."""

    def test_detect_outliers_iqr(self, dataset_with_outliers):
        outliers = dataset_with_outliers.detect_outliers(method="iqr")
        outlier_values = [dp.value for dp in outliers]
        # 100 and -50 should be outliers
        assert 100 in outlier_values
        assert -50 in outlier_values

    def test_detect_outliers_zscore(self, dataset_with_outliers):
        outliers = dataset_with_outliers.detect_outliers(method="zscore")
        outlier_values = [dp.value for dp in outliers]
        # At least one extreme value should be detected
        assert any(v in outlier_values for v in [100, -50])

    def test_detect_outliers_unknown_method(self, small_dataset):
        with pytest.raises(ValueError, match="Unknown outlier detection method"):
            small_dataset.detect_outliers(method="magic")

    def test_detect_outliers_empty_dataset(self, empty_dataset):
        assert empty_dataset.detect_outliers(method="iqr") == []

    def test_detect_outliers_zscore_empty_dataset(self, empty_dataset):
        assert empty_dataset.detect_outliers(method="zscore") == []


class TestDataSetFilterAndTransform:
    """Filter and transform tests."""

    def test_filter_by_date_range(self, dated_dataset):
        start = datetime(2024, 1, 3)
        end = datetime(2024, 1, 7)
        filtered = dated_dataset.filter_by_date_range(start, end)
        values = filtered.get_values()
        # Days 2, 3, 4, 5, 6 (indices into 0-based values match day offsets)
        assert all(start <= dp.timestamp <= end for dp in filtered.data_points)
        assert len(values) == 5  # days 2..6 inclusive

    def test_filter_by_date_range_no_match(self, dated_dataset):
        start = datetime(2025, 1, 1)
        end = datetime(2025, 12, 31)
        filtered = dated_dataset.filter_by_date_range(start, end)
        assert len(filtered.data_points) == 0

    def test_transform_log(self):
        ds = DataSet("log_test")
        ds.add_multiple_values([1, math.e, math.e**2])
        transformed = ds.transform_values("log")
        vals = transformed.get_values()
        assert len(vals) == 3
        assert vals[0] == pytest.approx(0.0)
        assert vals[1] == pytest.approx(1.0)
        assert vals[2] == pytest.approx(2.0)

    def test_transform_log_skips_non_positive(self):
        ds = DataSet("log_skip")
        ds.add_multiple_values([-5, 0, 1, 10])
        transformed = ds.transform_values("log")
        # -5 and 0 should be skipped
        assert len(transformed.data_points) == 2

    def test_transform_sqrt(self):
        ds = DataSet("sqrt_test")
        ds.add_multiple_values([0, 4, 9, 16])
        transformed = ds.transform_values("sqrt")
        vals = transformed.get_values()
        assert vals == pytest.approx([0.0, 2.0, 3.0, 4.0])

    def test_transform_sqrt_skips_negative(self):
        ds = DataSet("sqrt_neg")
        ds.add_multiple_values([-1, 4, 9])
        transformed = ds.transform_values("sqrt")
        assert len(transformed.data_points) == 2

    def test_transform_square(self):
        ds = DataSet("sq")
        ds.add_multiple_values([2, 3, -4])
        transformed = ds.transform_values("square")
        vals = transformed.get_values()
        assert vals == pytest.approx([4.0, 9.0, 16.0])

    def test_transform_normalize(self):
        ds = DataSet("norm")
        ds.add_multiple_values([10, 20, 30, 40, 50])
        transformed = ds.transform_values("normalize")
        vals = transformed.get_values()
        # Normalized values should have mean ~0
        assert sum(vals) / len(vals) == pytest.approx(0.0, abs=1e-10)
