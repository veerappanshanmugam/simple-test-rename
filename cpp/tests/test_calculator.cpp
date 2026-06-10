#include "calculator.h"
#include <gtest/gtest.h>

#include <cmath>
#include <limits>
#include <vector>

// ── Test fixture ────────────────────────────────────────────────────────
class CalculatorTest : public ::testing::Test {
  protected:
    Calculator calc;
};

// ========================================================================
// 1. Static constexpr pure arithmetic
// ========================================================================

// --- add ---

TEST_F(CalculatorTest, AddPositiveNumbers) {
    EXPECT_DOUBLE_EQ(Calculator::add(2.0, 3.0), 5.0);
}

TEST_F(CalculatorTest, AddNegativeNumbers) {
    EXPECT_DOUBLE_EQ(Calculator::add(-2.0, -3.0), -5.0);
}

TEST_F(CalculatorTest, AddZeroOperands) {
    EXPECT_DOUBLE_EQ(Calculator::add(0.0, 0.0), 0.0);
    EXPECT_DOUBLE_EQ(Calculator::add(5.0, 0.0), 5.0);
    EXPECT_DOUBLE_EQ(Calculator::add(0.0, 5.0), 5.0);
}

TEST_F(CalculatorTest, AddLargeValues) {
    EXPECT_DOUBLE_EQ(Calculator::add(1e15, 1e15), 2e15);
}

TEST_F(CalculatorTest, AddMixedPositiveNegative) {
    EXPECT_DOUBLE_EQ(Calculator::add(-3.0, 5.0), 2.0);
    EXPECT_DOUBLE_EQ(Calculator::add(5.0, -3.0), 2.0);
}

// static_assert works because the methods are constexpr
static_assert(Calculator::add(1.0, 2.0) == 3.0, "constexpr add");

// --- subtract ---

TEST_F(CalculatorTest, SubtractPositiveNumbers) {
    EXPECT_DOUBLE_EQ(Calculator::subtract(5.0, 3.0), 2.0);
}

TEST_F(CalculatorTest, SubtractNegativeNumbers) {
    EXPECT_DOUBLE_EQ(Calculator::subtract(-5.0, -3.0), -2.0);
}

TEST_F(CalculatorTest, SubtractZeroOperands) {
    EXPECT_DOUBLE_EQ(Calculator::subtract(0.0, 0.0), 0.0);
    EXPECT_DOUBLE_EQ(Calculator::subtract(5.0, 0.0), 5.0);
    EXPECT_DOUBLE_EQ(Calculator::subtract(0.0, 5.0), -5.0);
}

TEST_F(CalculatorTest, SubtractLargeValues) {
    EXPECT_DOUBLE_EQ(Calculator::subtract(1e15, 1e14), 9e14);
}

TEST_F(CalculatorTest, SubtractMixedPositiveNegative) {
    EXPECT_DOUBLE_EQ(Calculator::subtract(-3.0, 5.0), -8.0);
    EXPECT_DOUBLE_EQ(Calculator::subtract(5.0, -3.0), 8.0);
}

static_assert(Calculator::subtract(5.0, 3.0) == 2.0, "constexpr subtract");

// --- multiply ---

TEST_F(CalculatorTest, MultiplyPositiveNumbers) {
    EXPECT_DOUBLE_EQ(Calculator::multiply(3.0, 4.0), 12.0);
}

TEST_F(CalculatorTest, MultiplyNegativeNumbers) {
    EXPECT_DOUBLE_EQ(Calculator::multiply(-3.0, -4.0), 12.0);
}

TEST_F(CalculatorTest, MultiplyZeroOperands) {
    EXPECT_DOUBLE_EQ(Calculator::multiply(0.0, 5.0), 0.0);
    EXPECT_DOUBLE_EQ(Calculator::multiply(5.0, 0.0), 0.0);
    EXPECT_DOUBLE_EQ(Calculator::multiply(0.0, 0.0), 0.0);
}

TEST_F(CalculatorTest, MultiplyLargeValues) {
    EXPECT_DOUBLE_EQ(Calculator::multiply(1e7, 1e7), 1e14);
}

TEST_F(CalculatorTest, MultiplyMixedPositiveNegative) {
    EXPECT_DOUBLE_EQ(Calculator::multiply(-3.0, 4.0), -12.0);
    EXPECT_DOUBLE_EQ(Calculator::multiply(3.0, -4.0), -12.0);
}

static_assert(Calculator::multiply(3.0, 4.0) == 12.0, "constexpr multiply");

