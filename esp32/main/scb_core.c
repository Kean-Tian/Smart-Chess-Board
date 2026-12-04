#include "scb_core.h"
#include "board_pins.h"
#include <errno.h>
#include <limits.h>
#include <math.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static const unsigned columns[8] = SCB_COLUMN_PINS;
static const unsigned address[3] = {SCB_PIN_ROW_A0, SCB_PIN_ROW_A1, SCB_PIN_ROW_A2};
_Static_assert(SCB_SCAN_FRAME_US >= 8U * SCB_SCAN_SETTLE_US, "Frame shorter than row settling");
_Static_assert(SCB_SCAN_FRAME_US < SCB_SCAN_LIMIT_US, "Full-board scan must exceed 50 Hz");
_Static_assert(SCB_DEBOUNCE_SCANS >= 2U, "Require repeated stable observations");
static void motion_tick(ScbCore *c, int64_t now);
static bool motion_watchdogs(ScbCore *c, int64_t now);

static void emit(ScbCore *c, const char *fmt, ...) {
    char out[SCB_LINE_CAPACITY];
    va_list ap;
    va_start(ap, fmt);
    int n = vsnprintf(out, sizeof(out) - 1U, fmt, ap);
    va_end(ap);
    if (n < 0 || (size_t)n >= sizeof(out) - 1U) return;
    out[n] = '\n'; out[n + 1] = 0;
    c->io.emit(c->io.ctx, out);
}

static void reply(ScbCore *c, const char *kind, unsigned id, const char *what) {
    emit(c, "%s %u %s", kind, id, what);
}

/* Release the magnet, disable motor drivers and clear STEP outputs. */
static bool power_off(ScbCore *c) {
    bool ok = !c->io.test_stop || c->io.test_stop(c->io.ctx);
    c->test_motion=c->coordinated_motion=c->tracked_motion=false; c->magnet_pulse_until=c->transfer_deadline=0;
    ok = c->io.write(c->io.ctx, SCB_PIN_MOTOR_EN, true) && ok;
    ok = c->io.write(c->io.ctx, SCB_PIN_X_STEP, false) && ok;
    ok = c->io.write(c->io.ctx, SCB_PIN_Y_STEP, false) && ok;
    c->motor.enabled=c->motor.moving=c->motor.referenced=false;
    ok = c->io.write(c->io.ctx, SCB_PIN_MAGNET, false) && ok;
    c->magnet = c->diagnostic_magnet_latched = false;
    return ok;
}

static ScbMotionResult motor_initialize(ScbCore *c, int64_t now) {
    c->motion_last_tick=now;
    if(!power_off(c)) return SCB_MOTION_GPIO;
    memset(&c->motor,0,sizeof(c->motor));
    c->motor.initialized=now>=0 && now<=INT64_MAX-SCB_MOVE_TIMEOUT_US && scb_position_config_valid(&c->motor_config);
    return c->motor.initialized ? SCB_MOTION_OK:SCB_MOTION_CONFIG;
}

/* Stop actuators, invalidate position and report the failure. */
void scb_core_fault(ScbCore *c, const char *reason) {
    c->diagnostic_deadline=0;
    ++c->diagnostic_generation;
    bool interrupted = c->moving;
    unsigned id = c->move_id;
    if (!power_off(c)) reason = "GPIO";
    snprintf(c->fault, sizeof(c->fault), "%s", reason);
    c->armed = c->moving = false;
    c->tracker.initialized = false;
    c->tracker.pending_count = 0;
    if (interrupted) reply(c, "ERR", id, reason);
    if (c->snapshot_pending) reply(c, "ERR", c->snapshot_id, reason);
    c->snapshot_pending = false;
    emit(c, "FAULT %s", reason);
}

/* Write the three address bits that select one of eight sensor rows. */
static bool set_row(ScbCore *c, unsigned row) {
    for (unsigned i = 0; i < 3; ++i)
        if (!c->io.write(c->io.ctx, address[i], (row & (1U << i)) != 0)) return false;
    return true;
}

/* Initialize safe outputs, sensor polarity, debounce and move-tracking state. */
bool scb_core_init(ScbCore *c, ScbIo io, int64_t now) {
    if (!c || !io.write || !io.read || !io.show_leds || !io.emit) return false;
    memset(c, 0, sizeof(*c)); c->io = io; c->active_low = SCB_SENSOR_ACTIVE_LOW != 0;
    /* Must be the first outputs written: motor disable and magnet OFF. */
    if (!io.write(io.ctx, SCB_PIN_MOTOR_EN, true) ||
        !io.write(io.ctx, SCB_PIN_MAGNET, false) ||
        !io.write(io.ctx, SCB_PIN_X_STEP, false) ||
        !io.write(io.ctx, SCB_PIN_Y_STEP, false)) return false;
    /* Missing calibration is expected, but initialization must still stop safely. */
    ScbMotionResult motor_result = motor_initialize(c, now);
    if (motor_result != SCB_MOTION_OK && motor_result != SCB_MOTION_CONFIG) return false;
    scb_led_grid_init(&c->leds);
    c->leds.first_row_is_rank_eight = SCB_LED_REVERSE_ROWS;
    c->leds.first_column_is_file_h = SCB_LED_REVERSE_COLUMNS;
    scb_move_tracker_initialize(&c->tracker);
    if (scb_debouncer_initialize(&c->debounce, SCB_DEBOUNCE_SCANS) < 0 ||
        !set_row(c, 0)) return false;
    c->row_ready_at = now + SCB_SCAN_SETTLE_US;
    c->frame_started_at = now;
    if (!io.show_leds(io.ctx, &c->leds)) return false;
    emit(c, "HELLO SCB_MASTER_PCB_V3_S3 1");
    return true;
}

/* Pack 64 logical occupied flags into a mask: bit0=a1, bit63=h8. */
static uint64_t occupancy_bits(const bool map[64]) {
    uint64_t bits = 0;
    for (unsigned i = 0; i < 64; ++i) if (map[i]) bits |= UINT64_C(1) << i;
    return bits;
}

/* Send a stable BOARD or a complete pre-debounce RAW occupancy mask. */
static void board_report(ScbCore *c, bool raw) {
    uint64_t bits = occupancy_bits(raw ? c->raw_frame : c->stable);
    emit(c, "%s %016llX", raw ? "RAW" : "BOARD", (unsigned long long)bits);
    if (!raw) {
        /* Include vacated rows, including removal of the last magnet. Keep rows
         * pending through coalescing so a later change cannot hide the update.
         */
        uint64_t relevant = bits | (bits ^ c->sensor_reported_bits);
        c->sensor_reported_bits = bits;
        for (unsigned row = 0; row < 8; ++row) {
            unsigned rank = SCB_SENSOR_REVERSE_ROWS ? 7U - row : row;
            if ((relevant >> (rank * 8U)) & 0xffU)
                c->sensor_trace_rows |= (uint8_t)(1U << row);
        }
        c->sensor_trace_pending = c->sensor_trace_rows != 0;
    }
}

