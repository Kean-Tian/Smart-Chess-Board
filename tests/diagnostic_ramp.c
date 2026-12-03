/* Exercise the real pulse engine: one enable, smooth ramp, exact executed counts. */
#include "motor_test.h"
#include <assert.h>
#include <stdint.h>
static unsigned enables, rises, falls;
static bool write_pin(void *ctx,unsigned pin,bool value) {
 (void)ctx;
 if(pin==38 && !value) ++enables;
 if(pin==35 || pin==37) {if(value) ++rises;else ++falls;}
 return true;
}
static void delay(unsigned us) {assert(us==2);}
int main(void) {
 const unsigned maxima[]={3000,6000,10000,12000,15000,20000};
 for(unsigned axis=0;axis<2;++axis) for(unsigned sign=0;sign<2;++sign)
 for(unsigned k=0;k<sizeof(maxima)/sizeof(maxima[0]);++k) {
  unsigned maximum=maxima[k],start=maximum<6000 ? maximum : 6000;
  ScbTestMotor m={.write=write_pin,.delay=delay,.step={35,37},.dir={34,36},.enable=38,.magnet=33};
  ScbTestPlan p={.start=start,.maximum=maximum,.acceleration=4800};
  p.steps[axis]=sign ? -32768 : 32768;
  enables=rises=falls=0;assert(scb_test_start(&m,&p));
  assert(m.state.speed[axis]==start);
  unsigned peak=start,previous=start;
  for(unsigned n=1;n<=32768;++n) {
   uint32_t interval=scb_test_alarm(&m,axis);
   assert(m.state.issued[axis]==n);
   assert(m.state.position[axis]==(sign ? -(int64_t)n : (int64_t)n));
   if(n==32768) {assert(!interval);break;}
   unsigned speed=m.state.speed[axis];
   assert(speed>=start && speed<=maximum && interval==1000000U/speed);
   if(n<=16384) assert(speed>=previous);else assert(speed<=previous);
   if(speed>peak) peak=speed;
   previous=speed;
  }
  /* A symmetric ramp needs room to accelerate AND decelerate. */
  if((uint64_t)maximum*maximum-(uint64_t)start*start<=4800ULL*32768) assert(peak==maximum);
  assert(enables==1 && rises==32768 && falls==32768);
  assert(scb_test_stop(&m));
  /* A new press ramps once from start, preserving prior cumulative position. */
  p.steps[axis]=sign ? 32768 : -32768;
  assert(scb_test_start(&m,&p));assert(m.state.speed[axis]==start);
  for(unsigned n=0;n<123;++n) scb_test_alarm(&m,axis);
  assert(scb_test_stop(&m));assert(m.state.issued[axis]==123);
  assert(m.state.position[axis]==(sign ? -32645 : 32645));
 }
 return 0;
}
