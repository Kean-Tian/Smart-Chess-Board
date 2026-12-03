#include "scb_core.h"
#include "board_pins.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include <limits.h>

typedef struct {
    bool pins[SCB_GPIO_COUNT], board[64], fail_pulse;
    unsigned x_pulses, y_pulses, renders;
    char output[65536];
    size_t used;
    ScbTestMotor diagnostic;
} Fake;
static bool write_pin(void *v, unsigned pin, bool high) {
    Fake *f = v; assert(pin < SCB_GPIO_COUNT);
    if (high && !f->pins[pin] && (pin == SCB_PIN_X_STEP || pin == SCB_PIN_Y_STEP)) {
        assert(!f->pins[SCB_PIN_MOTOR_EN]);
        if (f->fail_pulse) return false;
        if (pin == SCB_PIN_X_STEP) ++f->x_pulses; else ++f->y_pulses;
    }
    f->pins[pin] = high; return true;
}
static bool read_pin(void *v, unsigned pin) {
    Fake *f = v;
    const unsigned columns[] = SCB_COLUMN_PINS;
    unsigned col = 0;
    while (col < 8 && columns[col] != pin) ++col;
    assert(col < 8);
    unsigned row = (unsigned)f->pins[SCB_PIN_ROW_A0] |
                   ((unsigned)f->pins[SCB_PIN_ROW_A1] << 1) |
                   ((unsigned)f->pins[SCB_PIN_ROW_A2] << 2);
    /* Model the measured sensor behavior independently of firmware polarity:
       a placed magnet produces a HIGH digital output. */
    return f->board[row * 8 + col];
}
static bool leds(void *v, const ScbLedGrid *grid) {
    Fake *f = v; assert(grid); ++f->renders; return true;
}
static void emit(void *v, const char *s) {
    Fake *f = v; size_t n = strlen(s); assert(n && s[n - 1] == '\n');
    assert(n + f->used < sizeof(f->output));
    memcpy(f->output + f->used, s, n + 1); f->used += n;
}
static void init(ScbCore *c, Fake *f) {
    memset(f, 0, sizeof(*f));
    assert(scb_core_init(c, (ScbIo){.ctx = f, .write = write_pin, .read = read_pin,
        .show_leds = leds, .emit = emit}, 1));
    assert(f->pins[SCB_PIN_MOTOR_EN] && !f->pins[SCB_PIN_MAGNET]);
    assert(!c->active_low);
}
static void cmd(ScbCore *c, const char *s, int64_t now) { scb_core_feed(c, s, strlen(s), now); }
static void ticks(ScbCore *c, int64_t start, int count) {
    for (int i = 1; i <= count; ++i) scb_core_tick(c, start + i * 1000);
}
static void contains(Fake *f, const char *s) { if (!strstr(f->output, s)) { fprintf(stderr, "Missing %s\n%s", s, f->output); assert(0); } }

