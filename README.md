# simple-test-rename

A repository containing two independent modernized programs:

- **`cpp/calculator.cpp`** — An interactive menu-driven calculator (C++17)
- **`python/data_analyzer.py`** — A data-analysis library with statistical tools (Python 3.12)

---

## Prerequisites

- **Python**: Python ≥ 3.12
- **C++**: CMake ≥ 3.16 and a C++17-capable compiler (GCC ≥ 7, Clang ≥ 5, MSVC 2017+)
- **Network**: The first CMake configure downloads Google Test 1.14 from GitHub (~18 MB)

---

## Python Component

### Install

```bash
pip install -e "python/.[dev]"
```

### Run

```bash
python python/data_analyzer.py
```

### Test

```bash
pytest python/tests/
```

---

## C++ Component

### Build

```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build
```

### Run

```bash
./build/cpp/calculator
```

### Test

```bash
ctest --test-dir build --output-on-failure
```

---

## Project Layout

```
simple-test-rename/
├── CMakeLists.txt               # root CMake delegating to cpp/
├── cpp/
│   ├── CMakeLists.txt           # C++17 + Google Test via FetchContent
│   ├── calculator.cpp           # C++17 Calculator class
│   └── tests/
│       └── test_calculator.cpp  # Google Test suite
└── python/
    ├── data_analyzer.py         # Python 3.12 data-analysis library
    ├── pyproject.toml           # requires-python = ">=3.12"
    └── tests/
        ├── test_dataset.py
        ├── test_advanced_statistics.py
        └── test_time_series.py
```