// ========================================================================
// 2. Instance arithmetic with history
// ========================================================================

TEST_F(CalculatorTest, AddToHistoryReturnsCorrectValue) {
    EXPECT_DOUBLE_EQ(calc.addToHistory(2.0, 3.0), 5.0);
}

TEST_F(CalculatorTest, AddToHistoryRecordsToHistory) {
    calc.addToHistory(2.0, 3.0);
    EXPECT_EQ(calc.getHistorySize(), 1u);
    EXPECT_DOUBLE_EQ(calc.getHistory()[0], 5.0);
}

TEST_F(CalculatorTest, SubtractToHistoryReturnsCorrectValue) {
    EXPECT_DOUBLE_EQ(calc.subtractToHistory(10.0, 4.0), 6.0);
}

TEST_F(CalculatorTest, SubtractToHistoryRecordsToHistory) {
    calc.subtractToHistory(10.0, 4.0);
    EXPECT_EQ(calc.getHistorySize(), 1u);
    EXPECT_DOUBLE_EQ(calc.getHistory()[0], 6.0);
}

TEST_F(CalculatorTest, MultiplyToHistoryReturnsCorrectValue) {
    EXPECT_DOUBLE_EQ(calc.multiplyToHistory(3.0, 5.0), 15.0);
}

TEST_F(CalculatorTest, MultiplyToHistoryRecordsToHistory) {
    calc.multiplyToHistory(3.0, 5.0);
    EXPECT_EQ(calc.getHistorySize(), 1u);
    EXPECT_DOUBLE_EQ(calc.getHistory()[0], 15.0);
}

TEST_F(CalculatorTest, MultipleHistoryOperationsAccumulate) {
    calc.addToHistory(1.0, 2.0);
    calc.subtractToHistory(10.0, 5.0);
    calc.multiplyToHistory(3.0, 3.0);
    EXPECT_EQ(calc.getHistorySize(), 3u);
    EXPECT_DOUBLE_EQ(calc.getHistory()[0], 3.0);
    EXPECT_DOUBLE_EQ(calc.getHistory()[1], 5.0);
    EXPECT_DOUBLE_EQ(calc.getHistory()[2], 9.0);
}

// ========================================================================
// 3. divide() — returns std::expected<double, std::string>
// ========================================================================

TEST_F(CalculatorTest, DivideNormalDivision) {
    auto result = calc.divide(10.0, 2.0);
    ASSERT_TRUE(result.has_value());
    EXPECT_DOUBLE_EQ(result.value(), 5.0);
}

TEST_F(CalculatorTest, DivideByZeroReturnsError) {
    auto result = calc.divide(10.0, 0.0);
    ASSERT_FALSE(result.has_value());
    EXPECT_NE(result.error().find("Division by zero"), std::string::npos);
}

TEST_F(CalculatorTest, DivideZeroByNonZeroSucceeds) {
    auto result = calc.divide(0.0, 5.0);
    ASSERT_TRUE(result.has_value());
    EXPECT_DOUBLE_EQ(result.value(), 0.0);
}

TEST_F(CalculatorTest, DivideNegativeOperands) {
    auto result = calc.divide(-10.0, -2.0);
    ASSERT_TRUE(result.has_value());
    EXPECT_DOUBLE_EQ(result.value(), 5.0);

    auto result2 = calc.divide(-10.0, 2.0);
    ASSERT_TRUE(result2.has_value());
    EXPECT_DOUBLE_EQ(result2.value(), -5.0);

    auto result3 = calc.divide(10.0, -2.0);
    ASSERT_TRUE(result3.has_value());
    EXPECT_DOUBLE_EQ(result3.value(), -5.0);
}

TEST_F(CalculatorTest, DivideSuccessRecordsToHistory) {
    calc.divide(10.0, 2.0);
    EXPECT_EQ(calc.getHistorySize(), 1u);
    EXPECT_DOUBLE_EQ(calc.getHistory()[0], 5.0);
}

TEST_F(CalculatorTest, DivideByZeroDoesNotRecordToHistory) {
    calc.divide(10.0, 0.0);
    EXPECT_EQ(calc.getHistorySize(), 0u);
}

// ========================================================================
// 4. squareRoot() — returns std::expected<double, std::string>
// ========================================================================

TEST_F(CalculatorTest, SquareRootPerfectSquare) {
    auto result = calc.squareRoot(25.0);
    ASSERT_TRUE(result.has_value());
    EXPECT_DOUBLE_EQ(result.value(), 5.0);
}

