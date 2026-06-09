import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from datetime import datetime, timedelta

from data_analyzer import DataSet, DataPoint


KNOWN_VALUES = [1.0, 2.0, 3.0, 4.0, 5.0, 100.0]


def make_dataset(values: list[float]) -> DataSet:
    ds = DataSet("test")
    ds.add_multiple_values(values)
    return ds


class TestCalculateStatistics:
    def test_mean(self):
        ds = make_dataset(KNOWN_VALUES)
        stats = ds.calculate_statistics()
        assert abs(stats['mean'] - (sum(KNOWN_VALUES) / len(KNOWN_VALUES))) < 1e-9

    def test_median(self):
        ds = make_dataset(KNOWN_VALUES)
        stats = ds.calculate_statistics()
        # sorted: [1,2,3,4,5,100] — median of 6 items = (3+4)/2 = 3.5
        assert stats['median'] == 3.5

    def test_std_dev(self):
        ds = make_dataset(KNOWN_VALUES)
        stats = ds.calculate_statistics()
        assert stats['std_dev'] > 0

    def test_min_max(self):
        ds = make_dataset(KNOWN_VALUES)
        stats = ds.calculate_statistics()
        assert stats['min'] == 1.0
        assert stats['max'] == 100.0

    def test_q1_q3(self):
        ds = make_dataset(KNOWN_VALUES)
        stats = ds.calculate_statistics()
        # sorted [1,2,3,4,5,100], n=6: q1 = index 1 = 2, q3 = index 4 = 5
        assert 'q1' in stats
        assert 'q3' in stats
        assert stats['q1'] < stats['q3']

    def test_empty_dataset_returns_empty_dict(self):
        ds = DataSet("empty")
        assert ds.calculate_statistics() == {}


class TestDetectOutliers:
    def test_iqr_finds_100_as_outlier(self):
        ds = make_dataset(KNOWN_VALUES)
        outliers = ds.detect_outliers(method='iqr')
        outlier_values = [dp.value for dp in outliers]
        assert 100.0 in outlier_values

    def test_zscore_finds_100_as_outlier(self):
        ds = make_dataset(KNOWN_VALUES)
        outliers = ds.detect_outliers(method='zscore')
        outlier_values = [dp.value for dp in outliers]
        assert 100.0 in outlier_values

    def test_empty_dataset_returns_empty_list_iqr(self):
        ds = DataSet("empty")
        assert ds.detect_outliers(method='iqr') == []

    def test_empty_dataset_returns_empty_list_zscore(self):
        ds = DataSet("empty")
        assert ds.detect_outliers(method='zscore') == []

    def test_returns_datapoint_instances(self):
        ds = make_dataset(KNOWN_VALUES)
        outliers = ds.detect_outliers(method='iqr')
        for item in outliers:
            assert isinstance(item, DataPoint)


class TestFilterByDateRange:
    def test_filter_returns_only_points_in_range(self):
        base = datetime(2024, 1, 1)
        ds = DataSet("dated")
        # Point inside range
        ds.add_data_point(10.0, base + timedelta(days=1))
        # Point outside range
        ds.add_data_point(20.0, base + timedelta(days=10))

        start = base
        end = base + timedelta(days=5)
        filtered = ds.filter_by_date_range(start, end)

        assert len(filtered.data_points) == 1
        assert filtered.data_points[0].value == 10.0

    def test_filter_returns_dataset_instance(self):
        base = datetime(2024, 1, 1)
        ds = DataSet("dated")
        ds.add_data_point(5.0, base)
        result = ds.filter_by_date_range(base - timedelta(days=1), base + timedelta(days=1))
        assert isinstance(result, DataSet)

    def test_filter_empty_range_returns_empty_dataset(self):
        base = datetime(2024, 1, 1)
        ds = DataSet("dated")
        ds.add_data_point(5.0, base + timedelta(days=100))
        start = base
        end = base + timedelta(days=1)
        filtered = ds.filter_by_date_range(start, end)
        assert len(filtered.data_points) == 0
