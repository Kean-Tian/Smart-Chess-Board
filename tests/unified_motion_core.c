/* Real core + real Motor Test engine: no second pulse generator in the harness. */
#include "scb_core.h"
#include "board_pins.h"
#include <assert.h>
#include <math.h>
#include <stdio.h>
#include <string.h>
typedef struct {
    ScbTestMotor engine;
    bool pins[49],fail_start,fail_state;
    unsigned rises[2],starts;
    char output[32768];
} Rig;
static bool write_pin(void *ctx,unsigned p,bool value) {
    Rig *r=ctx;r->pins[p]=value;
    if(value&&p==SCB_PIN_X_STEP) ++r->rises[0];
    if(value&&p==SCB_PIN_Y_STEP) ++r->rises[1];
    return true;
}
static bool read_pin(void *ctx,unsigned p) {(void)ctx;(void)p;return false;}
static bool leds(void *ctx,const ScbLedGrid *g) {(void)ctx;(void)g;return true;}
static void emit(void *ctx,const char *s) {Rig *r=ctx;strncat(r->output,s,sizeof(r->output)-strlen(r->output)-1);}
static void delay(unsigned us) {assert(us==2);}
static bool start(void *ctx,const ScbTestPlan *p) {Rig *r=ctx;++r->starts;return !r->fail_start&&scb_test_start(&r->engine,p);}
static bool stop(void *ctx) {Rig *r=ctx;return scb_test_stop(&r->engine);}
static bool finish(void *ctx) {Rig *r=ctx;return scb_test_finish(&r->engine);}
static bool state(void *ctx,ScbTestState *s) {Rig *r=ctx;*s=r->engine.state;return !r->fail_state;}
static void command(ScbCore *c,const char *s,int64_t now) {scb_core_feed(c,s,strlen(s),now);}
static void setup(Rig *r,ScbCore *c,const char *map) {
    memset(r,0,sizeof(*r));
    r->engine=(ScbTestMotor){.ctx=r,.write=write_pin,.delay=delay,
        .step={35,37},.dir={34,36},.enable=38,.magnet=33};
    ScbIo io={.ctx=r,.write=write_pin,.read=read_pin,.show_leds=leds,.emit=emit,
        .test_start=start,.test_stop=stop,.test_finish=finish,.test_state=state};
    assert(scb_core_init(c,io,100));
    command(c,map,200);
    command(c,"MOTOR_SCALE 100 100\nMOTOR_LIMITS -10 100 -10 100\nMOTOR_PROFILE 200 200\nMOTOR_MICROSTEPS 16\nMOTOR_GEOMETRY 20 20 0 0\nMOTOR_TIMING 100 100\n",300);
    assert(c->motor.initialized&&c->calibration_fields==127);
    command(c,"PING\nARM\nMOTOR_ENABLE CONFIRM\nMOTOR_REFERENCE 10 10\n",1000);
    assert(c->armed&&c->motor.enabled&&c->motor.referenced&&!r->pins[38]);
}
static void safe(const Rig *r,const ScbCore *c) {
    assert(r->pins[38]&&!r->pins[33]&&!r->pins[35]&&!r->pins[37]);
    assert(!c->moving&&!c->motor.referenced&&!c->motor.enabled);
}
static void complete(Rig *r,ScbCore *c,int64_t now) {
    while(r->engine.state.busy[0]||r->engine.state.busy[1]) scb_test_alarm(&r->engine,0);
    scb_core_tick(c,now);
}
int main(void) {
    Rig r,golden;ScbCore c;
    setup(&r,&c,"MOTOR_MAP 1 0 0 -1\n");
    command(&c,"@42 MOTOR_COORD 12 11 3000 10000 4800 CONFIRM\n",2000);
    assert(c.moving&&c.tracked_motion&&c.coordinated_motion&&r.starts==1);
    assert(r.engine.plan.steps[0]==200&&r.engine.plan.steps[1]==-100);
    assert(r.pins[34]&&!r.pins[36]);
    /* Compare every DDA step and speed against the unchanged Motor Test path. */
    memset(&golden,0,sizeof(golden));
    golden.engine=(ScbTestMotor){.ctx=&golden,.write=write_pin,.delay=delay,
        .step={35,37},.dir={34,36},.enable=38,.magnet=33};
    ScbTestPlan p={.steps={200,-100},.start=3000,.maximum=10000,.acceleration=4800,.coordinated=true};
    assert(scb_test_start(&golden.engine,&p));
    for(unsigned n=0;n<200;++n) {
        assert(scb_test_alarm(&r.engine,0)==scb_test_alarm(&golden.engine,0));
        assert(!memcmp(r.engine.state.issued,golden.engine.state.issued,sizeof(p.steps)));
        assert(!memcmp(r.engine.state.speed,golden.engine.state.speed,sizeof(p.steps)));
    }
    scb_core_tick(&c,3000);assert(!c.moving&&c.motor.referenced&&c.motor.enabled);
    assert(strstr(r.output,"ACK 42 MOTOR_COORD\n")&&strstr(r.output,"DONE 42 COORDINATED\n"));
    double x,y;assert(scb_position_get(&c.motor,&c.motor_config,&x,&y)==SCB_MOTION_OK&&x==12&&y==11);
    command(&c,"MOTOR_COORD 10 10 3000 10000 4800 CONFIRM\n",4000);complete(&r,&c,5000);
    assert(c.motor.position[0]==0&&c.motor.position[1]==0);
    command(&c,"MOTOR_COORD 10 10 3000 10000 4800 CONFIRM\n",6000);assert(!c.moving&&r.starts==2);
    /* Automatic carry shares the same engine and retains EMAG only inside the budget. */
    command(&c,"MOTION_BEGIN 1000 CONFIRM\nMAGNET ON\nMOTOR_COORD 11 10 3000 10000 4800 CONFIRM\n",7000);
    assert(c.moving&&c.magnet&&r.engine.plan.magnet_hold);complete(&r,&c,8000);
    assert(c.magnet&&r.pins[33]);command(&c,"MOTION_END\n",9000);safe(&r,&c);
    /* Legacy USB commands still work, now via that very same timer callback. */
    setup(&r,&c,"MOTOR_MAP 1 0 0 -1\n");command(&c,"MOTOR_XY 11 11\n",2000);
    assert(r.starts==1&&r.engine.plan.coordinated&&c.tracked_motion);
    complete(&r,&c,3000);assert(r.rises[0]==100&&r.rises[1]==100);safe(&r,&c);
    setup(&r,&c,"MOTOR_MAP 1 0 0 -1\n");command(&c,"MOTOR_JOG B -25\n",2000);
    assert(r.starts==1&&r.engine.plan.steps[0]==0&&r.engine.plan.steps[1]==-25);
    complete(&r,&c,3000);assert(r.rises[1]==25);safe(&r,&c);
    /* Axis swaps/signs/scales are metadata, not a second DDA implementation. */
    for(unsigned swap=0;swap<2;++swap) for(int a=-1;a<=1;a+=2) for(int b=-1;b<=1;b+=2) {
        char map[64];snprintf(map,sizeof(map),"MOTOR_MAP %d %d %d %d\n",swap?0:a,swap?a:0,swap?b:0,swap?0:b);
        setup(&r,&c,map);command(&c,"MOTOR_COORD 12 11 3000 10000 4800 CONFIRM\n",2000);
        assert(r.engine.plan.steps[0]==a*(swap?100:200)&&r.engine.plan.steps[1]==b*(swap?200:100));
        for(unsigned i=0;i<10;++i) scb_test_alarm(&r.engine,0);
        scb_core_tick(&c,2100);
        assert(c.motor.position[0]==a*(int64_t)r.engine.state.issued[0]);
        assert(c.motor.position[1]==b*(int64_t)r.engine.state.issued[1]);
        command(&c,"STOP\n",2200);safe(&r,&c);
    }
    setup(&r,&c,"MOTOR_MAP 1 0 0 -1\n");command(&c,"MOTOR_COORD 101 10 3000 10000 4800 CONFIRM\n",2000);
    assert(r.starts==0&&!strcmp(c.fault,"LIMIT"));safe(&r,&c);
    setup(&r,&c,"MOTOR_MAP 1 0 0 -1\n");r.fail_start=true;command(&c,"MOTOR_COORD 11 10 3000 10000 4800 CONFIRM\n",2000);safe(&r,&c);
    setup(&r,&c,"MOTOR_MAP 1 0 0 -1\n");command(&c,"MOTOR_COORD 11 10 3000 10000 4800 CONFIRM\n",2000);
    r.fail_state=true;scb_core_tick(&c,3000);assert(!strcmp(c.fault,"MOTOR_TIMER"));safe(&r,&c);
    setup(&r,&c,"MOTOR_MAP 1 0 0 -1\n");command(&c,"MOTOR_COORD 11 10 3000 10000 4800 CONFIRM\n",2000);
    scb_core_tick(&c,2001000);assert(!strcmp(c.fault,"LINK_TIMEOUT"));safe(&r,&c);
    setup(&r,&c,"MOTOR_MAP 1 0 0 -1\n");command(&c,"MOTOR_COORD 11 10 3000 10000 4800 CONFIRM\n",2000);
    for(int64_t t=1000000;t<=30000000;t+=1000000) command(&c,"PING\n",t);
    scb_core_tick(&c,30002000);assert(!strcmp(c.fault,"MOTION_TIMEOUT"));safe(&r,&c);
    setup(&r,&c,"MOTOR_MAP 1 0 0 -1\n");scb_core_tick(&c,1000000);command(&c,"PING\n",2000000);
    command(&c,"PING\n",3500000);command(&c,"PING\n",5000000);scb_core_tick(&c,5001000);
    assert(!strcmp(c.fault,"HOLD_TIMEOUT"));safe(&r,&c);
    setup(&r,&c,"MOTOR_MAP 1 0 0 -1\n");
    command(&c,"MOTOR_COORD 11 10 3000 10000 4800 CONFIRM\n",2000);
    scb_core_tick(&c,1999);assert(!strcmp(c.fault,"CLOCK"));safe(&r,&c);
    setup(&r,&c,"MOTOR_MAP 1 0 0 -1\n");
    command(&c,"MOTION_BEGIN 10 CONFIRM\nMAGNET ON\nMOTOR_COORD 11 10 3000 10000 4800 CONFIRM\n",2000);
    scb_core_tick(&c,12000);assert(!strcmp(c.fault,"TRANSFER_TIMEOUT"));safe(&r,&c);
    puts("Unified motion: shared pulses, mapping, position, carry, legacy protocol and safety passed");
}
