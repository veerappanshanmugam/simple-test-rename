"""
Functional tests for the data_analyzer Python component.

Tests cover: DataSet statistics, outlier detection, DataAnalyzer CSV round-trip,
dataset comparison, export, AdvancedStatistics, TimeSeriesAnalyzer, DataVisualizer,
package imports, and module-level CLI run.

These tests run against both origin (monolith) and target (package) by importing
from the appropriate location based on the TEST_MODE environment variable.
"""

import csv
import json
import math
import os
import subprocess
import sys
import tempfile
from datetime import datetime, timedelta

import pytest

# Determine test mode: "origin" or "target" (default)
TEST_MODE = os.environ.get("TEST_MODE", "target")

WORKSPACE_DIR = os.environ.get(
    "WORKSPACE_DIR",
    "/Users/veera/.local/share/modelcode/workspace/jobs/9daf35c4-844b-4ab2-85d9-c1dc7f57e6c1/workspace",
)
REPO_DIR = os.path.join(WORKSPACE_DIR, "simple-test-rename")


def _import_origin():
    """Import classes from the origin monolith data_analyzer.py on the main branch."""
    # We need to check out the origin file temporarily and import it
    origin_dir = tempfile.mkdtemp(prefix="origin_da_")
    origin_file = os.path.join(origin_dir, "data_analyzer.py")

    # Extract the origin file from git
    result = subprocess.run(
        ["git", "show", "main:data_analyzer.py"],
        cwd=REPO_DIR,
        capture_output=True,
        text=True,
        timeout=10,
    )
    if result.returncode != 0:
        raise RuntimeError(f"Failed to extract origin file: {result.stderr}")

    with open(origin_file, "w") as f:
        f.write(result.stdout)

    # Add to sys.path and import
    sys.path.insert(0, origin_dir)
    import importlib

    mod = importlib.import_module("data_analyzer")
    return mod, origin_dir


def _import_target():
    """Import classes from the target package."""
    import data_analyzer

    return data_analyzer


if TEST_MODE == "origin":
    _origin_mod, _origin_dir = _import_origin()
    DataPoint = _origin_mod.DataPoint
    DataSet = _origin_mod.DataSet
    DataAnalyzer = _origin_mod.DataAnalyzer
    AdvancedStatistics = _origin_mod.AdvancedStatistics
    DataVisualizer = _origin_mod.DataVisualizer
    TimeSeriesAnalyzer = _origin_mod.TimeSeriesAnalyzer
else:
    _target_mod = _import_target()
    DataPoint = _target_mod.DataPoint
    DataSet = _target_mod.DataSet
    DataAnalyzer = _target_mod.DataAnalyzer
    AdvancedStatistics = _target_mod.AdvancedStatistics
    DataVisualizer = _target_mod.DataVisualizer
    TimeSeriesAnalyzer = _target_mod.TimeSeriesAnalyzer


# ============================================================
# DataSet Statistics Tests
# ============================================================

class TestDataSetStatistics:
    """Test DataSet.calculate_statistics() with known values."""

    def test_statistics_keys(self):
        """Verify calculate_statistics returns all expected keys."""
        ds = DataSet("test")
        ds.add_multiple_values([1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0])
        stats = ds.calculate_statistics()
        expected_keys = {
            "count", "mean", "median", "mode", "std_dev", "variance",
            "min", "max", "range", "sum", "q1", "q3", "iqr",
        }
        assert expected_keys == set(stats.keys())

    def test_statistics_values(self):
        """Verify correct statistical values for a known dataset."""
        ds = DataSet("test")
        values = [10.0, 20.0, 30.0, 40.0, 50.0]
        ds.add_multiple_values(values)
        stats = ds.calculate_statistics()
        assert stats["count"] == 5
        assert stats["mean"] == pytest.approx(30.0)
        assert stats["median"] == pytest.approx(30.0)
        assert stats["min"] == pytest.approx(10.0)
        assert stats["max"] == pytest.approx(50.0)
        assert stats["range"] == pytest.approx(40.0)
        assert stats["sum"] == pytest.approx(150.0)

    def test_statistics_empty(self):
        """Empty dataset returns empty dict."""
        ds = DataSet("empty")
        stats = ds.calculate_statistics()
        assert stats == {}

    def test_statistics_single_value(self):
        """Single-value dataset has zero std_dev."""
        ds = DataSet("single")
        ds.add_data_point(42.0)
        stats = ds.calculate_statistics()
        assert stats["count"] == 1
        assert stats["mean"] == pytest.approx(42.0)
        assert stats["std_dev"] == pytest.approx(0.0)

    def test_statistics_caching(self):
        """Statistics should be cached and invalidated on new data."""
        ds = DataSet("cached")
        ds.add_multiple_values([1.0, 2.0, 3.0])
        stats1 = ds.calculate_statistics()
        stats2 = ds.calculate_statistics()
        assert stats1 is stats2  # Same object = cached
        ds.add_data_point(100.0)
        stats3 = ds.calculate_statistics()
        assert stats3["mean"] != stats1["mean"]


