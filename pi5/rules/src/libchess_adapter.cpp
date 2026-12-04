// 把 libchess 接成 Python 可调用的接口。
#include "scb/libchess_adapter.h"

#include <libchess/position.hpp>

#include <cstring>
#include <new>
#include <string>
#include "fen_validation.h"

// 真正的 libchess 棋盘藏在这里，C 文件只会看到一个指针。
struct ScbRulesGame {
    libchess::Position position{"startpos"};
};

namespace {

// 把 C++ 字符串交给 C 使用，空间不够时就直接返回失败。
// 检查空间后复制文本。
size_t copy_text(const std::string &text, char *output, size_t capacity) {
    if (output == nullptr || capacity == 0 || text.size() + 1 > capacity) {
        if (output != nullptr && capacity > 0) output[0] = '\0';
        return 0;
    }
    std::memcpy(output, text.c_str(), text.size() + 1);
    return text.size();
}

}  

// 从这里开始都是给 C 文件调用的接口。
extern "C" {

// 创建标准开局。
ScbRulesGame *scb_rules_create(void) {
    try {
        return new ScbRulesGame;
    } catch (...) {
        // 创建失败时不让异常跑进 C 代码，用空指针表示失败。
        return nullptr;
    }
}

// 检查 FEN，再创建棋局。
ScbRulesGame *scb_rules_create_fen(const char *fen, char *error, size_t capacity) {
    if(error && capacity) error[0]='\0';
    try {
        auto normalized=checked_fen(fen);
        ScbRulesGame *game=new ScbRulesGame;
        game->position.set_fen(normalized);
        return game;
    } catch(const std::exception &exc) {
        copy_text(exc.what(), error, capacity);
    } catch(...) {
        copy_text("Could not initialize custom position", error, capacity);
    }
    return nullptr;
}

// 释放原生棋局。
void scb_rules_destroy(ScbRulesGame *game) {
    delete game;
}

/* Parse a legal UCI move and apply it to the native logical position. */
// 合法才走，非法就返回失败。
bool scb_rules_play_move(ScbRulesGame *game, const char *uci) {
    if (game == nullptr || uci == nullptr) return false;
    try {
        // 先让 libchess 检查，确认没问题后再更新棋盘。
        const libchess::Move move = game->position.parse_move(uci);  // 不合法的走法在这里就会抛异常
        game->position.makemove(move);
        return true;
    } catch (...) {  // 任何异常都当成“不合法”，不让异常穿过 C 接口
        return false;
    }
}

// 检查当前一方是否被将军。
bool scb_rules_is_in_check(const ScbRulesGame *game) {
    return game != nullptr && game->position.in_check();
}

// 检查是否已经被将死。
bool scb_rules_is_checkmate(const ScbRulesGame *game) {
    return game != nullptr && game->position.is_checkmate();
}

// 检查是否无棋可走但没被将军。
bool scb_rules_is_stalemate(const ScbRulesGame *game) {
    return game != nullptr && game->position.is_stalemate();
}

// 读取和棋判定。
bool scb_rules_is_draw(const ScbRulesGame *game) {
    return game != nullptr && game->position.is_draw();
}

// 导出当前 FEN。
size_t scb_rules_fen(const ScbRulesGame *game, char *output, size_t capacity) {
    if (game == nullptr) return 0;
    return copy_text(game->position.get_fen(), output, capacity);
}

/* Export libchess legal moves as UCI text, normalizing castling notation. */
// 导出合法 UCI 走法。
size_t scb_rules_legal_moves(const ScbRulesGame *game, char *output, size_t capacity) {
    if (game == nullptr) return 0;

    std::string text;
    for (const libchess::Move &move : game->position.legal_moves()) {
        if (!text.empty()) text += ' ';
        if (move.type() == libchess::MoveType::ksc) {
            text += game->position.turn() == libchess::Side::White ? "e1g1" : "e8g8";
        } else if (move.type() == libchess::MoveType::qsc) {
            text += game->position.turn() == libchess::Side::White ? "e1c1" : "e8c8";
        } else {
            text += static_cast<std::string>(move);
        }
    }
    return copy_text(text, output, capacity);
}

}  // extern "C"
