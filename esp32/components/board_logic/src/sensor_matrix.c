#include "scb/sensor_matrix.h"

#include <errno.h>
#include <stdio.h>
#include <string.h>

// 参数错误时设置 errno。
static void set_invalid_argument(void) {
    errno = EINVAL;
}

// 初始化去抖器：设定需要连续几帧相同才算稳定。
int scb_debouncer_initialize(ScbDebouncer *debouncer,
                             unsigned int required_reads) {
    if (debouncer == NULL || required_reads == 0U) {
        set_invalid_argument();
        return -1;
    }
    memset(debouncer, 0, sizeof(*debouncer));
    debouncer->required_reads = required_reads;
    return 0;
}

//整盘连续 N 帧相同才更新稳定棋盘；有变化时返回 1。
int scb_debouncer_update(ScbDebouncer *debouncer,
                         const bool snapshot[SCB_BOARD_SQUARES],
                         bool stable_snapshot[SCB_BOARD_SQUARES]) {
    size_t bytes = sizeof(bool) * SCB_BOARD_SQUARES;
    if (debouncer == NULL || snapshot == NULL || stable_snapshot == NULL ||
        debouncer->required_reads == 0U) {
        set_invalid_argument();
        return -1;
    }
    // 新的一帧和候选帧完全一样：计数 +1（到上限为止）
    if (debouncer->has_candidate &&
        memcmp(snapshot, debouncer->candidate, bytes) == 0) {
        if (debouncer->candidate_count < debouncer->required_reads)
            ++debouncer->candidate_count;
    } else {
        //不一样：把这一帧当成新候选，从 1 重新数
        memcpy(debouncer->candidate, snapshot, bytes);
        debouncer->candidate_count = 1U;
        debouncer->has_candidate = true;
    }
    if (debouncer->candidate_count < debouncer->required_reads) return 0;  // ③ 还没数够：先不接受
    //数够了，但和当前稳定棋盘一样：没有变化，不用上报
    if (debouncer->has_stable &&
        memcmp(snapshot, debouncer->stable, bytes) == 0) {
        return 0;
    }
    // 数够了而且确实变了：更新稳定棋盘，返回 1 通知调用方上报
    memcpy(debouncer->stable, snapshot, bytes);
    memcpy(stable_snapshot, snapshot, bytes);
    debouncer->has_stable = true;
    return 1;
}

// 把格子名转成 0–63 编号。
int scb_square_index(const char *name) {
    if (name == NULL || name[0] < 'a' || name[0] > 'h' ||
        name[1] < '1' || name[1] > '8' || name[2] != '\0') {
        set_invalid_argument();
        return -1;
    }
    return (name[1] - '1') * 8 + (name[0] - 'a');  // 编号 = (行-1)*8 + 列，a1=0，h8=63
}

// 把 0–63 编号转回格子名。
void scb_square_name(unsigned int index, char name[3]) {
    if (name == NULL) return;
    if (index >= SCB_BOARD_SQUARES) {
        name[0] = '?';
        name[1] = '?';
    } else {
        name[0] = (char)('a' + index % 8U);
        name[1] = (char)('1' + index / 8U);
    }
    name[2] = '\0';
}

// 重置动作识别：清空上一盘记录和“已拿起”清单。
void scb_move_tracker_initialize(ScbMoveTracker *tracker) {
    if (tracker != NULL) memset(tracker, 0, sizeof(*tracker));
}

// 清空一个事件并设置它的类型。
static void event_initialize(ScbBoardEvent *event, ScbEventKind kind) {
    memset(event, 0, sizeof(*event));
    event->kind = kind;
    event->source = SCB_NO_SQUARE;
    event->destination = SCB_NO_SQUARE;
}

// 检查某格是否在“已拿起”清单里。
static bool pending_contains(const ScbMoveTracker *tracker,
                             unsigned int square) {
    for (size_t index = 0U; index < tracker->pending_count; ++index) {
        if (tracker->pending_lifts[index] == square) return true;
    }
    return false;
}

// 从“已拿起”清单里删掉某格。
static void pending_remove(ScbMoveTracker *tracker, unsigned int square) {
    for (size_t index = 0U; index < tracker->pending_count; ++index) {
        if (tracker->pending_lifts[index] == square) {
            memmove(&tracker->pending_lifts[index],
                    &tracker->pending_lifts[index + 1U],
                    (tracker->pending_count - index - 1U) * sizeof(unsigned int));
            --tracker->pending_count;
            return;
        }
    }
}

// 把多个格子名拼成一条事件文字。
static void format_square_list(char *output, size_t capacity, const char *prefix,
                               const unsigned int *squares, size_t count) {
    size_t used = (size_t)snprintf(output, capacity, "%s", prefix);
    for (size_t index = 0U; index < count && used < capacity; ++index) {
        char name[3];
        scb_square_name(squares[index], name);
        int written = snprintf(output + used, capacity - used, "%s%s",
                               index == 0U ? " " : ",", name);
        if (written < 0) break;
        used += (size_t)written;
    }
}

// 生成 MOVE 事件（起点 + 终点），并清空“已拿起”清单。
static int complete_move(ScbMoveTracker *tracker, unsigned int source,
                         unsigned int destination, ScbBoardEvent *event) {
    char source_name[3];
    char destination_name[3];
    scb_square_name(source, source_name);
    scb_square_name(destination, destination_name);
    tracker->pending_count = 0U;
    event_initialize(event, SCB_EVENT_MOVE);
    event->source = (int)source;
    event->destination = (int)destination;
    (void)snprintf(event->message, sizeof(event->message), "MOVE %s%s",
                   source_name, destination_name);
    return 0;
}

