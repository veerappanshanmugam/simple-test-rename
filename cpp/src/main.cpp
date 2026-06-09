#include "calculator.h"

#include <iostream>
#include <print>
#include <vector>

void displayMenu() {
    std::println("\n=== CALCULATOR MENU ===");
    std::println("1. Addition");
    std::println("2. Subtraction");
    std::println("3. Multiplication");
    std::println("4. Division");
    std::println("5. Power");
    std::println("6. Square Root");
    std::println("7. Calculate Mean");
    std::println("8. Find Max/Min");
    std::println("9. Show History");
    std::println("10. Clear History");
    std::println("0. Exit");
    std::print("Choice: ");
}

int main() {
    Calculator calc;
    int choice;
    double a, b;

    std::println("Welcome to the C++ Calculator!");

    do {
        displayMenu();
        std::cin >> choice;

        switch (choice) {
            case 1:
                std::print("Enter two numbers: ");
                std::cin >> a >> b;
                std::println("Result: {}", calc.addToHistory(a, b));
                break;

            case 2:
                std::print("Enter two numbers: ");
                std::cin >> a >> b;
                std::println("Result: {}", calc.subtractToHistory(a, b));
                break;

            case 3:
                std::print("Enter two numbers: ");
                std::cin >> a >> b;
                std::println("Result: {}", calc.multiplyToHistory(a, b));
                break;

            case 4: {
                std::print("Enter two numbers: ");
                std::cin >> a >> b;
                auto result = calc.divide(a, b);
                if (result.has_value()) {
                    std::println("Result: {}", result.value());
                } else {
                    std::println("Error: {}", result.error());
                }
                break;
            }

            case 5:
                std::print("Enter base and exponent: ");
                std::cin >> a >> b;
                std::println("Result: {}", calc.power(a, b));
                break;

            case 6: {
                std::print("Enter number: ");
                std::cin >> a;
                auto result = calc.squareRoot(a);
                if (result.has_value()) {
                    std::println("Result: {}", result.value());
                } else {
                    std::println("Error: {}", result.error());
                }
                break;
            }

            case 7: {
                int count;
                std::print("How many numbers? ");
                std::cin >> count;
                std::vector<double> numbers(count);
                std::print("Enter {} numbers: ", count);
                for (int i = 0; i < count; ++i) {
                    std::cin >> numbers[i];
                }
                std::println("Mean: {}", calc.calculateMean(numbers));
                break;
            }

            case 8: {
                int count;
                std::print("How many numbers? ");
                std::cin >> count;
                std::vector<double> numbers(count);
                std::print("Enter {} numbers: ", count);
                for (int i = 0; i < count; ++i) {
                    std::cin >> numbers[i];
                }
                std::println("Max: {}", calc.findMax(numbers));
                std::println("Min: {}", calc.findMin(numbers));
                break;
            }

            case 9:
                calc.printHistory();
                break;

            case 10:
                calc.clearHistory();
                break;

            case 0:
                std::println("Thank you for using the calculator!");
                break;

            default:
                std::println("Invalid choice. Please try again.");
        }

    } while (choice != 0);

    return 0;
}
