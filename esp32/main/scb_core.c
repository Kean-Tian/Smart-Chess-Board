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
static const unsigned address[3] = {SCB_PIN_ROW_A0, SCB_PIN_ROW_A1, SCB_PIN_ROW_A2};  // 3 根 MUX 行地址线
// 编译期检查时序参数：一帧要放得下 8 排的稳定时间；帧率高于 50 Hz；去抖至少 2 帧
_Static_assert(SCB_SCAN_FRAME_US >= 8U * SCB_SCAN_SETTLE_US, "Frame shorter than row settling");
_Static_assert(SCB_SCAN_FRAME_US < SCB_SCAN_LIMIT_US, "Full-board scan must exceed 50 Hz");
_Static_assert(SCB_DEBOUNCE_SCANS >= 2U, "Require repeated stable observations");
static void motion_tick(ScbCore *c, int64_t now);
static bool motion_watchdogs(ScbCore *c, int64_t now);

// 按格式拼出一行消息，交给发送回调。
static void emit(ScbCore *c, const char *fmt, ...) {
    char out[SCB_LINE_CAPACITY];
    va_list ap;
    va_start(ap, fmt);
    int n = vsnprintf(out, sizeof(out) - 1U, fmt, ap);
    va_end(ap);
    if (n < 0 || (size_t)n >= sizeof(out) - 1U) return;  // 太长就整行不发，绝不发半行
    out[n] = '\n'; out[n + 1] = 0;  // 协议规定：每条消息以换行结束
    c->io.emit(c->io.ctx, out);  // 交给 app_main.c 的 emit_frame() 放进发送队列
}

// 回复 ACK/ERR 等结果，并带上请求编号 @id。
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

// 进入故障状态：关闭执行器、作废定位、发出 FAULT。
void scb_core_fault(ScbCore *c, const char *reason) {
    c->diagnostic_deadline=0;
    ++c->diagnostic_generation;
    bool interrupted = c->moving;
    unsigned id = c->move_id;
    if (!power_off(c)) reason = "GPIO";  // 第一件事：关电机、关电磁铁
    snprintf(c->fault, sizeof(c->fault), "%s", reason);  // 锁存故障原因，要等 CLEAR_FAULT 才清除
    c->armed = c->moving = false;
    c->tracker.initialized = false;  // 动作识别重新建立基准，避免把故障前后的变化当成走棋
    c->tracker.pending_count = 0;
    // 正在等结果的请求（运动、快照）都回 ERR，Pi 不会一直等
    if (interrupted) reply(c, "ERR", id, reason);
    if (c->snapshot_pending) reply(c, "ERR", c->snapshot_id, reason);
    c->snapshot_pending = false;
    emit(c, "FAULT %s", reason);  // 主动通知 Pi
}

// 写 3 根 MUX 地址线，选中要读取的那一排。
static bool set_row(ScbCore *c, unsigned row) {
    for (unsigned i = 0; i < 3; ++i)  // 排号的第 i 位写到第 i 根地址线（3 位 = 0~7 排）
        if (!c->io.write(c->io.ctx, address[i], (row & (1U << i)) != 0)) return false;
    return true;
}

