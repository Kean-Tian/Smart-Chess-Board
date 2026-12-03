# ESP32-S3 PCB V3 Bench Firmware

The retained `corexy_s3` folder contains the standalone carriage bench application. Flashing it replaces the main chess firmware; it does not run full-board sensing, the touchscreen workflow, or game LED feedback.

| Folder | Function | Communication |
|---|---|---|
| corexy_s3 | Explicitly calibrated CoreXY carriage bench | Native USB or selected J6 UART; no automatic calibration, magnet held OFF |

This application uses the shared `board_pins.h` and ESP32-S3 target. The board needs external power because J5 VBUS connects to ESD protection and a capacitor, not the system power rail. Drivers and magnet are disabled on application startup; ROM/reset pin states are not controlled by the application.

Use a new ESP32-S3 build directory and the shared V3 pin map. Restore the main S3 release for full-board scanning. See the [firmware README](../README.md) and [CoreXY guide](corexy_s3/README.md).

The GPIO46-HIGH and fixed-MUX GPIO test applications have been removed. The retained bench's `motor_bench.c` and header are still used by motor-control host tests.
