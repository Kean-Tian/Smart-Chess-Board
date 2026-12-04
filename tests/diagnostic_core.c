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
static bool finish(void *ctx) {(void)ctx;return scb_test_finish(&motor);}
static bool state(void *ctx,ScbTestState *s) {(void)ctx;*s=motor.state;return true;}
static void command(ScbCore *c,const char *s,int64_t now) {scb_core_feed(c,s,strlen(s),now);}
int main(void) {
 ScbCore c;
 motor=(ScbTestMotor){.write=write_pin,.delay=delay,.step={35,37},.dir={34,36},.enable=38,.magnet=33};
 ScbIo io={.write=write_pin,.read=read_pin,.show_leds=leds,.emit=emit,.test_start=start,.test_stop=stop,.test_finish=finish,.test_state=state};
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
 /* Manual latch survives >5 seconds with heartbeat, but STOP/disconnect still win. */
 assert(scb_core_init(&c,io,100));
 command(&c,"PING\nARM\nMTEST_MAGNET_ON\n",1000);
 assert(c.magnet&&c.diagnostic_magnet_latched&&levels[33]&&levels[38]);
 for(int64_t t=1001000;t<=20001000;t+=1000000) {
  command(&c,"PING\n",t);scb_core_tick(&c,t);
  assert(c.magnet&&levels[33]&&!c.fault[0]);
 }
 command(&c,"MOTOR_TEST 100 0 3000 10000 4800 0 CONFIRM16\n",20002000);
 assert(c.moving&&c.magnet); /* Explicit Motor Test can run with the manual latch. */
 command(&c,"STOP\n",20003000);assert(!c.magnet&&!c.diagnostic_magnet_latched&&!levels[33]);
 command(&c,"PING\n",20004000);assert(!c.magnet); /* OFF stays OFF. */
 command(&c,"ARM\nMTEST_MAGNET_ON\n",20005000);
 scb_core_tick(&c,22004000);assert(!strcmp(c.fault,"LINK_TIMEOUT")&&!levels[33]);
 assert(!c.diagnostic_magnet_latched&&levels[38]);
 /* Independent OFF/ON during a diagnostic must not cancel or restart pulses. */
 assert(scb_core_init(&c,io,100));
 command(&c,"PING\nARM\nMOTOR_TEST 100 0 3000 10000 4800 0 CONFIRM16\n",1000);
 scb_test_alarm(&motor,0);assert(motor.state.issued[0]==1);
 command(&c,"MTEST_MAGNET ON\n",2000);assert(c.moving&&levels[33]);
 command(&c,"MTEST_MAGNET OFF\n",3000);assert(c.moving&&!levels[33]&&!levels[38]);
 command(&c,"MTEST_MAGNET ON\n",4000);assert(c.moving&&levels[33]);
 while(motor.state.busy[0]) scb_test_alarm(&motor,0);
 scb_core_tick(&c,5000);assert(!c.moving&&levels[38]&&levels[33]);
 assert(motor.state.issued[0]==100);
 command(&c,"MTEST_MAGNET OFF\n",6000);assert(!levels[33]&&!c.armed);
 command(&c,"ARM\nMTEST_MAGNET ON\nMOTOR_TEST 100 0 3000 10000 4800 0 CONFIRM16\n",7000);
 assert(c.moving&&levels[33]);
 command(&c,"STOP\n",8000);assert(levels[38]&&!levels[33]&&!levels[35]&&!levels[37]);
 /* Motion timeout and travel-limit fault use the identical immediate output shutdown. */
 command(&c,"PING\nARM\nMTEST_MAGNET ON\nMOTOR_TEST 100 0 3000 10000 4800 0 CONFIRM16\n",9000);
 for(int64_t t=1009000;t<30009000;t+=1000000) command(&c,"PING\n",t);
 scb_core_tick(&c,30009000);assert(!strcmp(c.fault,"MOTION_TIMEOUT"));
 assert(levels[38]&&!levels[33]&&!levels[35]&&!levels[37]);
 assert(scb_core_init(&c,io,100));
 command(&c,"PING\nARM\nMTEST_MAGNET ON\nMOTOR_TEST 100 0 3000 10000 4800 0 CONFIRM16\n",1000);
 scb_core_fault(&c,"LIMIT");assert(levels[38]&&!levels[33]&&!levels[35]&&!levels[37]);
 command(&c,"MTEST_MAGNET ON\n",2000);assert(!levels[33]);
 /* Original non-diagnostic ON still retains its 5-second safety limit. */
 assert(scb_core_init(&c,io,100));
 command(&c,"PING\nARM\nMAGNET ON\n",1000);
 for(int64_t t=1001000;t<5001000;t+=1000000) command(&c,"PING\n",t);
 command(&c,"PING\n",5001000);
 assert(!strcmp(c.fault,"MAGNET_TIMEOUT")&&!levels[33]);
 assert(scb_core_init(&c,io,100));
 command(&c,"PING\nARM\nMAGNET_PULSE 1000 CONFIRM\n",1000);
 scb_core_tick(&c,1001000);assert(!c.magnet&&!levels[33]&&!c.fault[0]);
 /* Like the bench demo: the magnet does not depend on motor enable state. */
 assert(scb_core_init(&c,io,100));
 command(&c,"PING\nARM\n",1000);c.motor.enabled=true;c.motor_enabled_at=1000;
 command(&c,"MTEST_MAGNET ON\n",2000);assert(c.magnet&&levels[33]&&!c.fault[0]);
 assert(scb_core_init(&c,io,100));
 command(&c,"PING\nARM\n",1000);c.motor.enabled=true;c.motor_enabled_at=1000;
 command(&c,"MAGNET ON\n",2000);assert(c.magnet&&levels[33]&&!c.fault[0]);
 /* Plain MAGNET ON stays ON through a whole Motor Test; only the motors are released. */
 assert(scb_core_init(&c,io,100));
 command(&c,"PING\nARM\nMAGNET ON\nMOTOR_TEST 100 0 3000 10000 4800 0 CONFIRM16\n",1000);
 assert(c.moving&&c.magnet&&levels[33]&&!levels[38]);
 while(motor.state.busy[0]) scb_test_alarm(&motor,0);
 scb_core_tick(&c,2000);assert(!c.moving&&c.magnet&&levels[33]&&levels[38]&&!c.fault[0]);
 /* Return-to-origin still requires the magnet OFF, and STOP still releases it. */
 command(&c,"MTEST_RETURN -90 45 6000 10000 4800 0 CONFIRM16\n",3000);assert(!c.moving&&levels[33]);
 command(&c,"STOP\n",4000);assert(!c.magnet&&!levels[33]&&levels[38]);
 assert(scb_core_init(&c,io,100));
 command(&c,"PING\nARM\nMTEST_MAGNET ON\nMOTOR_TEST 100 0 3000 10000 4800 0 CONFIRM16\n",1000);
 assert(c.moving&&levels[33]);
 command(&c,"MTEST_MOTOR_STOP\n",2000);
 assert(!c.moving&&c.magnet&&c.diagnostic_magnet_latched&&levels[33]&&levels[38]);
 command(&c,"MOTOR_TEST 100 0 3000 10000 4800 0 CONFIRM16\n",3000);
 assert(c.moving&&levels[33]);
 command(&c,"MTEST_MOTOR_STOP\n",4000);
 scb_core_tick(&c,5000);assert(c.magnet&&levels[33]&&!c.moving);
 command(&c,"STOP\n",6000);assert(!c.magnet&&!levels[33]);
 memset(&motor.state,0,sizeof(motor.state));
 assert(scb_core_init(&c,io,100));

 return 0;
}
