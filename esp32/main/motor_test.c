/* Adapted from the retired S2 prototype stepper.c (preserved in Git history): same integer trapezoid,
 * relative signed pulses and one-alarm/one-pulse algorithm. No wait/repeat loop. */
#include "motor_test.h"
#include <limits.h>
#include <stdlib.h>
#ifdef ESP_PLATFORM
#include "esp_attr.h"
#else
#define IRAM_ATTR
#endif
// 检查步数、速度、加速度和预计时间是否在安全范围内。
bool scb_test_valid(const ScbTestPlan *p) {
    if (!p) return false;
    /* Explicit reference diagnostic only; ordinary/calibrated limits stay intact. */
    if (p->reference_profile && (p->coordinated || p->magnet_hold ||
        p->start!=6000 || p->maximum!=12000 || p->acceleration!=4800 ||
        (!!p->steps[0]+!!p->steps[1])!=1)) return false;
    if (!p->start || p->maximum < p->start || p->maximum > (p->reference_profile ? 12000U : p->coordinated ? 10000U : SCB_TEST_MAX_SPS) ||
        !p->acceleration || p->acceleration > 1000000U || (!p->steps[0] && !p->steps[1])) return false;
    for (unsigned i=0;i<2;++i) {
        if (p->steps[i] < -SCB_TEST_MAX_STEPS || p->steps[i] > SCB_TEST_MAX_STEPS) return false;
        /* Conservative upper bound includes wake; no acceleration credit. */
        if ((uint64_t)abs(p->steps[i])*1000000U / p->start + SCB_TEST_WAKE_US >= 29000000U) return false;
    }
    return true;
}
// 整数开平方，供速度计算使用。
static uint32_t IRAM_ATTR isqrt32(uint32_t x) {
    uint32_t r=0,b=1U<<30;
    while (b>x) b>>=2;
    while (b) { if (x>=r+b) { x-=r+b; r=(r>>1)+b; } else r>>=1; b>>=2; }
    return r;
}
// 按 v² = v0² + 2as 计算速度：前半程加速，后半程减速，且不超过最高速度。
uint32_t IRAM_ATTR scb_test_speed(const ScbTestPlan *p, uint32_t done, uint32_t remaining) {
    uint32_t n=done<remaining ? done : remaining;
    uint64_t v2=(uint64_t)p->start*p->start+2ULL*p->acceleration*n;
    uint32_t cap=p->maximum*p->maximum;
    return isqrt32(v2>cap ? cap : (uint32_t)v2);
}
// 禁用电机并清零 STEP；release 为 true 时也关闭电磁铁。
static bool IRAM_ATTR disable_outputs(ScbTestMotor *m,bool release) {
    bool ok=m->write(m->ctx,m->enable,true);
    if(release) ok=m->write(m->ctx,m->magnet,false)&&ok;
    for (unsigned i=0;i<2;++i) {
        ok=m->write(m->ctx,m->step[i],false)&&ok;
        m->state.busy[i]=false; m->state.speed[i]=0;
    }
    m->state.enabled=false;
    if (!ok) m->state.failed=true;
    return ok;
}
// 全部停止：电机和电磁铁都关闭。
bool IRAM_ATTR scb_test_stop(ScbTestMotor *m) { return disable_outputs(m,true); }
// 只关闭电机，保留电磁铁当前状态。
bool scb_test_finish(ScbTestMotor *m) { return disable_outputs(m,false); }
// 启动前检查状态，记录目标步数，设置 DIR 并使能驱动器（ENABLE 低有效）。
bool scb_test_start(ScbTestMotor *m, const ScbTestPlan *p) {
    if (!scb_test_valid(p) || (m->state.enabled && !(m->plan.coordinated && p->coordinated)) ||
        m->state.busy[0] || m->state.busy[1]) return false;
    for (unsigned i=0;i<2;++i) {
        int64_t pos=m->state.position[i];
        if ((p->steps[i]>0 && pos>INT64_MAX-p->steps[i]) ||
            (p->steps[i]<0 && pos<INT64_MIN-p->steps[i])) return false;
    }
    m->plan=*p; m->state.failed=false;
    m->major=(uint32_t)(abs(p->steps[0])>abs(p->steps[1]) ? abs(p->steps[0]) : abs(p->steps[1]));
    m->emitted=m->error[0]=m->error[1]=0;
    for (unsigned i=0;i<2;++i) {
        m->state.requested[i]=p->steps[i]; m->state.issued[i]=0;
        m->state.busy[i]=p->steps[i]!=0; m->state.speed[i]=p->steps[i] ? p->start : 0;
        if (!m->write(m->ctx,m->dir[i],p->steps[i]>0)) goto fail;
    }
    if ((!p->magnet_hold && !m->write(m->ctx,m->magnet,false)) || !m->write(m->ctx,m->enable,false)) goto fail;
    m->state.enabled=true; return true;
fail:
    m->state.failed=true; (void)scb_test_stop(m); return false;
}
// 定时器每次触发时发脉冲；返回下次间隔（微秒），0 表示该路结束或不可运行。
uint32_t IRAM_ATTR scb_test_alarm(ScbTestMotor *m, unsigned i) {
    // 双轴联动：按两轴步数比例分配脉冲，让两轴一起完成。
    if (m->plan.coordinated) {
        if (i || !m->state.enabled || m->state.failed || m->emitted>=m->major) return 0;
        bool high[2]={false,false};
        /* Same integer DDA as ScbMotor, clocked by ONE major GPTimer alarm. */
        for(unsigned j=0;j<2;++j) {
            m->error[j]+=(uint32_t)abs(m->plan.steps[j]);
            high[j]=m->error[j]>=m->major;
            if(high[j]) {
                m->error[j]-=m->major;
                if(!m->write(m->ctx,m->step[j],true)) goto fail;
                ++m->state.issued[j];m->state.position[j]+=m->plan.steps[j]>0 ? 1 : -1;
            }
        }
        m->delay(2);
        for(unsigned j=0;j<2;++j) if(high[j] && !m->write(m->ctx,m->step[j],false)) goto fail;
        ++m->emitted;
        uint32_t remaining=m->major-m->emitted;
        uint32_t speed=remaining ? scb_test_speed(&m->plan,m->emitted,remaining) : 0;
        for(unsigned j=0;j<2;++j) {
            m->state.busy[j]=remaining && m->plan.steps[j];
            m->state.speed[j]=(uint32_t)((uint64_t)speed*(unsigned)abs(m->plan.steps[j])/m->major);
        }
        return speed ? 1000000U/speed : 0;
    }
    // 独立电机：STEP 拉高、保持 2 微秒、再拉低，产生一个步进脉冲。
    if (i>1 || !m->state.enabled || !m->state.busy[i] || m->state.failed) return 0;
    if (!m->write(m->ctx,m->step[i],true)) goto fail;
    /* Count a successful rising edge even if the subsequent falling edge fails. */
    ++m->state.issued[i]; m->state.position[i]+=m->state.requested[i]>0 ? 1 : -1;
    m->delay(2);
    if (!m->write(m->ctx,m->step[i],false)) goto fail;
    // 更新剩余步数；未完成时计算下一步速度和触发间隔。
    uint32_t remaining=(uint32_t)abs(m->state.requested[i])-m->state.issued[i];
    if (!remaining) { m->state.busy[i]=false; m->state.speed[i]=0; return 0; }
    m->state.speed[i]=scb_test_speed(&m->plan,m->state.issued[i],remaining);
    return 1000000U/m->state.speed[i];
fail:
    m->state.failed=true; (void)scb_test_stop(m); return 0;
}
