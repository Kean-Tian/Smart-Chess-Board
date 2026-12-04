"""Pi-side USB client. This module never opens Raspberry Pi GPIO lines."""
# 管理串口收发、请求编号和心跳。
from __future__ import annotations

import os
import queue
import secrets
import select
import sys
import threading
import time
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Frame:
    kind: str
    request_id: int | None
    payload: str
    received_at: float = field(default_factory=time.monotonic, compare=False, repr=False)


# Decode one MCU protocol line into a reply or an unsolicited event.
# 把 MCU 消息拆成类型、编号和内容。
def parse_frame(line: str) -> Frame:
    parts = line.strip().split(maxsplit=2)
    if not parts:
        raise ValueError("Empty frame")
    kind = parts[0]
    if kind in {"ACK", "ERR", "DONE", "STATUS", "TIMING", "PLATFORM", "SNAPSHOT"}:
        if len(parts) < 3 or not parts[1].isdigit():
            raise ValueError("Malformed reply")
        return Frame(kind, int(parts[1]), parts[2])
    if kind in {"BOARD", "RAW"}:
        if len(parts) != 2 or len(parts[1]) != 16:
            raise ValueError("Malformed occupancy frame")
        int(parts[1], 16)
        return Frame(kind, None, parts[1])
    if kind in {"EVENT", "FAULT", "HELLO", "SENSOR", "SENSOR_RAW", "DBSCAN"}:
        return Frame(kind, None, line.strip()[len(kind):].strip())
    raise ValueError("Unknown frame")


# Convert the wire mask to readable logical squares; this does not calibrate physical orientation.
# 把占用数据换成易读的格子名。
def format_occupancy(payload: str) -> str:
    if len(payload) != 16 or any(ch not in "0123456789abcdefABCDEF" for ch in payload):
        raise ValueError("Invalid occupancy mask")
    mask = int(payload, 16)
    if mask == 0:
        return "Empty"
    if mask == (1 << 64) - 1:
        return "All 64 squares"
    return ", ".join(f"{chr(ord('a') + square % 8)}{square // 8 + 1}"
                     for square in range(64) if mask & (1 << square))


# 清掉终端输入里的控制字符。
def normalize_terminal_command(line: str) -> str:
    """Accept lowercase command names, but never send terminal escape bytes."""
    if any((ord(ch) < 32 and ch != '\t') or ord(ch) > 126 for ch in line):
        raise ValueError("Input contains Esc/control characters or non-ASCII text. "
                         "Press Ctrl+U and retype SCAN using plain text.")
    parts = line.split()
    return " ".join([parts[0].upper(), *parts[1:]]) if parts else ""


# Format replies and sensor events for the terminal without changing the wire protocol.
# 把 MCU 回复整理成可读文字。
def format_frame(frame: Frame) -> str:
    if frame.kind in {"BOARD", "RAW"}:
        try:
            label = "BOARD" if frame.kind == "BOARD" else "RAW (before debounce)"
            return f"{label} | OCCUPY={format_occupancy(frame.payload)}"
        except ValueError:
            pass
    if frame.kind in {"SENSOR", "SENSOR_RAW"}:
        try:
            fields = dict(token.split("=", 1) for token in frame.payload.split())
            pins = [fields[name].split(":", 1) for name in ("A0", "A1", "A2")]
            gpio = ",".join(pin for pin, _ in pins)
            levels = "".join(level for _, level in pins)
            prefix = "RAW (before debounce) | " if frame.kind == "SENSOR_RAW" else ""
            return (f"{prefix}MUX(A2,A1,A0)={fields['mux']} [GPIO{gpio}={levels}] | "
                    f"INPUTS(DIG_OUT1..8)={fields['inputs']} | "
                    f"OCCUPY={format_occupancy(fields['occupy'])} | frame={fields['frame']}")
        except (ValueError, KeyError):
            pass
    if frame.kind == "ACK":
        return f"ACK | Request ID={frame.request_id} | Command={frame.payload}"
    if frame.kind == "DONE":
        return f"Motion pulses completed | Request ID={frame.request_id} | Details={frame.payload}"
    if frame.kind in {"STATUS", "TIMING", "PLATFORM"}:
        return f"{frame.kind} | Request ID={frame.request_id} | {frame.payload}"
    if frame.kind == "EVENT":
        return f"Board event | {frame.payload}"
    if frame.kind == "HELLO":
        return f"Board startup | Board ID and protocol version={frame.payload}"
    if frame.kind in {"ERR", "FAULT"}:
        label = "Command error" if frame.kind == "ERR" else "Device fault"
        return f"{label} | Reason code={frame.payload}"
    return f"Message type={frame.kind} | Payload={frame.payload}"