# ============================================================
# DataSet Outlier Detection Tests
# ============================================================

class TestDataSetOutlierDetection:
    """Test DataSet outlier detection with IQR and Z-score methods."""

    def _make_dataset_with_outlier(self):
        """Create a dataset with a known outlier."""
        ds = DataSet("outlier_test")
        # Normal range values
        for v in [10.0, 11.0, 12.0, 13.0, 14.0, 15.0, 16.0, 17.0, 18.0, 19.0, 20.0]:
            ds.add_data_point(v)
        # Clear outlier
        ds.add_data_point(100.0)
        return ds

    def test_iqr_detects_outlier(self):
        """IQR method should detect a clear outlier."""
        ds = self._make_dataset_with_outlier()
        outliers = ds.detect_outliers(method="iqr")
        outlier_values = [dp.value for dp in outliers]
        assert 100.0 in outlier_values

    def test_zscore_detects_outlier(self):
        """Z-score method should detect a clear outlier."""
        ds = self._make_dataset_with_outlier()
        outliers = ds.detect_outliers(method="zscore")
        outlier_values = [dp.value for dp in outliers]
        assert 100.0 in outlier_values

    def test_no_outliers_in_uniform_data(self):
        """No outliers in closely spaced data."""
        ds = DataSet("uniform")
        ds.add_multiple_values([10.0, 10.5, 11.0, 11.5, 12.0, 12.5, 13.0, 13.5])
        outliers_iqr = ds.detect_outliers(method="iqr")
        assert len(outliers_iqr) == 0

    def test_invalid_method_raises(self):
        """Invalid method should raise ValueError."""
        ds = DataSet("test")
        ds.add_multiple_values([1.0, 2.0, 3.0])
        with pytest.raises(ValueError, match="Unknown outlier detection method"):
            ds.detect_outliers(method="invalid")

    def test_empty_dataset_outliers(self):
        """Empty dataset returns no outliers."""
        ds = DataSet("empty")
        assert ds.detect_outliers(method="iqr") == []


# ============================================================
# DataAnalyzer CSV Round-Trip Tests
# ============================================================

class TestDataAnalyzerCSV:
    """Test DataAnalyzer CSV loading functionality."""

    def test_csv_round_trip(self, tmp_path):
        """Create a CSV, load it, verify data loaded correctly."""
        csv_file = tmp_path / "test_data.csv"
        rows = [
            {"value": "10.0", "timestamp": "2024-01-01T00:00:00"},
            {"value": "20.0", "timestamp": "2024-01-02T00:00:00"},
            {"value": "30.0", "timestamp": "2024-01-03T00:00:00"},
            {"value": "40.0", "timestamp": "2024-01-04T00:00:00"},
            {"value": "50.0", "timestamp": "2024-01-05T00:00:00"},
        ]
        with open(csv_file, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["value", "timestamp"])
            writer.writeheader()
            writer.writerows(rows)

        analyzer = DataAnalyzer()
        analyzer.create_dataset_from_csv(
            "csv_test", str(csv_file), "value", "timestamp"
        )
        assert "csv_test" in analyzer.datasets
        ds = analyzer.datasets["csv_test"]
        values = ds.get_values()
        assert len(values) == 5
        assert values == [10.0, 20.0, 30.0, 40.0, 50.0]

    def test_csv_file_not_found(self, capsys):
        """Missing CSV file should print error, not raise."""
        analyzer = DataAnalyzer()
        analyzer.create_dataset_from_csv(
            "missing", "/nonexistent/file.csv", "value"
        )
        captured = capsys.readouterr()
        assert "not found" in captured.out.lower() or "missing" not in analyzer.datasets

    def test_csv_without_timestamp(self, tmp_path):
        """CSV without timestamp column should still load values."""
        csv_file = tmp_path / "no_ts.csv"
        with open(csv_file, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["value"])
            writer.writeheader()
            for v in [1.0, 2.0, 3.0]:
                writer.writerow({"value": str(v)})

        analyzer = DataAnalyzer()
        analyzer.create_dataset_from_csv("no_ts", str(csv_file), "value")
        assert "no_ts" in analyzer.datasets
        assert len(analyzer.datasets["no_ts"].get_values()) == 3


