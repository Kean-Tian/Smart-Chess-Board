"""Isolated status, bounded GPTimer tests and measured calibration records.

Reuses UiCore's serial owner, ordinary I/O executor and priority STOP executor.
Authorization opens prompts only; every physical request needs safety confirmation.
"""
from ui_hardware import stopped_status, values
import threading
import time
from motor_calibration import measurement


class MotorDiagnostics:
    def __init__(self, io, stop_io, motion_io=None, calibration=None):
        self.io, self.stop_io = io, stop_io
        self.motion_io, self.calibration = motion_io or io, calibration
        self.run_future = None
        self.cancel = threading.Event()
        self.last_run = None
        self.progress = {}
        self.run_epoch = 0
        self.last_progress = 0.
        self.run_kind=''
        self.saved=[]; self.storage_error=''
        if calibration:
            try: self.saved=calibration.records()[-8:]
            except (OSError,ValueError) as exc: self.storage_error=str(exc)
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
        if status.get('test')=='1':
            test=link.request('MTEST_STATUS',timeout=.6)
            capability=values(test)
            if (test.kind!='STATUS' or capability.get('available')!='1' or capability.get('limit')!='10000'
                    or any(capability.get(k)!='0' for k in ('enabled','busy','failed'))):
                raise ValueError('GPTimer diagnostic capability unavailable')
        return dict(status, position='No valid reference' if status.get('origin') != '1'
                    else 'Estimated only; hardware verification pending', fault=safe['fault'],
                    magnet=safe['magnet'])

    def refresh(self):
        """Repeat the existing safe read, without arming or changing calibration."""
        if not self.owned or self.closing or self.phase != 'idle' or self.job or self.stop_job:
            raise ValueError('Finish safe status/STOP before reading motor configuration')
        self.phase = 'checking'
        self.message = 'Reading safe output and calibration status; no actuation.'
        self.job = (self.epoch, self.io.submit(self.inspect, self.link))

    def enter(self, link):
        if self.owned:
            raise ValueError('Exit the current motor diagnostic session first')
        self.epoch += 1
        self.last_run=None; self.progress={}
        self.owned, self.closing, self.authorized = True, False, False
        self.phase, self.message = 'checking', 'Reading safe output and calibration status; no actuation.'
        self.link, self.status, self.safe_acknowledged = link, {}, False
        self.blocked_reason = ''
        self.job = (self.epoch, self.io.submit(self.inspect, link))

    def authorize(self, enabled):
        if not self.owned or self.closing or self.phase != 'idle' or not isinstance(enabled, bool):
            raise ValueError('Read safe controller status before authorizing future diagnostics')
        self.authorized = enabled
        self.message = 'Authorization recorded. Confirm actual current, mode and clearance for each test. Cartesian and automated gameplay remain unverified.'

    @staticmethod
    def validate(steps, start, maximum, acceleration):
        if (not isinstance(steps,list) or len(steps)!=2 or
                any(isinstance(v,bool) or not isinstance(v,int) for v in steps+[start,maximum,acceleration])):
            raise ValueError('Use integer pulse counts and profile values')
        if (not any(steps) or any(abs(v)>32768 for v in steps) or
                not 1<=start<=maximum<=10000 or not 1<=acceleration<=1000000 or
                max(abs(v) for v in steps)/start+.1>=29):
            raise ValueError('Bounds: <=32768 pulses, 1..10000 SPS, acceleration 1..1000000, conservative duration <29 s')

    @staticmethod
    def pulse_status(link):
        result={}
        for axis in ('A','B'):
            frame=link.request('MTEST_AXIS '+axis,timeout=.6)
            if frame.kind!='STATUS': raise ValueError('Missing issued pulse report')
            row=values(frame)
            row={key:int(row[key]) for key in ('requested','issued','remaining','sps','dir','busy')}
            if (abs(row['requested'])>32768 or not 0<=row['issued']<=abs(row['requested']) or
                    row['remaining']!=abs(row['requested'])-row['issued'] or not 0<=row['sps']<=10000
                    or row['busy'] not in (0,1) or row['dir'] not in (-1,0,1)):
                raise ValueError('Invalid issued pulse report')
            result[axis]=row
        return result

    def run(self, request):
        if (not self.owned or not self.authorized or self.phase!='idle' or self.job or self.run_future
                or self.stop_job or self.closing or self.status.get('test')!='1'):
            raise ValueError('Read GPTimer-capable safe status and authorize diagnostics first')
        if request.get('hardware_confirmed') is not True:
            raise ValueError('Confirm current limit, actual 1/16 wiring, clearance and physical cutoff for this test')
        kind=request.get('operation','motor')
        self.run_kind=kind
        steps=request.get('steps'); profile=[request.get('start'),request.get('maximum'),request.get('acceleration')]
        if kind=='motor': self.validate(steps,*profile)
        elif kind=='magnet':
            ms=request.get('duration_ms')
            if isinstance(ms,bool) or not isinstance(ms,int) or not 1<=ms<=1000: raise ValueError('Magnet pulse must be 1..1000 ms')
        else: raise ValueError('Unknown diagnostic operation')
        link=self.link; self.cancel=threading.Event(); cancelled=self.cancel
        self.run_epoch=self.epoch; self.phase='running'; self.safe_acknowledged=False
        self.last_run=None; self.progress={}
        self.message='One bounded diagnostic request. Issued pulses do not prove physical movement.'
        def execute():
            try:
                stopped_status(link)
                controller=link.request('MTEST_STATUS',timeout=.6)
                if controller.kind!='STATUS' or any(values(controller).get(k)!='0' for k in ('enabled','busy','failed')):
                    raise ValueError('Diagnostic outputs not safely disabled')
                if cancelled.is_set(): raise ValueError('Diagnostic canceled before ARM')
                link.request('ARM',timeout=.6)
                if cancelled.is_set(): raise ValueError('Diagnostic canceled after ARM')
                if kind=='motor':
                    cmd=f'MOTOR_TEST {steps[0]} {steps[1]} {profile[0]} {profile[1]} {profile[2]} 0 CONFIRM16'
                    reply=link.request(cmd,timeout=30,wait_done=True)
                    if reply.kind!='DONE': raise ValueError('No pulse-completion DONE')
                    rows=self.pulse_status(link)
                    if any(rows[a]['issued']!=abs(steps[i]) or rows[a]['requested']!=steps[i] or rows[a]['busy'] for i,a in enumerate(('A','B'))):
                        raise ValueError('Completed pulse counts do not match request')
                    result=dict(completed=True,steps=steps,issued=[rows[a]['issued'] for a in ('A','B')],profile=profile,rows=rows,response=reply.payload)
                else:
                    link.request(f'MAGNET_PULSE {ms} CONFIRM',timeout=.6)
                    until=time.monotonic()+2
                    while True:
                        if cancelled.wait(.02): raise ValueError('Magnet test stopped')
                        status=values(link.request('STATUS',timeout=.6))
                        if status.get('magnet')=='0': break
                        if time.monotonic()>=until: raise TimeoutError('Magnet OFF not verified')
                    result=dict(completed=True,operation='magnet',response='OFF reported; pickup/release not verified')
                stopped_status(link)
                if cancelled.is_set(): raise ValueError('Diagnostic stopped')
                final=link.request('MTEST_STATUS',timeout=.6)
                if final.kind!='STATUS' or any(values(final).get(k)!='0' for k in ('enabled','busy','failed')):
                    raise ValueError('Diagnostic driver disable not confirmed')
                return result
            except BaseException:
                link.request('STOP',timeout=.6)
                raise
        self.run_future=self.motion_io.submit(execute)

    def save_measurement(self,request):
        if not self.calibration: raise ValueError('Calibration storage unavailable')
        if self.phase!='idle' or not self.owned or self.run_future: raise ValueError('Wait for safe completion before recording calibration')
        record=measurement(self.last_run,request.get('dx_mm'),request.get('dy_mm'),request.get('confirmed'))
        self.calibration.save(record)
        self.saved=self.calibration.records()[-8:]; self.storage_error=''
        self.message=f"Saved {record['motor']} candidate {record['steps_per_mm']:.6g} STEP pulses/mm. Review forward/reverse backlash and CoreXY geometry; gameplay remains disabled."
        return record

    def stop(self, link=None, *, exit_mode=False):
        if not self.owned:
            return
        self.authorized = False
        self.last_run=None
        self.cancel.set()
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
            if self.run_future:
                try: self.run_future.result(timeout=1)
                except Exception:
                    if not self.run_future.done(): raise ValueError('Diagnostic worker still pending; ownership retained')
            stopped_status(target)
        self.stop_job = self.stop_io.submit(safe_stop)

    def update(self, link):
        if self.run_future and self.run_future.done():
            job,self.run_future=self.run_future,None
            try:
                result=job.result()
                if self.run_epoch==self.epoch and not self.closing:
                    self.last_run=result; self.progress=result.get('rows',{})
                    self.phase='idle'; self.safe_acknowledged=True
                    self.message='DONE: issued pulses complete; physical displacement unverified. '+result.get('response','')
            except Exception as exc:
                if self.run_epoch==self.epoch:
                    self.blocked_reason=str(exc); self.stop(link)
        if self.phase=='running' and self.run_kind=='motor' and not self.job and time.monotonic()-self.last_progress>.2:
            self.last_progress=time.monotonic()
            self.job=(self.epoch,self.io.submit(self.pulse_status,self.link))
        if self.owned and link is not self.link and not self.stop_job:
            self.link = link
            self.stop(link, exit_mode=True)
        if self.job and self.job[1].done():
            epoch, job = self.job; self.job = None
            try:
                status = job.result()
                if epoch == self.epoch and not self.closing:
                    if 'A' in status:
                        if self.phase=='running': self.progress=status
                        return
                    self.status, self.phase, self.safe_acknowledged = status, 'idle', True
                    self.message = ('GPTimer diagnostics available: authorize prompts, then confirm hardware safety for each test. Cartesian/gameplay movement stays disabled.'
                                    if status.get('test')=='1' else 'Not ready: measured calibration, hardware and path verification are required.')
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
                    confirmation_available=self.owned and self.authorized and self.phase=='idle' and self.status.get('test')=='1' and not self.closing and not self.run_future and not self.job,
                    progress=self.progress, last_run=self.last_run,
                    saved_measurements=self.saved, storage_error=self.storage_error,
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
