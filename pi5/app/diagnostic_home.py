"""Estimated open-loop home; never substitutes for a physical position sensor."""
import time
from ui_hardware import values


class DiagnosticHome:
    def __init__(self):
        self.reference = None
        self.status = 'Idle'
        self.duration = None

    def invalidate(self):
        self.reference = None

    def read(self, link, timeout=.6):
        try:
            frame = link.request('MTEST_POSITION', timeout=timeout)
            row = values(frame)
            if row.get('fault') == 'HOMING_TIMEOUT': raise TimeoutError('Homing Timeout')
            if frame.kind != 'STATUS' or row['busy'] != '0' or row['failed'] != '0':
                raise ValueError('Stationary reliable executed counts required')
            result = (int(row['a']), int(row['b']), row['boot'], row['generation'])
            if self.reference and result[2:] != self.reference[2:]:
                self.invalidate()
            return result
        except BaseException:
            self.invalidate()
            raise

    def register(self, link):
        self.reference = self.read(link)
        self.status = 'Home Set (estimated)'

    def run(self, link, cancelled, now=time.monotonic, *, maximum=10000):
        started = now()
        deadline = started + 30
        self.status = 'Homing'
        def request(command, wait_done=False):
            remaining = deadline - now()
            if remaining <= 0:
                raise TimeoutError('Homing Timeout')
            if cancelled.is_set():
                raise ValueError('Homing Stopped')
            return link.request(command, timeout=min(remaining, 30 if wait_done else .6), wait_done=wait_done)
        try:
            if isinstance(maximum,bool) or not isinstance(maximum,int) or not 1<=maximum<=65535:
                raise ValueError('Invalid homing maximum rate')
            maximum=min(maximum,10000)  # Preserve the existing coordinated-motion limit.
            start=min(3000,maximum)
            if self.reference is None:
                raise ValueError('Set Home required')
            target = self.reference
            request('MAGNET OFF')
            request(f'MTEST_BUDGET {max(1,int((deadline-now())*1000))}')
            while True:
                remaining = deadline - now()
                if remaining <= 0: raise TimeoutError('Homing Timeout')
                current = self.read(link, min(.6, remaining))
                if self.reference is None or current[2:] != target[2:]:
                    raise ValueError('Home Reference Invalid; Set Home required')
                delta = [target[i] - current[i] for i in range(2)]
                if not any(delta):
                    if cancelled.is_set(): raise ValueError('Homing Stopped')
                    if now() >= deadline: raise TimeoutError('Homing Timeout')
                    self.duration = now() - started
                    self.status = 'Homing Completed'
                    return dict(completed=True, operation='home', response=self.status)
                # Proportional bounded segments preserve simultaneous A/B return.
                bound=min(32768,start*28)
                count = max(1, (max(map(abs, delta)) + bound-1) // bound)
                steps = [int(v / count) for v in delta]
                request('ARM')
                reply = request(f'MTEST_RETURN {steps[0]} {steps[1]} {start} {maximum} 4800 0 CONFIRM16', True)
                if reply.kind != 'DONE': raise ValueError('Missing homing completion')
        except BaseException as exc:
            self.duration = now() - started
            self.status = 'Homing Timeout' if isinstance(exc, TimeoutError) or 'HOMING_TIMEOUT' in str(exc) else 'Homing Stopped' if cancelled.is_set() else str(exc)
            if not cancelled.is_set(): self.invalidate()
            raise
        finally:
            try:
                link.request('STOP', timeout=.6)
            except BaseException:
                self.invalidate()
                self.status = 'Homing shutdown unverified'
                raise
            if self.status == 'Homing Completed':
                self.duration = now() - started
                if now() >= deadline:
                    self.status = 'Homing Timeout'
                    self.invalidate()
                    raise TimeoutError(self.status)
