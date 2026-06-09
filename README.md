# Simple Test Rename

A dual-language project containing a C++ calculator application and a Python data analysis toolkit, demonstrating modern language features and best practices.

## Project Structure

```
simple-test-rename/
├── cpp/                    # C++23 Calculator
│   ├── CMakeLists.txt      # CMake build configuration
│   ├── include/            # Public headers
│   │   └── calculator.h
│   ├── src/                # Source files
│   │   ├── calculator.cpp
│   │   └── main.cpp
│   └── tests/              # GoogleTest test suite
│       └── test_calculator.cpp
├── python/                 # Python Data Analyzer
│   ├── pyproject.toml      # Project configuration
│   ├── src/
│   │   └── data_analyzer/  # Package modules
│   └── tests/              # pytest test suite
├── .clang-format           # C++ formatting rules
├── .gitignore
└── README.md
```

## C++ Calculator

An interactive calculator supporting basic arithmetic, advanced math (power, square root), and statistical functions (mean, max, min) with computation history.

### Tech Stack
- **Standard**: C++23
- **Build System**: CMake (minimum 3.20)
- **Testing**: GoogleTest v1.16.x
- **Features**: `std::expected`, `std::print`, `constexpr`, `std::ranges`

### Build and Run

```bash
cd cpp/
cmake -B build
cmake --build build

# Run the calculator
./build/calculator

# Run tests
ctest --test-dir build --output-on-failure
```

## Python Data Analyzer

A comprehensive data analysis and visualization toolkit with support for statistical analysis, outlier detection, time series analysis, and ASCII visualizations.

### Tech Stack
- **Python**: 3.12+
- **Testing**: pytest 9.x
- **Code Quality**: Ruff

### Setup and Run

```bash
cd python/
pip install -e ".[dev]"

# Run the analyzer
python -m data_analyzer.data_analyzer

# Run tests
pytest

# Lint
ruff check src/ tests/
```

## Code Quality

- **C++**: Formatting enforced via `.clang-format` (LLVM-based style)
- **Python**: Linting and import sorting via Ruff (configured in `pyproject.toml`)
