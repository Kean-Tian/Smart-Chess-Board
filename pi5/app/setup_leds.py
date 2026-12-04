"""Custom setup visuals only. State is serial-acknowledged, never optical proof.

At most one command is handed to the existing service LED worker at a time.
There is no command queue: the next delta always uses the latest target.
"""
# 摆棋时只更新需要变化的灯。
from board_game import fen_board
from led_diagnostics import CHANNEL_LIMIT, square_name

OFF = (0, 0, 0)
WHITE = (8, 8, 8)
PURPLE = (12, 0, 12)
RED = (20, 0, 0)
# Every possible setup pixel uses at most 24 PWM channel units. Even 64 such
# pixels is below the existing operator-approved 64 x RGB(32,32,32) load.
# This bound is not an ampere measurement or new electrical protection.
assert all(0 <= v <= CHANNEL_LIMIT for rgb in (OFF, WHITE, PURPLE, RED) for v in rgb)


# 比较目标和实际占用，算出提示色。
def placement_colors(fen, occupancy):
    """FEN has already passed production validation; occupancy is debounced."""
    board = fen_board(fen)
    return tuple((OFF if occupancy & (1 << i) else WHITE if board[i].isupper() else PURPLE)
                 if i in board else (RED if occupancy & (1 << i) else OFF)
                 for i in range(64))


class SetupLeds:
    # 准备初始状态。
    def __init__(self):
        self.link = None
        self.target = self.key = None
        self.known = [None] * 64
        self.owned = self.needs_clear = self.blocked = False

    # 收取任务结果，更新当前状态。
    def update(self, link, key=None, target=None):
        if link is not self.link:
            self.link = link
            self.known = [None] * 64
            self.needs_clear = self.owned
            self.blocked = False
        if target is not None:
            if self.target is None or key != self.key:
                self.owned = self.needs_clear = True
                self.blocked = False
            self.key, self.target = key, target
        elif self.target is not None:
            self.target = self.key = None
            self.needs_clear = self.owned

    # 把灯光控制交给诊断页面。
    def release_to_diagnostic(self):
        # Diagnostic entry drains normal_busy then performs its own clear.
        self.target = self.key = None
        self.known = [None] * 64
        self.owned = self.needs_clear = self.blocked = False

    # 每次只发送下一条必要的灯光变化。
    def next_command(self):
        if not self.owned or self.link is None or self.blocked:
            return None
        if self.needs_clear:
            return "LED_CLEAR"
        if self.target is not None:
            # Clear obsolete colors first, keeping intermediate load within the
            # same setup power envelope while placements change rapidly.
            changed = [i for i in range(64) if self.known[i] != self.target[i]]
            changed.sort(key=lambda i: self.target[i] != OFF)
            if changed:
                i = changed[0]
                r, g, b = self.target[i]
                return f"LED {square_name(i)} {r} {g} {b}"
        return None

    # 收到确认后，再更新已知灯光状态。
    def acknowledge(self, command):
        if command == "LED_CLEAR":
            self.known = [OFF] * 64
            self.needs_clear = False
            if self.target is None:
                self.owned = False
        else:
            _, square, r, g, b = command.split()
            i = (int(square[1]) - 1) * 8 + ord(square[0]) - 97
            self.known[i] = (int(r), int(g), int(b))

    # 发送失败后，先标记状态未知。
    def failed(self):
        self.known = [None] * 64
        self.needs_clear = self.blocked = True

    # 明确恢复后，才允许重试清灯。
    def retry_clear(self):
        # Only explicit fault reset/reconnection authorizes a failed clear retry.
        self.blocked = False

    # 游戏更新灯光后，丢掉旧摆棋缓存。
    def normal_feedback(self, command):
        # A later gameplay MARK/GUIDE makes our old per-pixel snapshot obsolete.
        if not self.owned:
            self.known = [OFF] * 64 if command == "LED_CLEAR" else [None] * 64

    # 把当前状态交给界面。
    def state(self):
        codes = {OFF: ".", WHITE: "W", PURPLE: "P", RED: "R", None: "?"}
        return {"active": self.target is not None, "owned": self.owned,
                "acknowledged_pixels": "".join(codes[rgb] for rgb in self.known),
                "clear_acknowledged": not self.needs_clear and all(rgb == OFF for rgb in self.known),
                "blocked": self.blocked, "optical_verified": False}