# 分别显示扫描、消抖和往返时间。
def format_scan_timing(frame: Frame, reply_ms: float) -> str:
    """Format MCU frame statistics separately from the host SCAN round trip."""
    if frame.kind != "TIMING":
        raise ValueError("Expected a TIMING reply")
    fields = dict(token.split("=", 1) for token in frame.payload.split())
    values = {name: int(fields[name])
              for name in ("frame_us", "max_us", "debounce_us", "misses")}
    if any(value < 0 for value in values.values()):
        raise ValueError("Negative timing counter")

    # 把微秒计数显示成毫秒文字。
    def milliseconds(name):
        return f"{values[name] / 1000:.3f} ms" if values[name] else "not recorded yet"

    return (f"SCAN timing | Last full-board period={milliseconds('frame_us')} | "
            f"Maximum period={milliseconds('max_us')}\n"
            f"Latency | Debounce confirmation={milliseconds('debounce_us')} | "
            f"SCAN round trip={reply_ms:.3f} ms | Scan overruns={values['misses']}")


# 打印这次扫描的计时结果。
def print_scan_report(link):
    """Query the cached board, then query existing MCU timing diagnostics.

    The host duration ends at SCAN ACK and excludes the separate TIMING request.
    It includes OS/USB/UART/MCU queueing; it is not physical detection latency.
    """
    started = time.monotonic()
    reply = link.request("SCAN")
    reply_ms = (time.monotonic() - started) * 1000
    print(format_frame(reply), flush=True)
    try:
        timing = link.request("TIMING")
        print(format_scan_timing(timing, reply_ms), flush=True)
    except (DeviceError, TimeoutError, ValueError, KeyError) as exc:
        # A failed timing query must not replace an already successful SCAN.
        print(f"SCAN round trip={reply_ms:.3f} ms | Scan statistics unavailable: {exc}", flush=True)


class DeviceError(RuntimeError):
    pass


