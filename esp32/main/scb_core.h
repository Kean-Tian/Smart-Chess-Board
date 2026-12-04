#ifndef SCB_CORE_H
#define SCB_CORE_H
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include "scb/sensor_matrix.h"
#include "scb/led_grid.h"
#include "motion_position.h"
#include "motor_test.h"

#define SCB_LINE_CAPACITY 128U
typedef struct {
    unsigned led_last_us, led_max_us, led_late, led_failed;
    unsigned heap_free, heap_min;
} ScbPlatformStats;
typedef struct {
    void *ctx;
    bool (*write)(void *, unsigned pin, bool high);
    bool (*read)(void *, unsigned pin);
    bool (*show_leds)(void *, const ScbLedGrid *);
    void (*emit)(void *, const char *line); /* Whole newline-terminated frames. */
    bool (*stats)(void *, ScbPlatformStats *); /* Optional, platform measurements. */
    bool (*test_start)(void *, const ScbTestPlan *);
    bool (*test_stop)(void *);
    bool (*test_finish)(void *); /* Normal diagnostic completion: disable motors only. */
    bool (*test_state)(void *, ScbTestState *);
} ScbIo;

typedef struct {
    ScbIo io;
    ScbDebouncer debounce;
    ScbMoveTracker tracker;
    ScbLedGrid leds;
    bool sampled[64], raw_frame[64], stable[64], board_ready, active_low;
    uint8_t sampled_inputs[8], raw_inputs[8], stable_inputs[8];
    unsigned stable_frame;
    /* Bounded evidence of real full-board debounce observations; read on demand. */
    struct {
        uint64_t raw, accepted;
        unsigned frame, count;
        bool updated, known;
    } debounce_log[8];
    unsigned debounce_log_next, debounce_log_size;
    bool sensor_trace_pending;
    uint8_t sensor_trace_rows; /* Occupied or changed physical MUX rows awaiting a trace. */
    uint64_t sensor_reported_bits;
    int64_t sensor_trace_at;
    unsigned row;
    int64_t row_ready_at;
    int64_t frame_started_at, last_frame_at, debounce_started_at;
    unsigned scan_frames, frame_us, max_frame_us, scan_misses, debounce_us;
    bool armed, moving, magnet;
    bool diagnostic_magnet_latched; /* Explicit manual ON; link/fault shutdown still applies. */
    unsigned diagnostic_boot, diagnostic_generation;
    int64_t diagnostic_deadline;
    bool test_motion; /* All step pulses use the shared GPTimer engine. */
    bool tracked_motion; /* Calibrated move: update Cartesian position from issued pulses. */
    bool coordinated_motion;
    int64_t coordinated_start[2],transfer_deadline;
    int64_t magnet_pulse_until;
    ScbMotionPosition motor; /* Position metadata only; never generates pulses. */
    ScbMotionConfig motor_config;
    unsigned calibration_fields, microsteps;
    double square_pitch[2], square_offset[2]; /* Raw MCU square frame -> mechanical mm. */
    unsigned pickup_us, release_us; /* Explicit measurements; no mechanical defaults. */
    int64_t motor_enabled_at, motion_last_tick;
    char fault[20]; /* Latched until an explicit safe CLEAR_FAULT command. */
    bool snapshot_pending;
    unsigned snapshot_id, snapshot_after;
    unsigned move_id, ignore_frames;
    int64_t last_ping, move_started, magnet_started;
    char input[SCB_LINE_CAPACITY];
    size_t input_len;
    bool discard_line;
} ScbCore;

bool scb_core_init(ScbCore *, ScbIo, int64_t now_us);
void scb_core_tick(ScbCore *, int64_t now_us);
void scb_core_feed(ScbCore *, const void *, size_t, int64_t now_us);
/* For platform-level failures, also invalidates the carriage reference. */
void scb_core_fault(ScbCore *, const char *reason);
#endif
