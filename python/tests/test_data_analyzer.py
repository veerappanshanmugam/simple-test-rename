"""Tests for the DataAnalyzer class."""

import csv
import json
import os
from datetime import datetime

import pytest

from data_analyzer import DataAnalyzer, DataSet


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def analyzer():
    """A fresh DataAnalyzer instance."""
    return DataAnalyzer()


@pytest.fixture
def analyzer_with_datasets():
    """DataAnalyzer pre-loaded with two small datasets."""
    a = DataAnalyzer()
    ds1 = DataSet("ds1")
    ds1.add_multiple_values([10, 20, 30, 40, 50])
    ds2 = DataSet("ds2")
    ds2.add_multiple_values([15, 25, 35, 45, 55])
    a.add_dataset("first", ds1)
    a.add_dataset("second", ds2)
    return a


# ===========================================================================
# Tests
# ===========================================================================


class TestAddDataset:

    def test_add_dataset(self, analyzer):
        ds = DataSet("original_name")
        analyzer.add_dataset("new_name", ds)
        assert "new_name" in analyzer.datasets
        assert ds.name == "new_name"

    def test_add_multiple_datasets(self, analyzer):
        for i in range(5):
            ds = DataSet(f"ds{i}")
            ds.add_data_point(float(i))
            analyzer.add_dataset(f"ds{i}", ds)
        assert len(analyzer.datasets) == 5


class TestCreateDatasetFromCSV:

    def test_create_dataset_from_csv(self, analyzer, tmp_path):
        csv_file = tmp_path / "data.csv"
        csv_file.write_text("value,timestamp\n1.0,2024-01-01\n2.0,2024-01-02\n3.0,2024-01-03\n")
        analyzer.create_dataset_from_csv("csv_ds", str(csv_file), "value", "timestamp")
        assert "csv_ds" in analyzer.datasets
        assert len(analyzer.datasets["csv_ds"].data_points) == 3
        assert analyzer.datasets["csv_ds"].get_values() == [1.0, 2.0, 3.0]

    def test_create_dataset_from_csv_no_timestamp_column(self, analyzer, tmp_path):
        csv_file = tmp_path / "data.csv"
        csv_file.write_text("value\n10\n20\n30\n")
        analyzer.create_dataset_from_csv("no_ts", str(csv_file), "value")
        assert "no_ts" in analyzer.datasets
        assert len(analyzer.datasets["no_ts"].data_points) == 3

    def test_create_dataset_from_csv_file_not_found(self, analyzer, capsys):
        analyzer.create_dataset_from_csv("missing", "/nonexistent/file.csv", "value")
        captured = capsys.readouterr()
        assert "not found" in captured.out
        assert "missing" not in analyzer.datasets

    def test_create_dataset_from_csv_missing_column(self, analyzer, tmp_path, capsys):
        csv_file = tmp_path / "data.csv"
        csv_file.write_text("a,b\n1,2\n3,4\n")
        analyzer.create_dataset_from_csv("bad_col", str(csv_file), "nonexistent_col")
        captured = capsys.readouterr()
        assert "not found in CSV" in captured.out
        assert "bad_col" not in analyzer.datasets


class TestGenerateSampleData:

    def test_generate_normal(self, analyzer):
        analyzer.generate_sample_data("normal", size=50, distribution="normal")
        assert "normal" in analyzer.datasets
        assert len(analyzer.datasets["normal"].data_points) == 50

    def test_generate_uniform(self, analyzer):
        analyzer.generate_sample_data("uniform", size=40, distribution="uniform")
        assert "uniform" in analyzer.datasets
        assert len(analyzer.datasets["uniform"].data_points) == 40

    def test_generate_exponential(self, analyzer):
        analyzer.generate_sample_data("expo", size=30, distribution="exponential")
        assert "expo" in analyzer.datasets
        assert len(analyzer.datasets["expo"].data_points) == 30


class TestCompareDatasets:

    def test_compare_datasets(self, analyzer_with_datasets):
        result = analyzer_with_datasets.compare_datasets("first", "second")
        assert result["dataset1"] == "first"
        assert result["dataset2"] == "second"
        assert "stats_comparison" in result
        assert "correlation" in result
        # Both datasets have same length, so correlation should be computable
        assert result["correlation"] is not None

    def test_compare_datasets_stats_keys(self, analyzer_with_datasets):
        result = analyzer_with_datasets.compare_datasets("first", "second")
        comp = result["stats_comparison"]
        assert "mean" in comp
        assert "dataset1" in comp["mean"]
        assert "dataset2" in comp["mean"]
        assert "difference" in comp["mean"]
        assert "percent_change" in comp["mean"]

    def test_compare_datasets_nonexistent(self, analyzer):
        with pytest.raises(ValueError, match="not found"):
            analyzer.compare_datasets("a", "b")

    def test_compare_datasets_one_missing(self, analyzer):
        ds = DataSet("only")
        ds.add_multiple_values([1, 2, 3])
        analyzer.add_dataset("only", ds)
        with pytest.raises(ValueError):
            analyzer.compare_datasets("only", "nonexistent")


class TestExportAnalysisReport:

    def test_export_analysis_report(self, analyzer_with_datasets, tmp_path):
        report_file = tmp_path / "report.json"
        analyzer_with_datasets.export_analysis_report(str(report_file))
        assert report_file.exists()

        with open(report_file) as f:
            report = json.load(f)

        assert "datasets" in report
        assert "first" in report["datasets"]
        assert "second" in report["datasets"]
        assert "statistics" in report["datasets"]["first"]
        assert "outlier_count" in report["datasets"]["first"]
        assert "data_point_count" in report["datasets"]["first"]

    def test_export_analysis_report_empty_analyzer(self, analyzer, tmp_path):
        report_file = tmp_path / "empty_report.json"
        analyzer.export_analysis_report(str(report_file))
        assert report_file.exists()
        with open(report_file) as f:
            report = json.load(f)
        assert report["datasets"] == {}


class TestPrintSummary:

    def test_print_summary_with_data(self, analyzer_with_datasets, capsys):
        analyzer_with_datasets.print_summary()
        captured = capsys.readouterr()
        assert "DATA ANALYZER SUMMARY" in captured.out
        assert "first" in captured.out
        assert "Mean" in captured.out

    def test_print_summary_empty(self, analyzer, capsys):
        analyzer.print_summary()
        captured = capsys.readouterr()
        assert "DATA ANALYZER SUMMARY" in captured.out
