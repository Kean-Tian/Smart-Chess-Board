#ifndef SCB_MOTOR_TEST_H
#define SCB_MOTOR_TEST_H
#include <stdbool.h>
#include <stdint.h>
#define SCB_TEST_MAX_SPS 65535U /* maximum squared speed fits uint32_t */
#define SCB_TEST_MAX_STEPS 32768
#define SCB_TEST_WAKE_US 100000U
typedef struct { int32_t steps[2]; uint32_t start, maximum, acceleration;
    bool coordinated,magnet_hold,reference_profile; } ScbTestPlan;
typedef struct {
    int32_t requested[2]; uint32_t issued[2], speed[2];
    int64_t position[2]; bool busy[2], enabled, failed;
} ScbTestState;
typedef struct {
    ScbTestPlan plan; ScbTestState state;
    uint32_t major,emitted,error[2];
    void *ctx; bool (*write)(void *, unsigned, bool); void (*delay)(unsigned);
    unsigned step[2], dir[2], enable, magnet;
} ScbTestMotor;
bool scb_test_valid(const ScbTestPlan *);
uint32_t scb_test_speed(const ScbTestPlan *, uint32_t done, uint32_t remaining);
bool scb_test_stop(ScbTestMotor *);
bool scb_test_finish(ScbTestMotor *);
bool scb_test_start(ScbTestMotor *, const ScbTestPlan *);
/* Caller serializes task/ISR access. One alarm emits one 2 us pulse. */
uint32_t scb_test_alarm(ScbTestMotor *, unsigned axis);
#endif
