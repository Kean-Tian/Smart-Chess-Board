// 先检查 FEN，再交给棋规库。
/* Guard libchess's permissive/asserting FEN loader before it sees user input.
 * Chess attacks use the bundled libchess move-generation primitives. */
#pragma once
#include <libchess/movegen.hpp>
#include <array>
#include <sstream>
#include <stdexcept>
#include <algorithm>

// 检查 FEN 格式和局面字段。
inline std::string checked_fen(const char *input) {
    auto fail = [](const char *why) { throw std::invalid_argument(why); };
    if (!input) fail("FEN syntax: expected six fields");
    std::string fen;
    for (size_t i=0; input[i]; ++i) {
        if (i >= 200 || input[i] < 32 || input[i] > 126) fail("FEN syntax: use one ASCII line, at most 200 characters");
        fen += input[i];
    }
    std::istringstream stream(fen);
    std::array<std::string,6> f;
    std::string extra;
    for(auto &field:f) if(!(stream >> field)) fail("FEN syntax: expected six fields");
    if(stream >> extra) fail("FEN syntax: expected exactly six fields");
    std::array<char,64> board{};
    libchess::Bitboard pieces[2][6], occupied;
    int kings[2]={-1,-1}, counts[2][6]={};
    const std::string symbols="pnbrqk";
    int rank=7, file=0;
    bool digit=false;
    for(char c:f[0]) {
        if(c=='/') {
            if(file!=8 || rank==0) fail("FEN syntax: each of eight ranks must contain eight squares");
            --rank; file=0; digit=false;
        } else if(c>='1' && c<='8') {
            if(digit) fail("FEN syntax: combine adjacent empty-square digits");
            file+=c-'0'; digit=true;
            if(file>8) fail("FEN syntax: rank exceeds eight squares");
        } else {
            auto p=symbols.find(static_cast<char>(std::tolower(static_cast<unsigned char>(c))));
            if(p==std::string::npos || file>=8) fail("FEN syntax: invalid piece or rank width");
            int side=std::isupper(static_cast<unsigned char>(c)) ? 0:1, square=rank*8+file++;
            board[square]=c;
            pieces[side][p] |= libchess::Square(square);
            occupied |= libchess::Square(square);
            ++counts[side][p];
            if(p==5) kings[side]=square;
            if(p==0 && (rank==0 || rank==7)) fail("Position: pawns cannot occupy rank 1 or 8");
            digit=false;
        }
    }
    if(rank!=0 || file!=8) fail("FEN syntax: expected eight complete ranks");
    if(f[1]!="w" && f[1]!="b") fail("FEN syntax: active color must be w or b");
    for(int side=0;side<2;++side) {
        if(counts[side][5]!=1) fail("Position: exactly one king of each color is required");
        int total=0, promotions=0;
        for(int p=0;p<6;++p) total+=counts[side][p];
        for(int p=1;p<5;++p) promotions+=std::max(0, counts[side][p]-(p==4 ? 1:2));
        if(counts[side][0]>8 || total>16 || promotions>8-counts[side][0]) fail("Position: impossible piece/promotion counts");
    }
    // Reuse libchess attack primitives to reject illegal king configurations
    // BEFORE Position::set_fen can hit its assertion (also in debug builds).
    int mover=f[1]=="w" ? 0:1, king=kings[1-mover];
    auto sq=libchess::Square(king);
    auto bb=libchess::Bitboard(sq);
    auto pawn_attacks=mover==0 ? (bb.south().east() | bb.south().west()) : (bb.north().east() | bb.north().west());
    auto attackers=(pawn_attacks & pieces[mover][0]) |
        (libchess::movegen::knight_moves(sq) & pieces[mover][1]) |
        (libchess::movegen::bishop_moves(sq,occupied) & (pieces[mover][2]|pieces[mover][4])) |
        (libchess::movegen::rook_moves(sq,occupied) & (pieces[mover][3]|pieces[mover][4])) |
        (libchess::movegen::king_moves(sq) & pieces[mover][5]);
    if(!attackers.empty()) fail("Position: kings are adjacent or the player who just moved is in check");
    if(f[2]!="-") {
        std::string seen;
        for(char c:f[2]) {
            auto n=std::string("KQkq").find(c);
            if(n==std::string::npos || seen.find(c)!=std::string::npos) fail("FEN syntax: castling rights must be unique KQkq or -");
            seen+=c;
            int k=n<2 ? 4:60, r=n==0 ? 7:n==1 ? 0:n==2 ? 63:56;
            if(board[k]!=(n<2 ? 'K':'k') || board[r]!=(n<2 ? 'R':'r')) fail("Position: castling rights require the king and rook on their original squares");
        }
    }
    auto number=[&](const std::string &s, bool positive) {
        if(s.empty() || s.size()>7 || s.find_first_not_of("0123456789")!=std::string::npos) fail("FEN syntax: move counters must be decimal integers");
        auto value=std::stoul(s);
        if(value>1000000 || (positive && value==0)) fail("Position: counters must be 0..1000000 (fullmove >=1)");
        return value;
    };
    auto half=number(f[4],false), full=number(f[5],true);
    if(f[3]!="-") {
        if(f[3].size()!=2 || f[3][0]<'a' || f[3][0]>'h' || f[3][1]!=(mover==0 ? '6':'3')) fail("Position: en passant target must be on rank 6 for White or rank 3 for Black");
        int ep=(f[3][1]-'1')*8+f[3][0]-'a';
        int pawn=ep+(mover==0 ? -8:8), origin=ep+(mover==0 ? 8:-8);
        if(board[ep] || board[origin] || board[pawn]!=(mover==0 ? 'p':'P') || half!=0 || (mover==0 && full<2)) fail("Position: en passant requires a just-double-moved pawn, empty target/origin and halfmove 0");
    }
    std::string canonical=f[0]+" "+f[1]+" ";
    if(f[2]=="-") canonical+="-";
    else for(char c:std::string("KQkq")) if(f[2].find(c)!=std::string::npos) canonical+=c;
    return canonical+" "+f[3]+" "+std::to_string(half)+" "+std::to_string(full);
}
