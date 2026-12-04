#include "scb_transport.h"
#include "board_pins.h"
#include "driver/uart.h"
#include "driver/usb_serial_jtag.h"
#include "sdkconfig.h"

// 初始化通信：默认用原生 USB，也可以配置成 UART1。
esp_err_t scb_transport_init(void) {
#if CONFIG_SCB_LINK_UART  // 用 menuconfig 选择：UART1 备用接口（J6 排针）
    // UART1 用 GPIO17（TX）/ GPIO18（RX），引到 J6；ROM 默认的 UART0（43/44 脚）没有接出
    const uart_config_t config = {.baud_rate = SCB_UART_BAUD,
        .data_bits = UART_DATA_8_BITS, .parity = UART_PARITY_DISABLE,
        .stop_bits = UART_STOP_BITS_1, .flow_ctrl = UART_HW_FLOWCTRL_DISABLE,
        .source_clk = UART_SCLK_DEFAULT};
    esp_err_t result = uart_param_config(UART_NUM_1, &config);
    if (result != ESP_OK) return result;
    result = uart_set_pin(UART_NUM_1, SCB_PIN_UART_TX, SCB_PIN_UART_RX,
                          UART_PIN_NO_CHANGE, UART_PIN_NO_CHANGE);
    if (result != ESP_OK) return result;
    return uart_driver_install(UART_NUM_1, 2048, 2048, 0, NULL, 0);
#else
    // 默认：J5 USB-B 直连 S3 原生 USB（Serial/JTAG）。驱动内部用中断把收到的字节存进 2048 字节缓冲区
    usb_serial_jtag_driver_config_t config = {.tx_buffer_size = 2048, .rx_buffer_size = 2048};
    return usb_serial_jtag_driver_install(&config);
#endif
}

// 不等待地读取已经收到的字节。
int scb_transport_read(void *buffer, size_t length) {
#if CONFIG_SCB_LINK_UART
    return uart_read_bytes(UART_NUM_1, buffer, length, 0);
#else
    return usb_serial_jtag_read_bytes(buffer, length, 0);  // 等待时间 0：有就拿，没有立刻返回（轮询缓冲区）
#endif
}

// 发送字节，最多等待 wait；主机断开时不会卡住。
int scb_transport_write(const void *buffer, size_t length, TickType_t wait) {
#if CONFIG_SCB_LINK_UART
    (void)wait;
    return uart_write_bytes(UART_NUM_1, buffer, length);
#else
    // 等待有上限：主机拔掉时不会卡住控制任务
    return usb_serial_jtag_write_bytes(buffer, length, wait);
#endif
}