class ScbLink:
    """One reader owns the serial port; replies are correlated by request ID.

    Motion is never retried automatically. Timeout sends STOP and raises.
    A heartbeat maintains the MCU watchdog, but never arms the motors itself.
    """

    # Start serial reception, check PING, then start the background heartbeat.
    # 准备初始状态。
    def __init__(self, serial_port):
        self.serial = serial_port
        self.events = queue.Queue(maxsize=128)  # MCU 主动发的事件，最多存 128 条，满了丢最旧的
        self.board: int | None = None
        self._stop = threading.Event()
        self._lock = threading.Lock()
        self._write_lock = threading.Lock()
        self._pending = {}  # 请求编号 → 回信箱（每个请求一个 Queue）
        self._counter = secrets.randbelow(1_000_000_000) + 1  # 编号从随机数开始，重连后不会和旧回复混淆
        self._motion_log=os.environ.get("SCB_MOTION_LOG")=="1"
        self._failure: Exception | None = None
        # 两个后台线程：一个专门收消息，一个专门发心跳
        self._reader = threading.Thread(target=self._read_loop, daemon=True)
        self._heartbeat = threading.Thread(target=self._heartbeat_loop, daemon=True)
        self._reader.start()
        try:
            # USB 打开时板子可能仍在启动；只重试无副作用的 PING，不重发运动命令。
            for attempt in range(3):
                try:
                    self.request("PING", timeout=3)
                    break
                except TimeoutError:
                    if attempt == 2:
                        raise
                    time.sleep(0.25)
        except Exception:
            self.close()
            raise
        self._heartbeat.start()  # 确认 MCU 能回答 PING 之后才开始心跳

    # 打开串口，开始接收消息。
    @classmethod
    # Open the USB-UART port at 115200 baud and allow reset transients to settle.
    def open(cls, port="/dev/ttyACM0", *, exclusive=False):
        import serial  # pyserial is required only for a real connection.
        # Native S3 USB Serial/JTAG uses GPIO19/20. Keep control lines
        # inactive before opening and allow enumeration/reset transients to settle.
        device = serial.Serial(baudrate=115200, timeout=0.1, write_timeout=1)
        if exclusive:
            device.exclusive = True
        device.dtr = False
        device.rts = False
        device.port = port
        try:
            device.open()
            time.sleep(1.0)
            device.reset_input_buffer()
            return cls(device)
        except BaseException:
            device.close()
            raise

    # Send one ASCII command line with a request ID; serialize concurrent writes.
    # 给命令加上请求编号，检查后写入串口。
    def _write(self, command, request_id):
        if not command or any((ord(ch) < 32 and ch != '\t') or ord(ch) > 126
                              for ch in command):
            raise ValueError("Command must be one printable ASCII line; no Esc/control characters")
        payload = f"@{request_id} {command}\n".encode("ascii")  # 加上 @编号，MCU 回复时会原样带回
        if len(payload) > 127:  # MCU 一行最多收 127 字节
            raise ValueError("Command too long")
        with self._write_lock:  # 多个线程都会发命令：加锁，保证一行不会被别的内容插进来
            if self._failure:
                raise DeviceError(str(self._failure))
            if self.serial.write(payload) != len(payload):
                raise DeviceError("Incomplete serial write")

        if self._motion_log and command.split()[0] in {"ARM","STOP","HOME","SNAPSHOT","MAGNET","MAGNET_PULSE","MOTOR_TEST","MOTION_BEGIN","MOTION_END","MOTOR_COORD","MOTOR_REFERENCE","MOTOR_ENABLE","MARK"}:
            print(f'{time.time():.3f} TX @{request_id} {command}',flush=True)

    # 生成下一条请求编号。
    def _next_id(self):
        with self._lock:
            self._counter = self._counter % 2_000_000_000 + 1
            return self._counter

    # 发送消息，不单独等待回复。
    def _fire(self, command):
        self._write(command, self._next_id())

    # Reassemble serial lines, match replies by ID and queue asynchronous board events.
    # 持续收消息，分发回复和主动事件。
    def _read_loop(self):
        # Serial timeouts may split lines. Preserve fragments until newline.
        fragment = bytearray()
        discard = False
        try:
            while not self._stop.is_set():
                # Block for one byte, then drain only bytes already buffered. Small
                # BOARD/reply lines must not wait for a 256-byte read to time out.
                waiting = getattr(self.serial, "in_waiting", 0)
                chunk = self.serial.read(min(256, max(1, waiting)))  # 至少等 1 字节（最多 0.1 s），再把已到的全部取走
                for byte in chunk:
                    if byte != 10:
                        if not discard:
                            fragment.append(byte)
                            if len(fragment) > 512:  # 一行太长：丢弃到下一个换行
                                fragment.clear()
                                discard = True
                        continue
                    if discard:
                        discard = False
                        continue
                    try:
                        frame = parse_frame(fragment.decode("ascii"))  # 解析成 Frame（类型、编号、内容）
                    except (ValueError, UnicodeError):
                        fragment.clear()
                        continue
                    fragment.clear()
                    if self._motion_log and frame.kind in {"DONE","ERR","FAULT","SNAPSHOT"}:
                        print(f'{time.time():.3f} RX {frame.kind} {frame.request_id} {frame.payload}',flush=True)
                    # 有编号 = 某个请求的回复：投进对应的回信箱
                    if frame.request_id is not None:
                        with self._lock:
                            pending = self._pending.get(frame.request_id)
                        if pending:
                            pending.put(frame)
                    else:
                        if frame.kind == "BOARD":
                            self.board = int(frame.payload, 16)
                        try:
                            self.events.put_nowait(frame)
                        except queue.Full:  # 队列满：扔掉最旧的一条，保留最新的
                            try:
                                self.events.get_nowait()
                            except queue.Empty:
                                pass
                            self.events.put_nowait(frame)
        except Exception as exc:
            if not self._stop.is_set():
                self._failure = exc
                with self._lock:
                    for pending in self._pending.values():
                        pending.put(Frame("ERR", None, "DISCONNECTED"))  # 串口断了：让所有正在等回复的请求立刻失败

    # Send PING every 0.5 seconds so the MCU can detect a lost control link.
    # 定期发心跳，告诉 MCU 连接还在。
    def _heartbeat_loop(self):
        while not self._stop.wait(0.5):
            try:
                self._fire("PING")
            except Exception as exc:
                self._failure = exc
                return  # MCU independently disarms after its heartbeat timeout.

    # Wait for this command reply; on timeout send STOP without replaying motion.
    # 发请求，等对应编号的回复。
    def request(self, command, timeout=2.0, wait_done=False):
        request_id = self._next_id()
        pending = queue.Queue()  # 这个请求专用的回信箱
        with self._lock:
            self._pending[request_id] = pending
        try:
            self._write(command, request_id)
            deadline = time.monotonic() + timeout
            while True:
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise queue.Empty
                frame = pending.get(timeout=remaining)  # 只等自己的回信，最多等到截止时间
                if frame.kind == "ERR":
                    raise DeviceError(frame.payload)
                # 运动类请求要等 DONE；普通请求收到 ACK / STATUS 等就返回
                if frame.kind == "DONE" or (not wait_done and frame.kind in {"ACK", "STATUS", "TIMING", "PLATFORM", "SNAPSHOT"}):
                    return frame
        except queue.Empty as exc:
            # Never replay an uncertain movement request.
            try:
                self._fire("STOP")  # 超时：发 STOP，绝不重发原命令（动作可能已执行了一半）
            except Exception:
                pass
            raise TimeoutError(f"MCU reply timed out: {command}") from exc
        finally:
            with self._lock:
                self._pending.pop(request_id, None)

    # Send STOP, finish the background workers and release the serial port.
    # 停止任务，释放资源。
    def close(self):
        if self._stop.is_set():
            return
        try:
            self._fire("STOP")  # 关闭前先让 MCU 停下所有动作
        except Exception:
            pass
        self._stop.set()
        self._reader.join(timeout=0.5)
        if self._heartbeat.is_alive():
            self._heartbeat.join(timeout=0.5)
        self.serial.close()

    # 进入 with 时返回当前对象。
    def __enter__(self):
        return self

    # 离开 with 时释放资源。
    def __exit__(self, *args):
        self.close()


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Smart Chess Board USB terminal")
    parser.add_argument("--port", default="/dev/ttyACM0", help="Actual USB serial port of the PCB")
    args = parser.parse_args()
    with ScbLink.open(args.port) as link:
        print("Connected. Enter STATUS, SCAN, RAW, INPUTS, or quit.")
        print("Magnet placement/removal updates MUX, INPUTS and OCCUPY automatically.")
        print("INPUTS order: DIG_OUT1..8 = GPIO13,14,4,5,11,12,6,7 on PCB V3.")
        print("SCAN shows all 8 MUX rows. OCCUPY uses logical chess coordinates.")
        try:
            print_scan_report(link)
        except (DeviceError, TimeoutError) as exc:
            print(exc)
        print("SCB > ", end="", flush=True)
        while True:
            try:
                # Keep draining sensor events while waiting for a command,
                # instead of hiding placement/lift updates until Enter is pressed.
                if not link.events.empty():
                    print()
                    while not link.events.empty():
                        print(format_frame(link.events.get_nowait()), flush=True)
                    print("SCB > ", end="", flush=True)
                if not select.select([sys.stdin], [], [], 0.05)[0]:
                    continue
                command = normalize_terminal_command(input())
            except (EOFError, KeyboardInterrupt):
                break
            except ValueError as exc:
                print(exc)
                print("SCB > ", end="", flush=True)
                continue
            if command == "QUIT":
                break
            if not command:
                print("SCB > ", end="", flush=True)
                continue
            try:
                if command == "SCAN":
                    print_scan_report(link)
                elif command == "RAW":
                    # Verbose rows are opt-in; automated RAW sampling stays compact.
                    print(format_frame(link.request("RAW TRACE")), flush=True)
                else:
                    is_motion = command.split()[0] in {"MOVE", "GOTO", "JOG"}
                    print(format_frame(link.request(command, timeout=30 if is_motion else 2,
                                                   wait_done=is_motion)))
            except (DeviceError, TimeoutError, ValueError) as exc:
                print(exc)
            print("SCB > ", end="", flush=True)
