"""Authoritative physical-game state for the native UI, independent of widgets."""
# 一局棋的真实状态（GameSession），和界面控件无关；屏幕切页、重连都不会丢。
#
# ① 开局：prepare() 选模式、棋手和时间；check() / start() 先核对实际棋盘再开始。
# ② 走棋：on_board() 拿传感器读到的棋子占位图，和合法走法比对，判断走了哪一步；
#    commit() 记录这一步并写数据库；摆错了由 board_correction() 提示怎么改回来。
# ③ 时钟和流程：tick() / pause() / resume() / end()。
# ④ 电脑走棋：Stockfish 在 scb-engine 线程里算（maybe_search() 开始，poll_search() 取结果）；
#    提示和 AI 教练在 scb-ai-coach 线程里跑，都不卡住 ui_service 的主循环。
# ⑤ 机械自动走子：begin_motion() / finish_motion() / cancel_motion()。
# ⑥ state() 把以上内容整理成字典，由 ui_service 打包发给屏幕。
from concurrent.futures import ThreadPoolExecutor
import time

from game_leds import captured_square
from board_game import Game, expected_occupancy, occupancy, fen_board
from stockfish_engine import Stockfish
from ui_coach import request_ui_coaching
from position_presets import STANDARD_FEN

START_OCCUPANCY = 0xFFFF00000000FFFF


