"""DataAnalyzer - Main analyzer class for managing multiple datasets."""

import csv
import json
import random
import statistics
from datetime import datetime, timedelta
from typing import Any

from .data_point import DataPoint
from .data_set import DataSet


class DataAnalyzer:
    """Main analyzer class for managing multiple datasets."""

    def __init__(self):
        self.datasets: dict[str, DataSet] = {}
        self.analysis_history: list[dict[str, Any]] = []

    def add_dataset(self, name: str, dataset: DataSet) -> None:
        """Add a dataset to the analyzer."""
        self.datasets[name] = dataset
        dataset.name = name

    def create_dataset_from_csv(self, name: str, filename: str,
                               value_column: str, timestamp_column: str | None = None) -> None:
        """Create a dataset from CSV file."""
        dataset = DataSet(name)

        try:
            with open(filename, 'r', newline='') as csvfile:
                reader = csv.DictReader(csvfile)

                for row in reader:
                    value = float(row[value_column])
                    timestamp = None

                    if timestamp_column and timestamp_column in row:
                        try:
                            timestamp = datetime.fromisoformat(row[timestamp_column])
                        except ValueError:
                            timestamp = datetime.now()

                    dataset.add_data_point(value, timestamp)

            self.add_dataset(name, dataset)

        except FileNotFoundError:
            print(f"Error: File '{filename}' not found.")
        except KeyError as e:
            print(f"Error: Column '{e}' not found in CSV file.")
        except ValueError as e:
            print(f"Error: Invalid data format - {e}")

    def generate_sample_data(self, name: str, size: int = 100,
                           distribution: str = 'normal') -> None:
        """Generate sample data for testing purposes."""
        dataset = DataSet(name)

        if distribution == 'normal':
            # Generate normal distribution data
            for i in range(size):
                value = random.gauss(50, 15)  # mean=50, std=15
                timestamp = datetime.now() - timedelta(days=size-i)
                dataset.add_data_point(value, timestamp)

        elif distribution == 'uniform':
            # Generate uniform distribution data
            for i in range(size):
                value = random.uniform(0, 100)
                timestamp = datetime.now() - timedelta(days=size-i)
                dataset.add_data_point(value, timestamp)

        elif distribution == 'exponential':
            # Generate exponential distribution data
            for i in range(size):
                value = random.expovariate(0.1)
                timestamp = datetime.now() - timedelta(days=size-i)
                dataset.add_data_point(value, timestamp)

        self.add_dataset(name, dataset)

    def compare_datasets(self, dataset1_name: str, dataset2_name: str) -> dict[str, Any]:
        """Compare statistics between two datasets."""
        if dataset1_name not in self.datasets or dataset2_name not in self.datasets:
            raise ValueError("One or both datasets not found")

        ds1 = self.datasets[dataset1_name]
        ds2 = self.datasets[dataset2_name]

        stats1 = ds1.calculate_statistics()
        stats2 = ds2.calculate_statistics()

        comparison = {
            'dataset1': dataset1_name,
            'dataset2': dataset2_name,
            'stats_comparison': {},
            'correlation': self._calculate_correlation(ds1, ds2)
        }

        for stat in stats1:
            if stat in stats2:
                comparison['stats_comparison'][stat] = {
                    'dataset1': stats1[stat],
                    'dataset2': stats2[stat],
                    'difference': stats2[stat] - stats1[stat],
                    'percent_change': ((stats2[stat] - stats1[stat]) / stats1[stat] * 100)
                                    if stats1[stat] != 0 else float('inf')
                }

        return comparison

    def _calculate_correlation(self, ds1: DataSet, ds2: DataSet) -> float | None:
        """Calculate correlation coefficient between two datasets."""
        values1 = ds1.get_values()
        values2 = ds2.get_values()

        if len(values1) != len(values2) or len(values1) < 2:
            return None

        try:
            return statistics.correlation(values1, values2)
        except (ValueError, statistics.StatisticsError):
            return None

    def export_analysis_report(self, filename: str) -> None:
        """Export comprehensive analysis report to JSON file."""
        report = {
            'timestamp': datetime.now().isoformat(),
            'datasets': {},
            'analysis_history': self.analysis_history
        }

        for name, dataset in self.datasets.items():
            stats = dataset.calculate_statistics()
            outliers = dataset.detect_outliers()

            report['datasets'][name] = {
                'statistics': stats,
                'outlier_count': len(outliers),
                'data_point_count': len(dataset.data_points),
                'outlier_values': [dp.value for dp in outliers[:10]]  # First 10 outliers
            }

        try:
            with open(filename, 'w') as f:
                json.dump(report, f, indent=2, default=str)
            print(f"Analysis report exported to {filename}")
        except Exception as e:
            print(f"Error exporting report: {e}")

    def print_summary(self) -> None:
        """Print a summary of all datasets and their key statistics."""
        print("=" * 60)
        print("DATA ANALYZER SUMMARY")
        print("=" * 60)

        for name, dataset in self.datasets.items():
            print(f"\nDataset: {name}")
            print("-" * 40)

            stats = dataset.calculate_statistics()
            if stats:
                print(f"Count: {stats['count']:.0f}")
                print(f"Mean: {stats['mean']:.2f}")
                print(f"Median: {stats['median']:.2f}")
                print(f"Std Dev: {stats['std_dev']:.2f}")
                print(f"Range: {stats['min']:.2f} to {stats['max']:.2f}")

                outliers = dataset.detect_outliers()
                print(f"Outliers: {len(outliers)}")
            else:
                print("No data points")


