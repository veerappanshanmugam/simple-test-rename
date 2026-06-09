cmake_minimum_required(VERSION 3.20)
project(Calculator LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 23)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

# ── Library target ───────────────────────────────────────────────────
add_library(calculator_lib STATIC src/calculator.cpp)
target_include_directories(calculator_lib PUBLIC ${CMAKE_CURRENT_SOURCE_DIR}/include)

# ── Executable target ────────────────────────────────────────────────
add_executable(calculator src/main.cpp)
target_link_libraries(calculator PRIVATE calculator_lib)

# ── GoogleTest integration ───────────────────────────────────────────
include(FetchContent)
FetchContent_Declare(
  googletest
  GIT_REPOSITORY https://github.com/google/googletest.git
  GIT_TAG v1.16.0
)
FetchContent_MakeAvailable(googletest)

enable_testing()

# ── Test target ──────────────────────────────────────────────────────
add_executable(test_calculator tests/test_calculator.cpp)
target_link_libraries(test_calculator PRIVATE calculator_lib GTest::gtest_main)

include(GoogleTest)
gtest_discover_tests(test_calculator)
