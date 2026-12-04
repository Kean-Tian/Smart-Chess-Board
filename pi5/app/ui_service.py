"""Local Unix-socket service connecting native UI, SQLite, chess rules and MCU.

Manual execution is the default. Automatic execution requires explicit runtime
opt-in and a user request. All rules/database mutations stay on the state loop.
"""
# 后台程序：socket 的另一头，也是总调度。
#
# 消息格式：每条是一行 JSON，以换行结尾。屏幕发 {"cmd":...}，这里回 {"type":...}。
#
# Server：
#   建 socket，加文件锁（同一时间只能跑一个后台），只接受一个屏幕连接，多余的直接关掉。
#   主循环 run() 每一圈：
#     ① 最多等 5 ms，看有没有新连接或新数据；
#     ② 按换行切出命令交给 UiCore.handle() 分派；出错就把原因写进 notice，不让程序崩掉；
#     ③ UiCore.update() 推进后台：收工作线程结果、读 MCU 事件、走时钟；
#     ④ 棋盘一变就立刻推 state，否则每 50 ms（20 Hz）推一次。
#
# UiCore：
#   把命令分给棋盘连接（scb_link）、棋局（ui_game.GameSession）、LED / 电机诊断等模块。
#   管工作线程：USB、运动、LED、急停各有一个单线程小帮手（ThreadPoolExecutor），
#   会等待的慢操作交给它们做，主循环只用 done() 查结果，不会被卡住。
#   管故障：latch_fault() 锁住故障，stop_motion() 停止运动，
#   屏幕断开时 controller_lost() 收尾。
#   规则和数据库的修改都只在主循环里做，工作线程不直接改。
from __future__ import annotations
from game_leds import frame as game_led_frame, send_frame as send_game_led_frame
import argparse
from concurrent.futures import ThreadPoolExecutor
import fcntl
import json
import os
from pathlib import Path
import queue
import re
import selectors
import signal
import socket
import time
import threading

from game_store import GameStore
from scb_link import ScbLink, DeviceError
from board_coordinates import BoardCoordinateLink
from ui_game import GameSession
# MCU 状态解析共用一份代码。
from ui_hardware import execute_motion, reset_fault, stopped_status, fresh_snapshot, values as fields
from led_diagnostics import LedDiagnostics
from motor_diagnostics import MotorDiagnostics
from motor_calibration import MotorCalibration
from calibrated_motion import CalibratedMotion, execute_transfer, square_xy, transfer_plan, apply_profile, reference
from setup_leds import SetupLeds, placement_colors
from position_presets import PRESETS, validate_position
from user_position_presets import UserPositionPresets


def socket_path():
    # 本机进程间通道的文件路径，不是网络地址或 USB 设备路径。
    if os.environ.get("SCB_UI_SOCKET"):
        return Path(os.environ["SCB_UI_SOCKET"])
    base = Path(os.environ.get("XDG_RUNTIME_DIR") or Path.home() / ".local" / "share" / "scb")
    return base / "scb-ui.sock"


# 列出串口，不自动连接。
def ports():
    try:
        from serial.tools import list_ports
        return [{"port": p.device, "description": p.description or p.device}
                for p in list_ports.comports() if p.vid is not None][:8]
    except ImportError:
        return []