class GameSession:
    # 保存真实游戏状态；界面切页不会销毁这份状态。
    def __init__(self, store, *, now=time.monotonic, game_factory=Game, engine_factory=Stockfish,
                 coach_request=request_ui_coaching):
        self.store, self.now = store, now
        self.game_factory, self.engine_factory = game_factory, engine_factory
        self.initial_fen = STANDARD_FEN
        self.starting_position = "traditional"
        self.game = None
        self.engine = None
        self.worker = ThreadPoolExecutor(max_workers=1, thread_name_prefix="scb-engine")
        self.coach_worker = ThreadPoolExecutor(max_workers=1, thread_name_prefix="scb-ai-coach")
        self.coach_request = coach_request
        self.coaching = {"w": False, "b": False}
        self.search_started = None
        self.search = None
        self.search_key = None
        self.search_role = None
        self.generation = 0
        self.connected = False
        self.mask = None
        self.board_at = None
        self.board_generation = 0
        self.committed_generation = -1
        self.ready = False
        self.verified = False
        self.active = self.paused = False
        self.game_id = None
        self.mode = "pvp"
        self.human = "w"
        self.minutes = 10
        self.white = self.black = None
        self.clocks = [None, None]
        self.last_tick = now()
        self.pending = None
        self.promotions = []
        self.restore = False
        self.computer_move = ""
        self.last_move = ""
        self.hint = ""
        self.message = "Connect the board to begin."
        self.result = "*"
        self.reason = ""
        self.hint_error = ""
        self.guidance_sides = {"w": False, "b": False}
        self.legal_source = ""
        self.legal_destinations = []
        self.ambiguous = False
        self.automated_movement = False
        self.motion_active = False
        self.motion_move = ""
        self.feedback_command = "LED_CLEAR"
        # Track pending Stockfish guidance separately from accepted move feedback.
        self._computer_instruction = None
        self._computer_mark = None
        self._computer_feedback_allowed = True
        self._capture_flash = None
        # Private occupancy evidence; never used to accept a move or infer identity.
        self._guide_position = None
        self._guide_mask = self._guide_at = None
        self._guide_candidate = ""
        self._guide_uncertain = False

    # 看当前玩家是否开了提示。
    def guidance_enabled(self, *, preference=True):
        """Effective local guidance follows the authoritative side to move.

        preference=False permits tracking safe lift evidence while that player
        has guidance OFF; computer and coaching turns remain ineligible.
        """
        side = self.game.fen().split()[1] if self.game else "w"
        eligible = self.mode == "pvp" or (self.mode == "pvc" and side == self.human)
        return eligible and (self.guidance_sides[side] if preference else True)

    # 读取当前合法目的地提示。
    @property
    def guidance(self):
        # Compatibility state field: derived, never a second stored setting.
        return self.guidance_enabled()

    # 清掉抬子提示，不解除非法警告。
    def _clear_guidance(self):
        self.legal_source, self.legal_destinations = "", []
        if self.feedback_command.startswith("GUIDE "):
            self.feedback_command = "LED_CLEAR"

    # 清掉旧电脑走法的灯光缓存。
    def _clear_computer_feedback(self):
        if self._computer_mark and self.feedback_command == self._computer_mark:
            self.feedback_command = "LED_CLEAR"
        self._computer_mark = None

    # 按当前电脑走法更新灯光提示。
    def refresh_computer_feedback(self, *, allowed=None):
        """Publish verified execution instructions without accepting a move."""
        if allowed is not None:
            self._computer_feedback_allowed = allowed
        key = self._computer_instruction
        if key is None:
            return
        current = (self.generation, self.game.fen(), self.computer_move)
        if key != current or not self.active or self.mode != "pvc" or self.game.fen().split()[1] == self.human:
            self._clear_computer_feedback()
            self._computer_instruction = None
            return
        if (not self._computer_feedback_allowed or self.paused or not self.fresh()
                or self.restore or self.motion_active):
            self._clear_computer_feedback()
            return
        if self.feedback_command.endswith(" ILLEGAL"):
            self._clear_computer_feedback()
            return
        move = key[2]
        self._computer_mark = f"MARK {move[:2]} {move[2:4]} LEGAL"
        self.feedback_command = self._computer_mark

    # 重置这次抬子的提示状态。
    def _reset_guidance(self):
        self._guide_position = None
        self._guide_mask = self._guide_at = None
        self._guide_candidate = ""
        self._guide_uncertain = False
        self._clear_guidance()

    # 取消当前提示和待返回结果。
    def _cancel_guidance(self):
        # Multiple lifts may be a capture: cancel visuals without setting restore/ambiguity.
        self._guide_candidate = ""
        self._guide_uncertain = True
        self._clear_guidance()

    # 把合法目的地交给界面和灯光。
    def _publish_guidance(self):
        source = self._guide_candidate
        if not self.guidance or not source or self.legal_source == source:
            return
        self.legal_source = source
        self.legal_destinations = sorted({m[2:4] for m in self.game.legal_moves() if m[:2] == source})
        mask = sum(1 << ((int(sq[1])-1)*8 + ord(sq[0])-97) for sq in self.legal_destinations)
        self.feedback_command = f"GUIDE {mask:016X}"

    # 识别抬起的棋子，找出合法目的地。
    def _observe_guidance(self):
        # Keep evidence even with Guidance OFF so an explicit ON mid-lift can be safe.
        # These fields have no effect on validation, pending moves, records or clocks.
        if (not self.active or self.paused or self.motion_active or not self.guidance_enabled(preference=False) or
                not self.fresh() or self.restore or self.ambiguous or self.pending or self.promotions):
            self._reset_guidance()
            return
        fen = self.game.fen()
        position = (self.generation, fen)
        if position != self._guide_position:
            self._reset_guidance()
            self._guide_position = position
        board = fen_board(fen)
        expected = occupancy(board)
        continuous = self._guide_at is not None and self.now() - self._guide_at < 2.0
        if self.mask == expected:
            if self.guidance:
                self._clear_guidance()  # Never clears a MARK on a normal matching SCAN.
            self._guide_candidate = ""
            self._guide_uncertain = False
        else:
            missing = expected & ~self.mask
            single = missing and not (missing & (missing - 1)) and not (self.mask & ~expected)
            source = ""
            if single:
                index = missing.bit_length() - 1
                piece = board[index]
                if piece.isupper() == (fen.split()[1] == "w"):
                    source = chr(97 + index % 8) + str(index // 8 + 1)
            if (source and not self._guide_uncertain and continuous and
                    (self._guide_mask == expected or
                     (self._guide_mask == self.mask and self._guide_candidate == source))):
                self._guide_candidate = source
                self._publish_guidance()
            else:
                self._cancel_guidance()
        self._guide_mask, self._guide_at = self.mask, self.board_at

    def fresh(self):
        # 只有连接正常且两秒内收到棋盘数据，才把占用当作可用实况。
        return self.connected and self.board_at is not None and self.now() - self.board_at < 2.0

    def synchronized(self):
        # 比较传感器占用与逻辑局面；Hall 传感器不能区分棋子种类。
        return self.fresh() and self.game is not None and self.mask == occupancy(fen_board(self.game.fen()))

    def tick(self):
        # 按实际经过时间扣当前一方的时钟，并检查失联与搜索结果。
        now = self.now()
        elapsed = max(0.0, now - self.last_tick) * 1000
        self.last_tick = now
        if self.active and not self.paused and self.minutes:
            side = 0 if self.game.fen().split()[1] == "w" else 1
            self.clocks[side] = max(0.0, self.clocks[side] - elapsed)  # 按真实经过的时间扣当前一方的时间
            if not self.clocks[side]:
                # Clock expiry is measured; do not invent a FIDE result without material adjudication.
                self.pause("Time expired. End the game and record its result.")
        # 2 秒没收到棋盘数据：暂停，防止用旧数据下棋
        if self.active and not self.paused and not self.fresh():
            self.pause("Board data is stale. Reconnect and restore the current position.")
        self.poll_search()
        self.refresh_computer_feedback()

    # 读取双方剩余时间。
    def clock_values(self):
        return tuple(None if value is None else max(0, round(value)) for value in self.clocks)

    # 更新连接状态，断连就停止接招。
    def connection(self, connected):
        self.connected = connected
        if not connected:
            self._clear_computer_feedback()
            self._reset_guidance()
            self.ready = self.verified = False
            self.board_at = None
            if self.active and not self.paused:
                self.pause("Board disconnected. Reconnect and restore the current position.")

    def prepare(self, mode, white_id, black_id, human, minutes, guidance=None,
                coach_white=None, coach_black=None, *, starting_position="traditional", fen=None,
                guidance_white=None, guidance_black=None, guidance_human=None, automated_movement=False):
        # 检查设置和玩家，准备开局；这里只准备，不创建对局记录。
        if self.active or self.paused:
            raise ValueError("End the current game before preparing another")
        if mode not in {"pvp", "pvc", "coach"} or human not in {"w", "b"} or minutes not in {0, 5, 10}:
            raise ValueError("Invalid game settings")
        if any(value is not None and not isinstance(value, bool)
               for value in (guidance, guidance_white, guidance_black, guidance_human)):
            raise ValueError("Guidance must be on or off")
        if not isinstance(automated_movement, bool) or (automated_movement and mode != "pvc"):
            raise ValueError("Automated Movement is an ON/OFF preference for Vs computer only")
        if mode == "coach" and (not isinstance(coach_white, bool) or not isinstance(coach_black, bool)):
            raise ValueError("White and Black must each choose AI coaching ON or OFF")
        if mode == "pvc":
            player = self.store.player(white_id if human == "w" else black_id)
            computer = {"id": None, "name": "Stockfish"}
            white, black = (player, computer) if human == "w" else (computer, player)
        else:
            white, black = self.store.player(white_id), self.store.player(black_id)
            if white["id"] == black["id"]:
                raise ValueError("Choose two different saved players")
        if starting_position not in {"traditional", "custom"}:
            raise ValueError("Choose Traditional or Custom starting position")
        if starting_position == "custom" and not isinstance(fen, str):
            raise ValueError("Custom Mode requires a complete FEN")
        game = self.game_factory(fen=fen) if starting_position == "custom" else self.game_factory()
        if self.game:
            self.game.close()
        self.game = game
        self.initial_fen, self.starting_position = game.fen(), starting_position
        self.board_at = None  # A changed target requires a sensor report after preparation.
        if self.search:
            self.search.cancel()
            self.search = None
        self.generation += 1
        self.active = self.paused = False
        self.search_key = None
        self.mode, self.human, self.minutes = mode, human, minutes
        # Legacy prepare(guidance=...) still configures both PvP sides. New
        # callers send explicit per-player choices; only this dictionary stores them.
        self.guidance_sides = {"w": False, "b": False}
        if mode == "pvp":
            self.guidance_sides = {"w": bool(guidance) if guidance_white is None else guidance_white,
                                   "b": bool(guidance) if guidance_black is None else guidance_black}
        elif mode == "pvc":
            self.guidance_sides[human] = bool(guidance_human)
        self.automated_movement = automated_movement if mode == "pvc" else False
        self.motion_active, self.motion_move = False, ""
        self.feedback_command = "LED_CLEAR"
        self._computer_instruction = None
        self._computer_mark = None
        self._reset_guidance()
        self.coaching = {"w": coach_white is True, "b": coach_black is True} if mode == "coach" else {"w": False, "b": False}
        self.legal_source, self.legal_destinations, self.ambiguous = "", [], False
        self.white, self.black = white, black
        self.ready = self.verified = False
        self.game_id = None
        self.last_move = self.computer_move = self.hint = self.hint_error = ""
        self.pending = None
        self.promotions = []
        self.restore = False
        self.result, self.reason = "*", ""
        self.message = "Arrange the selected starting position, then check the board."

    def check(self):
        # 开局检查要求新鲜整盘数据与所选初始局面的占用一致。
        if self.game is None or self.active:
            raise ValueError("Prepare a new game first")
        self.verified = False
        self.ready = self.fresh() and self.mask == occupancy(fen_board(self.initial_fen))  # 实际棋盘必须和开局局面一致
        self.message = ("Occupancy matches. Confirm the piece types and colors before starting."
                        if self.ready else "Starting occupancy does not match, or board data is unavailable.")
        return self.ready

    def start(self, verified):
        # 后台重新核对条件，保存对局记录后才启动时钟。
        if self.game is None or self.game.move_history or self.game_id is not None or self.active or not self.ready or not self.fresh() or self.mask != occupancy(fen_board(self.initial_fen)):
            raise ValueError("Check a fresh, matching starting board first")
        if verified is not True:
            raise ValueError("Confirm the physical piece types and colors")
        self.clocks = [self.minutes * 60000 if self.minutes else None] * 2
        status = self.game.status()
        result = ("0-1" if self.game.fen().split()[1] == "w" else "1-0") if status.startswith("Checkmate") else "1/2-1/2" if status and status != "Check." else "*"
        terminal = {"result": result, "reason": status} if result != "*" else {}
        # 先建数据库记录，成功才开始计时
        self.game_id = self.store.start(self.white, self.black, self.mode, self.minutes, self.game.fen(), self.clock_values(), **terminal)
        self.result, self.reason = result, status
        self.verified = True
        self.active, self.paused = result == "*", False
        self.last_tick = self.now()
        self.message = status or ("White" if self.game.fen().split()[1] == "w" else "Black") + " to move. Play on the physical board."
        self.committed_generation = self.board_generation
        self._observe_guidance()
        self.maybe_search()

    def on_board(self, mask):
        # 收到整盘占用后更新时间，并尝试确认等待中的完整走法。
        if not isinstance(mask, int) or isinstance(mask, bool) or not 0 <= mask < (1 << 64):
            self.board_at = None
            self.ready = self.verified = False
            if self.active:
                self.pause("Invalid board data. Reconnect and check the current position.")
            raise ValueError("Invalid 64-square occupancy")
        self.mask = mask
        self.board_at = self.now()
        self.board_generation += 1  # 棋盘版本号 +1，用来判断搜索结果、提交是否过期
        if self.motion_active:
            self._reset_guidance()
            return  # 运动中的传感器变化只作实况，不作为玩家走法提交。
        if not self.active:
            if self.ready and mask != occupancy(fen_board(self.initial_fen)):
                self.ready = self.verified = False
            return
        # 整盘和当前局面一致：清掉“摆错了 / 不明确”等状态
        if self.synchronized():
            if self.restore or self.legal_source:
                self.feedback_command = "LED_CLEAR"
            self.restore = False
            self.ambiguous = False
            self.legal_source, self.legal_destinations = "", []
            self.pending = None
            self.promotions = []
            if not self.paused:
                self.message = "Board synchronized."
        elif self.pending and not self.paused:  # 有等待中的走法：棋盘可能刚好摆完，再试一次提交
            self.commit(self.pending)
        self._observe_guidance()
        self.refresh_computer_feedback()

    # 处理抬子、走法和歧义消息。
    def event(self, payload):
        if not self.active or self.paused or self.motion_active or self.committed_generation == self.board_generation:
            return
        if self.restore or self.ambiguous:
            return  # 阻止后续抬起事件覆盖尚未解决的错误提示。
        if payload.startswith("MOVE "):  # MCU 认出完整走法：尝试提交（仍要过三道门）
            self.commit(payload.split()[1])
        elif payload.startswith("AMBIGUOUS"):  # 看不懂的变化：要求人工确认
            self._cancel_guidance()
            self.ambiguous = True
            self.pending = None
            self.legal_source, self.legal_destinations = "", []
            self.message = "Ambiguous board change. Finish the move, or use Confirm move."
        elif payload.startswith("LIFT"):  # 拿起：只更新提示，不改变局面
            parts = payload.split()
            source = parts[1] if len(parts) == 2 else ""
            if self.guidance:
                if self.fresh() and source and source == self._guide_candidate:
                    self._publish_guidance()  # BOARD already handled the same debounced lift.
                elif self._guide_candidate or not self.synchronized():
                    self._cancel_guidance()
            self.message = "Piece lifted. Complete the move on the board."
        elif payload.startswith("WAIT PLACE"):
            self._cancel_guidance()

    # 修改提示开关，清掉旧提示。
    def set_guidance(self, enabled, side=None):
        # Legacy side-less PvP requests affect only the player currently to move.
        # PvC callers must explicitly address the human side, never the computer.
        if not isinstance(enabled, bool):
            raise ValueError("Guidance must be on or off")
        current = self.game.fen().split()[1] if self.game else "w"
        if side is None:
            if self.mode != "pvp":
                raise ValueError("Choose the human side explicitly for Vs computer guidance")
            side = current
        if not isinstance(side, str) or side not in {"w", "b"}:
            raise ValueError("Choose White or Black guidance")
        if self.mode != "pvp" and not (self.mode == "pvc" and side == self.human):
            raise ValueError("Local guidance is available only for human players outside AI Coaching")
        self.guidance_sides[side] = enabled
        if side != current:
            return  # Do not disturb the active guide, hint, or computer search.
        self.hint = self.hint_error = ""
        self.legal_source, self.legal_destinations = "", []
        if not enabled and self.search_role == "hint":
            self.search_key = None
        if not enabled:
            self._reset_guidance()
        else:
            self._observe_guidance()
        self.maybe_search()

    # 记录自动移动选择，执行前还要检查。
    def set_automated_movement(self, enabled):
        """Preference only: never schedules a motor operation or changes gameplay."""
        if self.mode != "pvc" or not isinstance(enabled, bool):
            raise ValueError("Automated Movement is an ON/OFF preference for Vs computer only")
        if enabled and self.motion_active:
            raise ValueError("Wait for the physical movement to finish before enabling automation")
        self.automated_movement = enabled

    def set_coaching(self, side, enabled):
        # 两个玩家独立决定；关闭一方不会改变另一方的选择。
        if self.mode != "coach" or side not in {"w", "b"} or not isinstance(enabled, bool):
            raise ValueError("Choose White or Black AI coaching ON or OFF")
        self.coaching[side] = enabled
        if self.game and self.game.fen().split()[1] == side:
            self.hint = self.hint_error = ""
            if self.search_role == "coach":
                self.search_key = None
            self.maybe_search()

    # 列出电脑走法需要的人工操作。
    def computer_action(self):
        """Describe manual steps and whether the optional motion interface may run."""
        if not self.computer_move or not self.game:
            return None
        move, board = self.computer_move, fen_board(self.game.fen())
        source = (int(move[1])-1)*8 + ord(move[0])-97
        target = (int(move[3])-1)*8 + ord(move[2])-97
        piece = board[source]
        steps, additional = [], []
        removal = target if target in board else None
        if piece.lower() == "p" and source % 8 != target % 8 and removal is None:
            removal = target-8 if piece == "P" else target+8
        # 把 0–63 编号转成格子名。
        def name(square):
            return f"{chr(97 + square % 8)}{square // 8 + 1}"
        if removal is not None:
            steps.append(f"Remove the opponent's piece from {name(removal)}.")
            additional.append(f"Remove the captured piece from {name(removal)} before completing the move.")
        steps.append(f"Move your piece from {move[:2]} to {move[2:4]}.")
        coordinated = piece.lower() == "k" and abs(source-target) == 2
        if coordinated:
            rook_source = source // 8 * 8 + (7 if target > source else 0)
            rook_target = source + (1 if target > source else -1)
            steps.append(f"Move the rook from {name(rook_source)} to {name(rook_target)}.")
            additional.append(f"Also move the rook from {name(rook_source)} to {name(rook_target)}.")
        replacement = {"q": "queen", "r": "rook", "b": "bishop", "n": "knight"}.get(move[4:])
        if replacement:
            steps.append(f"Replace the pawn on {move[2:4]} with a {replacement} of the same color.")
            steps.append("Confirm the replacement below after placing it.")
            additional.append(f"Replace the piece on {move[2:4]} with the indicated {replacement}, then confirm placement.")
        else:
            steps.append("The game continues only after the sensed board matches.")
        matches = self.fresh() and self.mask == expected_occupancy(self.game.fen(), move)
        # 占用只能提示操作进度；吃棋依据合法局面，不把意外多出的棋子当成可吃棋子。
        if not self.fresh():
            action_status = "Sensor data unavailable. Connect and scan the board before checking placement."
        elif matches:
            action_status = "Occupancy matches the requested move. Complete any required placement confirmation."
        elif removal is not None:
            occupied = bool(self.mask & (1 << removal))
            source_present = bool(self.mask & (1 << source))
            if occupied and (removal != target or source_present):
                action_status = f"Capture: {name(removal)} is occupied. Remove that piece, then move {move[:2]} to {move[2:4]}."
            elif not occupied:
                action_status = f"{name(removal)} is empty. Continue: move {move[:2]} to {move[2:4]}."
            else:
                action_status = "Finish the listed actions. The board must match before the next turn."
        elif target not in board and (self.mask & (1 << target)) and (self.mask & (1 << source)):
            action_status = f"Unexpected occupancy at {move[2:4]}. Restore the accepted board; this is not a capture."
        elif additional:
            action_status = " ".join(additional)
        else:
            action_status = "No additional piece actions. Follow the move below."
        return {"move": move, "source": move[:2], "destination": move[2:4], "steps": steps,
                "replacement": replacement, "execution": "manual",
                "placement_matches": matches, "capture_square": name(removal) if removal is not None else None,
                "additional_actions": additional, "additional_action_status": action_status,
                "automatic_eligible": removal is None and not coordinated and not replacement}

    def begin_motion(self, move):
        # 只有已经校验的电脑普通走法，才可进入运动等待状态。
        action = self.computer_action()
        if (not self.active or self.paused or self.motion_active or not self.synchronized() or
                self.mode != "pvc" or self.game.fen().split()[1] == self.human or
                not action or move != action["move"] or not action["automatic_eligible"] or
                move not in self.game.legal_moves()):
            raise ValueError("Automatic motion requires a validated simple computer move and a synchronized board")
        self._reset_guidance()
        self.motion_active, self.motion_move = True, move
        self._clear_computer_feedback()
        self.feedback_command = "LED_CLEAR"
        self.message = "Automatic motion in progress. Human moves are blocked."

    def finish_motion(self, move, mask):
        # 调用方必须先收到 DONE，再取得请求之后新扫描的 SNAPSHOT。
        if not self.motion_active or self.motion_move != move or self.paused or move != self.computer_move:
            raise ValueError("The motion result is no longer valid")
        self.on_board(mask)
        self.motion_active, self.motion_move = False, ""
        if self.mask != expected_occupancy(self.game.fen(), move):
            self.pause("Motion completed but occupancy does not match. Restore the accepted position before resuming.")
            raise ValueError("Post-motion board mismatch")
        return self.commit(move)

    # 取消运动，并要求重新检查棋盘。
    def cancel_motion(self):
        self.motion_active, self.motion_move = False, ""

    def commit(self, move, *, explicit=False):
        # 先查棋规与占用；数据库保存成功后才替换正式局面。
        self.tick_clock_only()
        accepted_at = self.last_tick
        if not self.active or self.paused or self.motion_active or not self.fresh() or self.restore:
            raise ValueError("Resume and synchronize the board before confirming a move")
        if self.ambiguous and not explicit:
            self.message = "Confirm the intended move before continuing."
            return False
        guided=bool(self._computer_instruction or self.legal_source)
        computer_guided=bool(self._computer_instruction)
        self._reset_guidance()
        # 第 1 道门：必须是 libchess 给出的合法走法
        legal = self.game.legal_moves()
        choices = [m for m in legal if m == move or (len(move) == 4 and m[:4] == move)]
        if not choices:  # 非法：要求恢复棋盘，并亮红灯
            self.pending = None
            self.restore = True
            self._clear_computer_feedback()
            if len(move) >= 4:
                self.feedback_command = f"MARK {move[:2]} {move[2:4]} ILLEGAL"
            self.message = "Illegal move. Restore the last accepted position; use View current position to check it."
            return False
        if len(choices) > 1:  # 升变：等用户选择变成哪种棋子
            self.pending = move
            self.promotions = choices
            self.message = "Place the promoted piece, then choose Queen, Rook, Bishop or Knight."
            return False
        move = choices[0]
        # 电脑回合：只接受屏幕上显示的那步电脑走法
        if self.mode == "pvc" and self.game.fen().split()[1] != self.human:
            if not self.computer_move or move != self.computer_move:
                self.restore = True
                self._clear_computer_feedback()
                self.message = "Restore the board, then execute the displayed computer move."
                return False
        if len(move) == 5 and not explicit:
            self.pending = None
            self.promotions = choices
            self.message = "Place the indicated replacement piece and confirm it on screen."
            return False
        # 第 2 道门：实际棋盘必须和“走完这步应有的样子”一致
        if expected_occupancy(self.game.fen(), move) != self.mask:
            # 模糊走法与替换棋子必须在摆好后重新人工确认，不能后台自动通过。
            self.pending = None if explicit or self.ambiguous else move
            self.message = "Waiting for the complete physical move."
            return False
        # Build a candidate first: a failed SQLite commit must not advance the live game.
        candidate = self.game_factory(fen=self.initial_fen) if self.starting_position == "custom" else self.game_factory()
        try:
            for prior in self.game.move_history:
                if not candidate.play(prior):
                    raise RuntimeError("Could not reconstruct the current position")
            if not candidate.play(move):
                raise ValueError("Rules rejected this move")
            status = candidate.status()
            result = "*"
            if status.startswith("Checkmate"):
                result = "0-1" if candidate.fen().split()[1] == "w" else "1-0"
            elif status and status != "Check.":
                result = "1/2-1/2"
            # 第 3 道门：先存进数据库（一个事务），成功才继续
            self.store.move(self.game_id, len(candidate.move_history), move, candidate.fen(), self.clock_values(), result, status)
        except BaseException:
            candidate.close()
            self.pause("Move was not saved. Restore the board before resuming.")
            self.restore = True
            raise
        capture=captured_square(self.game.fen(),move)
        self.game.close()
        self.game = candidate  # 三道门都通过：换上新局面
        self._capture_flash=(self.generation,candidate.fen(),capture,self.now()+.8) if capture is not None and not guided else None
        # Confirmed execution relinquishes the pending Stockfish LED guidance.
        self._computer_instruction = None
        self._computer_mark = None
        self.last_move, self.pending = move, None
        self.ambiguous = False
        self.legal_source, self.legal_destinations = "", []
        self.promotions = []
        self.computer_move = self.hint = self.hint_error = ""
        self.committed_generation = self.board_generation
        self.result, self.reason = result, status
        self.message = status or "Move accepted."
        self.feedback_command = "LED_CLEAR" if computer_guided else f"MARK {move[:2]} {move[2:4]} LEGAL"
        if result != "*":
            self.active = self.ready = self.verified = False
            self.feedback_command = "LED_CLEAR"
        self.last_tick = accepted_at
        self._observe_guidance()
        self.maybe_search()  # 轮到电脑或需要提示时，开始后台搜索
        return True

    # 只更新时钟，不重复处理其他任务。
    def tick_clock_only(self):
        # A command received between timer ticks must charge elapsed time to the old turn.
        now = self.now()
        if self.active and not self.paused and self.minutes:
            i = 0 if self.game.fen().split()[1] == "w" else 1
            self.clocks[i] = max(0.0, self.clocks[i] - max(0.0, now - self.last_tick) * 1000)
            if not self.clocks[i]:
                self.pause("Time expired. End the game and record its result.")
        self.last_tick = now

    def pause(self, reason="Game paused."):
        # 停止游戏计时并保存状态；传感器通信仍继续。
        if not self.active:
            raise ValueError("There is no active game")
        self._reset_guidance()
        self._clear_computer_feedback()
        if not self.paused:
            self.paused = True
            self.store.checkpoint(self.game_id, self.clock_values(), "paused", reason)
        if self.feedback_command.startswith("GUIDE "):
            self.feedback_command = "LED_CLEAR"
        self.message = reason

    def resume(self):
        # 实体棋盘恢复到当前逻辑局面后才能继续。
        if not self.active or not self.paused or self.motion_active or not self.synchronized():
            raise ValueError("Restore the current position and reconnect before resuming")
        if self.minutes and any(value <= 0 for value in self.clocks):
            raise ValueError("A clock has expired. End the game and record its result")
        self.store.checkpoint(self.game_id, self.clock_values(), "active")
        self.paused = False
        self.pending = None
        self.restore = self.ambiguous = False
        self.last_tick = self.now()
        self.message = "Game resumed."
        self.refresh_computer_feedback()
        self._observe_guidance()
        self.maybe_search()

    def end(self, result="*"):
        # 保存结束状态；* 表示未指定结果，不是和棋。
        if not self.active:
            raise ValueError("There is no active game")
        if result not in {"*", "1-0", "0-1", "1/2-1/2"}:
            raise ValueError("Invalid game result")
        self.tick_clock_only()
        reason = "Ended by players" if result == "*" else "Result confirmed by players"
        self.store.checkpoint(self.game_id, self.clock_values(), "completed", reason, result)
        self.active = self.paused = self.ready = self.verified = False
        self.result, self.reason, self.message = result, reason, reason
        self.generation += 1
        self.pending = None
        self.promotions = []
        self._computer_instruction = None
        self._computer_mark = None
        self.feedback_command = "LED_CLEAR"
        self._reset_guidance()

    # 在线程里用局面快照搜索。
    def _search_move(self, fen, legal, history, initial_fen=None):
        if self.engine is None:
            self.engine = self.engine_factory()
        if initial_fen is not None:
            return self.engine.best_move(fen, legal, 2000, history, initial_fen=initial_fen)
        return self.engine.best_move(fen, legal, 2000, history)

    def maybe_search(self, force_hint=False):
        # 将电脑走法或提示计算交给工作线程，避免阻塞通信。
        if not self.active or self.paused or self.motion_active or not self.synchronized() or self.search:
            return
        if self.hint_error and not force_hint:
            return
        computer = self.mode == "pvc" and self.game.fen().split()[1] != self.human
        coach = self.mode == "coach" and self.coaching[self.game.fen().split()[1]]
        if self.mode == "pvc" and not computer:
            return
        if not computer and not coach and not (self.mode == "pvp" and force_hint):
            return
        if computer and self.computer_move:
            return
        if not computer and self.hint and not force_hint:
            return
        fen = self.game.fen()
        self.search_key = (self.generation, fen)  # 给这次搜索贴标签：第几盘 + 什么局面
        self.search_role = "computer" if computer else "coach" if coach else "hint"
        self.search_started = self.now()
        if coach:
            self.search = self.coach_worker.submit(self.coach_request, fen, tuple(self.game.legal_moves()))
        else:
            self.search = self.worker.submit(self._search_move, fen, tuple(self.game.legal_moves()), tuple(self.game.move_history),
                                             self.initial_fen if self.starting_position == "custom" else None)
        self.hint_error = ""
        self.message = "AI coach is thinking. You can keep playing." if coach else "Stockfish is thinking. Board input remains active."

    def poll_search(self):
        # 只采用仍对应当前对局和局面的结果，丢弃过期搜索。
        if self.search and self.search_role == "coach" and not self.search.done() and self.now() - self.search_started >= 10:
            self.search.cancel()
            self.search = None
            if self.search_key == (self.generation, self.game.fen()) and self.coaching[self.game.fen().split()[1]]:
                self.hint_error = "AI coaching timed out. Check the connection and retry."
                self.message = "AI coaching unavailable. Both players can continue."
        if not self.search or not self.search.done() or self.paused:
            return
        future, key, role = self.search, self.search_key, self.search_role
        self.search = None
        try:
            answer = future.result()
            move = answer.move if role == "coach" else answer
        except Exception as exc:
            if role != "coach" and self.engine:
                self.engine.close()
                self.engine = None
            if self.active and key == (self.generation, self.game.fen()):
                self.hint_error = str(exc)
                self.message = "AI coaching unavailable. Both players can continue; open AI coaching to retry." if role == "coach" else "Stockfish unavailable. Check engine installation, then retry Hint."
            return
        if not self.active or key != (self.generation, self.game.fen()):  # 标签对不上：局面已经变了，结果作废
            return
        if role == "coach" and not self.coaching[self.game.fen().split()[1]]:
            return
        # 再查一次合法性，不合法的结果一律不用
        if move not in self.game.legal_moves():
            self.hint_error = "AI coach returned an invalid move" if role == "coach" else "Engine returned an invalid move"
            self.message = "Advice rejected. Open AI coaching or Hint to retry."
            return
        if role == "computer":
            self.computer_move = move
            self._computer_instruction = (*key, move)
            self.refresh_computer_feedback()
            self.message = f"Computer move: {move}. Execute it on the physical board."
        elif role == "coach":
            side = "White" if self.game.fen().split()[1] == "w" else "Black"
            self.hint = f"AI coaching [{side}] / {move[:2]} - {move[2:]}\n{answer.hint}"
            self.message = "AI coaching ready. The suggestion is optional; play your own move."
        else:
            if not self.guidance:
                return
            names = {"p": "pawn", "n": "knight", "b": "bishop", "r": "rook", "q": "queen", "k": "king"}
            board = fen_board(self.game.fen())
            source = (int(move[1]) - 1) * 8 + ord(move[0]) - 97
            piece = names[board[source].lower()]
            self.hint = f"Stockfish recommends {piece} {move[:2]} - {move[2:4]}" + (f", promote to {names[move[4]]}." if len(move) == 5 else ".")
            self.message = "Hint ready. Choose your own move on the board."

    def board_correction(self):
        # 根据最后接受的局面（或等待完成的合法走法）逐格说明占用差异。
        # 只报告缺少或多出棋子的坐标，不判断棋种或颜色。
        if not self.active or self.motion_active or not (self.restore or self.paused or self.pending or self.ambiguous):
            return None
        if not self.fresh() or self.game is None:
            return {"available": False, "missing": [], "unexpected": [],
                    "text": "Board data unavailable. Reconnect and scan before correcting the position."}
        target = fen_board(self.game.fen())
        expected = occupancy(target)
        completing = bool(self.pending and not self.restore and not self.paused)
        if completing:
            expected = expected_occupancy(self.game.fen(), self.pending)
        missing, unexpected, steps = [], [], []
        for q in range(64):
            name = chr(97+q%8)+str(q//8+1)
            if (expected >> q) & 1 and not (self.mask >> q) & 1:
                missing.append(name)
                # 只显示坐标，不推断或要求具体棋种。
                if completing:
                    steps.append(f"{name}: missing piece - complete the displayed move to this square.")
                else:
                    steps.append(f"{name}: missing piece - place a piece on {name}.")
            elif (self.mask >> q) & 1 and not (expected >> q) & 1:
                unexpected.append(name)
                steps.append(f"{name}: unexpected piece - remove the piece from {name}.")
        if not steps:
            return None
        ambiguous = self.ambiguous and not self.restore and not self.paused
        title = ("Finish the requested move:" if completing else
                 "Differences from the last accepted position:" if ambiguous else
                 "Restore the last accepted position:")
        text = title+"\n"+"\n".join(steps)+"\nSensors check occupancy only; confirm piece types and colors yourself."
        if ambiguous:
            text += "\nRestore these squares, or finish the move and use Confirm move for validation."
        elif not completing:
            text += "\nPlay remains blocked until the board matches. If paused, press Resume after correction."
        return {"available": True, "target": "pending_move" if completing else "accepted_position",
                "missing": missing, "unexpected": unexpected, "text": text}

    def state(self):
        # 整理 UI 需要的状态；这里返回数据，不直接修改界面控件。
        return {"active": self.active, "paused": self.paused, "ready": self.ready and self.fresh(),
                "verified": self.verified, "synced": self.synchronized(), "restore": self.restore,
                "board_correction": self.board_correction(),
                "game_id": self.game_id, "mode": self.mode, "minutes": self.minutes,
                "initial_fen": self.initial_fen, "starting_position": self.starting_position,
                "fen": self.game.fen() if self.game else "", "white": self.white["name"] if self.white else "",
                "black": self.black["name"] if self.black else "", "white_ms": self.clock_values()[0],
                "black_ms": self.clock_values()[1], "last_move": self.last_move, "computer_move": self.computer_move,
                "hint": self.hint, "thinking": bool(self.search and not self.search.done()), "message": self.message,
                "result": self.result, "reason": self.reason, "promotions": self.promotions,
                "guidance": self.guidance,
                "guidance_white": self.guidance_sides["w"], "guidance_black": self.guidance_sides["b"],
                "guidance_human": self.mode == "pvc" and self.guidance_sides[self.human], "human": self.human,
                "legal_source": self.legal_source,
                "automated_movement": self.automated_movement,
                "motion_active": self.motion_active, "motion_move": self.motion_move,
                "coach_white": self.coaching["w"], "coach_black": self.coaching["b"],
                "coaching_enabled": self.mode == "coach" and self.game is not None and self.coaching[self.game.fen().split()[1]],
                "legal_destinations": self.legal_destinations, "ambiguous": self.ambiguous,
                "computer_action": self.computer_action(), "game_status": self.game.status() if self.game else "",
                "moves": self.game.move_history[-8:] if self.game else []}

    # 停止任务，释放资源。
    def close(self):
        self._clear_computer_feedback()
        self._computer_instruction = None
        self._reset_guidance()
        if self.active:
            self.tick_clock_only()
            self.store.checkpoint(self.game_id, self.clock_values(), "interrupted", "UI service stopped")
            self.active = False
        self.worker.shutdown(wait=True, cancel_futures=True)
        self.coach_worker.shutdown(wait=True, cancel_futures=True)
        if self.engine:
            self.engine.close()
        if self.game:
            self.game.close()