static void test_debounce_evidence(void) {
    ScbCore c; Fake f; init(&c, &f);
    ticks(&c, 1, 30); /* Establish empty accepted occupancy. */
    f.board[0] = true;
    ticks(&c, 30001, 10); /* First occupied scan only. */
    assert(!c.stable[0] && c.debounce.candidate_count == 1);
    cmd(&c, "@800 DEBOUNCE\n", 40002);
    contains(&f, "DBSCAN frame=4 raw=0000000000000001 stable=0000000000000000 count=1 need=2 updated=0 known=1\n");
    ticks(&c, 40001, 10);
    assert(c.stable[0] && c.debounce.candidate_count == 2);
    cmd(&c, "@801 DEBOUNCE\n", 50002);
    contains(&f, "DBSCAN frame=5 raw=0000000000000001 stable=0000000000000001 count=2 need=2 updated=1 known=1\n");
    /* A return to occupied breaks a one-frame empty candidate. */
    f.board[0] = false; ticks(&c, 50001, 10);
    f.board[0] = true; ticks(&c, 60001, 10);
    f.board[0] = false; ticks(&c, 70001, 10);
    assert(c.stable[0] && c.debounce.candidate_count == 1);
    ticks(&c, 80001, 10);
    assert(!c.stable[0]);
    cmd(&c, "@802 DEBOUNCE\n", 90002);
    contains(&f, "DBSCAN frame=8 raw=0000000000000000 stable=0000000000000001 count=1 need=2 updated=0 known=1\n");
    contains(&f, "DBSCAN frame=9 raw=0000000000000000 stable=0000000000000000 count=2 need=2 updated=1 known=1\n");
    contains(&f, "ACK 802 DEBOUNCE\n");
    assert(c.debounce_log_size == 8); /* Bounded history, no per-scan serial stream. */
}
static void test_board(void) {
    ScbCore c; Fake f; init(&c, &f);
    f.board[0] = f.board[63] = f.board[12] = true;
    ticks(&c, 1, 30);
    assert(c.board_ready); contains(&f, "BOARD 8000000000001001\n");
    f.board[12] = false; ticks(&c, 30001, 30); contains(&f, "EVENT LIFT e2\n");
    f.board[28] = true; ticks(&c, 60001, 30); contains(&f, "EVENT MOVE e2e4\n");
    cmd(&c, "@4 SCAN\n", 91000); contains(&f, "ACK 4 SCAN\n");
    cmd(&c, "@5 RAW\n", 92000); contains(&f, "RAW 8000000010000001\n");
    cmd(&c, "POLARITY LOW\n", 93000); assert(!c.board_ready);
    ticks(&c, 93000, 30); assert(c.stable[1] && !c.stable[0]);
    cmd(&c, "POLARITY HIGH\n", 124000);
    ticks(&c, 124000, 30); assert(!c.stable[1] && c.stable[0]);
}
static void test_scan_covers_all_64_squares(void) {
    ScbCore c; Fake f; init(&c, &f);
    int64_t now = 1;
    for (unsigned square = 0; square < 64; ++square) {
        memset(f.board, 0, sizeof(f.board));
        f.board[square] = true;
        ticks(&c, now, 40);
        now += 40000;
        assert(c.board_ready);
        for (unsigned other = 0; other < 64; ++other)
            assert(c.stable[other] == (other == square));
        char expected[40];
        snprintf(expected, sizeof(expected), "BOARD %016llX\n", 1ULL << square);
        contains(&f, expected);
    }
    memset(f.board, 0, sizeof(f.board));
    ticks(&c, now, 40);
    for (unsigned square = 0; square < 64; ++square) assert(!c.stable[square]);
    contains(&f, "BOARD 0000000000000000\n");
}
static unsigned sensor_lines(const Fake *f) {
    unsigned count = 0;
    const char *cursor = f->output;
    while ((cursor = strstr(cursor, "SENSOR ")) != NULL) { ++count; cursor += 7; }
    return count;
}
static void test_sensor_traces_use_the_accepted_frame(void) {
    ScbCore c; Fake f; init(&c, &f);
    f.board[7] = f.board[16] = true; /* h1 and a3. */
    ticks(&c, 1, 33);
    assert(c.row != 0); /* The scanner has already switched away from row 0. */
    contains(&f, "SENSOR frame=2 mux=000 A0=10:0 A1=9:0 A2=8:0 inputs=00000001 occupy=0000000000010080 polarity=HIGH\n");
    contains(&f, "mux=010 A0=10:0 A1=9:1 A2=8:0 inputs=10000000 occupy=0000000000010080 polarity=HIGH\n");
    assert(sensor_lines(&f) == 2); /* Only occupied rows are reported. */

    f.used = 0; f.output[0] = '\0';
    f.board[7] = false; f.board[63] = true;
    ticks(&c, 33001, 40);
    assert(c.sensor_trace_pending && sensor_lines(&f) == 0);
    ticks(&c, 73001, 160);
    assert(!c.sensor_trace_pending && sensor_lines(&f) == 3);
    contains(&f, "mux=000 A0=10:0 A1=9:0 A2=8:0 inputs=00000000 occupy=8000000000010000 polarity=HIGH\n");
    contains(&f, "mux=111 A0=10:1 A1=9:1 A2=8:1 inputs=00000001 occupy=8000000000010000 polarity=HIGH\n");

    f.used = 0; f.output[0] = '\0';
    cmd(&c, "@55 SCAN\n", 233500);
    assert(sensor_lines(&f) == 8); /* SCAN includes all rows and bypasses rate limiting. */
    contains(&f, "BOARD 8000000000010000\n");
    contains(&f, "ACK 55 SCAN\n");

    f.used = 0; f.output[0] = '\0';
    memset(f.board, 0, sizeof(f.board));
    ticks(&c, 233001, 40);
    assert(sensor_lines(&f) == 0 && c.sensor_trace_pending);
    contains(&f, "BOARD 0000000000000000\n");
    ticks(&c, 273001, 180);
    assert(sensor_lines(&f) == 2 && !c.sensor_trace_pending);
    contains(&f, "mux=111 A0=10:1 A1=9:1 A2=8:1 inputs=00000000 occupy=0000000000000000 polarity=HIGH\n");

    f.used = 0; f.output[0] = '\0';
    cmd(&c, "@56 SCAN\n", 454000);
    assert(sensor_lines(&f) == 8); /* Empty board still has eight raw input rows. */
    contains(&f, "mux=000 A0=10:0 A1=9:0 A2=8:0 inputs=00000000 occupy=0000000000000000 polarity=HIGH\n");

    f.used = 0; f.output[0] = '\0';
    f.board[0] = true;
    cmd(&c, "POLARITY LOW\n", 455000);
    ticks(&c, 455000, 30);
    contains(&f, "inputs=10000000 occupy=FFFFFFFFFFFFFFFE polarity=LOW\n");
    assert(sensor_lines(&f) == 8);
    const char *start = f.output, *end;
    while ((end = strchr(start, '\n')) != NULL) {
        assert((size_t)(end - start) < SCB_LINE_CAPACITY);
        start = end + 1;
    }
}
static void test_protocol(void) {
    ScbCore c; Fake f; init(&c, &f);
    contains(&f, "HELLO SCB_MASTER_PCB_V3_S3 1\n");
    cmd(&c, "@6 STATUS\n", 50); contains(&f, "polarity=HIGH fault=NONE\n");
    cmd(&c, "@7 PI", 100); cmd(&c, "NG\r\n", 200); contains(&f, "ACK 7 PING\n");
    cmd(&c, "@8 LED a1 20 0 0\n", 300); assert(c.leds.pixels[0].red == 20);
    unsigned renders = f.renders;
    cmd(&c, "@9 LED a1 256 0 0\n", 400); assert(f.renders == renders);
    contains(&f, "ERR 9 COMMAND_OR_ARGS\n");
    cmd(&c, "@10 LED_CLEAR extra\n", 500); assert(f.renders == renders);
    cmd(&c, "@11 SET_STEPS 0\n@12 SET_STEPS 9999999999999999999999\n", 600);
    assert(!c.calibration_fields);
    char longline[300]; memset(longline, 'X', sizeof(longline));
    scb_core_feed(&c, longline, sizeof(longline), 700);
    cmd(&c, "MAGNET ON\n@13 STATUS\n", 800);
    assert(!c.magnet); contains(&f, "ERR 0 LINE_DROPPED\n"); contains(&f, "STATUS 13");
    const char nul[] = "MAGNET ON\0\n";
    scb_core_feed(&c, nul, sizeof(nul)-1, 900); assert(!c.magnet);
    cmd(&c, "@-1 ARM\n", 1000); assert(!c.armed);
}
static void test_live_inputs_do_not_drive_sensor_outputs(void) {
    ScbCore c; Fake f; init(&c, &f);
    bool pins_before[SCB_GPIO_COUNT];
    memcpy(pins_before, f.pins, sizeof(pins_before));
    cmd(&c, "@41 INPUTS\n", 100);
    contains(&f, "STATUS 41 inputs=00000000\n");
    f.board[0] = f.board[7] = true;
    cmd(&c, "@42 INPUTS\n", 200);
    contains(&f, "STATUS 42 inputs=10000001\n");
    assert(!memcmp(pins_before, f.pins, sizeof(pins_before)));
    assert(!c.armed && !c.moving && !c.magnet);
    assert(!c.board_ready); /* No frame/debounce needed for live electrical inputs. */
}
static void test_fresh_raw_diagnostics_and_unchanged_stable_frames(void) {
    ScbCore c; Fake f; init(&c, &f);
    ticks(&c, 1, 10);
    assert(c.scan_frames == 1 && !c.board_ready);
    cmd(&c, "@60 RAW TRACE\n", 10002); /* RAW works before debounce first confirms. */
    contains(&f, "SENSOR_RAW frame=1 mux=000 A0=10:0 A1=9:0 A2=8:0 inputs=00000000 occupy=0000000000000000 polarity=HIGH\n");
    contains(&f, "ACK 60 RAW\n");
    f.used = 0; f.output[0] = '\0';
    cmd(&c, "@63 RAW\n", 10003);
    contains(&f, "RAW 0000000000000000\n");
    assert(!strstr(f.output, "SENSOR_RAW")); /* Automated sampling is not flooded. */
    ticks(&c, 10001, 20);
    assert(c.board_ready && c.stable_frame == c.scan_frames && c.scan_frames == 3);
    size_t used = f.used;
    ticks(&c, 30001, 20);
    assert(c.stable_frame == 5 && f.used == used); /* Fresh observation, no duplicate events. */

    f.board[0] = true;
    ticks(&c, 50001, 10);
    assert(c.scan_frames == 6 && c.stable_frame == 5 && !c.stable[0]);
    assert(c.raw_frame[0]); /* A changed, unconfirmed input is visible separately. */
    f.used = 0; f.output[0] = '\0';
    cmd(&c, "@61 RAW TRACE\n", 60002);
    contains(&f, "RAW 0000000000000001\n");
    contains(&f, "SENSOR_RAW frame=6 mux=000 A0=10:0 A1=9:0 A2=8:0 inputs=10000000 occupy=0000000000000001 polarity=HIGH\n");

    f.board[0] = false;
    ticks(&c, 60001, 2); /* Row0 of the next, incomplete scan has changed again. */
    assert(c.sampled_inputs[0] == 0 && c.raw_inputs[0] == 1);
    f.used = 0; f.output[0] = '\0';
    cmd(&c, "@62 RAW TRACE\n", 62002);
    contains(&f, "SENSOR_RAW frame=6 mux=000 A0=10:0 A1=9:0 A2=8:0 inputs=10000000 occupy=0000000000000001 polarity=HIGH\n");
}
/* Simulation calibration ONLY, not our mechanism's measured values. */
static void configure(ScbCore *c) {
    cmd(c, "MOTOR_MAP 1 0 0 1\nMOTOR_SCALE 10 10\nMOTOR_LIMITS -20 20 -20 20\n"
           "MOTOR_PROFILE 10 20\nMOTOR_MICROSTEPS 1\nMOTOR_GEOMETRY 1 1 0 0\nMOTOR_TIMING 100000 100000\n", 1000);
    assert(c->calibration_fields == SCB_MOTOR_CALIBRATION_FIELDS && c->motor.initialized);
}
static void arm(ScbCore *c) {
    configure(c);
    cmd(c, "PING\nARM\nMOTOR_ENABLE CONFIRM\nMOTOR_REFERENCE 0 0\n", 1001);
    assert(c->armed && c->motor.referenced && c->motor.enabled);
}
static void test_motion(void) {
    ScbCore c; Fake f; init(&c, &f);
    cmd(&c, "@1 MOTOR_XY 1 0\n", 10); contains(&f, "ERR 1 NOT_ARMED\n");
    cmd(&c, "PING\nARM\n@2 MOTOR_ENABLE CONFIRM\n", 20);
    contains(&f, "ERR 2 CALIBRATION_REQUIRED"); cmd(&c,"STOP\n",30);
    arm(&c);
    cmd(&c,"@30 MAGNET ON\n@31 MOTOR_ENABLE CONFIRM\nMOTOR_POSITION\n",1500);
    contains(&f,"ERR 30 MOTOR_ACTIVE");contains(&f,"ERR 31 BUSY");contains(&f,"estimated=1");
    assert(!c.magnet);
    cmd(&c, "@3 MOTOR_XY 1 0\n", 2000); ticks(&c, 2000, 800);
    assert(f.x_pulses == 10 && f.y_pulses == 0); /* Independent X axis only. */
    assert(!c.moving && !c.motor.enabled && !c.motor.referenced && !c.armed);
    assert(f.pins[SCB_PIN_MOTOR_EN] && !c.magnet); contains(&f, "DONE 3 MOTION\n");
    cmd(&c,"PING\nARM\n@4 MOTOR_JOG A 2\n",803000);contains(&f,"ERR 4 NOT_ARMED");
    cmd(&c,"STOP\n",804000);
    arm(&c);cmd(&c,"@5 MOTOR_JOG A 5\n",2000);ticks(&c,2000,500);
    assert(f.x_pulses == 15 && f.y_pulses == 0); /* Only A. */
    init(&c,&f);arm(&c);cmd(&c,"@6 MOTOR_JOG B -5\n",2000);ticks(&c,2000,500);
    assert(f.x_pulses == 0 && f.y_pulses == 5 && !f.pins[SCB_PIN_Y_DIR]);
    init(&c,&f);arm(&c);cmd(&c,"@7 MOTOR_XY 100 0\n",2000);contains(&f,"ERR 7 LIMIT");
    assert(!c.moving && !c.motor.enabled && !c.motor.referenced);contains(&f,"FAULT LIMIT");
    init(&c,&f);arm(&c);
    cmd(&c,"@8 GOTO b1\n@9 MOVE a1 b1\nHOME\n",3000);
    contains(&f,"ERR 8 PATH_UNVERIFIED");contains(&f,"ERR 9 PATH_UNVERIFIED");contains(&f,"NO_HOME_SWITCHES");
    cmd(&c,"@10 MOTOR_XY 10 0\n",4000);scb_core_tick(&c,120000);
    unsigned edges=f.x_pulses+f.y_pulses; assert(edges > 0);
    cmd(&c,"@11 STOP\n",121000);
    assert(!c.armed && !c.moving && !c.motor.referenced && !c.magnet && f.pins[SCB_PIN_MOTOR_EN]);
    assert(f.x_pulses+f.y_pulses == edges);
    contains(&f,"ERR 10 STOPPED");contains(&f,"ACK 11 STOP");
    cmd(&c,"@32 MOTOR_POSITION\nMOTOR_STATUS\nMOTOR_RESET\n",122000);
    contains(&f,"ERR 32 REFERENCE_REQUIRED");contains(&f,"verified=0");
    assert(!c.calibration_fields && !c.motor.initialized && !c.motor.referenced);
}
static void test_watchdogs(void) {
    ScbCore c; Fake f; init(&c, &f); arm(&c);
    cmd(&c, "@21 MOTOR_XY 10 0\n", 2000);
    cmd(&c, "@22 PING\n", 3000000); /* Late heartbeat cannot rescue old movement. */
    assert(!c.armed && !c.moving && !c.magnet && f.pins[SCB_PIN_MOTOR_EN]);
    contains(&f, "ERR 21 LINK_TIMEOUT\n");
    init(&c, &f); cmd(&c,"PING\nARM\nMAGNET ON\n",2000);
    for (int i = 1; i <= 6; ++i) {
        cmd(&c, "PING\n", i * 1000000);
        if (i < 5) cmd(&c, "MAGNET ON\n", i * 1000000);
        scb_core_tick(&c, i * 1000000);
    }
    assert(!c.magnet && !c.armed); contains(&f, "FAULT MAGNET_TIMEOUT\n");
    init(&c, &f); arm(&c); f.fail_pulse = true;
    cmd(&c, "MOTOR_XY 1 0\n", 2000); scb_core_tick(&c, 120000);
    assert(!c.moving && !c.armed && !c.motor.referenced && f.pins[SCB_PIN_MOTOR_EN]);contains(&f,"FAULT GPIO");
    init(&c,&f);arm(&c);cmd(&c,"MOTOR_XY 10 0\n",2000);
    c.move_started = -30000000; scb_core_tick(&c,3000);
    contains(&f,"FAULT MOTION_TIMEOUT");assert(!c.moving && !c.motor.referenced);
    init(&c,&f);arm(&c);c.motor_enabled_at=-5000000;scb_core_tick(&c,3000);
    contains(&f,"FAULT HOLD_TIMEOUT");assert(!c.motor.enabled && !c.motor.referenced);
    init(&c,&f);cmd(&c,"MOTOR_MAP 1 1 1 1\nMOTOR_SCALE nan 1\n",10);
    contains(&f,"INVALID_CALIBRATION");assert(!c.calibration_fields && f.pins[SCB_PIN_MOTOR_EN]);
}
static void test_ambiguous_and_led_mapping(void) {
    ScbMoveTracker t; ScbBoardEvent e; bool b[64] = {0};
    b[4] = b[7] = true; scb_move_tracker_initialize(&t);
    assert(!scb_move_tracker_process(&t, b, &e));
    b[4] = b[7] = false; b[5] = b[6] = true;
    assert(!scb_move_tracker_process(&t, b, &e)); assert(e.kind == SCB_EVENT_AMBIGUOUS);
    ScbLedGrid g; scb_led_grid_init(&g);
    assert(scb_led_index(&g, 0) == 0 && scb_led_index(&g, 8) == 15);
    assert(scb_led_set_square(&g, 64, (ScbRgb){0}) == -1);
    assert(scb_led_mark_move(&g, 12, 28, true) == 0);
    assert(g.pixels[scb_led_index(&g, 12)].blue == 20);
    assert(g.pixels[scb_led_index(&g, 28)].green == 20);
}
static void test_spec_timing_and_power_defaults(void) {
    ScbCore c; Fake f; init(&c, &f);
    /* 1 ms control schedule: full frames arrive at 8, 18, 28 ... ms. */
    ticks(&c, 1, 1000);
    assert(c.scan_frames == 100 && c.frame_us == 10000 && c.max_frame_us == 10000);
    assert(c.scan_misses == 0 && c.debounce_us == 10000);
    f.board[12] = true;
    ticks(&c, 1000001, 30);
    assert(c.stable[12] && c.debounce_us == 10000);
    cmd(&c, "@31 TIMING\n", 1030002);
    contains(&f, "TIMING 31 frames=103 frame_us=10000 max_us=10000 misses=0 debounce_us=10000\n");
    cmd(&c, "LED a1 255 100 40\n", 1030003);
    assert(c.leds.pixels[0].red == SCB_LED_CHANNEL_LIMIT);
    assert(c.leds.pixels[0].green == SCB_LED_CHANNEL_LIMIT);
    assert(c.leds.pixels[0].blue == SCB_LED_CHANNEL_LIMIT);
    cmd(&c, "@32 PLATFORM\n", 1030004); contains(&f, "ERR 32 UNAVAILABLE\n");
    /* A delayed schedule must be measured, not reported as the target rate. */
    ticks(&c, 1100001, 30);
    assert(c.scan_misses > 0 && c.max_frame_us >= SCB_SCAN_LIMIT_US);
    /* Sensor/LED traffic while moving still advances complete scan frames. */
    init(&c, &f); arm(&c);
    cmd(&c, "MOTOR_XY 10 0\n", 2000);
    for (int i = 1; i <= 200; ++i) {
        if (i % 5 == 0) cmd(&c, "LED a1 10 0 0\n", 2000 + i * 1000);
        scb_core_tick(&c, 2000 + i * 1000);
    }
    assert(c.scan_frames >= 19 && c.scan_misses == 0);
    const unsigned columns[] = SCB_COLUMN_PINS;
    const unsigned expected_columns[] = {13,14,4,5,11,12,6,7};
    assert(!memcmp(columns, expected_columns, sizeof(columns)));
    assert(SCB_PIN_ROW_A0 == 10 && SCB_PIN_ROW_A1 == 9 && SCB_PIN_ROW_A2 == 8);
    assert(SCB_PIN_UART_TX == 17 && SCB_PIN_UART_RX == 18);
    assert(SCB_PIN_LED == 21 && SCB_PIN_MAGNET == 33 && SCB_PIN_MOTOR_EN == 38);
    assert(SCB_PIN_X_STEP == 35 && SCB_PIN_X_DIR == 34);
    assert(SCB_PIN_Y_STEP == 37 && SCB_PIN_Y_DIR == 36);
    assert(SCB_PIN_PCB_TEST == 46);

    const unsigned pins[] = {SCB_PIN_LED, SCB_PIN_ROW_A0, SCB_PIN_ROW_A1, SCB_PIN_ROW_A2,
        13,14,4,5,11,12,6,7,SCB_PIN_UART_TX,SCB_PIN_UART_RX,SCB_PIN_MAGNET,
        SCB_PIN_X_STEP,SCB_PIN_X_DIR,SCB_PIN_Y_STEP,SCB_PIN_Y_DIR,SCB_PIN_MOTOR_EN,
        SCB_PIN_USB_DM,SCB_PIN_USB_DP};
    for (unsigned i = 0; i < sizeof(pins)/sizeof(pins[0]); ++i) {
        assert(pins[i] < SCB_GPIO_COUNT);
        /* No nonexistent pins 22..25, external flash 26..32 or boot straps. */
        assert(!(pins[i] >= 22 && pins[i] <= 32));
        assert(pins[i] != 0 && pins[i] != 3 && pins[i] != 45 && pins[i] != 46);
        for (unsigned j = i + 1; j < sizeof(pins)/sizeof(pins[0]); ++j)
            assert(pins[i] != pins[j]);
    }
}
static void test_fresh_snapshot_fault_latch_and_guidance(void) {
    ScbCore c; Fake f; init(&c, &f);
    ticks(&c, 1, 30);
    cmd(&c, "@80 SNAPSHOT\n", 30002);
    assert(c.snapshot_pending && !strstr(f.output, "SNAPSHOT 80"));
    unsigned frames = c.scan_frames;
    ticks(&c, 30002, 8);
    assert(c.snapshot_pending); /* One fresh frame cannot pass debounce. */
    ticks(&c, 38002, 20);
    assert(!c.snapshot_pending && c.scan_frames >= frames + SCB_DEBOUNCE_SCANS);
    contains(&f, "SNAPSHOT 80 occupy=0000000000000000");
    cmd(&c, "GUIDE 8000000000000001\n", 60000);
    for (unsigned q = 0; q < 64; ++q) {
        ScbRgb v = c.leds.pixels[scb_led_index(&c.leds, q)];
        assert(!v.red && !v.blue && v.green == ((q == 0 || q == 63) ? 20 : 0));
    }
    cmd(&c, "GUIDE 0000000000000000\n", 60001);
    for (unsigned q = 0; q < 64; ++q) assert(!c.leds.pixels[q].green);
    cmd(&c, "@81 GUIDE xxxx\n", 60002); contains(&f, "ERR 81 COMMAND_OR_ARGS");
    cmd(&c, "@82 SNAPSHOT\n", 60003);
    scb_core_fault(&c, "TEST_MOTION");
    assert(!c.snapshot_pending); contains(&f, "ERR 82 TEST_MOTION");
    cmd(&c, "PING\nSTATUS\n@83 ARM\nSTOP\n", 60004);
    contains(&f, "fault=TEST_MOTION"); contains(&f, "ERR 83 FAULT_LATCHED");
    assert(!strcmp(c.fault, "TEST_MOTION"));
    cmd(&c, "CLEAR_FAULT\n", 60005);
    assert(!c.fault[0] && !c.armed && !c.motor.referenced && !c.magnet);
    c.motor.referenced = true;
    cmd(&c, "IDLE\n", 60006);
    assert(!c.motor.referenced && !c.armed && !c.magnet);
}
static void pulse_delay(unsigned us) { assert(us==2); }
static bool test_start(void *ctx,const ScbTestPlan *p) { return scb_test_start(&((Fake *)ctx)->diagnostic,p); }
static bool test_stop(void *ctx) { return scb_test_stop(&((Fake *)ctx)->diagnostic); }
static bool test_state(void *ctx,ScbTestState *s) { *s=((Fake *)ctx)->diagnostic.state; return true; }
static void timer_init(ScbCore *c,Fake *f) {
    init(c,f);
    f->diagnostic=(ScbTestMotor){.ctx=f,.write=write_pin,.delay=pulse_delay,
        .step={SCB_PIN_X_STEP,SCB_PIN_Y_STEP},.dir={SCB_PIN_X_DIR,SCB_PIN_Y_DIR},
        .enable=SCB_PIN_MOTOR_EN,.magnet=SCB_PIN_MAGNET};
    c->io.test_start=test_start;c->io.test_stop=test_stop;c->io.test_state=test_state;
}
static void test_timer_diagnostics(void) {
    for(unsigned axis=0;axis<2;++axis) for(int direction=-1;direction<=1;direction+=2) {
        ScbCore c;Fake f;timer_init(&c,&f);char command[128];
        cmd(&c,"PING\nARM\n@87 MOTOR_TEST 16 0 6000 12000 4800 0 CONFIRM16\n",2);
        contains(&f,"ERR 87 COMMAND_OR_ARGS");assert(!c.moving && f.pins[SCB_PIN_MOTOR_EN]);
        snprintf(command,sizeof(command),"@88 MOTOR_TEST %d %d 6000 12000 4800 0 CONFIRM16_REFERENCE\n",axis ? 0 : direction*32768,axis ? direction*32768 : 0);
        cmd(&c,command,3);assert(c.moving && f.diagnostic.plan.reference_profile);
        for(unsigned i=0;i<32768;++i) (void)scb_test_alarm(&f.diagnostic,axis);
        scb_core_tick(&c,1000000);contains(&f,"DONE 88 MOTION");
        assert(!c.armed && !c.moving && f.pins[SCB_PIN_MOTOR_EN] && !f.pins[SCB_PIN_MAGNET]);
        assert((axis ? f.y_pulses : f.x_pulses)==32768);
        timer_init(&c,&f);cmd(&c,"PING\nARM\n@88 MOTOR_TEST 16 16 6000 12000 4800 0 CONFIRM16_REFERENCE\n",2);
        contains(&f,"ERR 88 COMMAND_OR_ARGS");assert(f.pins[SCB_PIN_MOTOR_EN]);
        timer_init(&c,&f);cmd(&c,"@88 MOTOR_TEST 16 0 6000 12000 4800 0 CONFIRM16_REFERENCE\n",2);
        assert(!c.moving && f.pins[SCB_PIN_MOTOR_EN]); /* ARM still required. */
        timer_init(&c,&f);cmd(&c,"PING\nARM\n@88 MOTOR_TEST 32768 0 6000 12000 4800 0 CONFIRM16_REFERENCE\n",2);
        (void)scb_test_alarm(&f.diagnostic,0);cmd(&c,"STOP\n",3);
        unsigned issued=f.x_pulses;(void)scb_test_alarm(&f.diagnostic,0);
        assert(f.x_pulses==issued && f.pins[SCB_PIN_MOTOR_EN] && !c.moving);
    }
    for(unsigned axis=0;axis<2;++axis) for(int direction=-1;direction<=1;direction+=2) {
        ScbCore c;Fake f;timer_init(&c,&f);char command[128];
        snprintf(command,sizeof(command),"PING\nARM\n@88 MOTOR_TEST %d %d 100 200 200 0 CONFIRM16\n",axis ? 0 : direction*16,axis ? direction*16 : 0);
        cmd(&c,command,2);assert(c.test_motion && c.moving && !c.motor.enabled);
        for(unsigned n=0;n<16;++n) (void)scb_test_alarm(&f.diagnostic,axis);
        assert(f.x_pulses==(axis ? 0U : 16U));assert(f.y_pulses==(axis ? 16U : 0U));
        assert(f.diagnostic.state.position[axis]==direction*16);
        scb_core_tick(&c,300000);contains(&f,"DONE 88 MOTION");
        assert(!c.moving && f.pins[SCB_PIN_MOTOR_EN] && !f.pins[SCB_PIN_MAGNET]);
        cmd(&c,"@89 MTEST_AXIS A\nMTEST_STATUS\n",300001);contains(&f,"available=1");
    }
    ScbCore c;Fake f;timer_init(&c,&f);
    ScbTestPlan p={.steps={16,-11},.start=6000,.maximum=10000,.acceleration=4800};
    assert(scb_test_valid(&p));assert(scb_test_start(&f.diagnostic,&p));
    for(unsigned n=0;n<16;++n) { (void)scb_test_alarm(&f.diagnostic,0);(void)scb_test_alarm(&f.diagnostic,1); }
    assert(f.x_pulses==16 && f.y_pulses==11); assert(scb_test_stop(&f.diagnostic));
    p.maximum=12000;assert(!scb_test_valid(&p));p.maximum=10000;
    p.steps[0]=INT_MIN;assert(!scb_test_valid(&p));p.steps[0]=32769;assert(!scb_test_valid(&p));
    p.steps[0]=32768;p.start=1;assert(!scb_test_valid(&p));
    p=(ScbTestPlan){.steps={100,100},.start=100,.maximum=10000,.acceleration=1000000};
    for(unsigned n=0;n<100;++n) assert(scb_test_speed(&p,n,100-n)<=10000);
    timer_init(&c,&f);cmd(&c,"PING\nARM\n@90 MOTOR_TEST 16 0 100 200 200 0 CONFIRM16\n",2);
    for(int i=0;i<3;++i) (void)scb_test_alarm(&f.diagnostic,0);
    cmd(&c,"@91 STOP\n",1000);contains(&f,"ERR 90 STOPPED");
    (void)scb_test_alarm(&f.diagnostic,0);assert(f.x_pulses==3 && f.pins[SCB_PIN_MOTOR_EN]);
    timer_init(&c,&f);cmd(&c,"PING\nARM\nMOTOR_TEST 16 16 100 200 200 0 CONFIRM16\n",2);
    f.fail_pulse=true;(void)scb_test_alarm(&f.diagnostic,0);scb_core_tick(&c,1000);
    assert(!strcmp(c.fault,"MOTOR_TIMER") && !f.diagnostic.state.busy[1]);
    timer_init(&c,&f);cmd(&c,"PING\nARM\nMOTOR_TEST 1000 0 100 200 200 0 CONFIRM16\n",2);
    c.last_ping=30000002;scb_core_tick(&c,30000002);assert(!strcmp(c.fault,"MOTION_TIMEOUT"));
    timer_init(&c,&f);cmd(&c,"PING\nARM\nMOTOR_TEST 1000 0 100 200 200 0 CONFIRM16\n",2);
    scb_core_tick(&c,2000002);assert(!strcmp(c.fault,"LINK_TIMEOUT"));
    timer_init(&c,&f);cmd(&c,"PING\nARM\n@92 MAGNET_PULSE 100 CONFIRM\n",2);
    assert(c.magnet);scb_core_tick(&c,99002);assert(c.magnet);
    scb_core_tick(&c,100002);assert(!c.magnet && !c.armed && f.pins[SCB_PIN_MOTOR_EN]);
}
static void test_cartesian_runtime_mapping(void) {
    for(unsigned swap=0;swap<2;++swap) for(int x=-1;x<=1;x+=2) for(int y=-1;y<=1;y+=2) {
        ScbCore c;Fake f;timer_init(&c,&f);configure(&c);char command[128];
        cmd(&c,"@2147483647 MOTION_CAPS\n",1001);
        contains(&f,"STATUS 2147483647 coordinated=1 transfer=1 axes=xy");contains(&f,"hold_us=5000000\n");
        snprintf(command,sizeof(command),"MOTOR_MAP %d %d %d %d\nMOTOR_SCALE 10 12\nPING\nARM\nMOTOR_ENABLE CONFIRM\nMOTOR_REFERENCE 0 0\n",swap ? 0 : x,swap ? x : 0,swap ? y : 0,swap ? 0 : y);
        cmd(&c,command,1100);
        cmd(&c,"MOTOR_COORD 1 1 5 60 100 CONFIRM\n",2000);
        assert(c.motor.config.cartesian_axes && c.moving);
        assert(f.diagnostic.plan.steps[0]==10*x && f.diagnostic.plan.steps[1]==12*y);
        for(unsigned i=0;i<12;++i) (void)scb_test_alarm(&f.diagnostic,0);
        scb_core_tick(&c,3000);double px,py;
        assert(scb_motor_position(&c.motor,&px,&py)==SCB_MOTOR_OK && px==1 && py==1);
        cmd(&c,"MOTOR_COORD 1 0 5 60 100 CONFIRM\n",4000);
        assert(f.diagnostic.plan.steps[0]==(swap ? -10*x : 0) && f.diagnostic.plan.steps[1]==(swap ? 0 : -12*y));
        for(unsigned i=0;i<(swap ? 10U : 12U);++i) (void)scb_test_alarm(&f.diagnostic,0);
        scb_core_tick(&c,5000);assert(f.x_pulses==(swap ? 20U : 10U) && f.y_pulses==(swap ? 12U : 24U));
        cmd(&c,"MOTOR_COORD 0 0 5 60 100 CONFIRM\n",6000);
        assert(f.diagnostic.plan.steps[0]==(swap ? 0 : -10*x) && f.diagnostic.plan.steps[1]==(swap ? -12*y : 0));
        for(unsigned i=0;i<(swap ? 12U : 10U);++i) (void)scb_test_alarm(&f.diagnostic,0);
        scb_core_tick(&c,7000);
        assert(scb_motor_position(&c.motor,&px,&py)==SCB_MOTOR_OK && px==0 && py==0);
        cmd(&c,"STOP\nMOTOR_MAP 1 1 1 -1\n",8000);
        contains(&f,"INVALID_CALIBRATION");assert(!c.motor.referenced && f.pins[SCB_PIN_MOTOR_EN]);
    }
}
static void test_positioning_without_transfer_timing(void) {
    ScbCore c;Fake f;timer_init(&c,&f);
    /* Software fixture: verified interior bounds, no invented pickup/release timing. */
    cmd(&c,"MOTOR_MAP 0 -1 1 0\nMOTOR_SCALE 10 10\nMOTOR_LIMITS 1 10 1 10\nMOTOR_PROFILE 10 20\nMOTOR_MICROSTEPS 16\nMOTOR_GEOMETRY 1 1 0 0\n",1000);
    assert(c.calibration_fields==63 && c.motor.initialized);
    cmd(&c,"PING\nARM\nMOTOR_ENABLE CONFIRM\nMOTOR_REFERENCE 2 2\n@120 MOTOR_COORD 3 2 5 60 100 CONFIRM\n",2000);
    assert(c.moving && !c.magnet && f.diagnostic.plan.steps[0]==0 && f.diagnostic.plan.steps[1]==10);
    for(unsigned i=0;i<10;++i) (void)scb_test_alarm(&f.diagnostic,0);
    scb_core_tick(&c,3000);contains(&f,"DONE 120 COORDINATED");
    cmd(&c,"@121 MOTION_BEGIN 1000 CONFIRM\n@122 MAGNET ON\n",4000);
    contains(&f,"ERR 121 CALIBRATION_REQUIRED");contains(&f,"ERR 122 MOTOR_ACTIVE");assert(!c.magnet);
    unsigned edges=f.x_pulses+f.y_pulses;
    cmd(&c,"@123 MOTOR_COORD 0 0 5 60 100 CONFIRM\n",5000);
    assert(f.x_pulses+f.y_pulses==edges && !c.moving && f.pins[SCB_PIN_MOTOR_EN]);
}
static void test_calibrated_timer_motion(void) {
    ScbCore c;Fake f;timer_init(&c,&f);configure(&c);
    cmd(&c,"MOTOR_SCALE 10 12\nPING\nARM\nMOTOR_ENABLE CONFIRM\nMOTOR_REFERENCE 0 0\n",1100);
    cmd(&c,"@110 MOTOR_COORD 1 0.25 5 60 100 CONFIRM\n",2000);
    assert(c.moving && c.coordinated_motion && f.diagnostic.plan.coordinated);
    assert(f.diagnostic.plan.steps[0]==10 && f.diagnostic.plan.steps[1]==3);
    for(unsigned i=0;i<6;++i) (void)scb_test_alarm(&f.diagnostic,0);
    scb_core_tick(&c,3000);assert(c.motor.position[0]==6 && c.motor.position[1]==1);
    for(unsigned i=6;i<10;++i) (void)scb_test_alarm(&f.diagnostic,0);
    scb_core_tick(&c,4000);contains(&f,"DONE 110 COORDINATED");
    assert(c.motor.enabled && c.motor.referenced && !c.moving);
    assert(c.motor.position[0]==10 && c.motor.position[1]==3);
    cmd(&c,"@111 MOTOR_COORD 1 0 5 60 100 CONFIRM\n",5000);
    for(unsigned i=0;i<3;++i) (void)scb_test_alarm(&f.diagnostic,0);
    scb_core_tick(&c,6000);assert(c.motor.position[0]==10 && c.motor.position[1]==0);
    unsigned pulses=f.x_pulses+f.y_pulses;
    cmd(&c,"@112 MOTOR_COORD 1 0 5 60 100 CONFIRM\n",7000);
    assert(f.x_pulses+f.y_pulses==pulses && c.motor.referenced);contains(&f,"DONE 112 COORDINATED");
    cmd(&c,"MOTION_BEGIN 1000 CONFIRM\nMAGNET ON\n@113 MOTOR_COORD 2 0 5 60 100 CONFIRM\n",8000);
    assert(c.magnet && f.diagnostic.plan.magnet_hold);
    for(unsigned i=0;i<12;++i) (void)scb_test_alarm(&f.diagnostic,0);
    scb_core_tick(&c,9000);assert(c.magnet && c.motor.referenced);
    cmd(&c,"MAGNET OFF\nMOTION_END\n",10000);assert(!c.magnet && !c.motor.referenced && !c.motor.enabled);
    timer_init(&c,&f);arm(&c);cmd(&c,"MOTOR_COORD 1 0 10 100 100 CONFIRM\n",2000);
    for(unsigned i=0;i<10;++i) (void)scb_test_alarm(&f.diagnostic,0);
    scb_core_tick(&c,3000);c.last_ping=5003000;scb_core_tick(&c,5003000);
    assert(!strcmp(c.fault,"HOLD_TIMEOUT") && !c.motor.referenced);
    timer_init(&c,&f);arm(&c);cmd(&c,"MOTION_BEGIN 100 CONFIRM\nMAGNET ON\n",2000);
    scb_core_tick(&c,102000);assert(!strcmp(c.fault,"TRANSFER_TIMEOUT") && !c.magnet && !c.motor.referenced);
    timer_init(&c,&f);arm(&c);cmd(&c,"@114 MOTOR_COORD 20 0 10 100 100 CONFIRM\n",2000);
    assert(!strcmp(c.fault,"LIMIT") && !c.motor.referenced);contains(&f,"QUANTIZATION_MARGIN");
}
int main(void) {
    test_positioning_without_transfer_timing();
    test_cartesian_runtime_mapping();
    test_debounce_evidence();
    test_calibrated_timer_motion();
    test_timer_diagnostics();
    test_board(); test_scan_covers_all_64_squares();
    test_sensor_traces_use_the_accepted_frame();
    test_protocol(); test_live_inputs_do_not_drive_sensor_outputs();
    test_fresh_raw_diagnostics_and_unchanged_stable_frames();
    test_motion(); test_watchdogs(); test_ambiguous_and_led_mapping();
    test_spec_timing_and_power_defaults();
    test_fresh_snapshot_fault_latch_and_guidance();
    puts("ESP32-S3 PCB V3 portable-core tests passed (simulated GPIO): sensing, framing, outputs, motion, watchdogs.");
}
