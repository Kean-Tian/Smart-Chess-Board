#include "motion_position.h"
#include <math.h>
#include <stdlib.h>
static bool positive(double n) { return isfinite(n) && n>0; }
bool scb_position_config_valid(const ScbMotionConfig *c) {
    if(!c || !positive(c->speed_mm_s) || !positive(c->acceleration_mm_s2)) return false;
    for(unsigned i=0;i<2;++i) {
        if(!positive(c->steps_per_mm[i]) || !isfinite(c->min_mm[i]) || !isfinite(c->max_mm[i]) ||
           c->min_mm[i]>=c->max_mm[i]) return false;
        for(unsigned j=0;j<2;++j) if(c->map[i][j]!=0 && c->map[i][j]!=1 && c->map[i][j]!=-1) return false;
        if((c->map[i][0]!=0)+(c->map[i][1]!=0)!=1) return false;
    }
    return c->map[0][0]*c->map[1][0]+c->map[0][1]*c->map[1][1]==0;
}
static bool inside(const ScbMotionConfig *c,double x,double y) {
    return isfinite(x)&&isfinite(y)&&x>=c->min_mm[0]&&x<=c->max_mm[0]&&y>=c->min_mm[1]&&y<=c->max_mm[1];
}
static void coordinates(const ScbMotionPosition *p,const ScbMotionConfig *c,const int64_t steps[2],double *x,double *y) {
    double a=steps[0]/c->steps_per_mm[0], b=steps[1]/c->steps_per_mm[1];
    double det=c->map[0][0]*c->map[1][1]-c->map[0][1]*c->map[1][0];
    *x=p->reference_mm[0]+(c->map[1][1]*a-c->map[0][1]*b)/det;
    *y=p->reference_mm[1]+(c->map[0][0]*b-c->map[1][0]*a)/det;
}
ScbMotionResult scb_position_reference(ScbMotionPosition *p,const ScbMotionConfig *c,double x,double y) {
    if(!p->initialized) return SCB_MOTION_CONFIG;
    if(p->moving) return SCB_MOTION_BUSY;
    if(!inside(c,x,y)) return SCB_MOTION_LIMIT;
    p->reference_mm[0]=x;p->reference_mm[1]=y;
    p->position[0]=p->position[1]=0;p->referenced=true;
    return SCB_MOTION_OK;
}
ScbMotionResult scb_position_get(const ScbMotionPosition *p,const ScbMotionConfig *c,double *x,double *y) {
    if(!p->initialized) return SCB_MOTION_CONFIG;
    if(!p->referenced) return SCB_MOTION_REFERENCE;
    coordinates(p,c,p->position,x,y);return SCB_MOTION_OK;
}
static ScbMotionResult target(ScbMotionPosition *p,const ScbMotionConfig *c,const int64_t steps[2]) {
    if(!p->initialized) return SCB_MOTION_CONFIG;
    if(p->moving) return SCB_MOTION_BUSY;
    if(!p->enabled) return SCB_MOTION_DISABLED;
    if(!p->referenced) return SCB_MOTION_REFERENCE;
    double x,y;coordinates(p,c,steps,&x,&y);
    if(!inside(c,x,y)) return SCB_MOTION_LIMIT;
    uint32_t total=0;
    for(unsigned i=0;i<2;++i) {
        int64_t delta=steps[i]-p->position[i];
        if(steps[i]<-SCB_POSITION_LIMIT || steps[i]>SCB_POSITION_LIMIT) return SCB_MOTION_LIMIT;
        if(delta<-SCB_TEST_MAX_STEPS || delta>SCB_TEST_MAX_STEPS) return SCB_MOTION_PULSE_LIMIT;
        uint32_t n=(uint32_t)llabs(delta);if(n>total) total=n;
    }
    for(unsigned i=0;i<2;++i) {p->target[i]=steps[i];p->sign[i]=steps[i]<p->position[i] ? -1:1;}
    double old_x,old_y;coordinates(p,c,p->position,&old_x,&old_y);
    p->distance_mm=hypot(x-old_x,y-old_y);
    p->total=total;return SCB_MOTION_OK;
}
ScbMotionResult scb_position_target(ScbMotionPosition *p,const ScbMotionConfig *c,double x,double y) {
    if(!p->initialized) return SCB_MOTION_CONFIG;
    if(p->moving) return SCB_MOTION_BUSY;
    if(!p->enabled) return SCB_MOTION_DISABLED;
    if(!p->referenced) return SCB_MOTION_REFERENCE;
    if(!inside(c,x,y)) return SCB_MOTION_LIMIT;
    double delta[]={x-p->reference_mm[0],y-p->reference_mm[1]};int64_t steps[2];
    for(unsigned i=0;i<2;++i) {
        double n=c->steps_per_mm[i]*(c->map[i][0]*delta[0]+c->map[i][1]*delta[1]);
        if(!isfinite(n)||fabs(n)>SCB_POSITION_LIMIT) return SCB_MOTION_LIMIT;
        steps[i]=(int64_t)llround(n);
    }
    double old_x,old_y;coordinates(p,c,p->position,&old_x,&old_y);
    ScbMotionResult r=target(p,c,steps);
    if(r==SCB_MOTION_OK) p->distance_mm=hypot(x-old_x,y-old_y);
    return r;
}
ScbMotionResult scb_position_relative(ScbMotionPosition *p,const ScbMotionConfig *c,int32_t a,int32_t b) {
    const int64_t steps[]={p->position[0]+a,p->position[1]+b};return target(p,c,steps);
}
ScbMotionResult scb_position_plan(const ScbMotionPosition *p,const ScbMotionConfig *c,
                                uint32_t start,uint32_t maximum,uint32_t acceleration,bool magnet,ScbTestPlan *plan) {
    double distance=p->distance_mm,density=p->total/distance;
    if(!isfinite(density)||distance<=0) return SCB_MOTION_CONFIG;
    double rate=fmin(maximum,floor(c->speed_mm_s*density));
    double accel=fmin(acceleration,floor(c->acceleration_mm_s2*density));
    if(rate<1 || accel<1) return SCB_MOTION_CONFIG;
    *plan=(ScbTestPlan){.coordinated=true,.magnet_hold=magnet,.start=start ? start:(uint32_t)fmin(3000,rate),
        .maximum=(uint32_t)rate,.acceleration=(uint32_t)accel};
    for(unsigned i=0;i<2;++i) plan->steps[i]=(int32_t)(p->target[i]-p->position[i]);
    return scb_test_valid(plan) ? SCB_MOTION_OK:SCB_MOTION_CONFIG;
}
const char *scb_motion_result_name(ScbMotionResult r) {
    static const char *const names[]={"OK","CONFIG","BUSY","NOT_ARMED","REFERENCE_REQUIRED","LIMIT","GPIO","CLOCK","PULSE_LIMIT"};
    return (unsigned)r<sizeof(names)/sizeof(names[0]) ? names[r]:"UNKNOWN";
}