def main():
    """Demonstration of the data analyzer functionality."""
    analyzer = DataAnalyzer()

    # Generate sample datasets
    analyzer.generate_sample_data("Normal Distribution", 100, "normal")
    analyzer.generate_sample_data("Uniform Distribution", 80, "uniform")
    analyzer.generate_sample_data("Exponential Distribution", 60, "exponential")

    # Print summary
    analyzer.print_summary()

    # Compare datasets
    try:
        comparison = analyzer.compare_datasets("Normal Distribution", "Uniform Distribution")
        print(f"\nCorrelation between datasets: {comparison['correlation']:.4f}")
    except Exception as e:
        print(f"Error in comparison: {e}")

    # Export report
    analyzer.export_analysis_report("analysis_report.json")

    print("\nData analysis complete!")


def run_comprehensive_analysis():
    """Run a comprehensive analysis demonstration."""
    from .advanced_statistics import AdvancedStatistics
    from .data_visualizer import DataVisualizer
    from .time_series_analyzer import TimeSeriesAnalyzer

    print("=" * 80)
    print("COMPREHENSIVE DATA ANALYSIS DEMONSTRATION")
    print("=" * 80)

    # Create analyzer with multiple datasets
    analyzer = DataAnalyzer()

    # Generate different types of data
    analyzer.generate_sample_data("Stock Prices", 200, "normal")
    analyzer.generate_sample_data("Daily Temperature", 150, "uniform")
    analyzer.generate_sample_data("Website Traffic", 100, "exponential")

    # Perform advanced analysis
    for name, dataset in analyzer.datasets.items():
        print(f"\n{name} Analysis:")
        print("-" * 50)

        values = dataset.get_values()
        stats = dataset.calculate_statistics()

        # Basic statistics
        print(f"Count: {stats['count']}")
        print(f"Mean: {stats['mean']:.2f}")
        print(f"Std Dev: {stats['std_dev']:.2f}")

        # Advanced statistics
        adv_stats = AdvancedStatistics()
        skewness = adv_stats.calculate_skewness(values)
        kurtosis = adv_stats.calculate_kurtosis(values)

        print(f"Skewness: {skewness:.3f}")
        print(f"Kurtosis: {kurtosis:.3f}")

        # Time series analysis
        ts_analyzer = TimeSeriesAnalyzer(dataset)
        trend = ts_analyzer.detect_trend()
        print(f"Trend: {trend}")

        # Visualizations
        visualizer = DataVisualizer()
        visualizer.create_histogram(values[:50], bins=8)  # Limit for display
        visualizer.create_box_plot_ascii(values)

        # Moving averages
        moving_avg = adv_stats.moving_average(values, 10)
        print(f"10-period moving average (last 5): {moving_avg[-5:]}")

        print("\n" + "="*50)


if __name__ == "__main__":
    # Run main demonstration
    main()

    # Run comprehensive analysis
    run_comprehensive_analysis()
