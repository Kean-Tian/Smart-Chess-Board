// 屏幕程序这一头的 socket：和 Python 后台（ui_service.py）收发消息。
//
// 消息格式：每条是一行 JSON，以 '\n' 结尾。屏幕发 {"cmd":...}，后台回 {"type":...}。
//
// ① 连接：socket 路径先看环境变量 SCB_UI_SOCKET，没有就按用户目录推算。
//    没连上时每 1 秒重试一次，后台重启后会自己连回来。
// ② 发：ui_bridge_send() 只把命令放进 outgoing 排队，真正发送在 ui_bridge_poll() 里，
//    一次发不完下一圈接着发。消息太长或队列满了就直接拒绝，绝不发半条 JSON。
// ③ 收：ui_bridge_poll() 把能收的数据全收下来，按换行切成一条条消息，再按 "type"
//    分别存进 state / history / review / position / presets。每种只留最新一条，
//    返回 SCB_BRIDGE_* 标志位，告诉 scb_ui.c 这一圈哪些内容变了。
// ④ 读字：ui_json_text() / ui_json_int() 借用内存里的 SQLite 的 json_extract，
//    从消息里取出某个字段，省得自己写 JSON 解析器。
//
// 所有 socket 操作都不阻塞：没数据就立刻返回，触摸和绘图不会被卡住。
#include "ui_bridge.h"
#include <sqlite3.h>
#include <errno.h>
#include <fcntl.h>
#include <poll.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <sys/un.h>
#include <unistd.h>

