#ifndef SCB_MOTION_POSITION_H
#define SCB_MOTION_POSITION_H
#include "motor_test.h"
/* 这里只换算坐标和检查行程，不产生脉冲。 */
#define SCB_POSITION_LIMIT INT64_C(1000000000)
typedef enum {
    SCB_MOTION_OK, SCB_MOTION_CONFIG, SCB_MOTION_BUSY, SCB_MOTION_DISABLED,
    SCB_MOTION_REFERENCE, SCB_MOTION_LIMIT, SCB_MOTION_GPIO, SCB_MOTION_TIME, SCB_MOTION_PULSE_LIMIT
} ScbMotionResult;
typedef struct {
    int map[2][2];
    double steps_per_mm[2], min_mm[2], max_mm[2];
    double speed_mm_s, acceleration_mm_s2;
} ScbMotionConfig;
typedef struct {
    bool initialized, enabled, referenced, moving;
    int64_t position[2], target[2];
    int sign[2];
    uint32_t total;
    double reference_mm[2], distance_mm;
} ScbMotionPosition;
bool scb_position_config_valid(const ScbMotionConfig *);
ScbMotionResult scb_position_reference(ScbMotionPosition *, const ScbMotionConfig *, double, double);
ScbMotionResult scb_position_get(const ScbMotionPosition *, const ScbMotionConfig *, double *, double *);
ScbMotionResult scb_position_target(ScbMotionPosition *, const ScbMotionConfig *, double, double);
ScbMotionResult scb_position_relative(ScbMotionPosition *, const ScbMotionConfig *, int32_t, int32_t);
ScbMotionResult scb_position_plan(const ScbMotionPosition *, const ScbMotionConfig *,
                                uint32_t start, uint32_t maximum, uint32_t acceleration,
                                bool magnet, ScbTestPlan *);
const char *scb_motion_result_name(ScbMotionResult);
#endif
