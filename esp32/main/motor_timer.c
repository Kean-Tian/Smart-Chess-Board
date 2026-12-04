/* GPTimer lifecycle adapted from the teammate's stepper.c. The control task
 * alone starts/stops sessions; a shared lock protects both ISRs and snapshots.
 * Normal motion commands cannot run while this diagnostic owner is active. */
#include "motor_timer.h"
#include "board_pins.h"
#include "driver/gpio.h"
#include "driver/gptimer.h"
#include "esp_rom_sys.h"
#include "freertos/FreeRTOS.h"
#include <string.h>
#ifdef ESP_PLATFORM
#include "esp_attr.h"
#else
#define IRAM_ATTR
#endif
static portMUX_TYPE lock=portMUX_INITIALIZER_UNLOCKED;
static ScbTestMotor motor;
static gptimer_handle_t timers[2];
static bool ready;
static bool accepting;
static unsigned axes[2]={0,1};
static uint64_t next_due[2];
static void IRAM_ATTR delay_us(unsigned us) {
    esp_rom_delay_us(us);
}
static bool IRAM_ATTR write_gpio(void *ctx,unsigned pin,bool value) {
    (void)ctx; return gpio_set_level((gpio_num_t)pin,value)==ESP_OK;
}
static bool IRAM_ATTR alarm_cb(gptimer_handle_t timer,const gptimer_alarm_event_data_t *event,void *ctx) {
    (void)event;
    unsigned axis=*(unsigned *)ctx;
    portENTER_CRITICAL_ISR(&lock);
    if (!accepting) { portEXIT_CRITICAL_ISR(&lock); return false; }
    if (motor.plan.coordinated && axis!=0) { portEXIT_CRITICAL_ISR(&lock); return false; }
    uint64_t now=0;
    if (gptimer_get_raw_count(timer,&now)!=ESP_OK) {
        motor.state.failed=true; (void)scb_test_stop(&motor);
    }
    if (!motor.state.failed && (motor.state.busy[0] || motor.state.busy[1]) && now<next_due[axis]) {
        portEXIT_CRITICAL_ISR(&lock); return false;
    }
    uint32_t interval=scb_test_alarm(&motor,axis);
    if (interval) {
        /* Measure the period from before the pulse, not after pulse/ISR work. */
        uint64_t due=now+interval;
        esp_err_t result=gptimer_get_raw_count(timer,&now);
        /* Missed deadline: rebase, never catch up with a burst of short pulses. */
        gptimer_alarm_config_t alarm={.alarm_count=due>now ? due : now+interval};
        next_due[axis]=alarm.alarm_count;
        if (result!=ESP_OK || gptimer_set_alarm_action(timer,&alarm)!=ESP_OK) {
            motor.state.failed=true; (void)scb_test_stop(&motor);
        }
    }
    if (!interval || motor.state.failed) (void)gptimer_stop(timer);
    if (motor.state.failed) for(unsigned i=0;i<2;++i) (void)gptimer_stop(timers[i]);
    portEXIT_CRITICAL_ISR(&lock);
    return false;
}
static bool stop_timers(void *ctx,bool release) {
    (void)ctx;
    if (!ready) return true; /* No timer can have started after failed init. */
    portENTER_CRITICAL(&lock);
    accepting=false;
    bool ok=release ? scb_test_stop(&motor) : scb_test_finish(&motor); /* EN HIGH precedes timer cancellation. */
    portEXIT_CRITICAL(&lock);
    for(unsigned i=0;i<2;++i) {
        esp_err_t e=gptimer_stop(timers[i]);
        if (e!=ESP_OK && e!=ESP_ERR_INVALID_STATE) ok=false;
    }
    return ok;
}
bool scb_motor_timer_stop(void *ctx) { return stop_timers(ctx,true); }
bool scb_motor_timer_finish(void *ctx) { return stop_timers(ctx,false); }
bool scb_motor_timer_state(void *ctx,ScbTestState *out) {
    (void)ctx;
    if (!ready) return false;
    portENTER_CRITICAL(&lock); *out=motor.state; portEXIT_CRITICAL(&lock);
    return true;
}
bool scb_motor_timer_start(void *ctx,const ScbTestPlan *plan) {
    (void)ctx;
    if (!ready || !scb_test_valid(plan)) return false;
    portENTER_CRITICAL(&lock);
    accepting=false;
    bool ok=scb_test_start(&motor,plan);
    portEXIT_CRITICAL(&lock);
    if (!ok) return false;
    for(unsigned i=0;i<2;++i) if(plan->coordinated ? i==0 : plan->steps[i]!=0) {
        gptimer_alarm_config_t alarm={.alarm_count=SCB_TEST_WAKE_US+1000000U/plan->start};
        portENTER_CRITICAL(&lock); next_due[i]=alarm.alarm_count; portEXIT_CRITICAL(&lock);
        if (gptimer_set_raw_count(timers[i],0)!=ESP_OK ||
            gptimer_set_alarm_action(timers[i],&alarm)!=ESP_OK) {
            (void)scb_motor_timer_stop(NULL); return false;
        }
    }
    portENTER_CRITICAL(&lock); accepting=true; portEXIT_CRITICAL(&lock);
    for(unsigned i=0;i<2;++i) if((plan->coordinated ? i==0 : plan->steps[i]!=0) && gptimer_start(timers[i])!=ESP_OK) {
        (void)scb_motor_timer_stop(NULL); return false;
    }
    return true;
}
bool scb_motor_timer_init(void) {
    if (ready) return false;
    motor=(ScbTestMotor){.write=write_gpio,.delay=delay_us,
        .step={SCB_PIN_X_STEP,SCB_PIN_Y_STEP},.dir={SCB_PIN_X_DIR,SCB_PIN_Y_DIR},
        .enable=SCB_PIN_MOTOR_EN,.magnet=SCB_PIN_MAGNET};
    if (!scb_test_stop(&motor)) return false;
    bool enabled[2]={false,false};
    for(unsigned i=0;i<2;++i) {
        gptimer_config_t cfg={.clk_src=GPTIMER_CLK_SRC_DEFAULT,.direction=GPTIMER_COUNT_UP,.resolution_hz=1000000};
        gptimer_event_callbacks_t callbacks={.on_alarm=alarm_cb};
        if (gptimer_new_timer(&cfg,&timers[i])!=ESP_OK ||
            gptimer_register_event_callbacks(timers[i],&callbacks,&axes[i])!=ESP_OK ||
            gptimer_enable(timers[i])!=ESP_OK) goto fail;
        enabled[i]=true;
    }
    ready=true; return true;
fail:
    for(unsigned i=0;i<2;++i) if(timers[i]) {
        if(enabled[i]) (void)gptimer_disable(timers[i]);
        (void)gptimer_del_timer(timers[i]); timers[i]=NULL;
    }
    (void)scb_test_stop(&motor); return false;
}
