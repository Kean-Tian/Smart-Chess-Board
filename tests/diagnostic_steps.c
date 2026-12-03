#include "motor_test.h"
#include <assert.h>
#include <string.h>
static bool levels[49];
static bool write_pin(void *ctx,unsigned p,bool v) {(void)ctx;levels[p]=v;return true;}
static void delay(unsigned us) {assert(us==2);}
int main(void) {
 ScbTestMotor m={.write=write_pin,.delay=delay,.step={35,37},.dir={34,36},.enable=38,.magnet=33};
 for(unsigned n=0;n<4;++n) {
  ScbTestPlan p={.steps={n%2 ? -100 : 100,n%2 ? 50 : -50},.start=6000,.maximum=10000,.acceleration=4800,.coordinated=n>=2};
  assert(scb_test_start(&m,&p));
  if(p.coordinated) {while(m.state.busy[0]||m.state.busy[1]) scb_test_alarm(&m,0);}
  else {for(unsigned i=0;i<2;++i) while(m.state.busy[i]) scb_test_alarm(&m,i);}
  assert(m.state.position[0]==(n%2 ? 0 : 100));
  assert(scb_test_stop(&m));assert(levels[38]&&!levels[33]);
 }
 ScbTestPlan p={.steps={8192,0},.start=6000,.maximum=10000,.acceleration=4800};
 for(unsigned n=0;n<3;++n) {
  assert(scb_test_start(&m,&p));for(unsigned i=0;i<13;++i) scb_test_alarm(&m,0);
  assert(scb_test_stop(&m));assert(m.state.position[0]==(n+1)*13);assert(m.state.issued[0]==13);
 }
 assert(m.state.position[0]==39);return 0;
}
