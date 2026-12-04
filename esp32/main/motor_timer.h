#ifndef SCB_MOTOR_TIMER_H
#define SCB_MOTOR_TIMER_H
#include "motor_test.h"
bool scb_motor_timer_init(void);
bool scb_motor_timer_start(void *, const ScbTestPlan *);
bool scb_motor_timer_stop(void *);
bool scb_motor_timer_finish(void *);
bool scb_motor_timer_state(void *, ScbTestState *);
#endif
