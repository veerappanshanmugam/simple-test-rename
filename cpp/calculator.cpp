#include "calculator.h"
#include <iostream>
#include <iomanip>

void displayMenu() {
    std::cout << "\n=== CALCULATOR MENU ===" << std::endl;
    std::cout << "1. Addition" << std::endl;
    std::cout << "2. Subtraction" << std::endl;
    std::cout << "3. Multiplication" << std::endl;
    std::cout << "4. Division" << std::endl;
    std::cout << "5. Power" << std::endl;
    std::cout << "6. Square Root" << std::endl;
    std::cout << "7. Calculate Mean" << std::endl;
    std::cout << "8. Find Max/Min" << std::endl;
    std::cout << "9. Show History" << std::endl;
    std::cout << "10. Clear History" << std::endl;
    std::cout << "0. Exit" << std::endl;
    std::cout << "Choice: ";
}

int main() {
    Calculator calc;
    int choice;
    double a, b;

    std::cout << "Welcome to the C++ Calculator!" << std::endl;

    do {
        displayMenu();
        std::cin >> choice;

        switch (choice) {
            case 1:
                std::cout << "Enter two numbers: ";
                std::cin >> a >> b;
                std::cout << "Result: " << calc.add(a, b) << std::endl;
                break;

            case 2:
                std::cout << "Enter two numbers: ";
                std::cin >> a >> b;
                std::cout << "Result: " << calc.subtract(a, b) << std::endl;
                break;

            case 3:
                std::cout << "Enter two numbers: ";
                std::cin >> a >> b;
                std::cout << "Result: " << calc.multiply(a, b) << std::endl;
                break;

            case 4:
                std::cout << "Enter two numbers: ";
                std::cin >> a >> b;
                if (auto result = calc.divide(a, b); result) {
                    std::cout << "Result: " << *result << std::endl;
                } else {
                    std::cout << "Error: Division by zero!" << std::endl;
                }
                break;

            case 5:
                std::cout << "Enter base and exponent: ";
                std::cin >> a >> b;
                std::cout << "Result: " << calc.power(a, b) << std::endl;
                break;

            case 6:
                std::cout << "Enter number: ";
                std::cin >> a;
                if (auto result = calc.squareRoot(a); result) {
                    std::cout << "Result: " << *result << std::endl;
                } else {
                    std::cout << "Error: Cannot calculate square root of negative number!" << std::endl;
                }
                break;

            case 7: {
                int count;
                std::cout << "How many numbers? ";
                std::cin >> count;
                std::vector<double> numbers(count);
                std::cout << "Enter " << count << " numbers: ";
                for (int i = 0; i < count; ++i) {
                    std::cin >> numbers[i];
                }
                std::cout << "Mean: " << calc.calculateMean(numbers) << std::endl;
                break;
            }

            case 8: {
                int count;
                std::cout << "How many numbers? ";
                std::cin >> count;
                std::vector<double> numbers(count);
                std::cout << "Enter " << count << " numbers: ";
                for (int i = 0; i < count; ++i) {
                    std::cin >> numbers[i];
                }
                std::cout << "Max: " << calc.findMax(numbers) << std::endl;
                std::cout << "Min: " << calc.findMin(numbers) << std::endl;
                break;
            }

            case 9:
                calc.printHistory();
                break;

            case 10:
                calc.clearHistory();
                break;

            case 0:
                std::cout << "Thank you for using the calculator!" << std::endl;
                break;

            default:
                std::cout << "Invalid choice. Please try again." << std::endl;
        }

    } while (choice != 0);

    return 0;
}