// 初始化：先关电机和电磁铁，再准备去抖、动作识别和第 0 排扫描。
bool scb_core_init(ScbCore *c, ScbIo io, int64_t now) {
    if (!c || !io.write || !io.read || !io.show_leds || !io.emit) return false;  // 必需的硬件回调缺一不可
    // 清空全部状态，保存硬件回调，并设置传感器极性（有棋子时读到 HIGH 还是 LOW）
    memset(c, 0, sizeof(*c)); c->io = io; c->active_low = SCB_SENSOR_ACTIVE_LOW != 0;
    //安全优先：最先写的输出就是“电机关、电磁铁关”
    if (!io.write(io.ctx, SCB_PIN_MOTOR_EN, true) ||
        !io.write(io.ctx, SCB_PIN_MAGNET, false) ||
        !io.write(io.ctx, SCB_PIN_X_STEP, false) ||
        !io.write(io.ctx, SCB_PIN_Y_STEP, false)) return false;
    // 没有校准数据是正常的，但初始化后电机必须处于安全的停止状态
    ScbMotionResult motor_result = motor_initialize(c, now);
    if (motor_result != SCB_MOTION_OK && motor_result != SCB_MOTION_CONFIG) return false;
    scb_led_grid_init(&c->leds);
    c->leds.first_row_is_rank_eight = SCB_LED_REVERSE_ROWS;
    c->leds.first_column_is_file_h = SCB_LED_REVERSE_COLUMNS;
    scb_move_tracker_initialize(&c->tracker);  // 动作识别：清空基准
    // 去抖器设为连续 2 帧相同；先选中第 0 排
    if (scb_debouncer_initialize(&c->debounce, SCB_DEBOUNCE_SCANS) < 0 ||
        !set_row(c, 0)) return false;
    c->row_ready_at = now + SCB_SCAN_SETTLE_US;  // 第 0 排等 1 ms 稳定后才读
    c->frame_started_at = now;
    if (!io.show_leds(io.ctx, &c->leds)) return false;
    emit(c, "HELLO SCB_MASTER_PCB_V3_S3 1");  // 开机问候：Pi 收到 HELLO 就知道 MCU 刚启动
    return true;
}

// 把 64 格占用打包成 64 位掩码（bit0=a1，bit63=h8）。
static uint64_t occupancy_bits(const bool map[64]) {
    uint64_t bits = 0;
    for (unsigned i = 0; i < 64; ++i) if (map[i]) bits |= UINT64_C(1) << i;
    return bits;
}