class UiCore:
    # 准备初始状态。
    def __init__(self, store, *, link_factory=None, session=None, now=time.monotonic, automatic_motion=None, preset_store=None):
        self.store, self.now = store, now
        self.presets = preset_store if preset_store is not None else UserPositionPresets(store.path.parent / "position_presets.json")
        self.session = session or GameSession(store, now=now)
        self.link_factory = link_factory or (lambda port: BoardCoordinateLink(ScbLink.open(port, exclusive=True)))
        self.link = None
        self.io = ThreadPoolExecutor(max_workers=1, thread_name_prefix="scb-usb")
        self.job = None
        self.job_kind = None
        self.motion_io = ThreadPoolExecutor(max_workers=1, thread_name_prefix="scb-motion")
        self.led_io = ThreadPoolExecutor(max_workers=1, thread_name_prefix="scb-led")
        self.led_diagnostics = LedDiagnostics(self.led_io, now)
        self.stop_io = ThreadPoolExecutor(max_workers=1, thread_name_prefix="scb-stop")
        self.stop_job = None
        calibration=MotorCalibration(store.path.parent / 'motor_calibration.json')
        self.calibrated_motion=CalibratedMotion(calibration)
        self.motor_diagnostics = MotorDiagnostics(self.io, self.stop_io,self.motion_io,calibration,self.calibrated_motion)
        self.motion_job = self.led_job = None
        self.motion_cancel = threading.Event()
        self.motion_context = None
        self.auto_attempt = None
        self.game_hold_until = 0.
        self.auto_confirmed = False
        self.movement_stage = ''
        self.movement_move = ''
        self.movement_started = self.movement_elapsed = 0.
        self.led_sent = None
        self.led_context = None
        self.setup_leds = SetupLeds()
        self.setup_page = False
        self.setup_session = False
        self.motor_page = False
        self.motor_entry_error = ""
        self.setup_led_reason = "Open Set up the board"
        self.setup_pending = False
        self.automatic_motion = (os.environ.get("SCB_AUTOMATIC_MOTION") == "1"
                                 if automatic_motion is None else automatic_motion)
        settings = store.board_settings()
        self.port = settings["port"]
        self.available_ports = []
        self.last_ports = -10.0
        self.last_poll = -10.0
        self.fault, self.notice = "", ""
        self.check_after = None
        self.board_status = {}
        self.scan_timing = {}
        self.sensor_evidence = False
        self.debounce_records = []
        self.debounce_error = ""
        self.scan_round_trip_ms = None
        self.sensor_rows = {}
        self.diagnostic_error = ""
        self.board_barrier = 0.0

    # 检查现在是否允许自动移动。
    def automatic_movement_readiness(self):
        """Closed by default: require profile-bound physical evidence, firmware
        capability and explicit runtime opt-in. Request booleans cannot supply
        verification; each transfer still needs current geometry/occupancy/budget.
        """
        return self.calibrated_motion.readiness(self.automatic_motion,self.link,fault=self.fault,
                                                diagnostic_owned=self.motor_diagnostics.owned or self.led_diagnostics.owned)

    # 更新界面上的运动阶段。
    def stage(self, name):
        self.movement_stage=name
        self.movement_elapsed=max(0,time.monotonic()-self.movement_started)
        print(f'{time.time():.3f} move={self.movement_move} elapsed={self.movement_elapsed:.3f}s {name}',flush=True)

    # 取消运动任务，并请求停止。
    def stop_motion(self):
        # STOP uses the short-request worker, so a long MOVE wait cannot delay it.
        if self.motion_job or self.session.motion_active or self.game_hold_until:
            self.game_hold_until=0.
            self.calibrated_motion.invalidate()
            self.motion_cancel.set()
            self.session.cancel_motion()
            if self.link and (not self.stop_job or self.stop_job.done()):
                link = self.link
                self.stop_job = self.stop_io.submit(lambda: link.request("STOP", timeout=0.6))

    # 记住故障，暂停并阻止继续。
    def latch_fault(self, reason):
        self.fault = str(reason)  # 锁存：要等用户点 Reset fault 才清除
        self.calibrated_motion.invalidate()
        self.motor_diagnostics.home.invalidate()
        self.motor_diagnostics.stop(self.link)
        self.led_diagnostics.stop(exit_mode=True)
        self.check_after = None
        self.session.ready = False
        self.stop_motion()
        # 正在下棋就暂停，时钟停走
        if self.session.active:
            self.session.pause(f"Board fault: {reason}. Resolve it, reset fault, then Resume.")

    # 把灯光命令交给线程发送。
    def feedback_update(self):
        if self.led_job and self.led_job.done():
            job, context = self.led_job, self.led_context
            self.led_job = self.led_context = None
            setup_pending, self.setup_pending = self.setup_pending, False
            try:
                reply = job.result()
                if context[0] is self.link:
                    if setup_pending:
                        if reply.kind != "ACK":
                            raise ValueError("Setup LED command not acknowledged")
                        self.setup_leds.acknowledge(context[1])
                    elif self.setup_leds is not None:
                        self.setup_leds.normal_feedback(context[1])
                    self.led_sent = context[1]
            except Exception as exc:
                if context[0] is self.link:
                    self.latch_fault(f"LED feedback failed: {exc}")
                    if setup_pending:
                        self.setup_leds.failed()
        if self.setup_leds is not None:
            self.refresh_setup_feedback()
        if self.motor_diagnostics.owned:
            return  # Motor Test owns the hardware until verified shutdown.
        if self.led_diagnostics.owned:
            return  # Drain previous normal feedback, but never compete with diagnostic ownership.
        if self.setup_leds is not None and self.setup_leds.owned:
            command = self.setup_leds.next_command()
            if command and not self.led_job:
                link = self.link
                self.led_context = (link, command)
                self.setup_pending = True
                self.led_job = self.led_io.submit(lambda: link.request(command, timeout=0.4))
            return  # Cleanup precedes newer gameplay; no stale setup queue remains.
        if self.motor_page:
            return  # Entry drains setup cleanup, then acquires diagnostics.
        desired = game_led_frame(self.session)
        if self.link and not self.led_job and desired != self.led_sent and not self.fault:
            link = self.link
            self.led_context = (link, desired)
            previous=self.led_sent
            self.led_job = self.led_io.submit(send_game_led_frame,link,desired,previous)

    # 符合摆棋条件时，才更新提示灯。
    def refresh_setup_feedback(self):
        s = self.session
        idle = (self.board_status.get("fault") == "NONE" and
                all(self.board_status.get(k) == "0" for k in ("armed", "moving", "magnet")))
        conditions=(
            (self.setup_page, "Setup page LED request is disabled"),
            (s.game is not None and s.starting_position == "custom", "Prepare a Custom position first"),
            (s.game_id is None and not s.active and not s.paused, "A game has already started or is paused"),
            (s.fresh(), "Waiting for fresh board occupancy"),
            (isinstance(s.mask,int) and not isinstance(s.mask,bool) and 0<=s.mask<(1<<64), "Board occupancy unavailable"),
            (self.link is not None, "Board disconnected"),
            (not self.fault, "Resolve the board fault"),
            (idle, "Waiting for idle motor and magnet status"),
            (not self.led_diagnostics.owned, "Exit LED Test first"),
            (not self.motor_diagnostics.owned, "Exit Motor Test first"),
            (not self.motion_job and not s.motion_active and not self.stop_job, "Waiting for movement or STOP completion"))
        self.setup_led_reason=next((reason for ok,reason in conditions if not ok), "")
        eligible=not self.setup_led_reason
        if self.setup_leds.blocked:
            self.setup_led_reason="LED command failed; reconnect or reset the fault"
        self.setup_leds.update(self.link, (s.generation, s.initial_fen) if eligible else None,
                               placement_colors(s.initial_fen, s.mask) if eligible else None)
        if self.led_diagnostics.owned:
            self.setup_leds.release_to_diagnostic()

    def submit(self, kind, operation):
        # USB 请求可能等待回复，交给单独线程，主循环继续处理状态。
        if self.job:
            raise ValueError("USB operation in progress. Please wait.")
        self.job_kind = kind
        self.job = self.io.submit(operation)  # 交给 scb-usb 单线程小帮手；主循环用 job.done() 查结果

    def handle(self, request):
        # 接收 UI 的 JSON 命令，分发给棋盘连接或游戏状态模块。
        cmd = request.get("cmd")
        if cmd == "setup_session":
            enabled = request.get("enabled")
            if not isinstance(enabled, bool):
                raise ValueError("Setup session visibility must be true or false")
            if enabled and (self.motor_page or self.motor_diagnostics.owned):
                raise ValueError("Wait for Motor Test safe shutdown before New Game Setup")
            self.setup_session = enabled
            if not enabled:
                self.setup_page = False
                self.check_after = None
                if not self.session.active and not self.session.paused:
                    self.session.ready = self.session.verified = False
                self.refresh_setup_feedback()
            return None
        if cmd == "sensor_evidence":
            if not isinstance(request.get("enabled"), bool):
                raise ValueError("Sensor evidence visibility must be true or false")
            self.sensor_evidence = request["enabled"]
            return None
        if cmd == "setup_leds":
            if not isinstance(request.get("enabled"), bool):
                raise ValueError("Setup page visibility must be true or false")
            if request["enabled"] and (self.motor_page or self.motor_diagnostics.owned):
                raise ValueError("Wait for Motor Test safe shutdown before setup LEDs")
            self.setup_page = request["enabled"]
            self.refresh_setup_feedback()
            return None
        if isinstance(cmd, str) and cmd.startswith("motor_diag_"):
            return self.handle_motor_diagnostic(request)
        if (self.motor_page or self.motor_diagnostics.owned) and cmd in {"prepare", "check", "start", "resume", "game_reference", "execute_computer", "commit", "confirm_computer"}:
            raise ValueError("Exit Motor & Magnet Test and verify STOP before gameplay")
        if isinstance(cmd, str) and cmd.startswith("led_diag_"):
            return self.handle_led_diagnostic(request)
        if self.led_diagnostics.owned and cmd in {"prepare", "start", "resume", "execute_computer", "commit", "confirm_computer"}:
            raise ValueError("Exit LED diagnostics and wait for an acknowledged clear before gameplay")
        if cmd in {"preset_list", "preset_save", "preset_rename", "preset_delete"}:
            operation = cmd.removeprefix("preset_")
            try:
                if cmd == "preset_list":
                    payload = self.presets.page(request.get("section", "builtin"), request.get("offset", 0))
                elif cmd == "preset_save":
                    payload = self.presets.save(request.get("name"), request.get("fen"))
                elif cmd == "preset_rename":
                    payload = self.presets.rename(request.get("id"), request.get("name"))
                else:
                    payload = self.presets.delete(request.get("id"), request.get("confirmed"))
                return dict(type="presets", operation=operation, request_id=request.get("request_id"), success=True, **payload)
            except (OSError, ValueError, RuntimeError) as exc:
                return dict(type="presets", operation=operation, request_id=request.get("request_id"), success=False, error=str(exc))
        if cmd == "position_validate":
            try:
                result = validate_position(request.get("fen"))
                return dict(type="position", valid=True, revision=request.get("revision"), requested_fen=request.get("fen"), **result)
            except (ValueError, RuntimeError) as exc:
                return dict(type="position", valid=False, revision=request.get("revision"), requested_fen=request.get("fen"), error=str(exc))
        if cmd == "position_edit":
            if self.motor_page or self.motor_diagnostics.owned:
                raise ValueError("Exit Motor Test before editing New Game Setup")
            self.setup_session = True
            if self.session.active or self.session.paused:
                raise ValueError("End the current game before changing the starting position")
            self.session.ready = self.session.verified = False
            self.setup_page = False
            self.refresh_setup_feedback()
            # 编辑目标不等于实体传感器数据失效：保留仍新鲜的占用供红框比较。
            # 正式 prepare/check 仍要求新的扫描和身份确认，不能绕过开局门槛。
            self.last_poll = -10.0
            return None
        self.session.tick_clock_only()
        self.notice = ""
        # 在线程里连接，界面不用等 PING。
        if cmd == "connect":
            if self.link or (self.job and self.job_kind == "connect"):
                return None
            port = request.get("port", "") or os.environ.get("SCB_SERIAL_PORT", "")
            if not port and len(self.available_ports) == 1:
                port = self.available_ports[0]["port"]
            if not isinstance(port, str) or not port.startswith("/dev/") or len(port) > 128 or any(ord(c) < 32 for c in port):
                raise ValueError("Choose a USB serial port in board setup")
            self.port = port
            self.store.save_board_port(port)
            self.session.message = "Connecting to board..."
            self.submit("connect", lambda: self.link_factory(port))
        elif cmd == "disconnect":
            if not self.link or (self.job and self.job_kind == "disconnect"):
                return None
            if self.job:
                raise ValueError("USB operation in progress. Please wait.")
            self.latch_fault("USB disconnected")
            old, self.link = self.link, None
            self.session.connection(False)
            self.check_after = None
            self.board_status, self.scan_timing, self.sensor_rows = {}, {}, {}
            self.scan_round_trip_ms = None
            if old:
                self.submit("disconnect", old.close)
        # 先准备棋局，开局还要检查棋盘。
        elif cmd == "prepare":
            if self.motion_job:
                raise ValueError("Wait for motion to stop before preparing another game")
            self.session.prepare(request.get("mode"), request.get("white_id"), request.get("black_id"),
                                 request.get("human", "w"), request.get("minutes"), request.get("guidance"),
                                 request.get("coach_white"), request.get("coach_black"),
                                 starting_position=request.get("starting_position", "traditional"), fen=request.get("fen"),
                                 guidance_white=request.get("guidance_white"), guidance_black=request.get("guidance_black"),
                                 guidance_human=request.get("guidance_human"),
                                 automated_movement=request.get("automated_movement", False))
            self.setup_session = True
            self.movement_stage=''
            self.auto_confirmed=False
            self.setup_page = False  # Native page entry opts in after successful preparation.
        # 请求新扫描和计时数据。
        elif cmd == "scan":
            if not self.link:
                raise ValueError("Connect the board before scanning")
            self.diagnostic_error = ""
            self.submit("poll", lambda: self.poll_board(diagnostics=True))
        elif cmd == "guidance":
            self.session.set_guidance(request.get("enabled"), side=request.get("side"))
        elif cmd == "automated_movement":
            enabled=request.get("enabled")
            if enabled and (self.motion_job or self.stop_job):
                raise ValueError("Wait for active movement to finish before enabling automatic movement")
            self.session.set_automated_movement(enabled)
            self.auto_confirmed=enabled and request.get('hardware_confirmed') is True
            if not enabled and self.motion_context and self.motion_context[3:4]==('reference',):
                self.stop_motion()
            if not enabled and self.motion_context and self.motion_context[3:4]==('plan',):
                self.motion_cancel.set()
            if not enabled and self.game_hold_until and not self.session.motion_active:
                self.stop_motion()
        elif cmd == "game_reference":
            s=self.session
            doc=self.calibrated_motion.reload()
            if (request.get('hardware_confirmed') is not True or not s.automated_movement or not s.active
                    or s.paused or not s.synchronized() or self.job or self.motion_job or self.stop_job
                    or self.game_hold_until or not self.automatic_movement_readiness()['can_reference']):
                raise ValueError('Confirm safe alignment in an active synchronized game with verified transfer calibration')
            name=request.get('square')
            square_xy(doc['parameters'],name)
            self.auto_confirmed=True
            if s.computer_move:
                return self.handle(dict(cmd='execute_computer',move=s.computer_move,reference_square=name,
                                        reference_confirmed=True,hardware_confirmed=True))
            link=self.link
            self.motion_cancel=threading.Event()
            cancel=self.motion_cancel
            self.motion_context=(link,s.generation,'','reference')
            def align():
                digest=apply_profile(link,doc,True,cancel)
                until=time.monotonic()+4.4
                point=reference(link,doc['parameters'],name,True,cancel)
                return digest,point,until
            self.motion_job=self.motion_io.submit(align)
        elif cmd == "motion_stop":
            if self.motion_job or self.session.motion_active or self.game_hold_until:
                self.latch_fault("Operator STOP")
        elif cmd == "coaching":
            self.session.set_coaching(request.get("side"), request.get("enabled"))
        # 一起检查用户确认和实际占用。
        elif cmd == "check":
            if not self.link:
                raise ValueError("Connect the board in game setup first")
            if self.job:
                raise ValueError("USB operation in progress. Please try again shortly.")
            if self.session.game is None or self.session.active:
                raise ValueError("Prepare a new game first")
            self.session.ready = self.session.verified = False
            self.check_after = self.session.board_generation
            self.session.message = "Checking a fresh full-board occupancy frame..."
            self.submit("poll", self.poll_board)
        # 后台检查通过，才能开始。
        elif cmd == "start":
            if self.session.active:
                return None
            if self.fault:
                raise ValueError("Resolve the board fault and use Reset fault before starting")
            self.session.start(request.get("verified"))
            self.setup_session = self.setup_page = False
        # 先停运动，再暂停并保存时间。
        elif cmd == "pause":
            if self.session.motion_active or self.game_hold_until or self.motion_job:
                self.latch_fault("Motion interrupted by Pause")
            self.session.pause()
        # 故障解除、棋盘匹配后才恢复。
        elif cmd == "resume":
            if self.session.active and not self.session.paused:
                return None
            if self.fault:
                raise ValueError("Resolve the board fault and use Reset fault before resuming")
            if not self.link or self.motion_job:
                raise ValueError("Reconnect and wait for motion to stop before resuming")
            if self.job and self.job_kind == "resume":
                return None
            link = self.link
            def verify_resume():
                stopped_status(link)
                mask = fresh_snapshot(link)
                stopped_status(link)
                return mask
            self.submit("resume", verify_resume)
        elif cmd == "reset_fault":
            if not self.link or self.motion_job:
                raise ValueError("Reconnect and wait for motion to stop before resetting faults")
            link = self.link
            self.submit("reset_fault", lambda: reset_fault(link))
        # 执行前，先检查位置参考和安全条件。
        elif cmd == "execute_computer":
            if not self.session.automated_movement:
                raise ValueError("Automated Movement is OFF; follow the manual move instructions")
            readiness = self.automatic_movement_readiness()
            reference_square=request.get('reference_square')
            confirmed_reference=request.get('reference_confirmed') is True and request.get('hardware_confirmed') is True
            if not readiness["ready"] and not (readiness.get('can_reference') and confirmed_reference and isinstance(reference_square,str)):
                raise ValueError(readiness["reason"])
            if not self.automatic_motion:
                raise ValueError("Automatic motion is not enabled; execute the move manually")
            if self.fault or not self.link or self.motion_job or self.job:
                raise ValueError("Resolve faults and wait for board operations to finish")
            move = request.get("move")
            document=self.calibrated_motion.document
            if document:
                if request.get('hardware_confirmed') is not True: raise ValueError('Confirm actual carriage alignment and hardware safety')
                if reference_square is not None: square_xy(document['parameters'],reference_square)
            self.motion_cancel = threading.Event()
            self.motion_context = (self.link, self.session.generation, move)
            if document:
                current=square_xy(document['parameters'],reference_square) if reference_square else self.calibrated_motion.estimated_xy
                if current is None: raise ValueError('Explicit mechanical reference required')
                fen=self.session.game.fen();mask=self.session.mask
                self.motion_context+=("plan",fen,mask,document,reference_square,confirmed_reference)
                self.movement_move=move
                self.movement_started=time.monotonic()
                self.auto_attempt=(self.session.generation,fen,move)
                link=self.link
                def preflight():
                    self.stage('Reading occupancy')
                    sensed,_=fresh_snapshot(link)
                    if sensed!=mask: raise ValueError('Fresh occupancy differs from the accepted board')
                    self.stage('Planning path')
                    return transfer_plan(document,fen,move,sensed,current)
                self.motion_job = self.motion_io.submit(preflight)
            else:
                self.session.begin_motion(move)
                # Compatibility executor remains unreachable behind real readiness
                # without a profile; existing protocol fixtures exercise it.
                self.motion_job = self.motion_io.submit(execute_motion, self.link, move, self.motion_cancel)
        elif cmd == "end":
            if not self.session.active and self.session.game_id:
                return None
            if self.session.motion_active or self.game_hold_until or self.motion_job:
                self.latch_fault("Motion interrupted by End game")
            self.session.end(request.get("result", "*"))
        elif cmd == "hint":
            if not self.session.active or self.session.paused or not self.session.synchronized():
                raise ValueError("Resume and synchronize the current board before requesting a hint")
            if self.session.mode == "pvc":
                raise ValueError("Stockfish Hint is not available in Vs computer mode")
            if self.session.mode == "coach":
                if not self.session.coaching[self.session.game.fen().split()[1]]:
                    raise ValueError("The current player has AI coaching OFF")
            else:
                self.session.set_guidance(True)
            self.session.maybe_search(force_hint=True)
        elif cmd == "confirm_computer":
            move = request.get("move")
            if not self.session.computer_move or move != self.session.computer_move:
                raise ValueError("The requested computer move has changed")
            self.session.commit(move, explicit=True)
        # 确认后还要检查棋规、占用和保存。
        elif cmd == "commit":
            move = request.get("move", "")
            if not isinstance(move, str) or not re.fullmatch(r"[a-h][1-8][a-h][1-8][qrbn]?", move):
                raise ValueError("Enter a UCI move such as e2e4 or e7e8q")
            self.session.commit(move, explicit=True)
        elif cmd == "history":
            return self.store.history(request.get("offset", 0))
        elif cmd == "review":
            return self.store.review(request.get("game_id"), request.get("ply", 0))
        elif cmd not in {"state", "ports"}:
            raise ValueError("Unknown UI command")
        return None

    def motor_entry_reason(self):
        if self.session.active or self.session.paused:
            return "End the active or paused game before Motor Test"
        if self.setup_session or self.setup_page:
            return "Finish or leave New Game Setup before Motor Test"
        if self.motion_job or self.session.motion_active or self.stop_job:
            return "Wait for movement and STOP verification to finish"
        if self.led_diagnostics.owned:
            return "Exit LED Test before Motor Test"
        if self.fault:
            return "Resolve the board fault first: " + self.fault
        if self.link is None:
            return "Board disconnected: connect the USB controller first"
        if self.led_job or self.setup_leds.owned:
            return "Waiting for setup LED cleanup acknowledgement"
        return ""

    def advance_motor_entry(self):
        if not self.motor_page or self.motor_diagnostics.owned:
            return
        self.motor_entry_error = self.motor_entry_reason()
        if not self.motor_entry_error:
            self.motor_diagnostics.simple_session = True
            self.motor_diagnostics.enter(self.link)

    # 处理电机请求，保留安全检查。
    def handle_motor_diagnostic(self, request):
        self.notice = ""
        cmd = request.get("cmd")
        diagnostic = self.motor_diagnostics
        if cmd in {"motor_diag_stop", "motor_diag_exit", "motor_diag_release"}:
            if cmd == "motor_diag_exit":
                self.motor_page = False
                self.motor_entry_error = ""
            diagnostic.stop(self.link, exit_mode=cmd == "motor_diag_exit",
                            motors_only=cmd == "motor_diag_release" and diagnostic.directional_active)
            return None
        if cmd in {"motor_diag_enter", "motor_diag_setup"}:
            reason = UiCore.motor_entry_reason(self)
            if reason and (self.session.active or self.session.paused or self.setup_session or self.setup_page
                           or self.motion_job or self.session.motion_active or self.stop_job or self.led_diagnostics.owned):
                self.motor_entry_error = reason
                raise ValueError(reason)
            self.motor_page = True
            self.motor_entry_error = reason
            diagnostic.simple_session = True
            if diagnostic.owned and diagnostic.closing:
                raise ValueError("Wait for Motor Test safe shutdown")
            if not diagnostic.owned and not reason:
                diagnostic.enter(self.link)
            return None
        if cmd=="motor_diag_magnet" and request.get("on") is False:
            diagnostic.set_magnet(False);return None
        if (self.session.active or self.session.paused or self.setup_session or self.setup_page or self.motion_job or self.session.motion_active
                or self.stop_job or self.led_diagnostics.owned or self.fault):
            raise ValueError("Motor diagnostics require no game, motion, LED ownership or unresolved fault")
        if not self.link:
            raise ValueError("Connect the board first")
        if cmd == "motor_diag_magnet":
            if not diagnostic.owned:
                diagnostic.simple_session=True
                diagnostic.enter(self.link)
            diagnostic.set_magnet(request.get("on"))
        elif cmd == "motor_diag_authorize":
            diagnostic.authorize(request.get("enabled"))
        elif cmd == "motor_diag_refresh":
            if self.job:
                raise ValueError("Wait for board I/O to finish")
            diagnostic.refresh()
        elif cmd == "motor_diag_invalidate_home":
            diagnostic.home.invalidate()
        elif cmd in {"motor_diag_home", "motor_diag_set_home"}:
            diagnostic.home_action(set_home=cmd == "motor_diag_set_home", maximum=request.get("maximum",10000))
        elif cmd == "motor_diag_run":
            if self.job:
                raise ValueError("Wait for board I/O to finish")
            diagnostic.run(request)
        elif cmd == "motor_diag_measure":
            diagnostic.save_measurement(request)
        elif cmd == 'motor_diag_hold_alive':
            diagnostic.renew_hold()
        elif cmd == "motor_diag_calibrated":
            if self.job: raise ValueError('Wait for board I/O to finish')
            diagnostic.run_calibrated(request)
        elif cmd == "motor_diag_transfer":
            document=self.calibrated_motion.reload()
            if request.get('supervised_demo') is True and document and document['parameters'].get('positioning_only'):
                if self.job: raise ValueError('Wait for board I/O to finish')
                diagnostic.run_demo(request)
                return None
            if request.get('identity_confirmed') is not True:
                raise ValueError('Piece identities remain unverified: confirm actual piece types/colors match the prepared FEN before transfer')
            if self.job or not self.session.game or not self.session.synchronized():
                raise ValueError('Prepare and physically verify the current board before a diagnostic transfer')
            move=request.get('move')
            if move not in self.session.game.legal_moves(): raise ValueError('Production rules reject this diagnostic move')
            diagnostic.run_transfer(self.session.game.fen(),self.session.mask,move,request.get('hardware_confirmed'))
        else:
            if not diagnostic.owned or not diagnostic.authorized:
                raise ValueError("Explicit operator authorization is required")
            raise ValueError("Actuation unavailable: hardware calibration and paths remain unverified")
        return None

    # 处理测灯请求，避免抢游戏的灯。
    def handle_led_diagnostic(self, request):
        """Diagnostic namespace: no GameSession mutator, clock tick or store write."""
        cmd = request.get("cmd")
        diagnostic = self.led_diagnostics
        if self.motor_diagnostics.owned:
            raise ValueError("Exit Motor & Magnet Test before LED diagnostics")
        if cmd in {"led_diag_exit", "led_diag_stop", "led_diag_clear"}:
            diagnostic.stop(exit_mode=cmd == "led_diag_exit")
            return None
        if (self.session.active or self.session.paused or self.motion_job or self.session.motion_active
                or self.stop_job or self.fault):
            raise ValueError("LED diagnostics unavailable: end the game and resolve board faults first")
        if not self.link:
            raise ValueError("Connect the board in Sensor Test first")
        if cmd == "led_diag_enter":
            diagnostic.enter(request.get("mode"), self.link)
        elif cmd in {"led_diag_start", "led_diag_restart"}:
            if not diagnostic.owned:
                diagnostic.enter("auto", self.link)
            diagnostic.start()
        elif cmd == "led_diag_pause":
            diagnostic.pause()
        elif cmd == "led_diag_resume":
            diagnostic.resume()
        elif cmd == "led_diag_manual":
            diagnostic.manual(request.get("square"), request.get("color"))
        elif cmd == "led_diag_pattern":
            diagnostic.load(request.get("pattern"))
        else:
            raise ValueError("Unknown LED diagnostic command")
        return None

    def poll_board(self, diagnostics=False):
        # 只请求对局需要的整盘数据和状态；MCU 持续独立扫描。
        result = {"owned_motion": self.session.motion_active or bool(self.game_hold_until) or bool(self.motion_context and self.motion_context[3:4]==("reference",)) or
                  (self.motor_diagnostics.owned and (self.motor_diagnostics.phase=='running' or self.motor_diagnostics.holding or self.motor_diagnostics.stop_job is not None))}
        if self.calibrated_motion.document and self.calibrated_motion.capability_link is not self.link:
            try: result['motion_caps']=fields(self.link.request('MOTION_CAPS',timeout=.6))
            except (DeviceError,ValueError): result['motion_caps']={}
        started = time.monotonic()
        try:
            self.link.request("SCAN", timeout=0.6)
        except DeviceError as exc:
            if str(exc) != "NOT_READY":
                raise
        result["round_trip_ms"] = round((time.monotonic() - started) * 1000, 3)
        result["status"] = fields(self.link.request("STATUS", timeout=0.6))
        result["owned_manual_magnet"] = (self.link is self.motor_diagnostics.link and
                                          self.motor_diagnostics.owns_manual_magnet(result["status"]))
        if self.sensor_evidence:
            try:
                self.link.request("DEBOUNCE", timeout=0.6)
                result["debounce_error"] = ""
            except DeviceError:
                result["debounce_error"] = "Scan evidence unavailable: update MCU firmware."
        if diagnostics:
            # MCU 扫描周期和 USB 往返时间是两个独立测量，不把它们混为一谈。
            try:
                raw = fields(self.link.request("TIMING", timeout=0.6))
                result["timing"] = {k: int(raw[k]) for k in
                                    ("frames", "frame_us", "max_us", "misses", "debounce_us")}
                if any(v < 0 for v in result["timing"].values()):
                    raise ValueError("Invalid timing counters")
            except (DeviceError, ValueError, KeyError) as exc:
                result["diagnostic_error"] = f"Scan timing unavailable: {exc}"
        return result

    def update(self):
        # 收取 USB 任务结果和 MCU 事件，再推进游戏时钟与提示。
        now = self.now()
        self.calibrated_motion.observe(self.link)
        if now - self.last_ports > 2:
            self.available_ports = ports()
            configured = os.environ.get("SCB_SERIAL_PORT", "")
            if configured.startswith("/dev/") and Path(configured).exists() and not any(p["port"] == configured for p in self.available_ports):
                self.available_ports.insert(0, {"port": configured, "description": "Configured board port"})
            self.last_ports = now
        if self.job and self.job.done():
            future, kind = self.job, self.job_kind
            self.job = self.job_kind = None
            try:
                result = future.result()
                if kind == "connect":
                    self.link = result
                    self.session.connection(True)
                    self.session.message = "Board connected. Waiting for a full scan."
                    self.debounce_records = []
                    self.debounce_error = ""
                    self.last_poll = -10.0
                    self.sensor_rows, self.scan_timing, self.board_status = {}, {}, {}
                    self.scan_round_trip_ms = None
                    self.diagnostic_error = ""
                    self.led_sent = None
                    if self.fault:
                        self.session.message = "Reconnected. Fault remains latched; resolve it and use Reset fault."
                elif kind == "poll":
                    self.board_status = result["status"]
                    self.calibrated_motion.observe(self.link,self.board_status)
                    if 'motion_caps' in result: self.calibrated_motion.accept_caps(self.link,result['motion_caps'])
                    self.scan_round_trip_ms = result["round_trip_ms"]
                    if "debounce_error" in result:
                        self.debounce_error = result["debounce_error"]
                    if "timing" in result or "diagnostic_error" in result:
                        self.scan_timing = result.get("timing", {})
                        self.diagnostic_error = result.get("diagnostic_error", "")
                    fault = result["status"].get("fault", "NONE")
                    if fault != "NONE":
                        self.latch_fault(fault)
                    diagnostic = self.motor_diagnostics
                    owned_now = (diagnostic.owned and diagnostic.link is self.link and
                                 (diagnostic.phase in ('running', 'stopping') or diagnostic.holding or diagnostic.stop_job is not None))
                    manual_now = diagnostic.link is self.link and diagnostic.owns_manual_magnet(result["status"])
                    if not result.get("owned_motion") and not result.get("owned_manual_magnet") and not owned_now and not manual_now and not self.session.motion_active and not self.game_hold_until and any(result["status"].get(key) == "1" for key in ("armed", "moving", "magnet")):
                        self.latch_fault("Unexpected active actuators")
                        self.submit("stop", lambda: self.link.request("STOP", timeout=0.6))
                elif kind in {"reset_fault", "resume"}:
                    mask, self.board_barrier = result
                    self.session.on_board(mask)
                    if self.session.game and not self.session.synchronized():
                        raise ValueError("Restore the accepted board position before reset or resume")
                    if kind == "reset_fault":
                        self.fault = ""
                        diagnostic = self.motor_diagnostics
                        if self.motor_page and diagnostic.owned and diagnostic.phase == 'error' and diagnostic.safe_acknowledged:
                            diagnostic.refresh()
                        self.setup_leds.retry_clear()
                        self.led_sent = None
                        self.session.message = "Fault reset verified; outputs are off. Press Resume to continue."
                    else:
                        self.session.resume()
            except Exception as exc:
                transport_lost = (isinstance(exc, (OSError, TimeoutError)) or
                                  (self.link is not None and self.link._failure is not None) or
                                  (isinstance(exc, DeviceError) and str(exc) == "DISCONNECTED"))
                self.notice = f"Board {'communication failed' if transport_lost else 'not ready'}: {exc}"
                if not (kind == "poll" and isinstance(exc, DeviceError) and str(exc) in {"BUSY", "NOT_READY"}):
                    self.latch_fault(str(exc))
                self.check_after = None
                if self.link and transport_lost and kind not in {"reset_fault", "resume"}:
                    old, self.link = self.link, None
                    try:
                        old.close()
                    except Exception:
                        pass
                if not self.link:
                    self.session.connection(False)
        if self.stop_job and self.stop_job.done():
            job, self.stop_job = self.stop_job, None
            try:
                job.result()
            except Exception as exc:
                self.notice = f"STOP not acknowledged: {exc}. Check actuator power and reconnect."
        if self.link:
            if self.link._failure:
                self.latch_fault("USB disconnected")
                self.notice = "Board disconnected. Reconnect in game setup."
                old, self.link = self.link, None
                old.close()
                self.session.connection(False)
            else:
                # 每轮最多处理 256 条 MCU 事件，不长时间占住主循环
                for _ in range(256):
                    try:
                        frame = self.link.events.get_nowait()  # 不等待：没有新事件就跳出
                    except queue.Empty:
                        break
                    try:
                        if frame.kind in {"BOARD", "EVENT", "SENSOR"} and frame.received_at <= self.board_barrier:
                            continue  # 已由更新的、请求关联的扫描覆盖，不能倒退到旧棋盘。
                        if frame.kind == "BOARD":
                            if not re.fullmatch(r"[0-9a-fA-F]{16}", frame.payload):
                                self.session.board_at = None
                                self.latch_fault("Invalid board data")
                                raise ValueError("Invalid board data")
                            raw = int(frame.payload, 16)
                            if (self.motion_context and len(self.motion_context)>3 and self.motion_context[3]=='plan'
                                    and raw!=self.motion_context[5]):
                                self.motion_cancel.set()  # No actuation after a board change during preflight.
                            self.session.on_board(raw)  # 整盘占用交给游戏逻辑
                            if self.check_after is not None and self.session.board_generation > self.check_after:
                                self.session.check()
                                self.check_after = None
                        elif frame.kind == "EVENT":
                            if (self.motion_context and len(self.motion_context)>3 and self.motion_context[3]=='plan'
                                    and frame.payload.startswith('AMBIGUOUS')): self.motion_cancel.set()
                            self.session.event(frame.payload)  # LIFT / MOVE / AMBIGUOUS 交给游戏逻辑
                        elif frame.kind == "DBSCAN":
                            row = fields(frame)
                            if not all(re.fullmatch(r"[0-9a-fA-F]{16}", row.get(k, "")) for k in ("raw", "stable")):
                                raise ValueError("Invalid debounce evidence mask")
                            record = {k: int(row[k]) for k in ("frame", "count", "need", "updated", "known")}
                            if (not 1 <= record["count"] <= record["need"] <= 255
                                    or record["frame"] < 1 or record["updated"] not in (0,1)
                                    or record["known"] not in (0,1)
                                    or (record["updated"] and (record["count"] != record["need"] or not record["known"] or row["raw"] != row["stable"]))):
                                raise ValueError("Invalid debounce evidence counters")
                            record.update(raw=row["raw"], stable=row["stable"])
                            if not any(r["frame"] == record["frame"] for r in self.debounce_records):
                                self.debounce_records = (self.debounce_records + [record])[-8:]
                        elif frame.kind == "SENSOR":
                            row = fields(frame)
                            if re.fullmatch(r"[01]{3}", row.get("mux", "")) and re.fullmatch(r"[01]{8}", row.get("inputs", "")):
                                self.sensor_rows[row["mux"]] = row
                        elif frame.kind == "HELLO":  # MCU 重启过：之前的状态都不可信
                            self.debounce_records = []
                            self.debounce_error = ""
                            self.session.ready = False
                            self.calibrated_motion.invalidate()
                            self.calibrated_motion.capabilities={};self.calibrated_motion.capability_link=None
                            if self.session.active or self.motor_diagnostics.owned:
                                self.latch_fault("Board restarted")
                        elif frame.kind == "FAULT":  # MCU 报故障：锁存并暂停
                            self.latch_fault(frame.payload)
                    except Exception as exc:
                        self.notice = str(exc)
                # 兜底：每 1 秒主动问一次 SCAN + STATUS（同时测往返时间）
                if not self.job and now - self.last_poll >= 1.0:
                    self.last_poll = now
                    diagnostics = self.sensor_evidence
                    self.submit("poll", lambda: self.poll_board(diagnostics=diagnostics))
        if self.motion_job and self.motion_job.done():
            job, context = self.motion_job, self.motion_context
            self.motion_job = self.motion_context = None
            try:
                result = job.result()
                if (context[0] is not self.link or context[1] != self.session.generation or
                        self.motion_cancel.is_set() or self.fault):
                    raise ValueError("Interrupted motion cannot advance the game")
                if context[3:4]==('reference',):
                    self.calibrated_motion.applied,self.calibrated_motion.estimated_xy,self.game_hold_until=result
                    if not self.session.automated_movement or self.session.paused or not self.session.active:
                        self.stop_motion()
                elif len(context)>3 and context[3]=='plan':
                    if (not self.session.automated_movement or self.session.paused or not self.session.active or self.session.game.fen()!=context[4]
                            or self.session.restore or self.session.ambiguous or self.session.computer_move!=context[2]
                            or not self.session.synchronized()):
                        raise ValueError('Position changed while planning; use manual instructions')
                    self.session.begin_motion(context[2]);self.motion_context=context[:3]
                    self.game_hold_until=0.
                    self.motion_job=self.motion_io.submit(execute_transfer,self.link,context[6],context[4],context[2],context[5],
                        self.motion_cancel,reference_square=context[7],reference_confirmed=context[8],stage=self.stage)
                else:
                    mask,barrier=result
                    self.board_barrier = barrier
                    self.session.finish_motion(context[2], mask)
                    self.stage(f'Move accepted, occupancy {mask:016X}')
                    self.calibrated_motion.estimated_xy=None
            except Exception as exc:
                if len(context)>3 and context[3]=='plan':
                    self.stage(f'Manual fallback: {exc}')
                    self.notice=f'Automatic execution unavailable: {exc}. Follow manual computer-move instructions.'
                else:
                    self.stage(f'Failed: {exc}')
                    self.session.cancel_motion()
                    self.latch_fault(str(exc))
        self.session.tick()
        if self.session.motion_active and (self.session.paused or not self.session.active):
            self.latch_fault("Motion interrupted by game pause or expiry")
        if self.session.active and not self.session.paused:
            self.session.maybe_search()
        s=self.session
        if self.game_hold_until and (time.monotonic()>=self.game_hold_until or s.paused or not s.active
                                     or self.calibrated_motion.estimated_xy is None):
            self.stop_motion()
        if (self.auto_confirmed and s.automated_movement and s.active and not s.paused and s.computer_move
                and not self.motion_job and not self.job and not self.stop_job and s.synchronized()
                and not s.restore and not s.ambiguous and s.computer_action()['automatic_eligible']
                and self.auto_attempt!=(s.generation,s.game.fen(),s.computer_move)
                and self.automatic_movement_readiness()['ready']):
            self.handle(dict(cmd='execute_computer',move=s.computer_move,hardware_confirmed=True))
        self.session.refresh_computer_feedback(allowed=not (
            self.fault or self.led_diagnostics.owned or self.motor_diagnostics.owned
            or (self.motion_job is not None and not (self.motion_context and len(self.motion_context)>3 and self.motion_context[3]=='plan'))
            or self.session.motion_active))
        self.feedback_update()
        self.led_diagnostics.update(self.link, normal_busy=self.led_job is not None)
        self.advance_motor_entry()
        was_motor_owned = self.motor_diagnostics.owned
        self.motor_diagnostics.update(self.link)
        if was_motor_owned and not self.motor_diagnostics.owned:
            # 同一 USB 连接继续用；退出后丢弃旧灯光缓存。
            self.led_sent = None
            self.board_status = {}
            self.last_poll = -10.0
            self.setup_leds.release_to_diagnostic()


    def state(self):
        # 诊断页面复用同一串口，不另开连接，也不会驱动电机或修改局面。
        state = self.session.state()
        state['calibrated_motion']=self.calibrated_motion.state()
        state["setup_leds"] = dict(self.setup_leds.state(), page_enabled=self.setup_page,
                                   blocked_reason=self.setup_led_reason)
        age = None if self.session.board_at is None else max(0, round((self.now() - self.session.board_at) * 1000))
        state.update({"type": "state", "board_connected": self.link is not None,
                      "board_known": self.session.fresh(),
                      "board": f"{self.session.mask:016X}" if self.session.mask is not None and self.session.fresh() else None,
                      "board_age_ms": age, "port": self.port, "ports": self.available_ports,
                      "usb_busy": self.job is not None, "check_pending": self.check_after is not None,
                      "fault": self.fault, "error": self.notice,
                      "automatic_motion_enabled": self.automatic_motion,
                      "motion_busy": self.motion_job is not None,
                      "led_feedback_pending": self.led_job is not None,
                      "engine_error": self.session.hint_error})
        readiness = self.automatic_movement_readiness()
        state.update({"automated_movement_ready": readiness["ready"],
                      "automated_movement_readiness": readiness,
                      "automated_movement_status": self.movement_status(readiness),
                      "motion_setting_locked": self.session.motion_active or self.motion_job is not None or
                                               bool(self.stop_job and not self.stop_job.done())})
        state["motor_page"] = self.motor_page
        state["setup_session"] = self.setup_session
        state["motor_test_blocked_reason"] = self.motor_entry_reason()
        state["motor_diagnostics"] = self.motor_diagnostics.state()
        if self.motor_entry_error and not self.motor_diagnostics.owned:
            state["motor_diagnostics"]["message"] = self.motor_entry_error
        state["led_diagnostics"] = self.led_diagnostics.state()
        state["position_presets"] = PRESETS
        expected = None
        if self.session.game:
            from board_game import occupancy, fen_board
            expected = occupancy(fen_board(self.session.game.fen()))
        state.update({"expected_board": f"{expected:016X}" if expected is not None else None,
                      "debounce_records": self.debounce_records,
                      "debounce_error": self.debounce_error,
                      "board_status": self.board_status, "scan_timing": self.scan_timing,
                      "scan_round_trip_ms": self.scan_round_trip_ms,
                      "sensor_rows": self.sensor_rows if self.session.fresh() else {},
                      "diagnostic_error": self.diagnostic_error})
        return state

    # 读取电机和脉冲进度。
    def movement_status(self, readiness):
        s=self.session
        if self.movement_stage and (self.motion_job or not s.computer_move or self.movement_move==s.computer_move):
            elapsed=time.monotonic()-self.movement_started if self.motion_job else self.movement_elapsed
            return f'{self.movement_move}  {elapsed:.1f}s  {self.movement_stage}'
        if not s.automated_movement: return 'Manual execution.'
        prefix=(s.computer_move+'  ') if s.computer_move else ''
        if s.computer_move and not s.computer_action()['automatic_eligible']:
            return prefix+'Manual placement required for this move.'
        if readiness.get('can_reference') and not readiness['ready']:
            return prefix+'Align at a known square. Open Computer move to confirm reference.'
        return prefix+readiness['reason']

    # 断连后清理连接，保留未解决故障。
    def controller_lost(self):
        self.motor_page = self.setup_session = False
        self.setup_page = False
        self.refresh_setup_feedback()
        self.motor_diagnostics.stop(self.link, exit_mode=True)
        self.led_diagnostics.stop(exit_mode=True)
        if self.session.motion_active or self.motion_job or self.game_hold_until:
            self.latch_fault("UI disconnected during motion")
        if self.session.active and not self.session.paused:
            self.session.tick_clock_only()
            self.session.pause("UI disconnected. Reconnect and resume when ready.")

    # 停止任务，释放资源。
    def close(self):
        self.motor_diagnostics.close(self.link)
        self.stop_motion()
        diagnostic_owned = self.led_diagnostics.owned
        if self.setup_leds.owned and not diagnostic_owned:
            # Drain the sole in-flight request before final clear, using the same
            # executor/connection. A failed/disconnected clear is not success.
            try:
                if self.led_job is not None:
                    self.led_job.result()
                if self.link is None:
                    raise ValueError("Board disconnected; setup LED clear unverified")
                link = self.link
                reply = self.led_io.submit(lambda: link.request("LED_CLEAR", timeout=0.4)).result()
                if reply.kind != "ACK":
                    raise ValueError("Setup LED clear not acknowledged")
                self.setup_leds.update(link)
                self.setup_leds.acknowledge("LED_CLEAR")
            except Exception as exc:
                self.setup_leds.failed()
                print(f"Setup LEDs: final clear unverified: {exc}", flush=True)
        if diagnostic_owned and self.led_job is not None:
            try:
                self.led_job.result()  # Drain older normal feedback before the final diagnostic clear.
            except Exception:
                pass
        self.led_diagnostics.close(self.link)
        if diagnostic_owned:
            print("LED diagnostics: " + self.led_diagnostics.message, flush=True)
        self.motion_io.shutdown(wait=True, cancel_futures=True)
        self.stop_io.shutdown(wait=True, cancel_futures=True)
        self.led_io.shutdown(wait=True, cancel_futures=True)
        self.io.shutdown(wait=True, cancel_futures=True)
        if self.job and self.job_kind == "connect":
            try:
                self.job.result().close()
            except Exception:
                pass
        if self.link:
            self.link.close()
        self.session.close()


