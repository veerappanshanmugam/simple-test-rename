cmake_minimum_required(VERSION 3.16)
project(calculator CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

add_compile_options(-Wall -Wextra -Wpedantic)

# Main calculator executable
add_executable(calculator calculator.cpp)

# ──────────────────────────────────────────────
# Tests via Google Test 1.14 (FetchContent)
# ──────────────────────────────────────────────
include(FetchContent)

FetchContent_Declare(
  googletest
  GIT_REPOSITORY https://github.com/google/googletest.git
  GIT_TAG        v1.14.0
)

# For Windows: prevent overriding the parent project's compiler/linker settings
set(gtest_force_shared_crt ON CACHE BOOL "" FORCE)
FetchContent_MakeAvailable(googletest)

enable_testing()

# test_calculator only compiles tests/test_calculator.cpp which includes calculator.h
# No link to calculator.cpp needed — the Calculator class is fully inline in the header
add_executable(test_calculator tests/test_calculator.cpp)
target_link_libraries(test_calculator GTest::gtest_main)

include(GoogleTest)
gtest_discover_tests(test_calculator)
