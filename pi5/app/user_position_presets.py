"""Persistent user positions, independent of game records and tracked source.

One small JSON document, validated with the production FEN API, atomically
replaced under a file lock. Corrupt input is preserved and mutations are blocked.
"""
# 保存用户自己的布局。
from contextlib import contextmanager
import fcntl
import json
import os
from pathlib import Path
import re
import tempfile
import uuid

from position_presets import PRESETS, validate_position
from board_game import fen_board

MAX_PRESETS = 256
MAX_FILE_BYTES = 256 * 1024
NAME_LIMIT = 24


# 整理预设列表上的说明。
def preset_details(preset, builtin=False):
    return dict(preset, builtin=builtin, piece_count=len(fen_board(preset['fen'])),
                starting_player=preset['fen'].split()[1])


class PresetStorageError(ValueError):
    pass


class UserPositionPresets:
    # 准备初始状态。
    def __init__(self, path):
        self.path = Path(path)
        self.error = ''
        self.items = []
        self.reload()

    # 检查预设名字是否有效。
    @staticmethod
    def name(value):
        if not isinstance(value, str):
            raise ValueError('Enter a preset name')
        value = value.strip()
        if not 1 <= len(value) <= NAME_LIMIT or any(ord(c) < 32 or ord(c) > 126 for c in value):
            raise ValueError('Use 1-24 printable English letters, numbers or punctuation')
        return value

    # 读取预设，文件坏了就报错。
    def _read(self):
        try:
            with self.path.open('rb') as source:
                raw = source.read(MAX_FILE_BYTES + 1)
        except FileNotFoundError:
            return []
        if len(raw) > MAX_FILE_BYTES:
            raise ValueError('Preset file exceeds the supported size')
        data = json.loads(raw)
        if (not isinstance(data, dict) or set(data) != {'version', 'presets'} or
                type(data['version']) is not int or data['version'] != 1 or
                not isinstance(data['presets'], list) or len(data['presets']) > MAX_PRESETS):
            raise ValueError('Unsupported preset file format')
        names = {p['name'].casefold() for p in PRESETS}
        ids = set()
        result = []
        for p in data['presets']:
            if not isinstance(p, dict) or set(p) != {'id', 'name', 'fen'}:
                raise ValueError('Invalid saved preset entry')
            if not isinstance(p['id'], str) or not re.fullmatch(r'user-[0-9a-f]{32}', p['id']) or p['id'] in ids:
                raise ValueError('Invalid or duplicate saved preset ID')
            name = self.name(p['name'])
            if name.casefold() in names:
                raise ValueError('Duplicate saved preset name')
            if not isinstance(p['fen'], str):
                raise ValueError('Saved preset requires a complete FEN string')
            fen = validate_position(p['fen'])['fen']
            ids.add(p['id']); names.add(name.casefold())
            result.append(dict(id=p['id'], name=name, fen=fen))
        return result

    # 重新读取配置，保留错误提示。
    def reload(self):
        try:
            self.items = self._read()
            self.error = ''
        except (OSError, ValueError, RuntimeError, UnicodeError) as exc:
            self.items = []
            self.error = f'Cannot read My Presets: {exc}. The original file is unchanged; restore a valid backup before saving.'
        return not self.error

    # 按分类和页码取预设。
    def page(self, section='builtin', offset=0):
        if section not in {'builtin', 'user'} or type(offset) is not int or offset < 0:
            raise ValueError('Invalid preset library page')
        self.reload()
        rows = PRESETS if section == 'builtin' else self.items
        offset = min(offset, (len(rows)-1)//4*4) if rows else 0
        return dict(section=section, offset=offset, total=len(rows), storage_error=self.error,
                    presets=[preset_details(p, section == 'builtin') for p in rows[offset:offset+4]])

    # 锁住预设文件，避免同时覆盖。
    @contextmanager
    def _locked(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.with_suffix(self.path.suffix + '.lock').open('a') as lock:
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
            try:
                if not self.reload():
                    raise PresetStorageError(self.error)
                yield
            finally:
                fcntl.flock(lock.fileno(), fcntl.LOCK_UN)

    # 写完临时文件，再替换旧预设。
    def _write(self, items):
        temporary = None
        replaced = False
        try:
            fd, temporary = tempfile.mkstemp(prefix='.position-presets-', suffix='.tmp', dir=self.path.parent)
            with os.fdopen(fd, 'w', encoding='utf-8') as target:
                json.dump({'version': 1, 'presets': items}, target, ensure_ascii=True, indent=2)
                target.write('\n')
                target.flush()
                os.fsync(target.fileno())
            os.replace(temporary, self.path)
            temporary = None
            replaced = True
            # Persist the directory entry as well as the file on normal local filesystems.
            directory = os.open(self.path.parent, os.O_RDONLY | getattr(os, 'O_DIRECTORY', 0))
            try:
                os.fsync(directory)
            finally:
                os.close(directory)
            self.items, self.error = items, ''
        except OSError as exc:
            self.reload()
            detail = 'File was replaced, but durability could not be confirmed' if replaced else 'Previous presets were not replaced'
            raise PresetStorageError(f'Preset write failed: {exc}. {detail}.') from exc
        finally:
            if temporary is not None:
                try:
                    os.unlink(temporary)
                except OSError:
                    pass

    # 检查预设有没有重名。
    def _unique(self, name, excluding=None):
        if any(p['name'].casefold() == name.casefold() for p in PRESETS) or any(
                p['name'].casefold() == name.casefold() and p['id'] != excluding for p in self.items):
            raise ValueError('A preset with this name already exists. Choose another name; presets are never overwritten.')

    # 按 ID 找用户预设。
    def _user(self, ident):
        if any(p['id'] == ident for p in PRESETS):
            raise ValueError('Built-in presets cannot be renamed, deleted or overwritten')
        for p in self.items:
            if p['id'] == ident:
                return p
        raise ValueError('Saved preset no longer exists; reopen My Presets')

    # 保存布局，分配预设 ID。
    def save(self, name, fen):
        name = self.name(name)
        if not isinstance(fen, str):
            raise ValueError('Enter a complete six-field FEN position')
        fen = validate_position(fen)['fen']  # No occupancy, GameSession mutation or game record write.
        with self._locked():
            self._unique(name)
            if len(self.items) >= MAX_PRESETS:
                raise ValueError('My Presets is full (256 positions); delete an unused preset first')
            p = dict(id='user-' + uuid.uuid4().hex, name=name, fen=fen)
            self._write(self.items + [p])
        return p

    # 只改名字，保留原 ID。
    def rename(self, ident, name):
        name = self.name(name)
        with self._locked():
            old = self._user(ident)
            self._unique(name, ident)
            new = dict(old, name=name)
            self._write([new if p['id'] == ident else p for p in self.items])
        return new

    # 删除用户预设，不改正式棋局。
    def delete(self, ident, confirmed=False):
        if confirmed is not True:
            raise ValueError('Confirm deletion of this preset first')
        with self._locked():
            old = self._user(ident)
            self._write([p for p in self.items if p['id'] != ident])
        return old