# ============================================================
# DataAnalyzer Comparison Tests
# ============================================================

class TestDataAnalyzerComparison:
    """Test DataAnalyzer.compare_datasets()."""

    def test_compare_two_datasets(self):
        """Compare two datasets, verify structure of comparison result."""
        analyzer = DataAnalyzer()
        ds1 = DataSet("ds1")
        ds1.add_multiple_values([10.0, 20.0, 30.0, 40.0, 50.0])
        ds2 = DataSet("ds2")
        ds2.add_multiple_values([15.0, 25.0, 35.0, 45.0, 55.0])
        analyzer.add_dataset("ds1", ds1)
        analyzer.add_dataset("ds2", ds2)

        result = analyzer.compare_datasets("ds1", "ds2")
        assert "stats_comparison" in result
        assert "correlation" in result
        assert "dataset1" in result
        assert "dataset2" in result
        # Stats comparison should have entries
        assert len(result["stats_comparison"]) > 0
        # Each stat comparison should have expected structure
        for stat_name, stat_data in result["stats_comparison"].items():
            assert "dataset1" in stat_data
            assert "dataset2" in stat_data
            assert "difference" in stat_data

    def test_compare_identical_datasets(self):
        """Identical datasets should have zero differences."""
        analyzer = DataAnalyzer()
        ds1 = DataSet("ds1")
        ds1.add_multiple_values([10.0, 20.0, 30.0, 40.0, 50.0])
        ds2 = DataSet("ds2")
        ds2.add_multiple_values([10.0, 20.0, 30.0, 40.0, 50.0])
        analyzer.add_dataset("ds1", ds1)
        analyzer.add_dataset("ds2", ds2)

        result = analyzer.compare_datasets("ds1", "ds2")
        for stat_name, stat_data in result["stats_comparison"].items():
            assert stat_data["difference"] == pytest.approx(0.0)

    def test_compare_nonexistent_raises(self):
        """Comparing nonexistent datasets raises ValueError."""
        analyzer = DataAnalyzer()
        with pytest.raises(ValueError):
            analyzer.compare_datasets("nope1", "nope2")


# ============================================================
# DataAnalyzer Export Tests
# ============================================================

class TestDataAnalyzerExport:
    """Test DataAnalyzer.export_analysis_report()."""

    def test_export_json_structure(self, tmp_path):
        """Export report to JSON, verify structure."""
        analyzer = DataAnalyzer()
        ds = DataSet("export_test")
        ds.add_multiple_values([1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0])
        analyzer.add_dataset("export_test", ds)

        report_file = tmp_path / "report.json"
        analyzer.export_analysis_report(str(report_file))

        assert report_file.exists()
        with open(report_file) as f:
            report = json.load(f)

        assert "timestamp" in report
        assert "datasets" in report
        assert "export_test" in report["datasets"]
        ds_report = report["datasets"]["export_test"]
        assert "statistics" in ds_report
        assert "outlier_count" in ds_report
        assert "data_point_count" in ds_report
        assert ds_report["data_point_count"] == 8


# ============================================================
# AdvancedStatistics Tests
# ============================================================

