"""UI board coordinates: a1 bottom-left; legacy MCU row 1 is at the top.

Only the protocol boundary is relabelled. Chess rules, FEN and records always
use standard chess coordinates. Applying the conversion twice restores input.
"""
from dataclasses import replace
import re


def rank_mask(mask):
    # 每行八个位保持原顺序，只交换上下八行。
    return int.from_bytes(mask.to_bytes(8, 'little'), 'big')


def square_names(text):
    return re.sub(r'(?<![a-z0-9])[a-h][1-8](?:[a-h][1-8][qrbn]?)?(?![a-z0-9])',
                  lambda m: ''.join(str(9-int(c)) if c in '12345678' else c for c in m[0]), text)


def wire_command(command):
    parts = command.split()
    if parts and parts[0] == 'GUIDE' and len(parts) == 2:
        return f'GUIDE {rank_mask(int(parts[1], 16)):016X}'
    if parts and parts[0] in {'MARK', 'LED', 'MOVE', 'GOTO'}:
        return square_names(command)
    return command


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
    def __init__(self, events):
        self.events = events

    def get_nowait(self):
        return logical_frame(self.events.get_nowait())


class BoardCoordinateLink:
    """Single adapter for sensing, fresh snapshots, feedback and motion squares."""
    def __init__(self, link):
        self.link = link
        self.events = _LogicalEvents(link.events)

    def request(self, command, **kwargs):
        return logical_frame(self.link.request(wire_command(command), **kwargs))

    def __getattr__(self, name):
        return getattr(self.link, name)