TEST_F(CalculatorTest, SquareRootNonPerfectSquare) {
    auto result = calc.squareRoot(2.0);
    ASSERT_TRUE(result.has_value());
    EXPECT_NEAR(result.value(), std::sqrt(2.0), 1e-10);
}

TEST_F(CalculatorTest, SquareRootOfZero) {
    auto result = calc.squareRoot(0.0);
    ASSERT_TRUE(result.has_value());
    EXPECT_DOUBLE_EQ(result.value(), 0.0);
}

TEST_F(CalculatorTest, SquareRootNegativeValueReturnsError) {
    auto result = calc.squareRoot(-4.0);
    ASSERT_FALSE(result.has_value());
    EXPECT_NE(result.error().find("negative"), std::string::npos);
}

TEST_F(CalculatorTest, SquareRootSuccessRecordsToHistory) {
    calc.squareRoot(16.0);
    EXPECT_EQ(calc.getHistorySize(), 1u);
    EXPECT_DOUBLE_EQ(calc.getHistory()[0], 4.0);
}

TEST_F(CalculatorTest, SquareRootFailureDoesNotRecordToHistory) {
    calc.squareRoot(-1.0);
    EXPECT_EQ(calc.getHistorySize(), 0u);
}

// ========================================================================
// 5. power()
// ========================================================================

TEST_F(CalculatorTest, PowerBasicOperation) {
    EXPECT_DOUBLE_EQ(calc.power(2.0, 3.0), 8.0);
}

TEST_F(CalculatorTest, PowerZeroExponent) {
    EXPECT_DOUBLE_EQ(calc.power(5.0, 0.0), 1.0);
    EXPECT_DOUBLE_EQ(calc.power(100.0, 0.0), 1.0);
}

TEST_F(CalculatorTest, PowerNegativeExponent) {
    EXPECT_DOUBLE_EQ(calc.power(2.0, -1.0), 0.5);
    EXPECT_NEAR(calc.power(2.0, -3.0), 0.125, 1e-10);
}

TEST_F(CalculatorTest, PowerRecordsToHistory) {
    calc.power(2.0, 3.0);
    EXPECT_EQ(calc.getHistorySize(), 1u);
    EXPECT_DOUBLE_EQ(calc.getHistory()[0], 8.0);
}

TEST_F(CalculatorTest, PowerOneExponent) {
    EXPECT_DOUBLE_EQ(calc.power(7.0, 1.0), 7.0);
}

TEST_F(CalculatorTest, PowerNegativeBase) {
    EXPECT_DOUBLE_EQ(calc.power(-2.0, 2.0), 4.0);
    EXPECT_DOUBLE_EQ(calc.power(-2.0, 3.0), -8.0);
}

// ========================================================================
// 6. Statistical functions (calculateMean, findMax, findMin)
// ========================================================================

// --- calculateMean ---

TEST_F(CalculatorTest, MeanNormalVector) {
    std::vector<double> v = {1.0, 2.0, 3.0, 4.0, 5.0};
    EXPECT_DOUBLE_EQ(calc.calculateMean(v), 3.0);
}

TEST_F(CalculatorTest, MeanSingleElement) {
    std::vector<double> v = {42.0};
    EXPECT_DOUBLE_EQ(calc.calculateMean(v), 42.0);
}

TEST_F(CalculatorTest, MeanEmptyVector) {
    std::vector<double> v = {};
    EXPECT_DOUBLE_EQ(calc.calculateMean(v), 0.0);
}

TEST_F(CalculatorTest, MeanNegativeValues) {
    std::vector<double> v = {-1.0, -2.0, -3.0};
    EXPECT_DOUBLE_EQ(calc.calculateMean(v), -2.0);
}

TEST_F(CalculatorTest, MeanAllSameValues) {
    std::vector<double> v = {5.0, 5.0, 5.0, 5.0};
    EXPECT_DOUBLE_EQ(calc.calculateMean(v), 5.0);
}

// --- findMax ---

TEST_F(CalculatorTest, MaxNormalVector) {
    std::vector<double> v = {1.0, 5.0, 3.0, 2.0, 4.0};
    EXPECT_DOUBLE_EQ(calc.findMax(v), 5.0);
}

TEST_F(CalculatorTest, MaxSingleElement) {
    std::vector<double> v = {7.0};
    EXPECT_DOUBLE_EQ(calc.findMax(v), 7.0);
}

TEST_F(CalculatorTest, MaxEmptyVector) {
    std::vector<double> v = {};
    EXPECT_DOUBLE_EQ(calc.findMax(v), 0.0);
}

