/* Host-only GPTimer/GPIO API fixture. Never part of ESP-IDF builds. */
#ifndef SCB_TIMER_FIXTURE_H
#define SCB_TIMER_FIXTURE_H
#include <stdbool.h>
#include <stdint.h>
#include <stddef.h>
typedef int esp_err_t;
typedef int gpio_num_t;
typedef int portMUX_TYPE;
#define ESP_OK 0
#define ESP_FAIL 2
#define ESP_ERR_INVALID_STATE 1
#define portMUX_INITIALIZER_UNLOCKED 0
#define portENTER_CRITICAL(p) ((void)(p))
#define portEXIT_CRITICAL(p) ((void)(p))
#define portENTER_CRITICAL_ISR(p) ((void)(p))
#define portEXIT_CRITICAL_ISR(p) ((void)(p))
#define GPTIMER_CLK_SRC_DEFAULT 0
#define GPTIMER_COUNT_UP 0
typedef struct FakeTimer *gptimer_handle_t;
typedef struct { int clk_src,direction; uint32_t resolution_hz; } gptimer_config_t;
typedef struct { uint64_t alarm_count,reload_count; struct { bool auto_reload_on_alarm; } flags; } gptimer_alarm_config_t;
typedef struct { uint64_t count_value,alarm_value; } gptimer_alarm_event_data_t;
typedef struct { bool (*on_alarm)(gptimer_handle_t,const gptimer_alarm_event_data_t *,void *); } gptimer_event_callbacks_t;
esp_err_t gpio_set_level(gpio_num_t,int);
void esp_rom_delay_us(uint32_t);
esp_err_t gptimer_new_timer(const gptimer_config_t *,gptimer_handle_t *);
esp_err_t gptimer_register_event_callbacks(gptimer_handle_t,const gptimer_event_callbacks_t *,void *);
esp_err_t gptimer_enable(gptimer_handle_t);
esp_err_t gptimer_disable(gptimer_handle_t);
esp_err_t gptimer_del_timer(gptimer_handle_t);
esp_err_t gptimer_start(gptimer_handle_t);
esp_err_t gptimer_stop(gptimer_handle_t);
esp_err_t gptimer_get_raw_count(gptimer_handle_t,uint64_t *);
esp_err_t gptimer_set_raw_count(gptimer_handle_t,uint64_t);
esp_err_t gptimer_set_alarm_action(gptimer_handle_t,const gptimer_alarm_config_t *);
#endif