// 比较前后两盘的变化，判断 LIFT / RETURN / MOVE / PLACE / AMBIGUOUS。
int scb_move_tracker_process(ScbMoveTracker *tracker,
                             const bool snapshot[SCB_BOARD_SQUARES],
                             ScbBoardEvent *event) {
    unsigned int removed[SCB_BOARD_SQUARES];
    unsigned int added[SCB_BOARD_SQUARES];
    size_t removed_count = 0U;
    size_t added_count = 0U;
    if (tracker == NULL || snapshot == NULL || event == NULL) {
        set_invalid_argument();
        return -1;
    }
    // 第一次收到稳定棋盘：只记作基准，报告 READY 和棋子数，不判断动作
    if (!tracker->initialized) {
        memcpy(tracker->previous, snapshot, sizeof(tracker->previous));
        tracker->initialized = true;
        event_initialize(event, SCB_EVENT_READY);
        unsigned int pieces = 0U;
        for (size_t index = 0U; index < SCB_BOARD_SQUARES; ++index) {
            if (snapshot[index]) ++pieces;
        }
        (void)snprintf(event->message, sizeof(event->message),
                       "READY %u PIECES", pieces);
        return 0;
    }

    // 和上一盘逐格比较：原来有、现在没有 = removed；原来没有、现在有 = added
    for (unsigned int index = 0U; index < SCB_BOARD_SQUARES; ++index) {
        if (tracker->previous[index] && !snapshot[index]) {
            removed[removed_count++] = index;
        } else if (!tracker->previous[index] && snapshot[index]) {
            added[added_count++] = index;
        }
    }
    memcpy(tracker->previous, snapshot, sizeof(tracker->previous));  // 这一盘成为下次比较的基准

    // 同一时刻有 2 格以上一起变化：无法确定是哪一步，报 AMBIGUOUS 交给 Pi 处理
    if (removed_count > 1U || added_count > 1U) {
        tracker->pending_count = 0U;
        event_initialize(event, SCB_EVENT_AMBIGUOUS);
        (void)snprintf(event->message, sizeof(event->message), "AMBIGUOUS MULTI_SQUARE");
        return 0;
    }

    // 被拿起的格子加入“已拿起”清单（吃子时会先后拿起 2 颗）
    for (size_t index = 0U; index < removed_count; ++index) {
        if (!pending_contains(tracker, removed[index])) {
            tracker->pending_lifts[tracker->pending_count++] = removed[index];
        }
    }

    // 同时拿起超过 2 颗：不可能是一步正常走法，报 AMBIGUOUS
    if (tracker->pending_count > 2U) {
        tracker->pending_count = 0U;
        event_initialize(event, SCB_EVENT_AMBIGUOUS);
        (void)snprintf(event->message, sizeof(event->message), "AMBIGUOUS MULTI_LIFT");
        return 0;
    }

    // 有格子放上了棋子：结合“已拿起”清单判断是哪种动作
    for (size_t index = 0U; index < added_count; ++index) {
        unsigned int destination = added[index];
        if (pending_contains(tracker, destination)) {
            // 吃子：拿起过 2 格，放到其中一格上 → 另一格是起点。例：先拿走 d5 的对方棋子，再把 e4 放到 d5 = MOVE e4d5
            if (tracker->pending_count == 2U) {
                unsigned int source = tracker->pending_lifts[0] == destination
                                          ? tracker->pending_lifts[1]
                                          : tracker->pending_lifts[0];
                return complete_move(tracker, source, destination, event);
            }
            // 拿起 1 格又放回原处 → RETURN（不算走棋）
            if (tracker->pending_count == 1U) {
                char name[3];
                pending_remove(tracker, destination);
                scb_square_name(destination, name);
                event_initialize(event, SCB_EVENT_PLACE);
                (void)snprintf(event->message, sizeof(event->message),
                               "RETURN %s", name);
                return 0;
            }
        } else if (tracker->pending_count == 1U) {
            // 普通走棋：拿起 1 格，放到另一个空格 → MOVE 起点终点
            return complete_move(tracker, tracker->pending_lifts[0],
                                 destination, event);
        }
    }

    // 其余情况：凭空放子 PLACE、刚拿起 LIFT、拿起 2 颗还没放 WAIT PLACE、没有变化 READY
    if (added_count > 0U && tracker->pending_count == 0U) {
        event_initialize(event, SCB_EVENT_PLACE);
        format_square_list(event->message, sizeof(event->message),
                           "PLACE", added, added_count);
    } else if (removed_count > 0U) {
        event_initialize(event, SCB_EVENT_LIFT);
        if (removed_count == 1U) event->source = (int)removed[0];
        format_square_list(event->message, sizeof(event->message),
                           "LIFT", removed, removed_count);
    } else if (tracker->pending_count > 1U) {
        event_initialize(event, SCB_EVENT_AMBIGUOUS);
        format_square_list(event->message, sizeof(event->message),
                           "WAIT PLACE", tracker->pending_lifts,
                           tracker->pending_count);
    } else if (tracker->pending_count == 1U) {
        event_initialize(event, SCB_EVENT_LIFT);
        format_square_list(event->message, sizeof(event->message),
                           "LIFT", tracker->pending_lifts, 1U);
    } else {
        unsigned int pieces = 0U;
        event_initialize(event, SCB_EVENT_READY);
        for (size_t index = 0U; index < SCB_BOARD_SQUARES; ++index) {
            if (snapshot[index]) ++pieces;
        }
        (void)snprintf(event->message, sizeof(event->message),
                       "READY %u PIECES", pieces);
    }
    return 0;
}