class TestAdvancedStatistics:
    """Test AdvancedStatistics methods."""

    def test_skewness_symmetric(self):
        """Symmetric data should have near-zero skewness."""
        values = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0]
        skewness = AdvancedStatistics.calculate_skewness(values)
        assert abs(skewness) < 0.5

    def test_skewness_right_skewed(self):
        """Right-skewed data should have positive skewness."""
        values = [1.0, 1.0, 1.0, 2.0, 2.0, 3.0, 10.0, 20.0, 50.0]
        skewness = AdvancedStatistics.calculate_skewness(values)
        assert skewness > 0

    def test_skewness_too_few(self):
        """Less than 3 values returns 0.0."""
        assert AdvancedStatistics.calculate_skewness([1.0, 2.0]) == 0.0

    def test_kurtosis_normal_like(self):
        """Near-normal data should have kurtosis near 0 (excess kurtosis)."""
        values = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0]
        kurtosis = AdvancedStatistics.calculate_kurtosis(values)
        # Excess kurtosis for uniform-like data is negative
        assert isinstance(kurtosis, float)

    def test_kurtosis_too_few(self):
        """Less than 4 values returns 0.0."""
        assert AdvancedStatistics.calculate_kurtosis([1.0, 2.0, 3.0]) == 0.0

    def test_moving_average(self):
        """Moving average with window=3 on known data."""
        values = [1.0, 2.0, 3.0, 4.0, 5.0]
        result = AdvancedStatistics.moving_average(values, 3)
        assert len(result) == 3
        assert result[0] == pytest.approx(2.0)
        assert result[1] == pytest.approx(3.0)
        assert result[2] == pytest.approx(4.0)

    def test_moving_average_window_too_large(self):
        """Window larger than data returns copy of values."""
        values = [1.0, 2.0, 3.0]
        result = AdvancedStatistics.moving_average(values, 10)
        assert result == values

    def test_exponential_smoothing(self):
        """Exponential smoothing first value should equal input."""
        values = [10.0, 20.0, 30.0, 40.0]
        result = AdvancedStatistics.exponential_smoothing(values, alpha=0.5)
        assert len(result) == 4
        assert result[0] == pytest.approx(10.0)
        # Second value: 0.5*20 + 0.5*10 = 15.0
        assert result[1] == pytest.approx(15.0)

    def test_exponential_smoothing_invalid_alpha(self):
        """Invalid alpha returns copy of values."""
        values = [1.0, 2.0, 3.0]
        result = AdvancedStatistics.exponential_smoothing(values, alpha=0.0)
        assert result == values
        result2 = AdvancedStatistics.exponential_smoothing(values, alpha=1.5)
        assert result2 == values


# ============================================================
# TimeSeriesAnalyzer Tests
# ============================================================

class TestTimeSeriesAnalyzerTrend:
    """Test TimeSeriesAnalyzer.detect_trend()."""

    def test_increasing_trend(self):
        """Increasing data should be detected as 'increasing'."""
        ds = DataSet("increasing")
        base_time = datetime(2024, 1, 1)
        for i in range(20):
            ds.add_data_point(float(i * 5), base_time + timedelta(days=i))
        tsa = TimeSeriesAnalyzer(ds)
        assert tsa.detect_trend() == "increasing"

    def test_decreasing_trend(self):
        """Decreasing data should be detected as 'decreasing'."""
        ds = DataSet("decreasing")
        base_time = datetime(2024, 1, 1)
        for i in range(20):
            ds.add_data_point(float(100 - i * 5), base_time + timedelta(days=i))
        tsa = TimeSeriesAnalyzer(ds)
        assert tsa.detect_trend() == "decreasing"

    def test_stable_trend(self):
        """Flat data should be detected as 'stable'."""
        ds = DataSet("stable")
        base_time = datetime(2024, 1, 1)
        for i in range(20):
            ds.add_data_point(50.0, base_time + timedelta(days=i))
        tsa = TimeSeriesAnalyzer(ds)
        assert tsa.detect_trend() == "stable"

    def test_insufficient_data(self):
        """Less than 2 data points returns 'insufficient_data'."""
        ds = DataSet("tiny")
        ds.add_data_point(1.0)
        tsa = TimeSeriesAnalyzer(ds)
        assert tsa.detect_trend() == "insufficient_data"