/* Report one captured row; do not mix a partial new scan with a completed frame. */
static void sensor_row_report(ScbCore *c, const char *kind, unsigned row,
                              uint8_t captured, uint64_t bits, unsigned frame) {
    char inputs[9];
    for (unsigned col = 0; col < 8; ++col)
        inputs[col] = (captured & (1U << col)) ? '1' : '0';
    inputs[8] = '\0';
    emit(c, "%s frame=%u mux=%u%u%u A0=%u:%u A1=%u:%u A2=%u:%u inputs=%s occupy=%016llX polarity=%s",
         kind, frame, (row >> 2) & 1U, (row >> 1) & 1U, row & 1U,
         address[0], row & 1U, address[1], (row >> 1) & 1U,
         address[2], (row >> 2) & 1U, inputs, (unsigned long long)bits,
         c->active_low ? "LOW" : "HIGH");
}

/* Report captured MUX/input data from the accepted frame; limit automatic traces. */
static void sensor_trace(ScbCore *c, int64_t now, bool force) {
    if (!c->board_ready) return;
    /* Explicit SCAN includes empty rows: all eight MUX/input combinations. */
    if (force) c->sensor_trace_rows = 0xffU;
    if (!c->sensor_trace_rows) return;
    if (!force && c->sensor_trace_at &&
        now - c->sensor_trace_at < SCB_SENSOR_TRACE_INTERVAL_US) return;
    uint64_t bits = occupancy_bits(c->stable);
    for (unsigned row = 0; row < 8; ++row) {
        if (!(c->sensor_trace_rows & (1U << row))) continue;
        /* These inputs were captured for this MUX address in the same accepted
           frame as occupy, not re-read after the scanner changed address. */
        sensor_row_report(c, "SENSOR", row, c->stable_inputs[row], bits, c->stable_frame);
    }
    c->sensor_trace_pending = false;
    c->sensor_trace_rows = 0;
    c->sensor_trace_at = now;
}

/* Read one settled row; after eight rows, debounce and report the complete board. */
static void scan_tick(ScbCore *c, int64_t now) {
    if (now < c->row_ready_at) return;
    uint8_t inputs = 0;
    for (unsigned col = 0; col < 8; ++col) {
        bool high = c->io.read(c->io.ctx, columns[col]);
        if (high) inputs |= (uint8_t)(1U << col);
        unsigned rank = SCB_SENSOR_REVERSE_ROWS ? 7U - c->row : c->row;
        unsigned file = SCB_SENSOR_REVERSE_COLUMNS ? 7U - col : col;
        c->sampled[rank * 8U + file] = c->active_low ? !high : high;
    }
    c->sampled_inputs[c->row] = inputs;
    if (++c->row == 8) {
        c->row = 0;
        if (c->scan_frames) {
            int64_t gap = now - c->last_frame_at;
            c->frame_us = (unsigned)(gap > UINT_MAX ? UINT_MAX : gap);
            if (c->frame_us > c->max_frame_us) c->max_frame_us = c->frame_us;
            if (gap >= SCB_SCAN_LIMIT_US) ++c->scan_misses;
        }
        c->last_frame_at = now;
        ++c->scan_frames;
        memcpy(c->raw_frame, c->sampled, sizeof(c->raw_frame));
        memcpy(c->raw_inputs, c->sampled_inputs, sizeof(c->raw_inputs));
        if (!c->debounce.has_candidate ||
            memcmp(c->sampled, c->debounce.candidate, sizeof(c->sampled)))
            c->debounce_started_at = now;
        bool accepted = scb_debouncer_update(&c->debounce, c->sampled, c->stable) > 0;
        /* Keep changed candidates and their confirmation, not 100 serial prints/s.
         * No serial output or allocation is performed by this evidence capture. */
        if (c->debounce.candidate_count == 1U || accepted) {
            unsigned slot = c->debounce_log_next;
            c->debounce_log[slot].raw = occupancy_bits(c->sampled);
            c->debounce_log[slot].accepted = occupancy_bits(c->stable);
            c->debounce_log[slot].frame = c->scan_frames;
            c->debounce_log[slot].count = c->debounce.candidate_count;
            c->debounce_log[slot].updated = accepted;
            c->debounce_log[slot].known = c->debounce.has_stable;
            c->debounce_log_next = (slot + 1U) % 8U;
            if (c->debounce_log_size < 8U) ++c->debounce_log_size;
        }
        if (accepted) {
            c->debounce_us = (unsigned)(now - c->debounce_started_at);
            c->board_ready = true;
            memcpy(c->stable_inputs, c->sampled_inputs, sizeof(c->stable_inputs));
            c->stable_frame = c->scan_frames;
            board_report(c, false);
            /* During commanded robot travel, occupancy is telemetry, not a human move. */
            if (!c->moving && !c->ignore_frames) {
                ScbBoardEvent ev;
                if (scb_move_tracker_process(&c->tracker, c->stable, &ev) == 0)
                    emit(c, "EVENT %s", ev.message);
            }
        } else if (c->board_ready &&
                   c->debounce.candidate_count >= SCB_DEBOUNCE_SCANS &&
                   !memcmp(c->sampled, c->stable, sizeof(c->stable))) {
            /* An unchanged confirmed board is still a newly observed frame.
             * Refresh diagnostics without emitting duplicate moves or BOARD events.
             */
            memcpy(c->stable_inputs, c->sampled_inputs, sizeof(c->stable_inputs));
            c->stable_frame = c->scan_frames;
        }
        if (!c->moving && c->ignore_frames) {
            --c->ignore_frames;
            scb_move_tracker_initialize(&c->tracker);
            if (c->board_ready) {
                ScbBoardEvent ev;
                scb_move_tracker_process(&c->tracker, c->stable, &ev);
            }
        }
        /* A correlated snapshot must contain stable observations taken AFTER
           its request, including when occupancy did not change after motion. */
        if (c->snapshot_pending && !c->moving && !c->fault[0] &&
            !c->ignore_frames &&
            c->scan_frames - c->snapshot_after >= SCB_DEBOUNCE_SCANS + 1U &&
            c->board_ready && c->debounce.candidate_count >= SCB_DEBOUNCE_SCANS &&
            !memcmp(c->sampled, c->stable, sizeof(c->stable))) {
            emit(c, "SNAPSHOT %u occupy=%016llX frame=%u fault=NONE", c->snapshot_id,
                 (unsigned long long)occupancy_bits(c->stable), c->scan_frames);
            c->snapshot_pending = false;
        }
        sensor_trace(c, now, false);
    }
    if (!set_row(c, c->row)) { scb_core_fault(c, "GPIO"); return; }
    if (c->row == 0) {
        int64_t next = c->frame_started_at + SCB_SCAN_FRAME_US;
        /* A delayed task never fabricates catch-up frames. */
        c->frame_started_at = next > now ? next : now;
        c->row_ready_at = c->frame_started_at + SCB_SCAN_SETTLE_US;
    } else c->row_ready_at = now + SCB_SCAN_SETTLE_US;
}