TEST_F(CalculatorTest, MaxNegativeValues) {
    std::vector<double> v = {-10.0, -5.0, -20.0};
    EXPECT_DOUBLE_EQ(calc.findMax(v), -5.0);
}

TEST_F(CalculatorTest, MaxAllSameValues) {
    std::vector<double> v = {3.0, 3.0, 3.0};
    EXPECT_DOUBLE_EQ(calc.findMax(v), 3.0);
}

// --- findMin ---

TEST_F(CalculatorTest, MinNormalVector) {
    std::vector<double> v = {1.0, 5.0, 3.0, 2.0, 4.0};
    EXPECT_DOUBLE_EQ(calc.findMin(v), 1.0);
}

TEST_F(CalculatorTest, MinSingleElement) {
    std::vector<double> v = {7.0};
    EXPECT_DOUBLE_EQ(calc.findMin(v), 7.0);
}

TEST_F(CalculatorTest, MinEmptyVector) {
    std::vector<double> v = {};
    EXPECT_DOUBLE_EQ(calc.findMin(v), 0.0);
}

TEST_F(CalculatorTest, MinNegativeValues) {
    std::vector<double> v = {-10.0, -5.0, -20.0};
    EXPECT_DOUBLE_EQ(calc.findMin(v), -20.0);
}

TEST_F(CalculatorTest, MinAllSameValues) {
    std::vector<double> v = {3.0, 3.0, 3.0};
    EXPECT_DOUBLE_EQ(calc.findMin(v), 3.0);
}

// ========================================================================
// 7. History management
// ========================================================================

TEST_F(CalculatorTest, HistorySizeStartsAtZero) {
    EXPECT_EQ(calc.getHistorySize(), 0u);
}

TEST_F(CalculatorTest, HistoryEmptyInitially) {
    EXPECT_TRUE(calc.getHistory().empty());
}

TEST_F(CalculatorTest, HistorySizeIncreasesAfterOperations) {
    calc.addToHistory(1.0, 2.0);
    EXPECT_EQ(calc.getHistorySize(), 1u);
    calc.subtractToHistory(5.0, 3.0);
    EXPECT_EQ(calc.getHistorySize(), 2u);
    calc.multiplyToHistory(2.0, 4.0);
    EXPECT_EQ(calc.getHistorySize(), 3u);
    calc.divide(10.0, 2.0);
    EXPECT_EQ(calc.getHistorySize(), 4u);
    calc.squareRoot(9.0);
    EXPECT_EQ(calc.getHistorySize(), 5u);
    calc.power(2.0, 3.0);
    EXPECT_EQ(calc.getHistorySize(), 6u);
}

TEST_F(CalculatorTest, GetHistoryReturnsCorrectValues) {
    calc.addToHistory(1.0, 2.0);       // 3.0
    calc.subtractToHistory(10.0, 3.0); // 7.0
    calc.multiplyToHistory(2.0, 5.0);  // 10.0

    const auto& h = calc.getHistory();
    ASSERT_EQ(h.size(), 3u);
    EXPECT_DOUBLE_EQ(h[0], 3.0);
    EXPECT_DOUBLE_EQ(h[1], 7.0);
    EXPECT_DOUBLE_EQ(h[2], 10.0);
}

TEST_F(CalculatorTest, ClearHistoryResetsToEmpty) {
    calc.addToHistory(1.0, 2.0);
    calc.subtractToHistory(3.0, 1.0);
    ASSERT_EQ(calc.getHistorySize(), 2u);

    calc.clearHistory();

    EXPECT_EQ(calc.getHistorySize(), 0u);
    EXPECT_TRUE(calc.getHistory().empty());
}

TEST_F(CalculatorTest, HistorySizeIsZeroAfterClear) {
    calc.power(2.0, 10.0);
    calc.divide(100.0, 4.0);
    calc.squareRoot(49.0);
    ASSERT_EQ(calc.getHistorySize(), 3u);

    calc.clearHistory();
    EXPECT_EQ(calc.getHistorySize(), 0u);
}

TEST_F(CalculatorTest, HistoryAccumulatesAfterClearAndNewOperations) {
    calc.addToHistory(1.0, 1.0);
    calc.clearHistory();
    calc.addToHistory(10.0, 20.0);
    EXPECT_EQ(calc.getHistorySize(), 1u);
    EXPECT_DOUBLE_EQ(calc.getHistory()[0], 30.0);
}