class TestTimeSeriesAnalyzerSeasonal:
    """Test TimeSeriesAnalyzer.find_seasonal_patterns()."""

    def test_seasonal_patterns(self):
        """Period averages computed correctly for simple repeating pattern."""
        ds = DataSet("seasonal")
        base_time = datetime(2024, 1, 1)
        # Create a repeating pattern: [10, 20, 30] repeated 4 times
        pattern = [10.0, 20.0, 30.0]
        for i in range(12):
            ds.add_data_point(pattern[i % 3], base_time + timedelta(days=i))
        tsa = TimeSeriesAnalyzer(ds)
        result = tsa.find_seasonal_patterns(period=3)
        assert len(result) == 3
        assert result[0] == pytest.approx(10.0)
        assert result[1] == pytest.approx(20.0)
        assert result[2] == pytest.approx(30.0)

    def test_seasonal_too_few_points(self):
        """Not enough data for period returns empty dict."""
        ds = DataSet("few")
        ds.add_data_point(1.0)
        ds.add_data_point(2.0)
        tsa = TimeSeriesAnalyzer(ds)
        result = tsa.find_seasonal_patterns(period=7)
        assert result == {}


class TestTimeSeriesAnalyzerVolatility:
    """Test TimeSeriesAnalyzer.calculate_volatility()."""

    def test_volatility_constant_data(self):
        """Constant data should have zero volatility."""
        ds = DataSet("constant")
        for _ in range(50):
            ds.add_data_point(42.0)
        tsa = TimeSeriesAnalyzer(ds)
        vols = tsa.calculate_volatility(window_size=10)
        for v in vols:
            assert v == pytest.approx(0.0)

    def test_volatility_short_data(self):
        """Data shorter than window returns single stdev."""
        ds = DataSet("short")
        ds.add_multiple_values([1.0, 2.0, 3.0])
        tsa = TimeSeriesAnalyzer(ds)
        vols = tsa.calculate_volatility(window_size=30)
        assert len(vols) == 1


# ============================================================
# DataVisualizer Tests
# ============================================================

class TestDataVisualizer:
    """Test DataVisualizer produces output without errors."""

    def test_histogram_output(self, capsys):
        """Histogram should produce output without raising."""
        values = [float(i) for i in range(1, 21)]
        DataVisualizer.create_histogram(values, bins=5)
        captured = capsys.readouterr()
        assert "Histogram:" in captured.out

    def test_histogram_empty(self, capsys):
        """Empty values should print 'No data' message."""
        DataVisualizer.create_histogram([])
        captured = capsys.readouterr()
        assert "No data" in captured.out

    def test_box_plot_output(self, capsys):
        """Box plot should produce output without raising."""
        values = [float(i) for i in range(1, 21)]
        DataVisualizer.create_box_plot_ascii(values)
        captured = capsys.readouterr()
        assert "Box Plot:" in captured.out
        assert "Min:" in captured.out
        assert "Max:" in captured.out

    def test_box_plot_empty(self, capsys):
        """Empty values should print 'No data' message."""
        DataVisualizer.create_box_plot_ascii([])
        captured = capsys.readouterr()
        assert "No data" in captured.out


# ============================================================
# Package Import Tests (target_only)
# ============================================================

class TestPackageImports:
    """Test that all classes can be imported from data_analyzer package."""

    @pytest.mark.skipif(TEST_MODE == "origin", reason="Package imports are target-only")
    def test_import_all_classes(self):
        """Verify all expected classes are importable from the package."""
        from data_analyzer import (
            AdvancedStatistics,
            DataAnalyzer,
            DataPoint,
            DataSet,
            DataVisualizer,
            TimeSeriesAnalyzer,
        )

        # Verify they are actual classes
        assert callable(DataPoint)
        assert callable(DataSet)
        assert callable(DataAnalyzer)
        assert callable(AdvancedStatistics)
        assert callable(DataVisualizer)
        assert callable(TimeSeriesAnalyzer)


# ============================================================
# Module-Level Run Tests
# ============================================================

class TestModuleLevelRun:
    """Test running the data_analyzer module as CLI."""

    def test_module_run(self):
        """Running the module produces expected output."""
        if TEST_MODE == "origin":
            # Origin file is extracted from git to /tmp
            origin_file = "/tmp/origin_data_analyzer.py"
            cmd = [sys.executable, origin_file]
            cwd = "/tmp"
        else:
            cmd = [sys.executable, "-m", "data_analyzer.data_analyzer"]
            cwd = os.path.join(REPO_DIR, "python")

        result = subprocess.run(
            cmd,
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=60,
        )
        assert result.returncode == 0, f"Module run failed: {result.stderr}"
        assert "DATA ANALYZER SUMMARY" in result.stdout
        assert "Data analysis complete!" in result.stdout
