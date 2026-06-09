"""Tests for the AdvancedStatistics class."""

import pytest

from data_analyzer import AdvancedStatistics


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def adv():
    """An AdvancedStatistics instance."""
    return AdvancedStatistics()


@pytest.fixture
def symmetric_values():
    """A symmetric distribution (mean-centered)."""
    return [-3.0, -2.0, -1.0, 0.0, 1.0, 2.0, 3.0]


@pytest.fixture
def right_skewed_values():
    """A right-skewed distribution."""
    return [1.0, 1.5, 2.0, 2.5, 3.0, 10.0, 20.0, 50.0]


# ===========================================================================
# Skewness tests
# ===========================================================================


class TestCalculateSkewness:

    def test_symmetric_near_zero(self, adv, symmetric_values):
        skew = adv.calculate_skewness(symmetric_values)
        assert skew == pytest.approx(0.0, abs=0.1)

    def test_right_skewed_positive(self, adv, right_skewed_values):
        skew = adv.calculate_skewness(right_skewed_values)
        assert skew > 0

    def test_fewer_than_3_returns_zero(self, adv):
        assert adv.calculate_skewness([1.0, 2.0]) == 0.0
        assert adv.calculate_skewness([1.0]) == 0.0
        assert adv.calculate_skewness([]) == 0.0

    def test_zero_std_dev_returns_zero(self, adv):
        assert adv.calculate_skewness([5.0, 5.0, 5.0, 5.0]) == 0.0


# ===========================================================================
# Kurtosis tests
# ===========================================================================


class TestCalculateKurtosis:

    def test_normal_distribution_near_zero(self, adv):
        # A large-ish sample from a known distribution; excess kurtosis
        # for a uniform is -1.2, for normal is 0. We just test it's finite.
        import random
        random.seed(42)
        values = [random.gauss(0, 1) for _ in range(500)]
        kurt = adv.calculate_kurtosis(values)
        # Excess kurtosis of normal should be near 0
        assert kurt == pytest.approx(0.0, abs=0.5)

    def test_fewer_than_4_returns_zero(self, adv):
        assert adv.calculate_kurtosis([1.0, 2.0, 3.0]) == 0.0
        assert adv.calculate_kurtosis([1.0]) == 0.0
        assert adv.calculate_kurtosis([]) == 0.0

    def test_zero_std_dev_returns_zero(self, adv):
        assert adv.calculate_kurtosis([3.0, 3.0, 3.0, 3.0, 3.0]) == 0.0


# ===========================================================================
# Moving average tests
# ===========================================================================


class TestMovingAverage:

    def test_basic_window(self, adv):
        values = [1, 2, 3, 4, 5]
        result = adv.moving_average(values, 3)
        assert result == pytest.approx([2.0, 3.0, 4.0])

    def test_result_length(self, adv):
        values = list(range(10))
        result = adv.moving_average(values, 4)
        assert len(result) == len(values) - 4 + 1

    def test_window_size_zero_returns_copy(self, adv):
        values = [1, 2, 3]
        result = adv.moving_average(values, 0)
        assert result == values
        assert result is not values

    def test_window_size_negative_returns_copy(self, adv):
        values = [1, 2, 3]
        result = adv.moving_average(values, -1)
        assert result == values

    def test_window_larger_than_data_returns_copy(self, adv):
        values = [1, 2, 3]
        result = adv.moving_average(values, 10)
        assert result == values

    def test_window_equals_length(self, adv):
        values = [2, 4, 6]
        result = adv.moving_average(values, 3)
        assert result == pytest.approx([4.0])


# ===========================================================================
# Exponential smoothing tests
# ===========================================================================


class TestExponentialSmoothing:

    def test_basic_smoothing(self, adv):
        values = [10, 20, 30, 40, 50]
        result = adv.exponential_smoothing(values, alpha=0.5)
        assert len(result) == len(values)
        # First value is preserved
        assert result[0] == 10

    def test_first_value_preserved(self, adv):
        values = [42, 1, 2, 3]
        result = adv.exponential_smoothing(values, alpha=0.3)
        assert result[0] == 42

    def test_alpha_zero_returns_copy(self, adv):
        values = [1, 2, 3]
        result = adv.exponential_smoothing(values, alpha=0)
        assert result == values

    def test_alpha_negative_returns_copy(self, adv):
        values = [1, 2, 3]
        result = adv.exponential_smoothing(values, alpha=-0.5)
        assert result == values

    def test_alpha_one_follows_data(self, adv):
        values = [10, 20, 30]
        result = adv.exponential_smoothing(values, alpha=1.0)
        assert result == pytest.approx(values)

    def test_empty_list_returns_copy(self, adv):
        result = adv.exponential_smoothing([], alpha=0.3)
        assert result == []