static bool integer(const char *s, long lo, long hi, long *v) {
    if (!s || !*s || *s == '+' || *s == ' ') return false;
    char *end; errno = 0; long n = strtol(s, &end, 10);
    if (errno || *end || n < lo || n > hi) return false;
    *v = n; return true;
}

/* Reject actuator commands unless armed, heartbeat-current and idle. */
static bool require_armed(ScbCore *c, unsigned id, int64_t now) {
    if (c->fault[0]) { reply(c, "ERR", id, "FAULT_LATCHED"); return false; }
    if (!c->armed || now - c->last_ping >= SCB_LINK_TIMEOUT_US) {
        reply(c, "ERR", id, "NOT_ARMED"); return false;
    }
    if (c->moving || c->snapshot_pending) { reply(c, "ERR", id, "BUSY"); return false; }
    return true;
}

/* Runtime signs/scales for independent Cartesian axes; no assumed calibration. */
static bool number(const char *text, double *value) {
    char *end; errno = 0; *value = strtod(text, &end);
    return !errno && end != text && !*end && isfinite(*value);
}
static bool configure_motor(ScbCore *c, char **args, unsigned n, unsigned id, int64_t now) {
    const char *cmd = args[0];
    if (strcmp(cmd, "MOTOR_MAP") && strcmp(cmd, "MOTOR_SCALE") && strcmp(cmd, "MOTOR_LIMITS") &&
        strcmp(cmd, "MOTOR_PROFILE") && strcmp(cmd, "MOTOR_MICROSTEPS") &&
        strcmp(cmd, "MOTOR_GEOMETRY") && strcmp(cmd, "MOTOR_TIMING")) return false;
    if (c->armed || c->moving || c->magnet || c->snapshot_pending) {
        reply(c, "ERR", id, "BUSY"); return true;
    }
    if (c->fault[0]) { reply(c, "ERR", id, "FAULT_LATCHED"); return true; }
    double v[4] = {0};
    if (n < 2 || n > 5) goto bad;
    for (unsigned i = 1; i < n; ++i) if (!number(args[i], &v[i-1])) goto bad;
    unsigned field = 0;
    if (!strcmp(cmd, "MOTOR_MAP") && n == 5) {
        for (unsigned i=0;i<4;++i) if (v[i]!=-1 && v[i]!=0 && v[i]!=1) goto bad;
        if (fabs(v[0])+fabs(v[1])!=1 || fabs(v[2])+fabs(v[3])!=1 || v[0]*v[2]+v[1]*v[3]!=0) goto bad;
        for (unsigned i = 0; i < 4; ++i) c->motor_config.map[i/2][i%2] = (int)v[i];
        field = 1;
    } else if (!strcmp(cmd, "MOTOR_SCALE") && n == 3 && v[0] > 0 && v[1] > 0) {
        c->motor_config.steps_per_mm[0] = v[0]; c->motor_config.steps_per_mm[1] = v[1]; field = 2;
    } else if (!strcmp(cmd, "MOTOR_LIMITS") && n == 5 && v[0] < v[1] && v[2] < v[3]) {
        c->motor_config.min_mm[0] = v[0]; c->motor_config.max_mm[0] = v[1];
        c->motor_config.min_mm[1] = v[2]; c->motor_config.max_mm[1] = v[3]; field = 4;
    } else if (!strcmp(cmd, "MOTOR_PROFILE") && n == 3 && v[0] > 0 && v[1] > 0) {
        c->motor_config.speed_mm_s = v[0]; c->motor_config.acceleration_mm_s2 = v[1]; field = 8;
    } else if (!strcmp(cmd, "MOTOR_MICROSTEPS") && n == 2 && v[0] >= 1 && v[0] <= 256 && floor(v[0]) == v[0]) {
        unsigned steps = (unsigned)v[0]; if (steps & (steps-1U)) goto bad;
        c->microsteps = steps; field = 16; /* Declaration only; no driver mode pins written. */
    } else if (!strcmp(cmd, "MOTOR_GEOMETRY") && n == 5 && v[0] > 0 && v[1] > 0) {
        c->square_pitch[0] = v[0]; c->square_pitch[1] = v[1];
        c->square_offset[0] = v[2]; c->square_offset[1] = v[3]; field = 32;
    } else if (!strcmp(cmd, "MOTOR_TIMING") && n == 3 && v[0] >= 0 && v[1] >= 0 &&
               v[0] < SCB_MAGNET_MAX_US && v[1] < SCB_MOVE_TIMEOUT_US && floor(v[0]) == v[0] && floor(v[1]) == v[1]) {
        c->pickup_us = (unsigned)v[0]; c->release_us = (unsigned)v[1]; field = 64;
    } else goto bad;
    c->calibration_fields |= field;
    ScbMotionResult result = motor_initialize(c, now); /* Every edit disables and invalidates. */
    if (result == SCB_MOTION_GPIO) { scb_core_fault(c, "GPIO"); return true; }
    reply(c, "ACK", id, cmd); return true;
bad:
    reply(c, "ERR", id, "INVALID_CALIBRATION"); return true;
}
static bool calibrated(const ScbCore *c) {
    return c->calibration_fields == SCB_MOTOR_CALIBRATION_FIELDS && c->motor.initialized;
}
static bool positioning_calibrated(const ScbCore *c) {
    const unsigned fields=SCB_MOTOR_CALIBRATION_FIELDS & ~64U; /* No pickup/release timing needed with magnet OFF. */
    return (c->calibration_fields & fields)==fields && c->motor.initialized;
}
static void start_motor_result(ScbCore *c, unsigned id, ScbMotionResult result, int64_t now) {
    if (result != SCB_MOTION_OK) {
        if (result == SCB_MOTION_GPIO || result == SCB_MOTION_TIME || result == SCB_MOTION_LIMIT) scb_core_fault(c, scb_motion_result_name(result));
        if(result==SCB_MOTION_PULSE_LIMIT) scb_core_fault(c,"LIMIT");
        reply(c, "ERR", id, scb_motion_result_name(result)); return;
    }
    c->move_id = id; c->move_started = now; c->moving = c->motor.total!=0;
    reply(c, "ACK", id, "MOTION");
    if (!c->moving) {
        if (!power_off(c)) { scb_core_fault(c, "GPIO"); return; }
        c->armed = false; reply(c, "DONE", id, "MOTION");
    }
}
/* 坐标层只准备步数，实际加减速和 DDA 全交给 Motor Test。 */
static ScbMotionResult start_calibrated(ScbCore *c,uint32_t start,uint32_t maximum,uint32_t acceleration) {
    if(!c->motor.total) return SCB_MOTION_OK;
    if(!c->io.test_start || !c->io.test_state || !c->io.test_stop) return SCB_MOTION_CONFIG;
    ScbTestPlan plan;
    ScbMotionResult r=scb_position_plan(&c->motor,&c->motor_config,start,maximum,acceleration,c->magnet,&plan);
    if(r!=SCB_MOTION_OK) return r;
    for(unsigned i=0;i<2;++i) c->coordinated_start[i]=c->motor.position[i];
    if(!c->io.test_start(c->io.ctx,&plan)) return SCB_MOTION_GPIO;
    c->motor.moving=c->test_motion=c->tracked_motion=true;
    return SCB_MOTION_OK;
}