// 断开 socket，清空收发缓存。
static void disconnect(UiBridge *b) {
    if(b->fd >= 0) close(b->fd);
    b->fd = -1;
    b->connected = b->connecting = false;
    b->incoming_size = b->outgoing_size = 0;
}
static bool extract(UiBridge *b, const char *document, const char *path) {
    // 借用 SQLite 的 JSON 函数取字段；这里不读写玩家数据表。
    if(!b->extract || !document || !*document) return false;
    sqlite3_reset(b->extract);
    sqlite3_clear_bindings(b->extract);
    sqlite3_bind_text(b->extract, 1, document, -1, SQLITE_TRANSIENT);
    sqlite3_bind_text(b->extract, 2, path, -1, SQLITE_TRANSIENT);  // 相当于执行 SELECT json_extract(文档, 路径)
    return sqlite3_step(b->extract) == SQLITE_ROW && sqlite3_column_type(b->extract, 0) != SQLITE_NULL;
}
// 读取文字字段，并检查空间。
bool ui_json_text(UiBridge *b, const char *document, const char *path, char *out, size_t capacity) {
    if(!capacity) return false;
    out[0] = '\0';
    if(!extract(b, document, path)) return false;
    const unsigned char *value = sqlite3_column_text(b->extract, 0);
    if(!value || strlen((const char *)value) >= capacity) return false;
    snprintf(out, capacity, "%s", (const char *)value);
    return true;
}
// 读取整数，缺少时用默认值。
int64_t ui_json_int(UiBridge *b, const char *document, const char *path, int64_t fallback) {
    if(!extract(b, document, path)) return fallback;
    return sqlite3_column_int64(b->extract, 0);
}
// 处理文字里的引号，生成合法 JSON。
bool ui_json_quote(UiBridge *b, const char *value, char *out, size_t capacity) {
    sqlite3_stmt *stmt = NULL;
    if(!b->json || sqlite3_prepare_v2(b->json, "SELECT json_quote(?)", -1, &stmt, NULL) != SQLITE_OK) return false;
    sqlite3_bind_text(stmt, 1, value, -1, SQLITE_TRANSIENT);
    bool ok = sqlite3_step(stmt) == SQLITE_ROW;
    if(ok) {
        const char *quoted = (const char *)sqlite3_column_text(stmt, 0);
        ok = quoted && strlen(quoted) < capacity;
        if(ok) snprintf(out, capacity, "%s", quoted);
    }
    sqlite3_finalize(stmt);
    return ok;
}
bool ui_bridge_init(UiBridge *b) {
    // 内存数据库只解析 JSON；socket 才是连接 Python 后台的通道。
    memset(b, 0, sizeof(*b));
    b->fd = -1;
    if(sqlite3_open(":memory:", &b->json) != SQLITE_OK ||
       sqlite3_prepare_v2(b->json, "SELECT json_extract(?1,?2)", -1, &b->extract, NULL) != SQLITE_OK) {
        snprintf(b->error, sizeof(b->error), "SQLite JSON support is required.");
        return false;
    }
    // socket 路径：优先用启动器传来的环境变量，没有就按用户目录推算
    const char *path = getenv("SCB_UI_SOCKET");
    char fallback[4096];
    if(!path || !*path) {
        const char *runtime = getenv("XDG_RUNTIME_DIR");
        const char *home = getenv("HOME");
        if(runtime && *runtime) snprintf(fallback, sizeof(fallback), "%s/scb-ui.sock", runtime);
        else if(home && *home) snprintf(fallback, sizeof(fallback), "%s/.local/share/scb/scb-ui.sock", home);
        else snprintf(fallback, sizeof(fallback), "/tmp/scb-no-service.sock");
        path = fallback;
    }
    if(strlen(path) >= sizeof(b->path)) {
        snprintf(b->error, sizeof(b->error), "Local service socket path is too long.");
        return false;
    }
    snprintf(b->path, sizeof(b->path), "%s", path);
    b->last_attempt = (uint32_t)-1000;  // 让第一次 poll 立刻尝试连接
    return true;
}
// 关闭 socket 和 JSON 解析资源。
void ui_bridge_close(UiBridge *b) {
    disconnect(b);
    if(b->extract) sqlite3_finalize(b->extract);
    if(b->json) sqlite3_close(b->json);
    b->extract = NULL;
    b->json = NULL;
}
bool ui_bridge_send(UiBridge *b, const char *format, ...) {
    // 每条 JSON 以换行结束，先排队，实际发送由 poll() 完成。
    if(!b->connected) {
        snprintf(b->error, sizeof(b->error), "Game service unavailable. Start the UI with pi5/start.sh ui.");
        return false;
    }
    char message[1024];
    va_list arguments;
    va_start(arguments, format);
    int n = vsnprintf(message, sizeof(message), format, arguments);
    va_end(arguments);
    // 消息太长或发送缓冲区已满：直接拒绝，不截成半条 JSON
    if(n < 0 || (size_t)n >= sizeof(message) || b->outgoing_size + (size_t)n + 1 > sizeof(b->outgoing)) {
        snprintf(b->error, sizeof(b->error), "UI command queue is full. Please try again.");
        return false;
    }
    memcpy(b->outgoing + b->outgoing_size, message, (size_t)n);
    b->outgoing_size += (size_t)n;
    b->outgoing[b->outgoing_size++] = '\n';  // 换行 = 一条消息结束（后台按行拆分）
    return true;
}
static unsigned accept_line(UiBridge *b, char *line, uint32_t now) {
    // 按消息类型分别缓存实时状态、历史列表和回放局面。
    char kind[32];
    if(!ui_json_text(b, line, "$.type", kind, sizeof(kind))) return 0;
    char *destination = NULL;
    size_t capacity = 0;
    unsigned change = 0;
    if(!strcmp(kind, "state")) {
        destination = b->state; capacity = sizeof(b->state); change = SCB_BRIDGE_STATE;
        b->last_state = now;
    } else if(!strcmp(kind, "history")) {
        destination = b->history; capacity = sizeof(b->history); change = SCB_BRIDGE_HISTORY;
    } else if(!strcmp(kind, "review")) {
        destination = b->review; capacity = sizeof(b->review); change = SCB_BRIDGE_REVIEW;
    }
    if(!strcmp(kind, "position")) {
        destination = b->position; capacity = sizeof(b->position); change = SCB_BRIDGE_POSITION;
    }
    if(!strcmp(kind, "presets")) {
        destination = b->presets; capacity = sizeof(b->presets); change = SCB_BRIDGE_PRESETS;
    }
    if(!destination || strlen(line) >= capacity) return 0;  // 未知类型或太长：丢弃这条
    snprintf(destination, capacity, "%s", line);  // 每种消息只保留最新一条，屏幕总是显示最新状态
    return change;
}
unsigned ui_bridge_poll(UiBridge *b, uint32_t now) {
    // 非阻塞收发：没数据就返回，让触摸和绘图继续运行。
    if(!b->extract) return 0;
    unsigned changes = 0;
    // ① 还没连上：每 1 秒重试一次（后台重启后会自动连回）
    if(b->fd < 0 && (uint32_t)(now - b->last_attempt) >= 1000) {
        b->last_attempt = now;
        b->fd = socket(AF_UNIX, SOCK_STREAM, 0);
        if(b->fd < 0) return 0;
        // 非阻塞模式：connect / send / recv 都不会卡住界面
        if(fcntl(b->fd, F_SETFL, O_NONBLOCK) < 0) { disconnect(b); return 0; }
#ifdef SO_NOSIGPIPE
        int yes = 1;
        setsockopt(b->fd, SOL_SOCKET, SO_NOSIGPIPE, &yes, sizeof(yes));
#endif
        struct sockaddr_un address;
        memset(&address, 0, sizeof(address));
        address.sun_family = AF_UNIX;
        snprintf(address.sun_path, sizeof(address.sun_path), "%s", b->path);
        if(connect(b->fd, (struct sockaddr *)&address, sizeof(address)) == 0) {
            b->connected = true;
            changes |= SCB_BRIDGE_CONNECTION;
            b->error[0] = '\0';
        } else if(errno == EINPROGRESS) b->connecting = true;
        else disconnect(b);
    }
    // ② 连接进行中：poll(…, 0) 看一眼是否完成，不等待
    if(b->connecting) {
        struct pollfd p = {b->fd, POLLOUT, 0};
        if(poll(&p, 1, 0) > 0) {
            int error = 0;
            socklen_t size = sizeof(error);
            if(getsockopt(b->fd, SOL_SOCKET, SO_ERROR, &error, &size) != 0 || error) disconnect(b);
            else { b->connected = true; b->connecting = false; changes |= SCB_BRIDGE_CONNECTION; }
        }
    }
    if(!b->connected) return changes;
    // ③ 有待发命令：能发多少发多少，剩下的下一轮再发
    if(b->outgoing_size) {
#ifdef MSG_NOSIGNAL
        ssize_t n = send(b->fd, b->outgoing, b->outgoing_size, MSG_NOSIGNAL);
#else
        ssize_t n = send(b->fd, b->outgoing, b->outgoing_size, 0);
#endif
        if(n > 0) {
            b->outgoing_size -= (size_t)n;
            memmove(b->outgoing, b->outgoing + n, b->outgoing_size);
        } else if(n < 0 && errno != EAGAIN && errno != EWOULDBLOCK && errno != EINTR) {
            disconnect(b); return changes | SCB_BRIDGE_CONNECTION;
        }
    }
    // ④ 把能收的都收下来，按换行切成一条条 JSON
    for(;;) {
        // 一直没有换行、缓冲区被塞满：数据异常，断开后重连
        if(b->incoming_size + 1 >= sizeof(b->incoming)) { disconnect(b); return changes | SCB_BRIDGE_CONNECTION; }
        ssize_t n = recv(b->fd, b->incoming + b->incoming_size, sizeof(b->incoming) - b->incoming_size - 1, 0);
        // 对方关闭了连接（后台退出）
        if(n == 0) { disconnect(b); return changes | SCB_BRIDGE_CONNECTION; }
        if(n < 0) {
            if(errno == EAGAIN || errno == EWOULDBLOCK || errno == EINTR) break;  // 暂时没有数据：结束本轮，回到主循环
            disconnect(b); return changes | SCB_BRIDGE_CONNECTION;
        }
        b->incoming_size += (size_t)n;
        b->incoming[b->incoming_size] = '\0';
        char *newline;
        while((newline = memchr(b->incoming, '\n', b->incoming_size)) != NULL) {
            size_t length = (size_t)(newline - b->incoming);
            *newline = '\0';
            changes |= accept_line(b, b->incoming, now);  // 处理一条完整的消息
            b->incoming_size -= length + 1;
            memmove(b->incoming, newline + 1, b->incoming_size);
            b->incoming[b->incoming_size] = '\0';
        }
    }
    return changes;
}
