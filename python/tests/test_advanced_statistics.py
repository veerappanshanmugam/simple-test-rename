import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from data_analyzer import AdvancedStatistics


class TestCalculateSkewness:
    def test_positive_skew_with_high_outlier(self):
        # Most values at 1, one extreme high value — positive skew
        result = AdvancedStatistics.calculate_skewness([1, 1, 1, 1, 100])
        assert result > 0

    def test_returns_float_for_symmetric_data(self):
        result = AdvancedStatistics.calculate_skewness([1.0, 2.0, 3.0])
        assert isinstance(result, float)

    def test_too_few_values_returns_zero(self):
        assert AdvancedStatistics.calculate_skewness([]) == 0.0
        assert AdvancedStatistics.calculate_skewness([1.0]) == 0.0
        assert AdvancedStatistics.calculate_skewness([1.0, 2.0]) == 0.0

    def test_constant_values_returns_zero(self):
        # std_dev == 0 → skewness == 0
        result = AdvancedStatistics.calculate_skewness([5.0, 5.0, 5.0])
        assert result == 0.0


class TestCalculateKurtosis:
    def test_returns_float_for_valid_data(self):
        result = AdvancedStatistics.calculate_kurtosis([1.0, 2.0, 3.0, 4.0, 5.0])
        assert isinstance(result, float)

    def test_too_few_values_returns_zero(self):
        assert AdvancedStatistics.calculate_kurtosis([1.0, 2.0, 3.0]) == 0.0

    def test_minimum_four_values(self):
        result = AdvancedStatistics.calculate_kurtosis([1.0, 2.0, 3.0, 4.0])
        assert isinstance(result, float)

    def test_constant_values_returns_zero(self):
        result = AdvancedStatistics.calculate_kurtosis([3.0, 3.0, 3.0, 3.0])
        assert result == 0.0


class TestMovingAverage:
    def test_window_3_on_five_values(self):
        result = AdvancedStatistics.moving_average([1.0, 2.0, 3.0, 4.0, 5.0], window_size=3)
        assert result == [2.0, 3.0, 4.0]

    def test_window_size_zero_returns_copy(self):
        values = [1.0, 2.0, 3.0]
        result = AdvancedStatistics.moving_average(values, window_size=0)
        assert result == values
        # Ensure it's a copy, not the same object
        assert result is not values

    def test_window_larger_than_list_returns_copy(self):
        values = [1.0, 2.0]
        result = AdvancedStatistics.moving_average(values, window_size=5)
        assert result == values

    def test_window_equals_length_returns_single_average(self):
        result = AdvancedStatistics.moving_average([2.0, 4.0, 6.0], window_size=3)
        assert result == [4.0]

    def test_window_1_returns_same_values(self):
        values = [1.0, 2.0, 3.0]
        result = AdvancedStatistics.moving_average(values, window_size=1)
        assert result == values


class TestExponentialSmoothing:
    def test_alpha_1_returns_original_values(self):
        # alpha=1: smoothed[i] = 1*values[i] + 0*smoothed[i-1] = values[i]
        values = [10.0, 20.0, 30.0]
        result = AdvancedStatistics.exponential_smoothing(values, alpha=1.0)
        assert result == [10.0, 20.0, 30.0]

    def test_empty_list_returns_empty(self):
        result = AdvancedStatistics.exponential_smoothing([], alpha=0.3)
        assert result == []

    def test_returns_same_length(self):
        values = [1.0, 2.0, 3.0, 4.0, 5.0]
        result = AdvancedStatistics.exponential_smoothing(values, alpha=0.5)
        assert len(result) == len(values)

    def test_first_value_unchanged(self):
        values = [42.0, 10.0, 10.0]
        result = AdvancedStatistics.exponential_smoothing(values, alpha=0.5)
        assert result[0] == 42.0

    def test_returns_list_of_floats(self):
        result = AdvancedStatistics.exponential_smoothing([1.0, 2.0, 3.0], alpha=0.3)
        assert isinstance(result, list)
        for v in result:
            assert isinstance(v, float)
