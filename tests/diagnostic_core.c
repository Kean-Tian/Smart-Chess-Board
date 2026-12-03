#include "scb_core.h"
#include <assert.h>
#include <string.h>
static ScbTestMotor motor;
static bool levels[49];
static char output[4096];
static bool write_pin(void *ctx,unsigned p,bool v) {(void)ctx;levels[p]=v;return true;}
static bool read_pin(void *ctx,unsigned p) {(void)ctx;(void)p;return false;}
static bool leds(void *ctx,const ScbLedGrid *g) {(void)ctx;(void)g;return true;}
static void emit(void *ctx,const char *s) {(void)ctx;strncat(output,s,sizeof(output)-strlen(output)-1);}
static void delay(unsigned us) {(void)us;}
static bool start(void *ctx,const ScbTestPlan *p) {(void)ctx;return scb_test_start(&motor,p);}
static bool stop(void *ctx) {(void)ctx;return scb_test_stop(&motor);}
static bool state(void *ctx,ScbTestState *s) {(void)ctx;*s=motor.state;return true;}
static void command(ScbCore *c,const char *s,int64_t now) {scb_core_feed(c,s,strlen(s),now);}
int main(void) {
 ScbCore c;
 motor=(ScbTestMotor){.write=write_pin,.delay=delay,.step={35,37},.dir={34,36},.enable=38,.magnet=33};
 ScbIo io={.write=write_pin,.read=read_pin,.show_leds=leds,.emit=emit,.test_start=start,.test_stop=stop,.test_state=state};
 assert(scb_core_init(&c,io,100));
 command(&c,"PING\nARM\nMTEST_BUDGET 30000\nMTEST_RETURN 100 -50 6000 10000 4800 0 CONFIRM16\n",1000);
 assert(c.moving&&motor.plan.coordinated);assert(!levels[33]);
 while(motor.state.busy[0]||motor.state.busy[1]) scb_test_alarm(&motor,0);
 scb_core_tick(&c,2000);assert(!c.moving&&levels[38]);assert(c.diagnostic_deadline==30001000);
 command(&c,"MTEST_POSITION\nARM\nMTEST_RETURN -100 50 6000 10000 4800 0 CONFIRM16\n",3000);
 assert(strstr(output,"a=100 b=-50 busy=0 failed=0"));
 for(unsigned i=0;i<10;++i) scb_test_alarm(&motor,0);
 command(&c,"STOP\n",4000);assert(!c.moving&&levels[38]&&!levels[33]);assert(motor.state.position[0]==90);assert(c.diagnostic_deadline==0);
 command(&c,"PING\nARM\nMTEST_BUDGET 30000\nMTEST_RETURN -90 45 6000 10000 4800 0 CONFIRM16\n",5000);
 scb_core_tick(&c,30005000);assert(!strcmp(c.fault,"HOMING_TIMEOUT"));assert(!c.moving&&levels[38]&&!levels[33]);assert(c.diagnostic_generation==1);
 return 0;
}