// 发送整盘占用：去抖后的 BOARD，或去抖前的 RAW。
static void board_report(ScbCore *c, bool raw) {
    uint64_t bits = occupancy_bits(raw ? c->raw_frame : c->stable);
    emit(c, "%s %016llX", raw ? "RAW" : "BOARD", (unsigned long long)bits);  // 例：BOARD FFFF00000000FFFF
    // 下面只是标记哪些排需要输出调试信息（SENSOR 行），不影响棋盘数据
    if (!raw) {
        // 变空的排也要报告（包括拿走最后一颗棋子）；待报告的排会累积，后面的变化不会把这次更新盖掉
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

// 报告某一排的原始输入（调试用）。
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

// 按时间间隔输出传感器调试信息，避免刷屏。
static void sensor_trace(ScbCore *c, int64_t now, bool force) {
    if (!c->board_ready) return;
    // 收到 SCAN 时 8 排全部输出，包括空排
    if (force) c->sensor_trace_rows = 0xffU;
    if (!c->sensor_trace_rows) return;
    if (!force && c->sensor_trace_at &&
        now - c->sensor_trace_at < SCB_SENSOR_TRACE_INTERVAL_US) return;
    uint64_t bits = occupancy_bits(c->stable);
    for (unsigned row = 0; row < 8; ++row) {
        if (!(c->sensor_trace_rows & (1U << row))) continue;
        // 这些输入和 occupy 来自同一个被接受的帧，不是换排之后重新读的
        sensor_row_report(c, "SENSOR", row, c->stable_inputs[row], bits, c->stable_frame);
    }
    c->sensor_trace_pending = false;
    c->sensor_trace_rows = 0;
    c->sensor_trace_at = now;
}

// 扫描状态机：稳定时间到就读一排；读满 8 排后去抖、识别动作并上报。
static void scan_tick(ScbCore *c, int64_t now) {
    if (now < c->row_ready_at) return;  // 这一排还没稳定：立刻返回，不原地等待（非阻塞）
    // 轮询读取当前选中这一排的 8 个格子
    uint8_t inputs = 0;
    for (unsigned col = 0; col < 8; ++col) {
        bool high = c->io.read(c->io.ctx, columns[col]);
        if (high) inputs |= (uint8_t)(1U << col);  // 原始电平，留作调试
        // 按接线方向换算成棋盘的行和列
        unsigned rank = SCB_SENSOR_REVERSE_ROWS ? 7U - c->row : c->row;
        unsigned file = SCB_SENSOR_REVERSE_COLUMNS ? 7U - col : col;
        c->sampled[rank * 8U + file] = c->active_low ? !high : high;  // 按极性换成“有/没有棋子”
    }
    c->sampled_inputs[c->row] = inputs;
    if (++c->row == 8) {  //8 排都读完 = 得到完整的一帧 64 格
        c->row = 0;
        // 记录帧间隔：最近一次、最大值
        if (c->scan_frames) {
            int64_t gap = now - c->last_frame_at;
            c->frame_us = (unsigned)(gap > UINT_MAX ? UINT_MAX : gap);
            if (c->frame_us > c->max_frame_us) c->max_frame_us = c->frame_us;
            if (gap >= SCB_SCAN_LIMIT_US) ++c->scan_misses;
        }
        c->last_frame_at = now;
        ++c->scan_frames;
        // 保存去抖前的原始帧，供 RAW 命令查看
        memcpy(c->raw_frame, c->sampled, sizeof(c->raw_frame));
        memcpy(c->raw_inputs, c->sampled_inputs, sizeof(c->raw_inputs));
        // 出现新的候选帧时记下开始时间，用来计算去抖耗时
        if (!c->debounce.has_candidate ||
            memcmp(c->sampled, c->debounce.candidate, sizeof(c->sampled)))
            c->debounce_started_at = now;
        //去抖：连续 2 帧相同、而且和当前稳定棋盘不同，才返回“已接受”
        bool accepted = scb_debouncer_update(&c->debounce, c->sampled, c->stable) > 0;
        // 去抖证据：把“新候选出现”和“被接受”记进 8 格环形记录，供 DEBOUNCE 命令查看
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
        if (accepted) {  //稳定棋盘变了：主动上报（只在变化时发，事件驱动）
            c->debounce_us = (unsigned)(now - c->debounce_started_at);
            c->board_ready = true;  // 至少有过一次稳定棋盘，SCAN才能回答
            memcpy(c->stable_inputs, c->sampled_inputs, sizeof(c->stable_inputs));
            c->stable_frame = c->scan_frames;
            board_report(c, false);  // 发 BOARD <64 位掩码>
            // 电机移动时不识别动作；否则比较前后两盘，发 EVENT（LIFT/MOVE/AMBIGUOUS…）
            if (!c->moving && !c->ignore_frames) {
                ScbBoardEvent ev;
                if (scb_move_tracker_process(&c->tracker, c->stable, &ev) == 0)
                    emit(c, "EVENT %s", ev.message);
            }
        } else if (c->board_ready &&  // 棋盘没变但又确认了一帧：只刷新诊断数据，不重复上报
                   c->debounce.candidate_count >= SCB_DEBOUNCE_SCANS &&
                   !memcmp(c->sampled, c->stable, sizeof(c->stable))) {
            memcpy(c->stable_inputs, c->sampled_inputs, sizeof(c->stable_inputs));
            c->stable_frame = c->scan_frames;
        }
        // 运动刚结束的几帧：只用来重建动作识别的基准，不产生走棋事件
        if (!c->moving && c->ignore_frames) {
            --c->ignore_frames;
            scb_move_tracker_initialize(&c->tracker);
            if (c->board_ready) {
                ScbBoardEvent ev;
                scb_move_tracker_process(&c->tracker, c->stable, &ev);
            }
        }
        // new scan：请求之后至少又扫了 3 帧、而且棋盘稳定，才回答 SNAPSHOT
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
    //选中下一排，并安排下次读取的时间
    if (!set_row(c, c->row)) { scb_core_fault(c, "GPIO"); return; }
    if (c->row == 0) {  // 新一帧：从上一帧开始算起 10 ms 后开始（100 Hz）
        int64_t next = c->frame_started_at + SCB_SCAN_FRAME_US;
        // 已经迟到就从现在开始，不连扫好几帧来“补帧”
        c->frame_started_at = next > now ? next : now;
        c->row_ready_at = c->frame_started_at + SCB_SCAN_SETTLE_US;
    } else c->row_ready_at = now + SCB_SCAN_SETTLE_US;  // 同一帧内：换排后等 1 ms 稳定再读
}

// 把文字转成整数，并检查是否在范围内。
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

// 解析一行命令（含可选的 @id），分派给对应的处理代码。
static void command(ScbCore *c, char *line, int64_t now) {
    char *args[9]; unsigned n = 0, id = 0; char *save = NULL;
    // 按空格拆成单词，最多 9 个；太多就回 ERR ARGS
    for (char *t = strtok_r(line, " \t\r", &save); t; t = strtok_r(NULL, " \t\r", &save)) {
        if (n == 9) { reply(c, "ERR", 0, "ARGS"); return; }
        args[n++] = t;
    }
    if (!n) return;  // 空行：忽略
    //开头是 @数字 就是请求编号：记下来，回复时原样带回，Pi 才能配对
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
        // 和 demo 一样：电磁铁开着也能跑电机测试，电磁铁保持不变；回零（MTEST_RETURN）仍要求电磁铁关闭
        if ((c->magnet && strcmp(cmd,"MOTOR_TEST")) || c->motor.enabled || c->snapshot_pending) { reply(c,"ERR",id,"BUSY"); return; }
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
        p.magnet_hold=c->magnet;  // 开始运动时电磁铁是什么状态就保持什么状态
        if (!scb_test_valid(&p)) goto bad_args;
        if (!c->io.test_start || !c->io.test_state || !c->io.test_stop) { reply(c,"ERR",id,"UNAVAILABLE"); return; }
        if (!c->magnet && !power_off(c)) { scb_core_fault(c,"GPIO"); return; }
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
        if (on && (c->diagnostic_deadline || c->transfer_deadline ||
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
        if (c->magnet || c->transfer_deadline || c->diagnostic_deadline) {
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
        if (c->magnet || c->snapshot_pending) { reply(c,"ERR",id,"BUSY"); return; }
        if (!c->io.write(c->io.ctx,SCB_PIN_MAGNET,true)) { scb_core_fault(c,"GPIO"); return; }
        c->magnet=true; c->magnet_started=now; c->magnet_pulse_until=now+ms*1000;
        reply(c,"ACK",id,"MAGNET_PULSE"); return;
    }
    // PING：Pi 每 0.5 s 发一次心跳，记下时间供看门狗判断连接是否还在
    if (!strcmp(cmd, "PING") && n == 1) {
        c->last_ping = now; reply(c, "ACK", id, "PING"); return;
    }
    // CLEAR_FAULT：人工确认后清除锁存的故障；只清标记，不会启动任何动作
    if (!strcmp(cmd, "CLEAR_FAULT") && n == 1) {
        if (c->moving || c->snapshot_pending) { reply(c, "ERR", id, "BUSY"); return; }
        if (!power_off(c)) { scb_core_fault(c, "GPIO"); reply(c, "ERR", id, "GPIO"); return; }
        c->armed = false;
        ScbMotionResult reset = motor_initialize(c, now);
        if (reset == SCB_MOTION_GPIO) { scb_core_fault(c, "GPIO"); reply(c,"ERR",id,"GPIO"); return; }
        c->fault[0] = '\0';
        reply(c, "ACK", id, cmd); return;
    }
    /* Direction release may retain only the explicit manual magnet latch. */
    if (!strcmp(cmd,"MTEST_MOTOR_STOP") && n==1) {
        bool keep=c->magnet && c->diagnostic_magnet_latched;
        if (c->fault[0] || c->diagnostic_deadline || c->transfer_deadline ||
            (c->moving && (!c->test_motion || c->tracked_motion))) {
            reply(c,"ERR",id,"BUSY");return;
        }
        bool busy=c->moving;unsigned old=c->move_id;
        if (keep) {
            if (!c->armed || now-c->last_ping>=SCB_LINK_TIMEOUT_US) {
                scb_core_fault(c,"LINK_TIMEOUT");reply(c,"ERR",id,"NOT_ARMED");return;
            }
            if (!c->io.test_finish || !c->io.test_finish(c->io.ctx)) {
                scb_core_fault(c,"GPIO");reply(c,"ERR",id,"GPIO");return;
            }
            c->test_motion=c->coordinated_motion=c->tracked_motion=false;
            c->motor.enabled=c->motor.moving=c->motor.referenced=false;
        } else if (!power_off(c)) {
            scb_core_fault(c,"GPIO");reply(c,"ERR",id,"GPIO");return;
        }
        c->moving=false;c->armed=keep;
        c->tracker.initialized=false;c->tracker.pending_count=0;
        if (busy) reply(c,"ERR",old,"STOPPED");
        reply(c,"ACK",id,cmd);return;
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
    // STATUS：报告当前状态（是否通电、是否在动、电磁铁、极性、故障）
    if (!strcmp(cmd, "STATUS") && n == 1) {
        emit(c, "STATUS %u armed=%u moving=%u magnet=%u origin=%u steps=%u polarity=%s fault=%s manual_magnet=%u", id,
             c->armed, c->moving, c->magnet, c->motor.referenced, 0U,
             c->active_low ? "LOW" : "HIGH", c->fault[0] ? c->fault : "NONE", c->diagnostic_magnet_latched);
        return;
    }
    // SNAPSHOT：要一张“请求之后才拍的”棋盘；这里只登记，真正的回答在 scan_tick() 里发
    if (!strcmp(cmd, "SNAPSHOT") && n == 1) {
        if (c->fault[0]) { reply(c, "ERR", id, "FAULT_LATCHED"); return; }
        if (c->moving || c->snapshot_pending) { reply(c, "ERR", id, "BUSY"); return; }
        if (!c->board_ready) { reply(c, "ERR", id, "NOT_READY"); return; }
        c->snapshot_pending = true; c->snapshot_id = id;
        c->snapshot_after = c->scan_frames; return;  // 记下当前帧号，之后的帧才算“新的”
    }
    // INPUTS：立即读一次 8 根列引脚的电平（查线用，不是整盘扫描）
    if (!strcmp(cmd, "INPUTS") && n == 1) {
        char levels[9];
        for (unsigned col = 0; col < 8; ++col)
            levels[col] = c->io.read(c->io.ctx, columns[col]) ? '1' : '0';
        levels[8] = '\0';
        emit(c, "STATUS %u inputs=%s", id, levels);
        return;
    }
    // DEBOUNCE：把最近 8 条去抖记录发给 Pi（证明“连续 2 帧相同才接受”）
    if (!strcmp(cmd, "DEBOUNCE") && n == 1) {
        // 最多保留 8 条记录，界面刷新不会清掉，也不影响扫描时序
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
    // TIMING：扫描计时证据：总帧数、帧间隔、最大间隔、漏帧数、去抖耗时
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
    // SCAN：发最新的稳定整盘（BOARD）+ 每排输入；RAW：发去抖前的原始整盘
    if ((!strcmp(cmd, "SCAN") && n == 1) ||
        (!strcmp(cmd, "RAW") && (n == 1 || (n == 2 && !strcmp(args[1], "TRACE"))))) {
        bool raw = !strcmp(cmd, "RAW");
        if (raw ? !c->scan_frames : !c->board_ready) {  // 还没扫出过第一帧：回 NOT_READY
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

// 把收到的字节拼成一行：坏行整行丢弃，完整的行交给 command()。
void scb_core_feed(ScbCore *c, const void *bytes, size_t len, int64_t now) {
    (void)motion_watchdogs(c, now);  // 先检查看门狗，迟到的 PING 不能掩盖已经超时
    const unsigned char *p = bytes;
    for (size_t i = 0; i < len; ++i) {
        unsigned char ch = p[i];
        if (ch == '\n') {  // 遇到换行 = 一行结束
            if (c->discard_line) reply(c, "ERR", 0, "LINE_DROPPED");  // 这一行之前已判定为坏行
            else { c->input[c->input_len] = 0; command(c, c->input, now); }  // 完整的行：交给解析
            c->input_len = 0; c->discard_line = false;  // 重新开始收下一行
        } else if (!c->discard_line) {
            // 控制字符、非 ASCII 或超长：整行作废，一直丢到下一个换行
            if ((ch < 32 && ch != '\t' && ch != '\r') || ch > 126 ||
                c->input_len >= sizeof(c->input) - 1U) {
                c->discard_line = true; c->input_len = 0;
            } else c->input[c->input_len++] = (char)ch;  // 正常字符：追加到当前行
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
        if(c->test_motion && c->magnet && c->io.test_finish) {  // 运动结束：电磁铁开着就只关电机，电磁铁保持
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

// 每个 1 ms 节拍调用一次：先推进电机，再推进扫描。
void scb_core_tick(ScbCore *c, int64_t now) {
    motion_tick(c, now);  // 电机进度和安全检查（队友部分）
    scan_tick(c, now);  // 传感器扫描状态机
}
