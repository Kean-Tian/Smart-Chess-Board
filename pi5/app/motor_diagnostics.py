"""Isolated read-only motor diagnostic framework; actuation remains unavailable.

Reuses UiCore's serial owner, ordinary I/O executor and priority STOP executor.
Authorization records operator intent only, never hardware verification.
"""
from ui_hardware import stopped_status, values


class MotorDiagnostics:
    def __init__(self, io, stop_io):
        self.io, self.stop_io = io, stop_io
        self.owned = self.closing = self.authorized = False
        self.phase, self.message = 'closed', 'Hardware calibration and clearance are unverified.'
        self.status = {}
        self.link = self.job = self.stop_job = None
        self.epoch = 0
        self.safe_acknowledged = False
        self.blocked_reason = ''

    @staticmethod
    def inspect(link):
        safe = stopped_status(link)
        frame = link.request('MOTOR_STATUS', timeout=.6)
        status = values(frame)
        if (frame.kind != 'STATUS' or status.get('required') != '127' or
                not status.get('config', '').isdigit() or not 0 <= int(status['config']) <= 127):
            raise ValueError('Controller calibration status unavailable; reviewed CoreXY firmware is required')
        if any(status.get(key) != '0' for key in ('enabled', 'moving')):
            raise ValueError('Motor outputs are not safely idle')
        return dict(status, position='Unavailable: reference invalid' if status.get('origin') != '1'
                    else 'Estimated only; hardware verification pending', fault=safe['fault'])

    def enter(self, link):
        if self.owned:
            raise ValueError('Exit the current motor diagnostic session first')
        self.epoch += 1
        self.owned, self.closing, self.authorized = True, False, False
        self.phase, self.message = 'checking', 'Reading safe output and calibration status; no actuation.'
        self.link, self.status, self.safe_acknowledged = link, {}, False
        self.blocked_reason = ''
        self.job = (self.epoch, self.io.submit(self.inspect, link))

    def authorize(self, enabled):
        if not self.owned or self.closing or self.phase != 'idle' or not isinstance(enabled, bool):
            raise ValueError('Read safe controller status before authorizing future diagnostics')
        self.authorized = enabled
        self.message = 'Authorization recorded. Hardware and paths remain unverified; actuation is disabled.'

    def stop(self, link=None, *, exit_mode=False):
        if not self.owned:
            return
        self.authorized = False
        self.closing = self.closing or exit_mode
        self.epoch += 1  # Stale read-only completions must not reopen a closing page.
        if self.stop_job:
            return
        target = link or self.link
        self.phase, self.message, self.safe_acknowledged = 'stopping', 'Requesting STOP and safe outputs.', False
        def safe_stop():
            if target is None:
                raise ValueError('Disconnected: physical output state is unknown')
            target.request('STOP', timeout=.6)
            stopped_status(target)
        self.stop_job = self.stop_io.submit(safe_stop)

    def update(self, link):
        if self.owned and link is not self.link and not self.stop_job:
            self.link = link
            self.stop(link, exit_mode=True)
        if self.job and self.job[1].done():
            epoch, job = self.job; self.job = None
            try:
                status = job.result()
                if epoch == self.epoch and not self.closing:
                    self.status, self.phase, self.safe_acknowledged = status, 'idle', True
                    self.message = 'Not ready: measured calibration, hardware and path verification are required.'
            except Exception as exc:
                if epoch == self.epoch:
                    self.blocked_reason = str(exc)
                    self.stop(link)
        if self.stop_job and self.stop_job.done():
            job, self.stop_job = self.stop_job, None
            try:
                job.result()
                self.status = {}
                self.safe_acknowledged = True
                self.phase = 'closed' if self.closing else 'error' if self.blocked_reason else 'idle'
                self.message = (self.blocked_reason + '. ' if self.blocked_reason else '') + 'STOP acknowledged; reference discarded. Verify physical outputs are safe.'
                if self.closing:
                    self.owned = False
            except Exception as exc:
                self.phase, self.message = 'error', f'Safe shutdown unverified: {exc}. Check outputs physically.'

    def state(self):
        return dict(owned=self.owned, closing=self.closing, phase=self.phase,
                    authorized=self.authorized, actuation_ready=False,
                    message=self.message, status=self.status, safe_acknowledged=self.safe_acknowledged)

    def close(self, link):
        if not self.owned:
            return
        self.stop(link, exit_mode=True)
        try:
            self.stop_job.result(timeout=2)
        except Exception:
            pass  # update records unknown outputs; never fabricate a safe acknowledgement.
        self.update(link)
        if not self.safe_acknowledged:
            print('Motor diagnostics BLOCKED: ' + self.message, flush=True)