/* Dispatch complete commands to status, sensing, LED, motion and stop handlers. */
static void command(ScbCore *c, char *line, int64_t now) {
    char *args[9]; unsigned n = 0, id = 0; char *save = NULL;
    for (char *t = strtok_r(line, " \t\r", &save); t; t = strtok_r(NULL, " \t\r", &save)) {
        if (n == 9) { reply(c, "ERR", 0, "ARGS"); return; }
        args[n++] = t;
    }
    if (!n) return;
    if (args[0][0] == '@') {
        long number;
        if (!integer(args[0] + 1, 0, INT_MAX, &number)) { reply(c, "ERR", 0, "ID"); return; }
        id = (unsigned)number;
        for (unsigned i = 1; i < n; ++i) args[i - 1] = args[i];
        if (!--n) { reply(c, "ERR", id, "ARGS"); return; }
    }
    const char *cmd = args[0];
    if (!strcmp(cmd,"MOTION_CAPS") && n==1) {
        ScbTestState s;
        unsigned ready=c->io.test_state && c->io.test_state(c->io.ctx,&s);
        emit(c,"STATUS %u coordinated=%u transfer=%u axes=xy pos=1 max_sps=10000 move_us=30000000 magnet_us=5000000 hold_us=5000000",id,ready,ready);
        return;
    }
    if (!strcmp(cmd,"MOTION_BEGIN") && n==3) {
        long ms;
        if (!integer(args[1],1,30000,&ms) || strcmp(args[2],"CONFIRM")) goto bad_args;
        if (!require_armed(c,id,now)) return;
        if (!calibrated(c)) { reply(c,"ERR",id,"CALIBRATION_REQUIRED");return; }
        if (c->magnet || !c->motor.referenced || !c->motor.enabled || c->transfer_deadline) { reply(c,"ERR",id,"REFERENCE_REQUIRED");return; }
        c->transfer_deadline=now+ms*1000;reply(c,"ACK",id,cmd);return;
    }
    if (!strcmp(cmd,"MOTION_END") && n==1) {
        if (c->moving) { reply(c,"ERR",id,"BUSY");return; }
        if (!power_off(c)) { scb_core_fault(c,"GPIO");return; }
        c->armed=false;reply(c,"ACK",id,cmd);return;
    }
    if (!strcmp(cmd,"MOTOR_COORD") && n==7) {
        if (!require_armed(c,id,now)) return;
        if (!positioning_calibrated(c) || (c->magnet && !calibrated(c)) || !c->motor.referenced || !c->motor.enabled) { reply(c,"ERR",id,"CALIBRATION_REQUIRED");return; }
        if (!c->io.test_start || !c->io.test_state || !c->io.test_stop || (c->magnet && !c->transfer_deadline)) { reply(c,"ERR",id,"UNVERIFIED_TRANSFER");return; }
        double x,y,old_x,old_y;long rates[3];
        if (!number(args[1],&x) || !number(args[2],&y) || strcmp(args[6],"CONFIRM")) goto bad_args;
        for(unsigned i=0;i<3;++i) if(!integer(args[i+3],1,i==2 ? 1000000 : 10000,&rates[i])) goto bad_args;
        if (scb_position_get(&c->motor,&c->motor_config,&old_x,&old_y)!=SCB_MOTION_OK) { reply(c,"ERR",id,"REFERENCE_REQUIRED");return; }
        double quantum=1/c->motor_config.steps_per_mm[0]+1/c->motor_config.steps_per_mm[1];
        /* Convex travel envelope plus the derived worst DDA quantization margin.
         * No ISR floating-point geometry or unbounded preflight pulse simulation. */
        double points[]={old_x,x,old_y,y};
        for(unsigned i=0;i<4;++i) if(points[i]<c->motor_config.min_mm[i/2]+quantum || points[i]>c->motor_config.max_mm[i/2]-quantum) {
            scb_core_fault(c,"LIMIT");reply(c,"ERR",id,"QUANTIZATION_MARGIN");return;
        }
        ScbMotionResult r=scb_position_target(&c->motor,&c->motor_config,x,y);
        if(r!=SCB_MOTION_OK) { start_motor_result(c,id,r,now);return; }
        if(!c->motor.total) { reply(c,"ACK",id,cmd);reply(c,"DONE",id,"COORDINATED");return; }
        r=start_calibrated(c,(uint32_t)rates[0],(uint32_t)rates[1],(uint32_t)rates[2]);
        if(r!=SCB_MOTION_OK) {
            scb_core_fault(c,"MOTOR_PROFILE");reply(c,"ERR",id,"MOTOR_PROFILE");return;
        }
        c->test_motion=c->coordinated_motion=c->moving=true;
        c->move_id=id;c->move_started=now;reply(c,"ACK",id,cmd);return;
    }
    if (!strcmp(cmd,"MTEST_STATUS") && n==1) {
        ScbTestState s;
        bool available=c->io.test_state && c->io.test_state(c->io.ctx,&s);
        emit(c,"STATUS %u available=%u enabled=%u busy=%u failed=%u limit=65535 reference=1",id,
             available,available && s.enabled,available && (s.busy[0]||s.busy[1]),available && s.failed);
        return;
    }
    if (!strcmp(cmd,"MTEST_BUDGET") && n==2) {
        long ms;
        if (!integer(args[1],1,30000,&ms)) goto bad_args;
        if (c->moving || c->magnet || c->diagnostic_deadline || c->fault[0]) { reply(c,"ERR",id,"BUSY"); return; }
        c->diagnostic_deadline=now+ms*1000;
        reply(c,"ACK",id,cmd);return;
    }
    if (!strcmp(cmd,"MTEST_POSITION") && n==1) {
        ScbTestState s;
        if (!c->io.test_state || !c->io.test_state(c->io.ctx,&s)) { reply(c,"ERR",id,"UNAVAILABLE"); return; }
        emit(c,"STATUS %u a=%lld b=%lld busy=%u failed=%u boot=%u generation=%u fault=%s",id,
             (long long)s.position[0],(long long)s.position[1],s.busy[0]||s.busy[1],
             s.failed || c->fault[0],c->diagnostic_boot,c->diagnostic_generation,c->fault[0] ? c->fault : "NONE");
        return;
    }
    if (!strcmp(cmd,"MTEST_AXIS") && n==2 && (!strcmp(args[1],"A")||!strcmp(args[1],"B"))) {
        ScbTestState s; unsigned i=!strcmp(args[1],"B");
        if (!c->io.test_state || !c->io.test_state(c->io.ctx,&s)) { reply(c,"ERR",id,"UNAVAILABLE"); return; }
        emit(c,"STATUS %u requested=%ld issued=%u remaining=%u sps=%u dir=%d busy=%u",id,
             (long)s.requested[i],s.issued[i],(unsigned)abs(s.requested[i])-s.issued[i],s.speed[i],
             s.requested[i]>0 ? 1 : s.requested[i]<0 ? -1 : 0,s.busy[i]); return;
    }
    if ((!strcmp(cmd,"MOTOR_TEST") || !strcmp(cmd,"MTEST_RETURN")) && n==8) {
        if (!require_armed(c,id,now)) return;
        if ((c->magnet && (!c->diagnostic_magnet_latched || strcmp(cmd,"MOTOR_TEST"))) || c->motor.enabled || c->snapshot_pending) { reply(c,"ERR",id,"BUSY"); return; }
        long v[5];
        bool reference=!strcmp(args[7],"CONFIRM16_REFERENCE");
        if (strcmp(args[6],"0") || (!reference && strcmp(args[7],"CONFIRM16"))) goto bad_args;
        for(unsigned i=0;i<5;++i) if(!integer(args[i+1],-1000000,1000000,&v[i])) goto bad_args;
        ScbTestPlan p={.steps={(int32_t)v[0],(int32_t)v[1]},.start=(uint32_t)v[2],
                      .maximum=(uint32_t)v[3],.acceleration=(uint32_t)v[4],.reference_profile=reference};
        if (!strcmp(cmd,"MTEST_RETURN")) {
            if (reference) goto bad_args;
            p.coordinated=true;
        }
        p.magnet_hold=c->diagnostic_magnet_latched;
        if (!scb_test_valid(&p)) goto bad_args;
        if (!c->io.test_start || !c->io.test_state || !c->io.test_stop) { reply(c,"ERR",id,"UNAVAILABLE"); return; }
        if (!c->diagnostic_magnet_latched && !power_off(c)) { scb_core_fault(c,"GPIO"); return; }
        if (!c->io.test_start(c->io.ctx,&p)) { scb_core_fault(c,"MOTOR_TIMER"); reply(c,"ERR",id,"MOTOR_TIMER"); return; }
        c->test_motion=c->moving=true; c->move_id=id; c->move_started=now;
        reply(c,"ACK",id,"MOTOR_TEST"); return;
    }
    if (!strcmp(cmd,"MTEST_MAGNET") && n==2) {
        bool on=!strcmp(args[1],"ON");
        if (!on && strcmp(args[1],"OFF")) goto bad_args;
        if (on && (c->fault[0] || !c->armed || now-c->last_ping>=SCB_LINK_TIMEOUT_US)) {
            reply(c,"ERR",id,"NOT_ARMED");return;
        }
        if (on && (c->diagnostic_deadline || c->transfer_deadline || c->motor.enabled ||
                   (c->moving && (!c->test_motion || c->tracked_motion)))) {
            reply(c,"ERR",id,"BUSY");return;
        }
        if (!c->io.write(c->io.ctx,SCB_PIN_MAGNET,on)) { scb_core_fault(c,"GPIO");return; }
        c->magnet=c->diagnostic_magnet_latched=on;c->magnet_pulse_until=0;
        if(on) c->magnet_started=now;
        else if(!c->moving && !c->motor.enabled) c->armed=false;
        reply(c,"ACK",id,cmd);return;
    }
    if (!strcmp(cmd,"MTEST_MAGNET_ON") && n==1) {
        if (!require_armed(c,id,now)) return;
        if (c->motor.enabled || c->magnet || c->transfer_deadline || c->diagnostic_deadline) {
            reply(c,"ERR",id,"BUSY"); return;
        }
        if (!c->io.write(c->io.ctx,SCB_PIN_MAGNET,true)) { scb_core_fault(c,"GPIO"); return; }
        c->magnet=true; c->diagnostic_magnet_latched=true;
        c->magnet_started=now; c->magnet_pulse_until=0;
        reply(c,"ACK",id,cmd); return;
    }
    if (!strcmp(cmd,"MAGNET_PULSE") && n==3) {
        if (!require_armed(c,id,now)) return;
        long ms;
        if (!integer(args[1],1,1000,&ms) || strcmp(args[2],"CONFIRM")) goto bad_args;
        if (c->motor.enabled || c->magnet || c->snapshot_pending) { reply(c,"ERR",id,"BUSY"); return; }
        if (!c->io.write(c->io.ctx,SCB_PIN_MAGNET,true)) { scb_core_fault(c,"GPIO"); return; }
        c->magnet=true; c->magnet_started=now; c->magnet_pulse_until=now+ms*1000;
        reply(c,"ACK",id,"MAGNET_PULSE"); return;
    }
    if (!strcmp(cmd, "PING") && n == 1) {
        c->last_ping = now; reply(c, "ACK", id, "PING"); return;
    }
    if (!strcmp(cmd, "CLEAR_FAULT") && n == 1) {
        /* This resets the latch only; it never arms or moves the mechanism. */
        if (c->moving || c->snapshot_pending) { reply(c, "ERR", id, "BUSY"); return; }
        if (!power_off(c)) { scb_core_fault(c, "GPIO"); reply(c, "ERR", id, "GPIO"); return; }
        c->armed = false;
        ScbMotionResult reset = motor_initialize(c, now);
        if (reset == SCB_MOTION_GPIO) { scb_core_fault(c, "GPIO"); reply(c,"ERR",id,"GPIO"); return; }
        c->fault[0] = '\0';
        reply(c, "ACK", id, cmd); return;
    }
    if ((!strcmp(cmd, "STOP") || !strcmp(cmd, "DISARM")) && n == 1) {
        c->diagnostic_deadline=0;
        bool busy = c->moving; unsigned old = c->move_id;
        if (!power_off(c)) { scb_core_fault(c, "GPIO"); reply(c, "ERR", id, "GPIO"); return; }
        c->armed = c->moving = false;
        c->tracker.initialized = false; c->tracker.pending_count = 0;
        if (busy) reply(c, "ERR", old, "STOPPED");
        reply(c, "ACK", id, cmd); return;
    }
    if (!strcmp(cmd, "IDLE") && n == 1) {
        /* Keep declared calibration, but disabling outputs discards position reference. */
        if (c->moving) { reply(c, "ERR", id, "BUSY"); return; }
        if (!power_off(c)) { scb_core_fault(c, "GPIO"); reply(c, "ERR", id, "GPIO"); return; }
        c->armed = false;
        reply(c, "ACK", id, cmd); return;
    }
    if (!strcmp(cmd, "STATUS") && n == 1) {
        emit(c, "STATUS %u armed=%u moving=%u magnet=%u origin=%u steps=%u polarity=%s fault=%s manual_magnet=%u", id,
             c->armed, c->moving, c->magnet, c->motor.referenced, 0U,
             c->active_low ? "LOW" : "HIGH", c->fault[0] ? c->fault : "NONE", c->diagnostic_magnet_latched);
        return;
    }
    if (!strcmp(cmd, "SNAPSHOT") && n == 1) {
        if (c->fault[0]) { reply(c, "ERR", id, "FAULT_LATCHED"); return; }
        if (c->moving || c->snapshot_pending) { reply(c, "ERR", id, "BUSY"); return; }
        if (!c->board_ready) { reply(c, "ERR", id, "NOT_READY"); return; }
        c->snapshot_pending = true; c->snapshot_id = id;
        c->snapshot_after = c->scan_frames; return;
    }
    if (!strcmp(cmd, "INPUTS") && n == 1) {
        char levels[9];
        for (unsigned col = 0; col < 8; ++col)
            levels[col] = c->io.read(c->io.ctx, columns[col]) ? '1' : '0';
        levels[8] = '\0';
        /* Instantaneous pin levels in DIG_OUT1..8 order, not a board scan. */
        emit(c, "STATUS %u inputs=%s", id, levels);
        return;
    }
    if (!strcmp(cmd, "DEBOUNCE") && n == 1) {
        /* The bounded history survives UI refreshes; no change to scan timing. */
        for (unsigned i = 0; i < c->debounce_log_size; ++i) {
            unsigned slot = (c->debounce_log_next + 8U - c->debounce_log_size + i) % 8U;
            emit(c, "DBSCAN frame=%u raw=%016llX stable=%016llX count=%u need=%u updated=%u known=%u",
                 c->debounce_log[slot].frame,
                 (unsigned long long)c->debounce_log[slot].raw,
                 (unsigned long long)c->debounce_log[slot].accepted,
                 c->debounce_log[slot].count, SCB_DEBOUNCE_SCANS,
                 c->debounce_log[slot].updated, c->debounce_log[slot].known);
        }
        reply(c, "ACK", id, "DEBOUNCE"); return;
    }
    if (!strcmp(cmd, "TIMING") && n == 1) {
        emit(c, "TIMING %u frames=%u frame_us=%u max_us=%u misses=%u debounce_us=%u", id,
             c->scan_frames, c->frame_us, c->max_frame_us, c->scan_misses, c->debounce_us);
        return;
    }
    if (!strcmp(cmd, "PLATFORM") && n == 1) {
        ScbPlatformStats s;
        if (!c->io.stats || !c->io.stats(c->io.ctx, &s)) {
            reply(c, "ERR", id, "UNAVAILABLE"); return;
        }
        emit(c, "PLATFORM %u led_us=%u max_us=%u late=%u failed=%u heap=%u min_heap=%u", id,
             s.led_last_us, s.led_max_us, s.led_late, s.led_failed, s.heap_free, s.heap_min);
        return;
    }
    if ((!strcmp(cmd, "SCAN") && n == 1) ||
        (!strcmp(cmd, "RAW") && (n == 1 || (n == 2 && !strcmp(args[1], "TRACE"))))) {
        bool raw = !strcmp(cmd, "RAW");
        if (raw ? !c->scan_frames : !c->board_ready) {
            reply(c, "ERR", id, "NOT_READY"); return;
        }
        board_report(c, raw);
        if (raw && n == 2) {
            uint64_t bits = occupancy_bits(c->raw_frame);
            for (unsigned row = 0; row < 8; ++row)
                sensor_row_report(c, "SENSOR_RAW", row, c->raw_inputs[row], bits, c->scan_frames);
        } else if (!raw) sensor_trace(c, now, true);
        reply(c, "ACK", id, cmd); return;
    }
    if (!strcmp(cmd, "ARM") && n == 1) {
        if (c->fault[0]) { reply(c, "ERR", id, "FAULT_LATCHED"); return; }
        if (now - c->last_ping >= SCB_LINK_TIMEOUT_US || c->last_ping == 0) {
            reply(c, "ERR", id, "PING_REQUIRED"); return;
        }
        if (c->moving) { reply(c, "ERR", id, "BUSY"); return; }
        c->armed = true; reply(c, "ACK", id, cmd); return;
    }
    if (!strcmp(cmd, "MOTOR_RESET") && n == 1) {
        if (c->armed || c->moving || c->magnet || c->snapshot_pending) { reply(c,"ERR",id,"BUSY"); return; }
        c->motor_config = (ScbMotionConfig){0};
        c->calibration_fields = c->microsteps = c->pickup_us = c->release_us = 0;
        memset(c->square_pitch,0,sizeof(c->square_pitch)); memset(c->square_offset,0,sizeof(c->square_offset));
        if (motor_initialize(c,now) == SCB_MOTION_GPIO) { scb_core_fault(c,"GPIO"); return; }
        reply(c,"ACK",id,cmd); return;
    }
    if (configure_motor(c, args, n, id, now)) return;
    if (!strcmp(cmd, "MOTOR_STATUS") && n == 1) {
        ScbTestState test_state;
        unsigned test=c->io.test_state && c->io.test_state(c->io.ctx,&test_state);
        emit(c, "STATUS %u config=%u required=%u origin=%u enabled=%u moving=%u microsteps=%u verified=0 test=%u kinematics=cartesian", id,
             c->calibration_fields, SCB_MOTOR_CALIBRATION_FIELDS, c->motor.referenced,
             c->motor.enabled, c->motor.moving, c->microsteps,test); return;
    }
    if (!strcmp(cmd, "MOTOR_POSITION") && n == 1) {
        double x, y; ScbMotionResult r = scb_position_get(&c->motor,&c->motor_config, &x, &y);
        if (r == SCB_MOTION_OK) emit(c, "STATUS %u x_mm=%.9g y_mm=%.9g estimated=1", id, x, y);
        else reply(c, "ERR", id, scb_motion_result_name(r));
        return;
    }
    if (!strcmp(cmd, "MOTOR_ENABLE") && n == 2 && !strcmp(args[1], "CONFIRM")) {
        if (!require_armed(c, id, now)) return;
        if (!positioning_calibrated(c)) { reply(c, "ERR", id, "CALIBRATION_REQUIRED"); return; }
        if (c->motor.enabled) { reply(c, "ERR", id, "BUSY"); return; }
        if (c->magnet) { reply(c, "ERR", id, "MAGNET_ACTIVE"); return; }
        ScbMotionResult r = c->io.write(c->io.ctx,SCB_PIN_MOTOR_EN,false) ? SCB_MOTION_OK:SCB_MOTION_GPIO;
        if(r==SCB_MOTION_OK) c->motor.enabled=true;
        if (r == SCB_MOTION_OK) c->motor_enabled_at = now;
        else if (r == SCB_MOTION_GPIO) scb_core_fault(c, "GPIO");
        reply(c, r == SCB_MOTION_OK ? "ACK" : "ERR", id, r == SCB_MOTION_OK ? cmd : scb_motion_result_name(r)); return;
    }
    if (!strcmp(cmd, "MOTOR_REFERENCE") && n == 3) {
        double x, y;
        if (!number(args[1], &x) || !number(args[2], &y)) goto bad_args;
        if (!require_armed(c, id, now)) return;
        if (!positioning_calibrated(c) || !c->motor.enabled) { reply(c, "ERR", id, "ENABLE_AND_CALIBRATE_FIRST"); return; }
        ScbMotionResult r = scb_position_reference(&c->motor,&c->motor_config, x, y);
        if (r == SCB_MOTION_LIMIT) scb_core_fault(c, "LIMIT");
        reply(c, r == SCB_MOTION_OK ? "ACK" : "ERR", id, r == SCB_MOTION_OK ? cmd : scb_motion_result_name(r)); return;
    }
    if ((!strcmp(cmd, "MOTOR_JOG") || !strcmp(cmd, "MOTOR_XY")) && n == 3) {
        if (!require_armed(c, id, now)) return;
        if (!positioning_calibrated(c)) { reply(c, "ERR", id, "CALIBRATION_REQUIRED"); return; }
        if (c->magnet) { reply(c, "ERR", id, "MAGNET_ACTIVE"); return; }
        ScbMotionResult r;
        if (!strcmp(cmd, "MOTOR_JOG")) {
            long steps;
            if ((strcmp(args[1], "A") && strcmp(args[1], "B")) ||
                !integer(args[2], -SCB_MAX_JOG_STEPS, SCB_MAX_JOG_STEPS, &steps) || !steps) goto bad_args;
            r = scb_position_relative(&c->motor,&c->motor_config, !strcmp(args[1], "A") ? (int32_t)steps : 0,
                                      !strcmp(args[1], "B") ? (int32_t)steps : 0);
        } else {
            double x, y;
            if (!number(args[1], &x) || !number(args[2], &y)) goto bad_args;
            r = scb_position_target(&c->motor,&c->motor_config,x,y);
        }
        if(r==SCB_MOTION_OK) {
            // 普通定位也走同一个定时器；默认起速沿用 Motor Test 的 3000。
            r=start_calibrated(c,0,10000,1000000);
        }
        start_motor_result(c, id, r, now); return;
    }
    if (!strcmp(cmd, "HOME") && n == 1) {
        reply(c, "ERR", id, "NO_HOME_SWITCHES"); return;
    }
    if ((!strcmp(cmd, "SET_STEPS") || !strcmp(cmd, "ORIGIN") || !strcmp(cmd, "JOG"))) {
        reply(c, "ERR", id, "USE_COREXY_CALIBRATION"); return;
    }
    if (!strcmp(cmd, "POLARITY") && n == 2) {
        if (c->moving || c->snapshot_pending) { reply(c, "ERR", id, "BUSY"); return; }
        if (strcmp(args[1], "LOW") && strcmp(args[1], "HIGH")) goto bad_args;
        c->active_low = !strcmp(args[1], "LOW");
        c->debounce_log_next = c->debounce_log_size = 0;
        scb_debouncer_initialize(&c->debounce, SCB_DEBOUNCE_SCANS);
        scb_move_tracker_initialize(&c->tracker); c->board_ready = false; c->row = 0;
        c->sensor_trace_pending = false; c->sensor_trace_at = 0;
        c->sensor_trace_rows = 0; c->sensor_reported_bits = 0;
        if (!set_row(c, 0)) { scb_core_fault(c, "GPIO"); return; }
        c->row_ready_at = now + SCB_SCAN_SETTLE_US;
        c->frame_started_at = now;
        c->scan_frames = c->frame_us = c->max_frame_us = c->scan_misses = c->debounce_us = 0;
        reply(c, "ACK", id, cmd); return;
    }
    if (!strcmp(cmd, "MAGNET") && n == 2) {
        if (strcmp(args[1], "ON") && strcmp(args[1], "OFF")) goto bad_args;
        bool on = !strcmp(args[1], "ON");
        if (c->moving) { reply(c, "ERR", id, "BUSY"); return; }
        if (on && !require_armed(c, id, now)) return;
        if (on && c->motor.enabled && !c->transfer_deadline) { reply(c,"ERR",id,"MOTOR_ACTIVE"); return; }
        if (!c->io.write(c->io.ctx, SCB_PIN_MAGNET, on)) { scb_core_fault(c, "GPIO"); return; }
        if (on && !c->magnet) { c->magnet_started = now; c->magnet_pulse_until=0; }
        if (!on) c->magnet_pulse_until=0;
        c->diagnostic_magnet_latched=false;
        c->magnet = on;
        reply(c, "ACK", id, cmd); return;
    }
    if (!strcmp(cmd, "LED_CLEAR") && n == 1) {
        scb_led_clear(&c->leds);
        if (!c->io.show_leds(c->io.ctx, &c->leds)) { reply(c, "ERR", id, "LED"); return; }
        reply(c, "ACK", id, cmd); return;
    }
    if (!strcmp(cmd, "GUIDE") && n == 2) {
        if (strlen(args[1]) != 16) goto bad_args;
        for (unsigned i = 0; i < 16; ++i)
            if (!strchr("0123456789abcdefABCDEF", args[1][i])) goto bad_args;
        char *end; errno = 0;
        unsigned long long mask = strtoull(args[1], &end, 16);
        if (errno || *end) goto bad_args;
        scb_led_clear(&c->leds);
        for (unsigned i = 0; i < 64; ++i)
            if (mask & (1ULL << i)) scb_led_set_square(&c->leds, i, (ScbRgb){0, 20, 0});
        if (!c->io.show_leds(c->io.ctx, &c->leds)) { reply(c, "ERR", id, "LED"); return; }
        reply(c, "ACK", id, cmd); return;
    }
    if (!strcmp(cmd, "LED") && n == 5) {
        int sq = scb_square_index(args[1]); long r, g, b;
        if (sq < 0 || !integer(args[2], 0, 255, &r) || !integer(args[3], 0, 255, &g) ||
            !integer(args[4], 0, 255, &b)) goto bad_args;
        if (r > SCB_LED_CHANNEL_LIMIT) r = SCB_LED_CHANNEL_LIMIT;
        if (g > SCB_LED_CHANNEL_LIMIT) g = SCB_LED_CHANNEL_LIMIT;
        if (b > SCB_LED_CHANNEL_LIMIT) b = SCB_LED_CHANNEL_LIMIT;
        scb_led_set_square(&c->leds, (unsigned)sq, (ScbRgb){(uint8_t)r, (uint8_t)g, (uint8_t)b});
        if (!c->io.show_leds(c->io.ctx, &c->leds)) { reply(c, "ERR", id, "LED"); return; }
        reply(c, "ACK", id, cmd); return;
    }
    if (!strcmp(cmd, "MARK") && n == 4) {
        int from = scb_square_index(args[1]), to = scb_square_index(args[2]);
        if (from < 0 || to < 0 || (strcmp(args[3], "LEGAL") && strcmp(args[3], "ILLEGAL"))) goto bad_args;
        scb_led_mark_move(&c->leds, (unsigned)from, (unsigned)to, !strcmp(args[3], "LEGAL"));
        if (!c->io.show_leds(c->io.ctx, &c->leds)) { reply(c, "ERR", id, "LED"); return; }
        reply(c, "ACK", id, cmd); return;
    }
    if ((!strcmp(cmd, "GOTO") && n == 2) || (!strcmp(cmd, "MOVE") && n == 3)) {
        if (!require_armed(c, id, now)) return;
        /* No verified approach/drag path or complete transfer state machine yet. */
        reply(c, "ERR", id, "PATH_UNVERIFIED"); return;
    }
bad_args:
    reply(c, "ERR", id, "COMMAND_OR_ARGS");
}

