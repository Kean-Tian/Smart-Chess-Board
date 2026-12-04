idf_component_register(
    SRCS "app_main.c" "scb_core.c" "motion_position.c" "motor_test.c" "motor_timer.c"
    INCLUDE_DIRS "."
    REQUIRES board_logic scb_transport esp_driver_gpio esp_driver_rmt esp_driver_gptimer esp_timer
)
target_compile_options(${COMPONENT_LIB} PRIVATE -Wall -Wextra -Werror)
