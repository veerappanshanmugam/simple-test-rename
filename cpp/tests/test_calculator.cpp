#include <gtest/gtest.h>
#include "../calculator.h"

// ──────────────────────────────────────────────
// Basic Arithmetic
// ──────────────────────────────────────────────

TEST(CalculatorTest, BasicArithmetic) {
    Calculator calc;
    EXPECT_DOUBLE_EQ(calc.add(3, 4), 7.0);
    EXPECT_DOUBLE_EQ(calc.subtract(10, 3), 7.0);
    EXPECT_DOUBLE_EQ(calc.multiply(3, 4), 12.0);
}

// ──────────────────────────────────────────────
// Division
// ──────────────────────────────────────────────

TEST(CalculatorTest, DivideValid) {
    Calculator calc;
    auto result = calc.divide(10, 2);
    ASSERT_TRUE(result.has_value());
    EXPECT_DOUBLE_EQ(*result, 5.0);
}

TEST(CalculatorTest, DivideByZero) {
    Calculator calc;
    auto result = calc.divide(10, 0);
    EXPECT_FALSE(result.has_value());
    EXPECT_EQ(result, std::nullopt);
}

// ──────────────────────────────────────────────
// Square Root
// ──────────────────────────────────────────────

TEST(CalculatorTest, SquareRootValid) {
    Calculator calc;
    auto result = calc.squareRoot(4.0);
    ASSERT_TRUE(result.has_value());
    EXPECT_DOUBLE_EQ(*result, 2.0);
}

TEST(CalculatorTest, SquareRootNegative) {
    Calculator calc;
    auto result = calc.squareRoot(-1.0);
    EXPECT_FALSE(result.has_value());
    EXPECT_EQ(result, std::nullopt);
}

// ──────────────────────────────────────────────
// Power
// ──────────────────────────────────────────────

TEST(CalculatorTest, Power) {
    Calculator calc;
    EXPECT_DOUBLE_EQ(calc.power(2, 10), 1024.0);
}

// ──────────────────────────────────────────────
// Statistical Functions
// ──────────────────────────────────────────────

TEST(CalculatorTest, CalculateMean) {
    Calculator calc;
    EXPECT_DOUBLE_EQ(calc.calculateMean({1, 2, 3, 4, 5}), 3.0);
}

TEST(CalculatorTest, FindMax) {
    Calculator calc;
    EXPECT_DOUBLE_EQ(calc.findMax({1, 5, 3}), 5.0);
}

TEST(CalculatorTest, FindMin) {
    Calculator calc;
    EXPECT_DOUBLE_EQ(calc.findMin({1, 5, 3}), 1.0);
}

// ──────────────────────────────────────────────
// History
// ──────────────────────────────────────────────

TEST(CalculatorTest, HistorySize) {
    Calculator calc;
    (void)calc.add(1, 2);
    (void)calc.subtract(10, 3);
    (void)calc.multiply(4, 5);
    EXPECT_EQ(calc.getHistorySize(), 3u);
}

TEST(CalculatorTest, HistorySizeNoErrorOps) {
    Calculator calc;
    // One successful operation
    (void)calc.add(1, 2);
    // Error operations must NOT increment history
    (void)calc.divide(1, 0);
    (void)calc.squareRoot(-1);
    EXPECT_EQ(calc.getHistorySize(), 1u);
}

// ──────────────────────────────────────────────
// Additional squareRoot / power cases
// ──────────────────────────────────────────────

TEST(CalculatorTest, SquareRootNine) {
    Calculator calc;
    auto result = calc.squareRoot(9.0);
    ASSERT_TRUE(result.has_value());
    EXPECT_DOUBLE_EQ(*result, 3.0);
}

TEST(CalculatorTest, SquareRootZero) {
    Calculator calc;
    auto result = calc.squareRoot(0.0);
    ASSERT_TRUE(result.has_value());
    EXPECT_DOUBLE_EQ(*result, 0.0);
}

TEST(CalculatorTest, PowerThreeCubed) {
    Calculator calc;
    EXPECT_DOUBLE_EQ(calc.power(3, 3), 27.0);
}