/* Assemble UART bytes into command lines; discard malformed or overlong lines. */
void scb_core_feed(ScbCore *c, const void *bytes, size_t len, int64_t now) {
    /* A late PING must not conceal an already-expired motion watchdog. */
    (void)motion_watchdogs(c, now);
    const unsigned char *p = bytes;
    for (size_t i = 0; i < len; ++i) {
        unsigned char ch = p[i];
        if (ch == '\n') {
            if (c->discard_line) reply(c, "ERR", 0, "LINE_DROPPED");
            else { c->input[c->input_len] = 0; command(c, c->input, now); }
            c->input_len = 0; c->discard_line = false;
        } else if (!c->discard_line) {
            if ((ch < 32 && ch != '\t' && ch != '\r') || ch > 126 ||
                c->input_len >= sizeof(c->input) - 1U) {
                c->discard_line = true; c->input_len = 0;
            } else c->input[c->input_len++] = (char)ch;
        }
    }
}

/* GPTimer produces pulses; the control task only checks progress and safety. */
static bool motion_watchdogs(ScbCore *c, int64_t now) {
    if((c->armed || c->moving || c->magnet) && (now<c->motion_last_tick || now<0 || now>INT64_MAX-SCB_MOVE_TIMEOUT_US)) {
        scb_core_fault(c,"CLOCK");return false;
    }
    c->motion_last_tick=now;
    if(c->diagnostic_deadline && now>=c->diagnostic_deadline) { scb_core_fault(c,"HOMING_TIMEOUT");return false; }
    if(c->transfer_deadline && now>=c->transfer_deadline) { scb_core_fault(c,"TRANSFER_TIMEOUT");return false; }
    if ((c->armed || c->moving || c->magnet) && now - c->last_ping >= SCB_LINK_TIMEOUT_US) {
        scb_core_fault(c, "LINK_TIMEOUT"); return false;
    }
    if (c->magnet && c->magnet_pulse_until && now>=c->magnet_pulse_until) {
        if (!power_off(c)) { scb_core_fault(c,"GPIO"); return false; }
        c->armed=false;
    }
    if (c->magnet && !c->diagnostic_magnet_latched && now - c->magnet_started >= SCB_MAGNET_MAX_US) {
        scb_core_fault(c, "MAGNET_TIMEOUT"); return false;
    }
    if (c->motor.enabled && !c->moving && now - c->motor_enabled_at >= SCB_MOTOR_IDLE_HOLD_US) {
        scb_core_fault(c, "HOLD_TIMEOUT"); return false;
    }
    if (!c->moving) return true;
    if (now - c->move_started >= SCB_MOVE_TIMEOUT_US) {
        scb_core_fault(c, "MOTION_TIMEOUT"); return false;
    }
    return true;
}
static void motion_tick(ScbCore *c, int64_t now) {
    if (!motion_watchdogs(c, now) || !c->moving) return;
    ScbTestState s;
    if (!c->test_motion || !c->io.test_state || !c->io.test_state(c->io.ctx,&s) || s.failed) {
        scb_core_fault(c,"MOTOR_TIMER"); return;
    }
    if(c->tracked_motion) for(unsigned i=0;i<2;++i)
        c->motor.position[i]=c->coordinated_start[i]+(c->motor.sign[i]>0 ? (int64_t)s.issued[i] : -(int64_t)s.issued[i]);
    bool busy=s.busy[0] || s.busy[1];
    if (!busy) {
        if(c->coordinated_motion) {
            c->motor.moving=false;c->moving=c->test_motion=c->coordinated_motion=c->tracked_motion=false;
            c->motor_enabled_at=now; /* At most the existing 5 s idle hold. */
            reply(c,"DONE",c->move_id,"COORDINATED");return;
        }
        if(c->test_motion && c->diagnostic_magnet_latched && c->io.test_finish) {
            if(!c->io.test_finish(c->io.ctx)) {
                scb_core_fault(c,"GPIO");return;
            }
            c->moving=c->test_motion=false;
            c->motor.enabled=c->motor.moving=c->motor.referenced=false;
            c->ignore_frames=SCB_DEBOUNCE_SCANS+1;
            scb_move_tracker_initialize(&c->tracker);
            reply(c,"DONE",c->move_id,"MOTION");return;
        }
        /* One-shot diagnostics: disable immediately and never preserve a reference
         * after losing holding torque. DONE is pulse completion, not relocation. */
        if (!power_off(c)) { scb_core_fault(c, "GPIO"); return; }
        c->armed = c->moving = false;
        c->ignore_frames = SCB_DEBOUNCE_SCANS + 1;
        scb_move_tracker_initialize(&c->tracker);
        reply(c, "DONE", c->move_id, "MOTION");
        if (c->board_ready) board_report(c, false);
    }
}

/* Advance motion/watchdogs and scanning once per control-task tick. */
void scb_core_tick(ScbCore *c, int64_t now) {
    motion_tick(c, now);
    scan_tick(c, now);
}
