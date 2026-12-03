/* Actual adapter + actual pulse engine, fake timer/GPIO; no hardware proof. */
#include "timer_platform.h"
#include "motor_timer.h"
#include "board_pins.h"
#include <assert.h>
#include <stdio.h>
struct FakeTimer { bool enabled,running; uint64_t count,alarm; gptimer_event_callbacks_t cb;void *ctx; };
static struct FakeTimer timers[2];
static unsigned allocated,deleted,edges[2];
static uint32_t delay_extra;
static bool pins[49],fail_register=true,fail_count,fail_start;
esp_err_t gpio_set_level(gpio_num_t pin,int high) {
    if(high && !pins[pin] && (pin==35 || pin==37)) { assert(!pins[38]);++edges[pin==37]; }
    pins[pin]=high;return ESP_OK;
}
void esp_rom_delay_us(uint32_t us) {
    assert(us==2);
    for(unsigned i=0;i<2;++i) if(timers[i].running) timers[i].count+=us+delay_extra;
}
esp_err_t gptimer_new_timer(const gptimer_config_t *c,gptimer_handle_t *out) {
    assert(c->resolution_hz==1000000 && allocated<2);*out=&timers[allocated++];return ESP_OK;
}
esp_err_t gptimer_register_event_callbacks(gptimer_handle_t t,const gptimer_event_callbacks_t *cb,void *ctx) {
    if(fail_register && allocated==2) return ESP_FAIL;
    t->cb=*cb;t->ctx=ctx;return ESP_OK;
}
esp_err_t gptimer_enable(gptimer_handle_t t) { t->enabled=true;return ESP_OK; }
esp_err_t gptimer_disable(gptimer_handle_t t) { t->enabled=false;return ESP_OK; }
esp_err_t gptimer_del_timer(gptimer_handle_t t) { assert(!t->enabled && !t->running);++deleted;return ESP_OK; }
esp_err_t gptimer_start(gptimer_handle_t t) { if(fail_start && t==&timers[1]) return ESP_FAIL;assert(t->enabled);t->running=true;return ESP_OK; }
esp_err_t gptimer_stop(gptimer_handle_t t) { if(!t->running) return ESP_ERR_INVALID_STATE;t->running=false;return ESP_OK; }
esp_err_t gptimer_get_raw_count(gptimer_handle_t t,uint64_t *count) {
    if(fail_count) { fail_count=false;return ESP_FAIL; }*count=t->count;return ESP_OK;
}
esp_err_t gptimer_set_raw_count(gptimer_handle_t t,uint64_t count) { t->count=count;return ESP_OK; }
esp_err_t gptimer_set_alarm_action(gptimer_handle_t t,const gptimer_alarm_config_t *a) { t->alarm=a->alarm_count;return ESP_OK; }
static void fire(unsigned i,bool advance) {
    struct FakeTimer *t=&timers[i];if(advance) t->count=t->alarm;
    gptimer_alarm_event_data_t e={.alarm_value=t->alarm,.count_value=t->count};
    assert(!t->cb.on_alarm(t,&e,t->ctx));
}
int main(void) {
    assert(!scb_motor_timer_init());assert(deleted==2 && pins[38] && !pins[33]);
    allocated=deleted=0;fail_register=false;assert(scb_motor_timer_init());
    ScbTestPlan p={.steps={16,-11},.start=100,.maximum=200,.acceleration=200};ScbTestState s;
    assert(scb_motor_timer_start(NULL,&p));assert(!pins[38] && pins[34] && !pins[36]);
    assert(timers[0].alarm==110000);fire(0,false);assert(edges[0]==0); /* Late old callback, not yet due. */
    for(unsigned n=0;n<16;++n) { fire(0,true);if(n<11) fire(1,true); }
    assert(scb_motor_timer_state(NULL,&s) && s.issued[0]==16 && s.issued[1]==11);
    assert(!timers[0].running && !timers[1].running);assert(scb_motor_timer_stop(NULL));assert(pins[38]);
    p.steps[0]=-16;p.steps[1]=0;assert(scb_motor_timer_start(NULL,&p));
    for(unsigned n=0;n<3;++n) fire(0,true);
    assert(scb_motor_timer_stop(NULL));unsigned n=edges[0];fire(0,true);assert(edges[0]==n);
    assert(scb_motor_timer_start(NULL,&p));fire(0,false);assert(edges[0]==n);
    fail_count=true;fire(0,true);assert(scb_motor_timer_state(NULL,&s) && s.failed && !s.enabled && pins[38]);
    assert(scb_motor_timer_stop(NULL));p.steps[1]=16;fail_start=true;
    assert(!scb_motor_timer_start(NULL,&p));assert(pins[38] && !timers[0].running);
    p.maximum=12000;assert(!scb_motor_timer_start(NULL,&p));
    fail_start=false;
    p=(ScbTestPlan){.steps={100,-33},.start=100,.maximum=1000,.acceleration=1000,.coordinated=true};
    unsigned a0=edges[0],b0=edges[1];assert(scb_motor_timer_start(NULL,&p));
    assert(timers[0].running && !timers[1].running);
    for(unsigned i=1;i<=100;++i) {
        fire(0,true);fire(1,true); /* Timer B must never clock coordinated motion. */
        assert(edges[0]-a0==i);assert(edges[1]-b0==i*33/100);
    }
    assert(scb_motor_timer_state(NULL,&s) && s.enabled && !s.busy[0] && !s.busy[1]);
    p.steps[0]=0;p.steps[1]=25;assert(scb_motor_timer_start(NULL,&p));
    a0=edges[0];b0=edges[1];
    for(unsigned i=0;i<25;++i) fire(0,true);
    assert(edges[0]==a0 && edges[1]-b0==25);assert(scb_motor_timer_stop(NULL));
    p=(ScbTestPlan){.steps={32768,0},.start=6000,.maximum=12000,.acceleration=4800,.reference_profile=true};
    assert(scb_motor_timer_start(NULL,&p));assert(timers[0].alarm==100166);
    a0=edges[0];b0=edges[1];
    for(unsigned i=1;i<=32768;++i) {
        uint64_t rise=timers[0].alarm;fire(0,true);
        assert(scb_motor_timer_state(NULL,&s));
        assert(s.issued[0]==i && edges[0]-a0==i && edges[1]==b0);
        if(i<32768) assert(timers[0].alarm-rise==1000000U/s.speed[0]);
        if(i==16384) assert(s.speed[0]==12000); /* Long enough to reach cruise. */
    }
    assert(!timers[0].running && !s.busy[0]);assert(scb_motor_timer_stop(NULL));
    p.steps[0]=-16;assert(scb_motor_timer_start(NULL,&p));assert(!pins[34]);
    delay_extra=1000;fire(0,true); /* Overrun must rebase rather than catch up. */
    assert(scb_motor_timer_state(NULL,&s));
    assert(timers[0].alarm==timers[0].count+1000000U/s.speed[0]);
    delay_extra=0;assert(scb_motor_timer_stop(NULL));
    a0=edges[0];fire(0,true);assert(edges[0]==a0 && pins[38]);
    p.steps[1]=1;assert(!scb_motor_timer_start(NULL,&p));p.steps[1]=0;
    p.coordinated=true;assert(!scb_motor_timer_start(NULL,&p));p.coordinated=false;
    p.start=5999;assert(!scb_motor_timer_start(NULL,&p));p.start=6000;
    p.reference_profile=false;assert(!scb_motor_timer_start(NULL,&p));
    puts("GPTimer adapter tests passed (fake timer/GPIO; not ESP-IDF or physical verification).");
}
