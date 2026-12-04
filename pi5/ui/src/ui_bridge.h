// 屏幕程序和后台之间的通信接口（实现在 ui_bridge.c）。
//
// UiBridge 保存：socket 连接状态、收发缓存，以及每种后台消息的最新一条
// （state / history / review / position / presets）。
// ui_bridge_poll() 返回下面的 SCB_BRIDGE_* 标志位组合，表示这一圈哪些消息更新了，
// 调用方（scb_ui.c）据此决定刷新哪部分屏幕。
#ifndef SCB_UI_BRIDGE_H
#define SCB_UI_BRIDGE_H
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
struct sqlite3;
struct sqlite3_stmt;
#define SCB_BRIDGE_STATE 1U
#define SCB_BRIDGE_HISTORY 2U
#define SCB_BRIDGE_REVIEW 4U
#define SCB_BRIDGE_CONNECTION 8U
#define SCB_BRIDGE_POSITION 16U
#define SCB_BRIDGE_PRESETS 32U

typedef struct {
    int fd;
    bool connecting, connected;
    uint32_t last_attempt, last_state;
    char path[104], error[192];
    char incoming[32768], outgoing[8192];
    size_t incoming_size, outgoing_size;
    char state[16384], history[8192], review[4096], position[2048], presets[8192];
    struct sqlite3 *json;
    struct sqlite3_stmt *extract;
} UiBridge;

bool ui_bridge_init(UiBridge *bridge);
void ui_bridge_close(UiBridge *bridge);
unsigned ui_bridge_poll(UiBridge *bridge, uint32_t now);
bool ui_bridge_send(UiBridge *bridge, const char *format, ...);
bool ui_json_text(UiBridge *bridge, const char *document, const char *path, char *out, size_t capacity);
int64_t ui_json_int(UiBridge *bridge, const char *document, const char *path, int64_t fallback);
bool ui_json_quote(UiBridge *bridge, const char *value, char *out, size_t capacity);
#endif
