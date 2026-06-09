#pragma once

#include <vector>
#include <cmath>
#include <algorithm>
#include <optional>
#include <numeric>
#include <iostream>
#include <iomanip>

/**
 * Simple Calculator - Basic mathematical operations
 * Demonstrates C++17 features including:
 * - Classes and methods
 * - STL containers
 * - Mathematical functions
 * - std::optional for error-free return types
 * - [[nodiscard]] attribute
 */

class Calculator {
private:
    std::vector<double> history;

public:
    // Basic arithmetic operations
    [[nodiscard]] double add(double a, double b) {
        double result = a + b;
        history.push_back(result);
        return result;
    }

    [[nodiscard]] double subtract(double a, double b) {
        double result = a - b;
        history.push_back(result);
        return result;
    }

    [[nodiscard]] double multiply(double a, double b) {
        double result = a * b;
        history.push_back(result);
        return result;
    }

    [[nodiscard]] std::optional<double> divide(double a, double b) {
        if (b == 0) {
            return std::nullopt;
        }
        double result = a / b;
        history.push_back(result);
        return result;
    }

    // Advanced operations
    [[nodiscard]] double power(double base, double exponent) {
        double result = std::pow(base, exponent);
        history.push_back(result);
        return result;
    }

    [[nodiscard]] std::optional<double> squareRoot(double value) {
        if (value < 0) {
            return std::nullopt;
        }
        double result = std::sqrt(value);
        history.push_back(result);
        return result;
    }

    // Statistical functions
    [[nodiscard]] double calculateMean(const std::vector<double>& numbers) {
        if (numbers.empty()) return 0;

        double sum = 0;
        for (double num : numbers) {
            sum += num;
        }
        return sum / numbers.size();
    }

    [[nodiscard]] double findMax(const std::vector<double>& numbers) {
        if (numbers.empty()) return 0;
        return *std::max_element(numbers.begin(), numbers.end());
    }

    [[nodiscard]] double findMin(const std::vector<double>& numbers) {
        if (numbers.empty()) return 0;
        return *std::min_element(numbers.begin(), numbers.end());
    }

    // History management
    void printHistory() const {
        std::cout << "Calculation History:" << std::endl;
        for (size_t i = 0; i < history.size(); ++i) {
            std::cout << i + 1 << ": " << std::fixed << std::setprecision(2)
                      << history[i] << std::endl;
        }
    }

    void clearHistory() {
        history.clear();
        std::cout << "History cleared." << std::endl;
    }

    [[nodiscard]] size_t getHistorySize() const {
        return history.size();
    }
};