class Server:
    # 一个本机控制端连接一个服务，统一管理串口和对局。
    def __init__(self, path, database=None):
        self.path = Path(path)
        if len(os.fsencode(path)) >= 100:
            raise ValueError("Unix socket path is too long")
        self.path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        self.lock = open(str(path) + ".lock", "a")
        fcntl.flock(self.lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        self.path.unlink(missing_ok=True)
        self.listener = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.listener.bind(str(path))
        os.chmod(path, 0o600)
        self.listener.listen(1)
        self.listener.setblocking(False)
        self.selector = selectors.DefaultSelector()
        self.selector.register(self.listener, selectors.EVENT_READ)
        self.client = None
        self.incoming = bytearray()
        self.outgoing = bytearray()
        self.store = GameStore(database)
        self.store.interrupt_previous()  # 开机先把上次没下完的对局标成中断
        self.core = UiCore(self.store)
        self.running = True
        self.last_state = -10.0

    # 把 JSON 回复排队发给界面。
    def send(self, message):
        if not self.client:
            return
        self.outgoing.extend((json.dumps(message, ensure_ascii=True, separators=(",", ":")) + "\n").encode())
        if len(self.outgoing) > 131072:
            self.drop()

    # 关闭断开的界面连接。
    def drop(self):
        if self.client:
            self.selector.unregister(self.client)
            self.client.close()
            self.client = None
            self.core.controller_lost()
        self.incoming.clear()
        self.outgoing.clear()

    def run(self):
        # 按换行拆分 JSON 请求，更新后台，并持续发送状态。
        while self.running:
            # ① 看 socket 有没有新连接或新数据，最多等 5 ms
            for key, _ in self.selector.select(0.005):
                if key.fileobj is self.listener:
                    client, _ = self.listener.accept()
                    client.setblocking(False)  # 非阻塞：读写都不会卡住主循环
                    if self.client:  # 只允许一个界面连接，多余的直接关闭
                        client.close()
                    else:
                        self.client = client
                        self.selector.register(client, selectors.EVENT_READ)
                        self.send(self.core.state())
                else:
                    try:
                        chunk = self.client.recv(4096)
                        if not chunk:
                            self.drop()
                            continue
                        self.incoming.extend(chunk)
                        if len(self.incoming) > 16384:  # 超过 16 KB 还没有换行：视为异常，断开
                            self.drop()
                            continue
                        # ② 按换行切出每条 JSON 命令，交给 handle()
                        while b"\n" in self.incoming:
                            line, _, tail = self.incoming.partition(b"\n")
                            self.incoming[:] = tail
                            try:
                                request = json.loads(line)
                                if not isinstance(request, dict):
                                    raise ValueError("Expected a command object")
                                reply = self.core.handle(request)
                                if reply:
                                    self.send(reply)
                            except (ValueError, TypeError, OSError, RuntimeError) as exc:
                                self.core.notice = str(exc)
                            except Exception as exc:
                                self.core.notice = f"Operation failed: {type(exc).__name__}: {exc}"
                            self.send(self.core.state())
                    except (ConnectionError, OSError):
                        self.drop()
            board_generation = self.core.session.board_generation
            try:
                self.core.update()  # ③ 推进后台：取 MCU 事件、查小帮手结果、走时钟
            except Exception as exc:
                self.core.notice = f"Service error: {type(exc).__name__}: {exc}"
            # Push sensor changes immediately; clocks/status target a 20 Hz refresh.
            # ④ 棋盘一变立刻推状态，否则每 50 ms（20 Hz）推一次
            if self.core.session.board_generation != board_generation or self.now() - self.last_state >= 0.05:
                self.send(self.core.state())
                self.last_state = self.now()
            if self.client and self.outgoing:
                try:
                    sent = self.client.send(self.outgoing)  # 能发多少发多少，剩下的下一轮再发
                    del self.outgoing[:sent]
                except BlockingIOError:
                    pass
                except (ConnectionError, OSError):
                    self.drop()

    # 读取不受系统校时影响的时钟。
    @staticmethod
    def now():
        return time.monotonic()

    # 停止任务，释放资源。
    def close(self):
        self.drop()
        self.core.close()
        self.store.close()
        self.selector.close()
        self.listener.close()
        self.path.unlink(missing_ok=True)
        self.lock.close()


# 读取参数，启动程序。
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--socket", type=Path, default=socket_path())
    parser.add_argument("--database")
    args = parser.parse_args()
    server = Server(args.socket, args.database)
    # 收到退出信号时，让主循环停下来。
    def stop(*_):
        server.running = False
    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    try:
        server.run()
    finally:
        server.close()


if __name__ == "__main__":
    main()
