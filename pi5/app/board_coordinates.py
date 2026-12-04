"""UI board coordinates: a1 bottom-left; legacy MCU row 1 is at the top.

Only the protocol boundary is relabelled. Chess rules, FEN and records always
use standard chess coordinates. Applying the conversion twice restores input.
"""
# 在 USB 边界统一转换棋盘坐标。
from dataclasses import replace
import re


def rank_mask(mask):
    # 每行八个位保持原顺序，只交换上下八行。
    return int.from_bytes(mask.to_bytes(8, 'little'), 'big')


# 把消息里的格子名换成对应坐标。
def square_names(text):
    return re.sub(r'(?<![a-z0-9])[a-h][1-8](?:[a-h][1-8][qrbn]?)?(?![a-z0-9])',
                  lambda m: ''.join(str(9-int(c)) if c in '12345678' else c for c in m[0]), text)


# 发给 MCU 前，先转换坐标。
def wire_command(command):
    parts = command.split()
    if parts and parts[0] == 'GUIDE' and len(parts) == 2:
        return f'GUIDE {rank_mask(int(parts[1], 16)):016X}'
    if parts and parts[0] in {'MARK', 'LED', 'MOVE', 'GOTO'}:
        return square_names(command)
    return command


# 收到 MCU 数据后，换回棋盘坐标。
def logical_frame(frame):
    payload = frame.payload
    if frame.kind in {'BOARD', 'RAW'} and re.fullmatch(r'[0-9a-fA-F]{16}', payload):
        payload = f'{rank_mask(int(payload,16)):016X}'
    elif frame.kind in {'SNAPSHOT', 'SENSOR', 'SENSOR_RAW', 'DBSCAN'}:
        payload = re.sub(r'\b(occupy|raw|stable)=([0-9a-fA-F]{16})\b',
                         lambda m: f'{m[1]}={rank_mask(int(m[2],16)):016X}', payload)
    elif frame.kind in {'EVENT', 'ACK', 'DONE'}:
        payload = square_names(payload)
    return replace(frame, payload=payload)


class _LogicalEvents:
    # 准备初始状态。
    def __init__(self, events):
        self.events = events

    # 取出已有事件，不等待。
    def get_nowait(self):
        return logical_frame(self.events.get_nowait())


class BoardCoordinateLink:
    """Single adapter for sensing, fresh snapshots, feedback and motion squares."""
    # 准备初始状态。
    def __init__(self, link):
        self.link = link
        self.events = _LogicalEvents(link.events)

    # 发请求，等对应编号的回复。
    def request(self, command, **kwargs):
        return logical_frame(self.link.request(wire_command(command), **kwargs))

    # 其他属性继续用原连接的。
    def __getattr__(self, name):
        return getattr(self.link, name)
