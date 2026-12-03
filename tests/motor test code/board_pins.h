#pragma once
/*
 * Pin map for the ESP32-S2-Saola-1 prototype.
 * Avoided on purpose: GPIO0/45/46 (boot strapping), GPIO18 (on-board RGB LED),
 * GPIO19/20 (USB D-/D+), GPIO26-32 (flash/PSRAM bus).
 * When moving to the custom ESP32-S3 board, only this file should change.
 */
#include "driver/gpio.h"

#define PIN_Y_DIR    GPIO_NUM_34
#define PIN_Y_STEP   GPIO_NUM_35
#define PIN_X_DIR    GPIO_NUM_36
#define PIN_X_STEP   GPIO_NUM_37
#define PIN_MOTOR_EN GPIO_NUM_38   /* shared /ENABLE of both A4988s, active LOW */
#define PIN_EMAG_EN  GPIO_NUM_33
#define PIN_HEARTBEAT_LED GPIO_NUM_46

/* Flip if an axis moves the wrong way (or swap one coil pair on the motor). */
#define X_INVERT_DIR false
#define Y_INVERT_DIR false
