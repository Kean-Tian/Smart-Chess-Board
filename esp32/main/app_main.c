#include "board_pins.h"
#include "scb_core.h"
#include "motor_timer.h"
#include "driver/gpio.h"
#include "driver/rmt_tx.h"
#include "driver/rmt_encoder.h"
#include "scb_transport.h"
#include "esp_log.h"
#include "esp_rom_sys.h"
#include "esp_timer.h"
#include "esp_random.h"
#include "esp_heap_caps.h"
#include "soc/soc_caps.h"
#include "freertos/FreeRTOS.h"
#include "freertos/queue.h"
#include "freertos/task.h"
#include <string.h>

#if !CONFIG_IDF_TARGET_ESP32S3
#error "This firmware targets SCB Master PCB V3 bare ESP32-S3."
#endif
_Static_assert(SOC_CPU_CORES_NUM == 2, "ESP32-S3 has two CPU cores");
#if CONFIG_FREERTOS_UNICORE || CONFIG_SPIRAM
#error "PCB V3 requires the configured dual-core S3 without PSRAM (GPIO33..38 are actuators)."
#endif
_Static_assert(SCB_PIN_UART_TX == 17 && SCB_PIN_UART_RX == 18, "J6 UART pins from schematic");
#define SCB_CHECK_OUTPUT(pin) \
    _Static_assert(GPIO_IS_VALID_OUTPUT_GPIO(pin), "Invalid S3 output GPIO: " #pin); \
    _Static_assert((pin) != 19 && (pin) != 20 && !((pin) >= 26 && (pin) <= 32), \
                   "Output overlaps native USB or external Flash: " #pin)
SCB_CHECK_OUTPUT(SCB_PIN_LED);
SCB_CHECK_OUTPUT(SCB_PIN_ROW_A0);
SCB_CHECK_OUTPUT(SCB_PIN_ROW_A1);
SCB_CHECK_OUTPUT(SCB_PIN_ROW_A2);
SCB_CHECK_OUTPUT(SCB_PIN_MAGNET);
SCB_CHECK_OUTPUT(SCB_PIN_MOTOR_EN);
SCB_CHECK_OUTPUT(SCB_PIN_X_STEP);
SCB_CHECK_OUTPUT(SCB_PIN_X_DIR);
SCB_CHECK_OUTPUT(SCB_PIN_Y_STEP);
SCB_CHECK_OUTPUT(SCB_PIN_Y_DIR);
#undef SCB_CHECK_OUTPUT

static ScbCore core;
static QueueHandle_t tx_queue;
static QueueHandle_t led_queue;
static portMUX_TYPE stats_lock = portMUX_INITIALIZER_UNLOCKED;
static ScbPlatformStats platform_stats;
typedef struct {
    ScbLedGrid grid;
    int64_t queued_at;
} LedFrame;
static rmt_channel_handle_t led_channel;
static rmt_encoder_handle_t led_encoder;
static rmt_symbol_word_t symbols[SCB_LED_COUNT * 24U + 1U];

// 设置一个输出引脚的高低电平（提供给 core 的硬件回调）。
static bool write_pin(void *ctx, unsigned pin, bool high) {
    (void)ctx;
    return gpio_set_level((gpio_num_t)pin, high) == ESP_OK;
}
// 读取一根传感器列输入的电平；要读哪一排由 core 先选好。
static bool read_pin(void *ctx, unsigned pin) {
    (void)ctx;
    return gpio_get_level((gpio_num_t)pin) != 0;
}
/* Encode the pixel buffer as GRB pulses and transmit it through RMT. */
static bool transmit_leds(const ScbLedGrid *grid) {
    size_t n = 0;
    for (unsigned i = 0; i < SCB_LED_COUNT; ++i) {
        const uint8_t bytes[] = {grid->pixels[i].green, grid->pixels[i].red, grid->pixels[i].blue};
        for (unsigned ch = 0; ch < 3; ++ch) {
            for (int bit = 7; bit >= 0; --bit) {
                bool one = (bytes[ch] & (1U << bit)) != 0;
                symbols[n++] = (rmt_symbol_word_t){
                    .level0 = 1, .duration0 = one ? 9 : 3,
                    .level1 = 0, .duration1 = one ? 3 : 9,
                };
            }
        }
    }
    /* 10 MHz ticks: at least 300 us LOW reset at the end of every frame. */
    symbols[n++] = (rmt_symbol_word_t){.level0 = 0, .duration0 = 1500,
                                           .level1 = 0, .duration1 = 1500};
    const rmt_transmit_config_t config = {.loop_count = 0};
    if (rmt_transmit(led_channel, led_encoder, symbols, n * sizeof(symbols[0]), &config) != ESP_OK)
        return false;
    return rmt_tx_wait_all_done(led_channel, 20) == ESP_OK;
}
/* Queue the latest LED state without blocking sensor scanning. */
static bool show_leds(void *ctx, const ScbLedGrid *grid) {
    (void)ctx;
    LedFrame frame = {.grid = *grid, .queued_at = esp_timer_get_time()};
    /* Copy the pixels: the control task may immediately update its own grid. */
    return xQueueOverwrite(led_queue, &frame) == pdTRUE;
}
// 读取 LED 发送统计和剩余内存，供 PLATFORM 命令使用。
static bool read_stats(void *ctx, ScbPlatformStats *out) {
    (void)ctx;
    portENTER_CRITICAL(&stats_lock);
    *out = platform_stats;
    portEXIT_CRITICAL(&stats_lock);
    out->heap_free = heap_caps_get_free_size(MALLOC_CAP_INTERNAL | MALLOC_CAP_8BIT);
    out->heap_min = heap_caps_get_minimum_free_size(MALLOC_CAP_INTERNAL | MALLOC_CAP_8BIT);
    return true;
}
/* Run queued LED transfers and record completion time or failure. */
static void led_writer(void *unused) {
    (void)unused;
    LedFrame frame;
    for (;;) {
        if (xQueueReceive(led_queue, &frame, portMAX_DELAY) != pdTRUE) continue;
        bool ok = transmit_leds(&frame.grid);
        unsigned elapsed = (unsigned)(esp_timer_get_time() - frame.queued_at);
        portENTER_CRITICAL(&stats_lock);
        platform_stats.led_last_us = elapsed;
        if (elapsed > platform_stats.led_max_us) platform_stats.led_max_us = elapsed;
        if (elapsed >= SCB_FEEDBACK_LIMIT_US) ++platform_stats.led_late;
        if (!ok) ++platform_stats.led_failed;
        portEXIT_CRITICAL(&stats_lock);
        if (!ok) {
            /* Quiesce the channel before reusing the in-flight symbol buffer. */
            ESP_ERROR_CHECK(rmt_disable(led_channel));
            ESP_ERROR_CHECK(rmt_enable(led_channel));
        }
    }
}
// 把一整行消息放进发送队列；队列满就丢整行，从不阻塞。
static void emit_frame(void *ctx, const char *line) {
    (void)ctx;
    char frame[SCB_LINE_CAPACITY] = {0};
    size_t n = strlen(line);
    if (n >= sizeof(frame)) return;  // 超长消息直接丢弃，防止越界
    memcpy(frame, line, n);  // 复制一份：队列存的是副本，调用方可以马上复用缓冲区
    // 等待时间为 0：队列满就丢掉这一整行，扫描任务绝不会被 USB 卡住
    (void)xQueueSend(tx_queue, frame, 0);
}
// 发送任务：从队列取出消息，经 USB/UART 发给 Pi。
static void serial_writer(void *unused) {
    (void)unused;
    char frame[SCB_LINE_CAPACITY];
    for (;;) {
        // 阻塞等待队列里的下一行；没消息时这个任务不占 CPU
        if (xQueueReceive(tx_queue, frame, portMAX_DELAY) != pdTRUE) continue;
        size_t sent = 0, length = strlen(frame);
        while (sent < length) {  // 一次可能只写出一部分，循环直到整行写完
            // 每次最多等 20 ms：Pi 没在读时不会无限等待
            int n = scb_transport_write(frame + sent, length - sent, pdMS_TO_TICKS(20));
            if (n > 0) sent += (size_t)n;
            else {  // 写不出去：补一个换行结束这半行，让 Pi 识别为坏行
                (void)scb_transport_write("\n", 1, 0);
                break;
            }
        }
    }
}
// 配置 GPIO：传感器列设为输入（关中断），控制脚设为输出并先置于安全电平。
static void configure_gpio(void) {
    const unsigned outs[] = {SCB_PIN_ROW_A0, SCB_PIN_ROW_A1, SCB_PIN_ROW_A2,
        SCB_PIN_X_STEP, SCB_PIN_X_DIR, SCB_PIN_Y_STEP, SCB_PIN_Y_DIR,
        SCB_PIN_MOTOR_EN, SCB_PIN_MAGNET};
    uint64_t output_mask = 0, input_mask = 0;
    for (unsigned i = 0; i < sizeof(outs) / sizeof(outs[0]); ++i) {
        output_mask |= UINT64_C(1) << outs[i];
        // 先写电平再设为输出：MOTOR_EN 低有效，所以写 1 = 电机关；其余输出写 0
        ESP_ERROR_CHECK(gpio_set_level((gpio_num_t)outs[i], outs[i] == SCB_PIN_MOTOR_EN));
    }
    const unsigned inputs[] = SCB_COLUMN_PINS;  // 8 根传感器列输入（每次读选中那一排的 8 格）
    for (unsigned i = 0; i < 8; ++i) input_mask |= UINT64_C(1) << inputs[i];
    const gpio_config_t out_config = {.pin_bit_mask = output_mask, .mode = GPIO_MODE_OUTPUT};
    // 安全检查：输入脚不能同时是输出脚，也不能占用 LED、UART、USB 的引脚
    configASSERT((input_mask & output_mask) == 0);
    configASSERT((input_mask & ((1ULL << SCB_PIN_LED) |
        (1ULL << SCB_PIN_UART_TX) | (1ULL << SCB_PIN_UART_RX) | (1ULL << SCB_PIN_USB_DM) |
        (1ULL << SCB_PIN_USB_DP))) == 0);
    const gpio_config_t in_config = {
        .pin_bit_mask = input_mask,
        .mode = GPIO_MODE_INPUT,
        .pull_up_en = GPIO_PULLUP_DISABLE,  // 传感器板上已有上拉，MCU 内部不再上拉/下拉
        .pull_down_en = GPIO_PULLDOWN_DISABLE,
        .intr_type = GPIO_INTR_DISABLE,  // 关中断：传感器用定时轮询读取，不用中断
    };
    ESP_ERROR_CHECK(gpio_config(&out_config));
    // 列输入只读取传感器板上拉后的输出；HIGH 是测到的电平，不是 MCU 主动输出 HIGH
    ESP_ERROR_CHECK(gpio_config(&in_config));

    // PCB 测试点
    _Static_assert(GPIO_IS_VALID_OUTPUT_GPIO(SCB_PIN_PCB_TEST), "GPIO46 must support output on this chip");
    const gpio_config_t probe_config = {
        .pin_bit_mask = UINT64_C(1) << SCB_PIN_PCB_TEST,
        .mode = GPIO_MODE_OUTPUT,
        .pull_up_en = GPIO_PULLUP_DISABLE,
        .pull_down_en = GPIO_PULLDOWN_DISABLE,
        .intr_type = GPIO_INTR_DISABLE,
    };
    ESP_ERROR_CHECK(gpio_set_level((gpio_num_t)SCB_PIN_PCB_TEST, 1));
    ESP_ERROR_CHECK(gpio_config(&probe_config));
}
// 主控制任务：每 1 ms 推进一次扫描，并把收到的 USB 字节交给命令解析。
static void control_task(void *unused) {
    (void)unused;
    TickType_t wake = xTaskGetTickCount();  // 记下起始时刻，之后按绝对时间每 1 ms 醒一次
    unsigned led_failures = 0;
    for (;;) {
        uint8_t buf[64];
        // 读取 LED 任务的失败计数
        portENTER_CRITICAL(&stats_lock);
        unsigned failures = platform_stats.led_failed;
        portEXIT_CRITICAL(&stats_lock);
        if (failures != led_failures) {  // LED 输出新失败：由本任务统一进入故障
            led_failures = failures;
            scb_core_fault(&core, "LED_OUTPUT");
        }
        // ① 推进扫描，检查电机进度和安全超时
        scb_core_tick(&core, esp_timer_get_time());
        // ② 轮询 USB 接收缓冲区（不等待），有字节就交给命令解析
        int n = scb_transport_read(buf, sizeof(buf));
        if (n > 0) scb_core_feed(&core, buf, (size_t)n, esp_timer_get_time());
        xTaskDelayUntil(&wake, pdMS_TO_TICKS(SCB_CONTROL_TICK_MS));
    }
}
// 固件入口：初始化 GPIO、USB、队列、任务和 core，最后启动主控制任务。
void app_main(void) {
    configure_gpio();  // ① 最先配置 GPIO，让电机和电磁铁处于关闭状态
    esp_log_level_set("*", ESP_LOG_NONE);  // 关闭系统日志：USB 线上只能出现我们的协议行
    ESP_ERROR_CHECK(scb_transport_init());  // ② 初始化 USB（或 UART）通信
    tx_queue = xQueueCreate(32, SCB_LINE_CAPACITY);  // ③ 发送队列：最多缓存 32 行
    led_queue = xQueueCreate(1, sizeof(LedFrame));  // LED 队列只放最新一帧
    configASSERT(tx_queue && led_queue);
    // ④ 发送任务（优先级 4）：专门把队列里的消息写到 USB
    configASSERT(xTaskCreate(serial_writer, "scb_serial_tx", 3072, NULL, 4, NULL) == pdPASS);
    const rmt_tx_channel_config_t rmt = {.gpio_num = SCB_PIN_LED,
        .clk_src = RMT_CLK_SRC_DEFAULT, .resolution_hz = 10000000,
        .mem_block_symbols = 2 * SOC_RMT_MEM_WORDS_PER_CHANNEL,
        .trans_queue_depth = 1, .flags.with_dma = false};
    ESP_ERROR_CHECK(rmt_new_tx_channel(&rmt, &led_channel));
    const rmt_copy_encoder_config_t encoder = {};
    ESP_ERROR_CHECK(rmt_new_copy_encoder(&encoder, &led_encoder));
    ESP_ERROR_CHECK(rmt_enable(led_channel));
    configASSERT(xTaskCreate(led_writer, "scb_led", 3072, NULL, 3, NULL) == pdPASS);
    // 只分配电机定时器、不启用驱动；分配失败只是没有电机诊断，传感、LED 和手动对局照常运行
    (void)scb_motor_timer_init();
    // ⑤ 依赖注入：把硬件操作打包成回调交给 core，core 本身不直接调用 ESP-IDF
    ScbIo io = {.write = write_pin, .read = read_pin,
        .show_leds = show_leds, .emit = emit_frame, .stats = read_stats,
        .test_finish=scb_motor_timer_finish,.test_start=scb_motor_timer_start,.test_stop=scb_motor_timer_stop,.test_state=scb_motor_timer_state};
    if (!scb_core_init(&core, io, esp_timer_get_time())) {
        scb_core_fault(&core, "INIT");  // 初始化失败：进入故障并停在这里，不启动控制任务
        for (;;) vTaskDelay(pdMS_TO_TICKS(1000));
    }
    core.diagnostic_boot = esp_random();  // 每次开机一个随机编号，电机诊断状态里会带上它，用来区分不同次开机
    // ⑥ 主控制任务：最高优先级 10，固定在 Core 1，是唯一能修改 core 状态的任务
    configASSERT(xTaskCreatePinnedToCore(control_task, "scb_control", 8192, NULL, 10, NULL, 1) == pdPASS);
}
