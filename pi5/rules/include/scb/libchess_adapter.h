// 给 Python 调用的 C 棋规接口。
#ifndef SCB_LIBCHESS_ADAPTER_H
#define SCB_LIBCHESS_ADAPTER_H

#include <stdbool.h>
#include <stddef.h>

#ifdef __cplusplus
// 让这些函数保持 C 的名字，这样 main.c 才能正常调用。
extern "C" {
#endif

// C 代码只拿着这个“棋局句柄”，不用管里面的 C++ 细节。
typedef struct ScbRulesGame ScbRulesGame;

// 创建新棋局，用完后记得销毁。
ScbRulesGame *scb_rules_create(void);
// Validated orthodox FEN; failure returns NULL and a readable error.
ScbRulesGame *scb_rules_create_fen(const char *fen, char *error, size_t capacity);
void scb_rules_destroy(ScbRulesGame *game);

// 检查走法是否合法，并在合法时更新棋局。
bool scb_rules_play_move(ScbRulesGame *game, const char *uci);

// 下面这些函数用来查看当前棋局状态。
bool scb_rules_is_in_check(const ScbRulesGame *game);
bool scb_rules_is_checkmate(const ScbRulesGame *game);
bool scb_rules_is_stalemate(const ScbRulesGame *game);
bool scb_rules_is_draw(const ScbRulesGame *game);

// 导出 FEN 局面和合法走法。
size_t scb_rules_fen(const ScbRulesGame *game, char *output, size_t capacity);
size_t scb_rules_legal_moves(const ScbRulesGame *game, char *output, size_t capacity);

#ifdef __cplusplus
}
#endif

#endif
