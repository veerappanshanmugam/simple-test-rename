#pragma once

#include <algorithm>
#include <cmath>
#include <expected>
#include <numeric>
#include <ranges>
#include <string>
#include <vector>

/**
 * Calculator - Modern C++23 calculator class
 *
 * Provides both pure static constexpr arithmetic methods and
 * instance methods that record results to history.
 */
class Calculator {
  private:
    std::vector<double> history;

  public:
    // ── Pure arithmetic (constexpr, static) ──────────────────────────
    static constexpr double add(double a, double b) { return a + b; }
    static constexpr double subtract(double a, double b) { return a - b; }
    static constexpr double multiply(double a, double b) { return a * b; }

    // ── Instance methods that delegate and record history ────────────
    double addToHistory(double a, double b) {
        double result = add(a, b);
        history.push_back(result);
        return result;
    }

    double subtractToHistory(double a, double b) {
        double result = subtract(a, b);
        history.push_back(result);
        return result;
    }

    double multiplyToHistory(double a, double b) {
        double result = multiply(a, b);
        history.push_back(result);
        return result;
    }

    // ── Operations returning std::expected ───────────────────────────
    std::expected<double, std::string> divide(double a, double b);
    std::expected<double, std::string> squareRoot(double value);

    // ── Advanced operations ──────────────────────────────────────────
    double power(double base, double exponent);

    // ── Statistical functions (std::ranges) ──────────────────────────
    double calculateMean(const std::vector<double>& numbers);
    double findMax(const std::vector<double>& numbers);
    double findMin(const std::vector<double>& numbers);

    // ── History management ───────────────────────────────────────────
    void printHistory() const;
    void clearHistory();
    [[nodiscard]] size_t getHistorySize() const;
    [[nodiscard]] const std::vector<double>& getHistory() const;
};
