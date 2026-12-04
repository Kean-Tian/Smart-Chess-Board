# 编译 Python 后台使用的棋规库。
cmake_minimum_required(VERSION 3.16)
if(CMAKE_SOURCE_DIR STREQUAL CMAKE_CURRENT_SOURCE_DIR)
    project(SCB_Pi5 LANGUAGES C CXX)
endif()
set(CMAKE_C_STANDARD 17)
set(CMAKE_C_STANDARD_REQUIRED ON)
set(CMAKE_C_EXTENSIONS OFF)
set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
set(SCB_PI5_ROOT "${CMAKE_CURRENT_SOURCE_DIR}")
set(SCB_CHESS_SRC "${SCB_PI5_ROOT}/vendor/libchess/src")
add_library(libchess_vendor STATIC
    ${SCB_CHESS_SRC}/attackers.cpp
    ${SCB_CHESS_SRC}/check_evasions.cpp
    ${SCB_CHESS_SRC}/checkers.cpp
    ${SCB_CHESS_SRC}/count_moves.cpp
    ${SCB_CHESS_SRC}/get_fen.cpp
    ${SCB_CHESS_SRC}/is_legal.cpp
    ${SCB_CHESS_SRC}/king_allowed.cpp
    ${SCB_CHESS_SRC}/legal_captures.cpp
    ${SCB_CHESS_SRC}/legal_moves.cpp
    ${SCB_CHESS_SRC}/legal_noncaptures.cpp
    ${SCB_CHESS_SRC}/makemove.cpp
    ${SCB_CHESS_SRC}/movegen.cpp
    ${SCB_CHESS_SRC}/perft.cpp
    ${SCB_CHESS_SRC}/pinned.cpp
    ${SCB_CHESS_SRC}/predict_hash.cpp
    ${SCB_CHESS_SRC}/set_fen.cpp
    ${SCB_CHESS_SRC}/square_attacked.cpp
    ${SCB_CHESS_SRC}/squares_attacked.cpp
    ${SCB_CHESS_SRC}/undomove.cpp
    ${SCB_CHESS_SRC}/valid.cpp
    ${SCB_CHESS_SRC}/zobrist.cpp
)
target_include_directories(libchess_vendor SYSTEM PUBLIC "${SCB_CHESS_SRC}")
set_target_properties(libchess_vendor PROPERTIES POSITION_INDEPENDENT_CODE ON)
add_library(scb_rules SHARED rules/src/libchess_adapter.cpp)
target_include_directories(scb_rules PUBLIC rules/include)
target_link_libraries(scb_rules PUBLIC libchess_vendor)
target_compile_options(scb_rules PRIVATE -Wall -Wextra -Wpedantic)
set_target_properties(scb_rules PROPERTIES LIBRARY_OUTPUT_DIRECTORY "${CMAKE_BINARY_DIR}/lib")
