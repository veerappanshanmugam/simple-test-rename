"""DataVisualizer - Simple text-based data visualization tools."""

import statistics


class DataVisualizer:
    """Simple text-based data visualization tools."""

    @staticmethod
    def create_histogram(values: list[float], bins: int = 10) -> None:
        """Create a simple text-based histogram."""
        if not values:
            print("No data to visualize")
            return

        min_val, max_val = min(values), max(values)
        bin_width = (max_val - min_val) / bins

        bin_counts = [0] * bins
        for value in values:
            bin_index = min(int((value - min_val) / bin_width), bins - 1)
            bin_counts[bin_index] += 1

        max_count = max(bin_counts) if bin_counts else 1
        scale = 50 / max_count  # Scale to 50 characters max

        print("\nHistogram:")
        print("-" * 60)
        for i in range(bins):
            bin_start = min_val + i * bin_width
            bin_end = bin_start + bin_width
            bar_length = int(bin_counts[i] * scale)
            bar = "█" * bar_length

            print(f"{bin_start:6.1f}-{bin_end:6.1f} |{bar:<50} ({bin_counts[i]})")

    @staticmethod
    def create_box_plot_ascii(values: list[float]) -> None:
        """Create a simple ASCII box plot."""
        if not values:
            print("No data to visualize")
            return

        sorted_vals = sorted(values)
        n = len(sorted_vals)

        q1 = sorted_vals[n // 4]
        median = statistics.median(sorted_vals)
        q3 = sorted_vals[3 * n // 4]
        min_val, max_val = min(values), max(values)

        # Simple ASCII box plot
        print("\nBox Plot:")
        print("-" * 60)
        print(f"Min: {min_val:.2f}")
        print(f"Q1:  {q1:.2f}    ┌─────┐")
        print(f"Med: {median:.2f}    │  ●  │")
        print(f"Q3:  {q3:.2f}    └─────┘")
        print(f"Max: {max_val:.2f}")
