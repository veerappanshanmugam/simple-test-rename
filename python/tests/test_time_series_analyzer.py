"""Tests for the TimeSeriesAnalyzer class."""

from datetime import datetime, timedelta

import pytest

from data_analyzer import DataSet, TimeSeriesAnalyzer


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def increasing_dataset():
    """DataSet with monotonically increasing values."""
    ds = DataSet("increasing")
    base = datetime(2024, 1, 1)
    for i in range(20):
        ds.add_data_point(float(i * 10), base + timedelta(days=i))
    return ds


@pytest.fixture
def decreasing_dataset():
    """DataSet with monotonically decreasing values."""
    ds = DataSet("decreasing")
    base = datetime(2024, 1, 1)
    for i in range(20):
        ds.add_data_point(float(200 - i * 10), base + timedelta(days=i))
    return ds


@pytest.fixture
def constant_dataset():
    """DataSet with constant values (no trend)."""
    ds = DataSet("constant")
    base = datetime(2024, 1, 1)
    for i in range(20):
        ds.add_data_point(50.0, base + timedelta(days=i))
    return ds


@pytest.fixture
def small_dataset():
    """DataSet with one data point (insufficient for trend)."""
    ds = DataSet("tiny")
    ds.add_data_point(10.0, datetime(2024, 1, 1))
    return ds


@pytest.fixture
def seasonal_dataset():
    """DataSet with a repeating weekly pattern."""
    ds = DataSet("seasonal")
    base = datetime(2024, 1, 1)
    pattern = [10, 20, 30, 40, 50, 60, 70]  # Weekly pattern
    for week in range(4):
        for day, val in enumerate(pattern):
            ds.add_data_point(float(val), base + timedelta(days=week * 7 + day))
    return ds


# ===========================================================================
# detect_trend tests
# ===========================================================================


class TestDetectTrend:

    def test_increasing_trend(self, increasing_dataset):
        tsa = TimeSeriesAnalyzer(increasing_dataset)
        assert tsa.detect_trend() == "increasing"

    def test_decreasing_trend(self, decreasing_dataset):
        tsa = TimeSeriesAnalyzer(decreasing_dataset)
        assert tsa.detect_trend() == "decreasing"

    def test_stable_trend(self, constant_dataset):
        tsa = TimeSeriesAnalyzer(constant_dataset)
        result = tsa.detect_trend()
        assert result in ("stable", "no_trend")

    def test_insufficient_data(self, small_dataset):
        tsa = TimeSeriesAnalyzer(small_dataset)
        assert tsa.detect_trend() == "insufficient_data"

    def test_insufficient_data_empty(self):
        ds = DataSet("empty")
        tsa = TimeSeriesAnalyzer(ds)
        assert tsa.detect_trend() == "insufficient_data"


# ===========================================================================
# find_seasonal_patterns tests
# ===========================================================================


class TestFindSeasonalPatterns:

    def test_returns_period_averages(self, seasonal_dataset):
        tsa = TimeSeriesAnalyzer(seasonal_dataset)
        patterns = tsa.find_seasonal_patterns(period=7)
        assert len(patterns) == 7
        # Each period position should have the same value repeated 4 times,
        # so the average equals the original pattern value.
        assert patterns[0] == pytest.approx(10.0)
        assert patterns[6] == pytest.approx(70.0)

    def test_fewer_data_than_period_returns_empty(self):
        ds = DataSet("short")
        ds.add_multiple_values([1, 2, 3])
        tsa = TimeSeriesAnalyzer(ds)
        assert tsa.find_seasonal_patterns(period=10) == {}

    def test_period_equals_data_length(self):
        ds = DataSet("exact")
        ds.add_multiple_values([10, 20, 30])
        tsa = TimeSeriesAnalyzer(ds)
        patterns = tsa.find_seasonal_patterns(period=3)
        assert len(patterns) == 3
        assert patterns[0] == pytest.approx(10.0)
        assert patterns[1] == pytest.approx(20.0)
        assert patterns[2] == pytest.approx(30.0)


# ===========================================================================
# calculate_volatility tests
# ===========================================================================


class TestCalculateVolatility:

    def test_basic_rolling_volatility(self, increasing_dataset):
        tsa = TimeSeriesAnalyzer(increasing_dataset)
        vol = tsa.calculate_volatility(window_size=5)
        assert len(vol) == 20 - 5 + 1
        # All windows of a linearly increasing sequence have the same stdev
        assert all(v > 0 for v in vol)

    def test_fewer_values_than_window(self):
        ds = DataSet("small_vol")
        ds.add_multiple_values([10, 20, 30])
        tsa = TimeSeriesAnalyzer(ds)
        vol = tsa.calculate_volatility(window_size=10)
        assert len(vol) == 1
        assert vol[0] > 0

    def test_single_value_returns_zero(self):
        ds = DataSet("one")
        ds.add_data_point(5.0)
        tsa = TimeSeriesAnalyzer(ds)
        vol = tsa.calculate_volatility(window_size=10)
        assert vol == [0.0]

    def test_constant_values_zero_volatility(self, constant_dataset):
        tsa = TimeSeriesAnalyzer(constant_dataset)
        vol = tsa.calculate_volatility(window_size=5)
        assert all(v == pytest.approx(0.0) for v in vol)

    def test_two_values_fewer_than_window(self):
        ds = DataSet("two")
        ds.add_multiple_values([10, 20])
        tsa = TimeSeriesAnalyzer(ds)
        vol = tsa.calculate_volatility(window_size=5)
        # len(values) < window_size, len(values) > 1 => single stdev
        assert len(vol) == 1
        assert vol[0] > 0
