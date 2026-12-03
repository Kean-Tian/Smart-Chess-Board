cmake_minimum_required(VERSION 3.16)
if(CMAKE_SOURCE_DIR STREQUAL CMAKE_CURRENT_SOURCE_DIR)
    project(SCB_ESP32_HostTests LANGUAGES C)
    enable_testing()
endif()
set(CMAKE_C_STANDARD 17)
set(CMAKE_C_STANDARD_REQUIRED ON)
set(CMAKE_C_EXTENSIONS OFF)
set(SCB_ESP_ROOT "${CMAKE_CURRENT_SOURCE_DIR}/..")
add_library(scb_board_logic STATIC
    "${SCB_ESP_ROOT}/components/board_logic/src/sensor_matrix.c"
    "${SCB_ESP_ROOT}/components/board_logic/src/led_grid.c"
)
target_include_directories(scb_board_logic PUBLIC "${SCB_ESP_ROOT}/components/board_logic/include")
target_compile_options(scb_board_logic PRIVATE -Wall -Wextra -Werror)
add_executable(esp32_core_tests esp32_core_tests.c "${SCB_ESP_ROOT}/main/scb_core.c"
    "${SCB_ESP_ROOT}/main/motor_test.c"
    "${SCB_ESP_ROOT}/components/motor_control/src/motor_control.c")
target_include_directories(esp32_core_tests PRIVATE "${SCB_ESP_ROOT}/main" "${SCB_ESP_ROOT}/components/motor_control/include")
target_compile_definitions(esp32_core_tests PRIVATE _POSIX_C_SOURCE=200809L)
target_compile_options(esp32_core_tests PRIVATE -Wall -Wextra -Werror -UNDEBUG)
target_link_libraries(esp32_core_tests PRIVATE scb_board_logic)
if(UNIX)
    target_link_libraries(esp32_core_tests PRIVATE m)
endif()
set_target_properties(esp32_core_tests PROPERTIES RUNTIME_OUTPUT_DIRECTORY "${CMAKE_BINARY_DIR}/bin")
add_test(NAME esp32_core_tests COMMAND esp32_core_tests)

set(SCB_MOTOR_ROOT "${SCB_ESP_ROOT}/components/motor_control")
set(SCB_MOTOR_BENCH "${SCB_ESP_ROOT}/bench/corexy_s3/main")
add_executable(motor_control_tests motor_control_tests.c
    "${SCB_MOTOR_ROOT}/src/motor_control.c" "${SCB_MOTOR_BENCH}/motor_bench.c")
target_include_directories(motor_control_tests PRIVATE "${SCB_MOTOR_ROOT}/include" "${SCB_MOTOR_BENCH}")
target_compile_definitions(motor_control_tests PRIVATE _POSIX_C_SOURCE=200809L)
target_compile_options(motor_control_tests PRIVATE -Wall -Wextra -Werror -UNDEBUG)
if(UNIX)
    target_link_libraries(motor_control_tests PRIVATE m)
endif()
set_target_properties(motor_control_tests PROPERTIES RUNTIME_OUTPUT_DIRECTORY "${CMAKE_BINARY_DIR}/bin")
add_test(NAME motor_control_tests COMMAND motor_control_tests)

add_executable(motor_timer_tests motor_timer_tests.c
    "${SCB_ESP_ROOT}/main/motor_test.c" "${SCB_ESP_ROOT}/main/motor_timer.c")
target_include_directories(motor_timer_tests PRIVATE "${CMAKE_CURRENT_SOURCE_DIR}/timer_stubs" "${SCB_ESP_ROOT}/main")
target_compile_options(motor_timer_tests PRIVATE -Wall -Wextra -Werror -UNDEBUG)
set_target_properties(motor_timer_tests PROPERTIES RUNTIME_OUTPUT_DIRECTORY "${CMAKE_BINARY_DIR}/bin")
add_test(NAME motor_timer_tests COMMAND motor_timer_tests)
