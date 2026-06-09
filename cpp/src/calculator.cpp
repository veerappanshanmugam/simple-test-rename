#include "calculator.h"

#include <format>
#include <iomanip>
#include <iostream>

// ── Operations returning std::expected ───────────────────────────────

std::expected<double, std::string> Calculator::divide(double a, double b) {
    if (b == 0) {
        return std::unexpected("Division by zero");
    }
    double result = a / b;
    history.push_back(result);
    return result;
}

std::expected<double, std::string> Calculator::squareRoot(double value) {
    if (value < 0) {
        return std::unexpected("Cannot calculate square root of negative number");
    }
    double result = std::sqrt(value);
    history.push_back(result);
    return result;
}

// ── Advanced operations ──────────────────────────────────────────────

double Calculator::power(double base, double exponent) {
    double result = std::pow(base, exponent);
    history.push_back(result);
    return result;
}

// ── Statistical functions (std::ranges) ──────────────────────────────

double Calculator::calculateMean(const std::vector<double>& numbers) {
    if (numbers.empty())
        return 0;

    double sum = std::ranges::fold_left(numbers, 0.0, std::plus<>{});
    return sum / static_cast<double>(numbers.size());
}

double Calculator::findMax(const std::vector<double>& numbers) {
    if (numbers.empty())
        return 0;
    return std::ranges::max(numbers);
}

double Calculator::findMin(const std::vector<double>& numbers) {
    if (numbers.empty())
        return 0;
    return std::ranges::min(numbers);
}

// ── History management ───────────────────────────────────────────────

void Calculator::printHistory() const {
    std::cout << "Calculation History:" << std::endl;
    for (size_t i = 0; i < history.size(); ++i) {
        std::cout << i + 1 << ": " << std::fixed << std::setprecision(2) << history[i] << std::endl;
    }
}

void Calculator::clearHistory() {
    history.clear();
    std::cout << "History cleared." << std::endl;
}

size_t Calculator::getHistorySize() const {
    return history.size();
}

const std::vector<double>& Calculator::getHistory() const {
    return history;
}
