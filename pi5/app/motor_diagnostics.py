"""Isolated status, bounded GPTimer tests and measured calibration records.

Reuses UiCore's serial owner, ordinary I/O executor and priority STOP executor.
Authorization opens prompts only; every physical request needs safety confirmation.
"""
from diagnostic_home import DiagnosticHome
import one_shot
# 处理 UI 的电机诊断和停止。
from ui_hardware import stopped_status, values
import math
import threading
import time
from motor_calibration import measurement
from calibrated_motion import apply_profile, reference, position, move_xy, square_xy, positioning_inside, segment_budget, missing_checks,execute_transfer,execute_supervised_demo,demo_requirements


class MotorDiagnostics:
    # 准备初始状态。
    def __init__(self, io, stop_io, motion_io=None, calibration=None, motion=None):
        self.io, self.stop_io = io, stop_io
        self.motion_io, self.calibration = motion_io or io, calibration
        self.one_shot_path=calibration.path.parent / 'one_shot.json' if calibration else None
        try: self.one_shot_defaults=one_shot.load(self.one_shot_path)
        except (OSError,ValueError): self.one_shot_defaults=dict(one_shot.DEFAULTS)
        self.motion=motion;self.holding=False
        self.home = DiagnosticHome()
        self.run_future = None
        self.cancel = threading.Event()
        self.last_run = None
        self.progress = {}
        self.run_epoch = 0
        self.last_progress = 0.
        self.run_kind=''
        self.directional_active=False
        self.magnet_active=False
        self.magnet_job=None
        self.run_max_sps=10000
        self.current_action=''
        self.simple_session=False
        self.hold_until=0.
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

    # 读取 MCU 状态，确认输出已停止。
    @staticmethod
    def diagnostic_idle(link):
        safe=values(link.request('STATUS',timeout=.6))
        if safe.get('fault')!='NONE' or safe.get('moving')!='0':
            raise ValueError('Diagnostic motors are not idle or a fault is active')
        if safe.get('magnet')=='1' and safe.get('manual_magnet')=='1':
            return safe
        if any(safe.get(k)!='0' for k in ('armed','magnet')):
            raise ValueError('Diagnostic outputs are not safely idle')
        return safe

    def owns_manual_magnet(self, status):
        """Recognize only the explicit manual latch, including its pending ACK."""
        return (self.owned and not self.closing and self.stop_job is None
                and self.phase not in ('stopping','error')
                and (self.magnet_active or (self.magnet_job is not None and self.magnet_job[0]==self.epoch))
                and status.get('manual_magnet')=='1' and status.get('magnet')=='1'
                and status.get('armed')=='1' and status.get('moving')=='0'
                and status.get('fault')=='NONE')

    def set_magnet(self, on):
        if not isinstance(on,bool): raise ValueError('Magnet state must be ON or OFF')
        if self.link is None: raise ValueError('Connect the board first')
        if on and self.phase=='running' and self.run_kind=='home':
            raise ValueError('Home keeps the electromagnet OFF')
        if on and (not self.owned or self.closing or self.stop_job or self.phase in ('stopping','error')):
            raise ValueError('Motor Test is stopping or a fault must be cleared')
        if self.magnet_job and not self.magnet_job[1].done(): return
        epoch=self.epoch;link=self.link
        def execute():
            if epoch!=self.epoch: return None
            if on:
                row=values(link.request('STATUS',timeout=.6))
                if row.get('fault')!='NONE': raise ValueError('Clear the active fault before ON')
                if row.get('armed')!='1': link.request('ARM',timeout=.6)
                if epoch!=self.epoch: return None
            link.request('MTEST_MAGNET '+('ON' if on else 'OFF'),timeout=.6)
            return on
        self.magnet_job=(epoch,self.io.submit(execute))

    @staticmethod
    def inspect(link):
        safe = MotorDiagnostics.diagnostic_idle(link)
        frame = link.request('MOTOR_STATUS', timeout=.6)
        status = values(frame)
        if (frame.kind != 'STATUS' or status.get('required') != '127' or
                not status.get('config', '').isdigit() or not 0 <= int(status['config']) <= 127):
            raise ValueError('Controller calibration status unavailable; reviewed motion firmware is required')
        if any(status.get(key) != '0' for key in ('enabled', 'moving')):
            raise ValueError('Motor outputs are not safely idle')
        status['reference_profile'] = False
        if status.get('test')=='1':
            test=link.request('MTEST_STATUS',timeout=.6)
            capability=values(test)
            if (test.kind!='STATUS' or capability.get('available')!='1' or capability.get('limit') not in ('10000','65535')
                    or any(capability.get(k)!='0' for k in ('enabled','busy','failed'))):
                raise ValueError('GPTimer diagnostic capability unavailable')
            status['reference_profile'] = capability.get('reference') == '1'
        return dict(status, position='No valid reference' if status.get('origin') != '1'
                    else 'Estimated only; hardware verification pending', fault=safe['fault'],
                    magnet=safe['magnet'])

    # 重新读状态，不启动电机。
    def refresh(self):
        """Repeat the existing safe read, without arming or changing calibration."""
        if (not self.owned or self.closing or self.job or self.stop_job
                or not (self.phase=='idle' or (self.phase=='error' and self.safe_acknowledged))):
            raise ValueError('Finish safe status/STOP before reading motor configuration')
        self.phase = 'checking'
        if self.motion: self.motion.reload()
        self.message = 'Reading safe output and calibration status; no actuation.'
        if self.holding:
            link=self.link
            def held_status():
                live=values(link.request('STATUS',timeout=.6))
                frame=link.request('MOTOR_STATUS',timeout=.6);row=values(frame)
                if (frame.kind!='STATUS' or live.get('fault')!='NONE' or live.get('moving')!='0'
                        or live.get('magnet')!='0' or row.get('enabled')!='1' or row.get('origin')!='1'):
                    raise ValueError('Held reference no longer valid; STOP and align again')
                return dict(held_status=row,estimated_position=position(link))
            self.job=(self.epoch,self.io.submit(held_status))
        else: self.job = (self.epoch, self.io.submit(self.inspect, self.link))

    # 先检查状态，再进入诊断。
    def enter(self, link):
        if self.owned:
            raise ValueError('Exit the current motor diagnostic session first')
        self.epoch += 1
        self.home.invalidate()
        if self.motion:
            self.motion.observe(link);self.motion.reload()
        self.last_run=None; self.progress={}
        self.owned, self.closing, self.authorized = True, False, False
        self.phase, self.message = 'checking', 'Reading safe output and calibration status; no actuation.'
        self.link, self.status, self.safe_acknowledged = link, {}, False
        self.blocked_reason = ''
        self.job = (self.epoch, self.io.submit(self.inspect, link))

    # 记录授权，执行时还要再检查。
    def authorize(self, enabled):
        if not self.owned or self.closing or self.phase != 'idle' or not isinstance(enabled, bool):
            raise ValueError('Read safe controller status before authorizing future diagnostics')
        self.authorized = enabled
        self.message = 'Authorization recorded. Confirm current, mode and clearance per test. Calibrated operations and gameplay retain their verification gates.'

    # 检查参数和当前状态。
    @staticmethod
    def validate(steps, start, maximum, acceleration):
        if (not isinstance(steps,list) or len(steps)!=2 or
                any(isinstance(v,bool) or not isinstance(v,int) for v in steps+[start,maximum,acceleration])):
            raise ValueError('Use integer pulse counts and profile values')
        if (not any(steps) or any(abs(v)>32768 for v in steps) or
                not 1<=start<=maximum<=65535 or not 1<=acceleration<=1000000 or
                max(abs(v) for v in steps)/start+.1>=29):
            raise ValueError('Bounds: <=32768 pulses, 1..65535 SPS, acceleration 1..1000000, conservative duration <29 s')

    # 查看脉冲进度，不代表实际到位。
    @staticmethod
    def pulse_status(link, max_sps=10000):
        result={}
        for axis in ('A','B'):
            frame=link.request('MTEST_AXIS '+axis,timeout=.6)
            if frame.kind!='STATUS': raise ValueError('Missing issued pulse report')
            row=values(frame)
            row={key:int(row[key]) for key in ('requested','issued','remaining','sps','dir','busy')}
            if (abs(row['requested'])>32768 or not 0<=row['issued']<=abs(row['requested']) or
                    row['remaining']!=abs(row['requested'])-row['issued'] or not 0<=row['sps']<=max_sps
                    or row['busy'] not in (0,1) or row['dir'] not in (-1,0,1)):
                raise ValueError('Invalid issued pulse report')
            result[axis]=row
        return result

    # 执行有限步数、有限时间的操作。
    def run(self, request):
        if (not self.owned or not self.authorized or self.phase!='idle' or self.job or self.run_future
                or self.stop_job or self.closing or self.status.get('test')!='1'):
            raise ValueError('Read GPTimer-capable safe status and authorize diagnostics first')
        if request.get('hardware_confirmed') is not True:
            raise ValueError('Confirm current limit, actual 1/16 wiring, clearance and physical cutoff for this test')
        hold=request.get('hold') is True
        if hold: self.hold_until=time.monotonic()+.45
        kind=request.get('operation','motor')
        shot=kind=='one_shot'
        shot_parameters=request.get('parameters',dict(self.one_shot_defaults)) if shot else None
        chunks=one_shot.segments(shot_parameters) if shot else None
        if shot:
            if hold or request.get('profile') is not None:
                raise ValueError('One Shot uses its own finite profile, without direction hold')
            kind='motor'
            request=dict(request,steps=[-chunks[0],0], **{k:shot_parameters[k] for k in ('start','maximum','acceleration')})
        self.run_kind=kind
        self.directional_active=hold and kind=='motor'
        steps=request.get('steps'); profile=[request.get('start'),request.get('maximum'),request.get('acceleration')]
        reference_profile=request.get('profile')=='reference'
        if request.get('profile') not in (None,'reference'):
            raise ValueError('Unknown diagnostic profile')
        if reference_profile:
            if kind!='motor' or not self.status.get('reference_profile'):
                raise ValueError('Reference-profile firmware capability required')
            if any(v is not None for v in profile):
                raise ValueError('Reference profile fixes rates at 6000/12000 STEP/s and 4800 STEP/s2')
            self.validate(steps,6000,10000,4800)  # Preserve pulse/time/type bounds.
            if sum(bool(v) for v in steps)!=1:
                raise ValueError('Reference profile requires exactly one motor')
            profile=[6000,12000,4800]
        elif kind=='motor':
            if hold:
                maximum=profile[1]
                if isinstance(maximum,bool) or not isinstance(maximum,int):
                    raise ValueError('Use an integer direction speed')
                profile=[min(3000,maximum),maximum,4800]
            self.validate(steps,*profile)
            if hold and sum(bool(v) for v in steps)!=1:
                raise ValueError('Direction control requires exactly one motor')
        elif kind=='magnet':
            ms=request.get('duration_ms')
            if isinstance(ms,bool) or not isinstance(ms,int) or not 1<=ms<=1000: raise ValueError('Magnet pulse must be 1..1000 ms')
        elif kind=='magnet_latch':
            pass  # Explicit manual ON remains active until OFF/STOP or a fault.
        else: raise ValueError('Unknown diagnostic operation')
        if shot:
            one_shot.save(self.one_shot_path,shot_parameters)
            self.one_shot_defaults=dict(shot_parameters)
        link=self.link; self.cancel=threading.Event(); cancelled=self.cancel
        self.run_epoch=self.epoch; self.phase='running'; self.safe_acknowledged=False
        self.last_run=None; self.progress={}
        self.message=('Magnet stays ON until OFF/STOP, exit or fault.' if kind=='magnet_latch' else
                      'One bounded diagnostic request. Issued pulses do not prove physical movement.')
        self.run_max_sps=profile[1] if kind=='motor' else 10000
        def execute():
            try:
                self.diagnostic_idle(link)
                controller=link.request('MTEST_STATUS',timeout=.6)
                if controller.kind!='STATUS' or any(values(controller).get(k)!='0' for k in ('enabled','busy','failed')):
                    raise ValueError('Diagnostic outputs not safely disabled')
                if kind=='motor' and not reference_profile and profile[1]>int(values(controller).get('limit','0')):
                    raise ValueError('Requested rate exceeds installed firmware capability; update firmware')
                if reference_profile and values(controller).get('reference')!='1':
                    raise ValueError('Reference-profile firmware capability required')
                if cancelled.is_set(): raise ValueError('Diagnostic canceled before ARM')
                link.request('ARM',timeout=.6)
                if cancelled.is_set(): raise ValueError('Diagnostic canceled after ARM')
                if kind=='motor':
                    confirmation='CONFIRM16_REFERENCE' if reference_profile else 'CONFIRM16'
                    issued=[0,0]
                    for index,chunk in enumerate(chunks if shot else [None]):
                        current=[-chunk,0] if shot else steps
                        cmd=f'MOTOR_TEST {current[0]} {current[1]} {profile[0]} {profile[1]} {profile[2]} 0 {confirmation}'
                        if cancelled.is_set() or (hold and time.monotonic()>=self.hold_until):
                            raise ValueError('Direction released')
                        reply=link.request(cmd,timeout=30,wait_done=True)
                        if reply.kind!='DONE': raise ValueError('No pulse-completion DONE')
                        rows=self.pulse_status(link,profile[1])
                        if any(rows[a]['issued']!=abs(current[i]) or rows[a]['requested']!=current[i] or rows[a]['busy'] for i,a in enumerate(('A','B'))):
                            raise ValueError('Completed pulse counts do not match request')
                        issued=[x+rows[a]['issued'] for x,a in zip(issued,('A','B'))]
                        if shot and index+1<len(chunks): self.diagnostic_idle(link);link.request('ARM',timeout=.6)
                    result=dict(completed=True,steps=[-sum(chunks),0] if shot else steps,issued=issued,profile=profile,rows=rows,response=reply.payload)
                    if shot:
                        result['operation']='one_shot'

                else:
                    link.request('MTEST_MAGNET_ON' if kind=='magnet_latch' else f'MAGNET_PULSE {ms} CONFIRM',timeout=.6)
                    self.magnet_active=True
                    until=None if kind=='magnet_latch' else time.monotonic()+2
                    while True:
                        if cancelled.wait(.02): raise ValueError('Magnet test stopped')
                        status=values(link.request('STATUS',timeout=.6))
                        if status.get('magnet') not in ('0','1'): raise ValueError('Magnet state unknown')
                        self.magnet_active=status.get('magnet')=='1'
                        if status.get('fault')!='NONE': raise ValueError('Magnet fault: '+status.get('fault','UNKNOWN'))
                        if status.get('magnet')=='0':
                            if kind=='magnet_latch': raise ValueError('Latched magnet switched OFF unexpectedly')
                            break
                        if until is not None and time.monotonic()>=until: raise TimeoutError('Magnet OFF not verified')
                    result=dict(completed=True,operation='magnet',response='OFF reported; pickup/release not verified')
                self.diagnostic_idle(link)
                if cancelled.is_set(): raise ValueError('Diagnostic stopped')
                final=link.request('MTEST_STATUS',timeout=.6)
                if final.kind!='STATUS' or any(values(final).get(k)!='0' for k in ('enabled','busy','failed')):
                    raise ValueError('Diagnostic driver disable not confirmed')
                return result
            except BaseException as exc:
                # The priority stop worker owns shutdown during user cancellation.
                if cancelled.is_set() and str(exc) in ('STOPPED','Direction released','Diagnostic stopped',
                                                       'Diagnostic canceled before ARM','Diagnostic canceled after ARM','Magnet test stopped'):
                    return dict(completed=False,operation=kind,response='Stopped')
                if not cancelled.is_set():
                    link.request('STOP',timeout=.6)
                raise
        self.run_future=self.motion_io.submit(execute)

    def home_action(self, set_home=False, maximum=10000):
        if (not self.owned or not self.authorized or self.phase!='idle' or self.job
                or self.run_future or self.stop_job or self.closing):
            raise ValueError('Wait for stationary diagnostic readiness')
        if set_home:
            self.home.register(self.link)
            return
        if self.home.reference is None: raise ValueError('Set Home required')
        self.cancel=threading.Event()
        self.run_kind='home';self.run_epoch=self.epoch;self.phase='running'
        self.run_future=self.motion_io.submit(self.home.run,self.link,self.cancel,maximum=maximum)

    # 保存用户输入的实测位移。
    def save_measurement(self,request):
        if not self.calibration: raise ValueError('Calibration storage unavailable')
        if self.phase!='idle' or not self.owned or self.run_future: raise ValueError('Wait for safe completion before recording calibration')
        record=measurement(self.last_run,request.get('dx_mm'),request.get('dy_mm'),request.get('confirmed'))
        self.calibration.save(record)
        self.saved=self.calibration.records()[-8:]; self.storage_error=''
        self.message=f"Saved {record['motor']} candidate {record['steps_per_mm']:.6g} STEP pulses/mm. Review forward/reverse backlash and independent axis direction; gameplay remains disabled."
        return record

    # 按已验证的配置执行。
    def run_calibrated(self,request):
        self.home.invalidate()
        if (not self.motion or not self.owned or not self.authorized or self.phase!='idle' or self.job
                or self.run_future or self.stop_job or self.closing or request.get('hardware_confirmed') is not True):
            raise ValueError('Authorize diagnostics and explicitly confirm hardware safety first')
        document=self.motion.reload()
        if not document or missing_checks(document): raise ValueError('Store measured calibration and its physical evidence first')
        action=request.get('action');p=document['parameters'];link=self.link
        self.current_action=action
        if action not in ('apply','reference','xy','square','origin','position','distance','hold'): raise ValueError('Unknown calibrated action')
        if action!='apply' and self.motion.applied!=document['fingerprint']:
            raise ValueError('Explicitly apply this exact calibration before reference/movement')
        if action in ('distance','hold'):
            if not self.holding or self.motion.estimated_xy is None:
                raise ValueError('Align and establish a live manual reference first')
            directions={'X+':(1,0),'X-':(-1,0),'Y+':(0,1),'Y-':(0,-1)}
            direction=directions.get(request.get('direction'))
            speed=request.get('speed')
            if direction is None or speed not in ('start','profile'):
                raise ValueError('Select a Cartesian direction and a verified speed')
            p=dict(p)
            if speed=='start':
                start,maximum,accel=p['pulse_profile']
                p['pulse_profile']=[start,start,accel]
            cm=request.get('cm')
            if action=='distance' and (type(cm) not in (float,int) or not math.isfinite(cm) or cm<=0):
                raise ValueError('Enter a finite positive distance in centimeters')
            self.message=(f'{direction} {cm:g} cm requested' if action=='distance' else f'Holding {direction}').strip()
            if action=='hold': self.hold_until=time.monotonic()+.45
        if action=='xy':
            from calibrated_motion import pair
            pair(request.get('delta_mm'))
        if action in ('square','reference'): square_xy(p,request.get('square'))
        self.cancel=threading.Event();cancelled=self.cancel
        self.run_kind='calibrated';self.run_epoch=self.epoch;self.phase='running'
        self.safe_acknowledged=False;self.last_run=None
        def execute():
            try:
                if action=='apply':
                    digest=apply_profile(link,document,True,cancelled)
                    return dict(completed=True,operation='calibrated',applied=digest,status=self.inspect(link),response='Calibration declarations applied; reference invalid.')
                if action=='reference': point=reference(link,p,request['square'],True,cancelled)
                elif action in ('distance','hold'):
                    current=position(link)
                    deadline=time.monotonic()+30
                    margin=sum(1/v for v in p['scales'])
                    if values(link.request('STATUS',timeout=.6)).get('magnet')!='0':
                        raise ValueError('Jog requires magnet OFF')
                    # Preflight the entire distance. Serialize shorter controller commands.
                    if action=='distance':
                        length=cm*10
                        end=[x+d*length for x,d in zip(current,direction)]
                        if not positioning_inside(p,end,margin): raise ValueError('Requested endpoint outside verified travel')
                        pulses=max(scale*abs(sum(v*d for v,d in zip(row,direction)))*length
                                   for row,scale in zip(p['map'],p['scales']))
                        segments=max(1,math.ceil(pulses/32760))
                        if segments*segment_budget(p,current,[x+d*length/segments for x,d in zip(current,direction)])>=30000000:
                            raise ValueError('Requested distance exceeds the 30 s budget')
                    n=0
                    while True:
                        if cancelled.is_set() or (action=='hold' and time.monotonic()>=self.hold_until):
                            raise ValueError('Directional control released or expired')
                        n+=1
                        offset=n*(5. if action=='hold' else length/segments)
                        target=[x+d*offset for x,d in zip(current,direction)]
                        if not positioning_inside(p,target,margin): raise ValueError('Verified travel boundary reached')
                        point=move_xy(link,p,target,cancelled,deadline)
                        if action=='distance' and n==segments: break
                elif action=='position': point=position(link)
                else:
                    current=position(link)
                    point=(tuple(current[i]+request['delta_mm'][i] for i in range(2)) if action=='xy'
                           else self.motion.manual_origin if action=='origin' else square_xy(p,request['square']))
                    if point is None: raise ValueError('Manual origin is invalid; align/reference again')
                    point=move_xy(link,p,point,cancelled)
                if cancelled.is_set(): raise ValueError('Calibrated operation stopped')
                return dict(completed=True,operation='calibrated',point=point,holding=True,
                            origin=point if action=='reference' else None,
                            response=(f'{direction} {cm:g} cm completed. ' if action=='distance' else '')+'Estimated position only. Existing 5 s idle hold still applies.')
            except BaseException:
                link.request('STOP',timeout=.6);raise
        self.run_future=self.motion_io.submit(execute)

    # 停止当前操作。
    def stop(self, link=None, *, exit_mode=False, motors_only=False):
        if not self.owned:
            return
        motors_only = motors_only and not exit_mode and not self.closing
        self.hold_until=0.
        self.authorized = False
        self.holding=False
        if self.motion: self.motion.invalidate()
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
            stop_command='MTEST_MOTOR_STOP' if motors_only else 'STOP'
            try:
                target.request(stop_command, timeout=.6)
            except Exception:
                target.request('STOP', timeout=.6)
                raise
            # 等已排队的读写退出，再次 STOP，防止迟到的 ON 覆盖退出。
            pending = [self.run_future, self.job[1] if self.job else None,
                       self.magnet_job[1] if self.magnet_job else None]
            for future in pending:
                if future is None:
                    continue
                try:
                    future.result(timeout=1)
                except Exception:
                    if not future.done():
                        raise ValueError('Diagnostic worker still pending; ownership retained')
            target.request(stop_command, timeout=.6)
            if motors_only:
                safe=self.diagnostic_idle(target)
                self.magnet_active=safe.get('magnet')=='1'
            else:
                stopped_status(target)
                self.magnet_active=False
            if self.closing:
                self.inspect(target)  # Both drivers and diagnostic pulse engine must be idle.
            if self.home.reference is not None: self.home.read(target)
            return self.inspect(target) if self.simple_session and not self.closing else None
        self.stop_job = self.stop_io.submit(safe_stop)

    # 做单棋子演示，不记入对局。
    def run_demo(self,request):
        self.home.invalidate()
        if (not self.motion or not self.owned or not self.authorized or self.phase!='idle' or self.job or self.run_future
                or self.stop_job or self.closing or self.holding or request.get('hardware_confirmed') is not True
                or request.get('identity_confirmed') is not True):
            raise ValueError('Disable motors, manually align at source, clear all other pieces and explicitly confirm supervised safety')
        document=self.motion.reload()
        if not document or demo_requirements(document): raise ValueError('Complete interior positioning and measured magnet pickup/release checks first')
        self.cancel=threading.Event();cancelled=self.cancel
        self.run_epoch=self.epoch;self.run_kind='transfer';self.phase='running'
        self.progress={};self.last_run=None;self.safe_acknowledged=False
        self.message='Supervised adjacent-square trial; one piece only, no game transaction or automatic verification.'
        link=self.link
        def execute():
            execute_supervised_demo(link,document,request.get('move'),cancelled)
            return dict(completed=True,operation='supervised_demo',response='Fresh arrival occupancy matched; STOP issued. No verification evidence or game record changed.')
        self.run_future=self.motion_io.submit(execute)

    # 检查通过后，按计划搬运棋子。
    def run_transfer(self,fen,mask,move,confirmed):
        self.home.invalidate()
        if (not self.motion or not self.owned or not self.authorized or self.phase!='idle' or self.job or self.run_future
                or self.stop_job or self.closing or confirmed is not True):
            raise ValueError('Explicit safety confirmation and exclusive idle diagnostics required')
        document=self.motion.reload()
        if (not document or missing_checks(document,True) or self.motion.applied!=document['fingerprint']
                or self.motion.estimated_xy is None):
            raise ValueError('Verified transfer profile and live mechanical reference required')
        link=self.link;self.cancel=threading.Event();cancelled=self.cancel
        self.run_epoch=self.epoch;self.run_kind='transfer';self.phase='running'
        self.progress={};self.last_run=None;self.safe_acknowledged=False
        self.message='One verified-path diagnostic transfer; no game transaction will be committed.'
        def execute():
            snapshot,_=execute_transfer(link,document,fen,move,mask,cancelled)
            return dict(completed=True,operation='transfer',response=f'Fresh occupancy {snapshot:016X} matched; no game record changed.')
        self.run_future=self.motion_io.submit(execute)

    # 按钮还按着，就继续发送存活信号。
    def renew_hold(self):
        now=time.monotonic()
        if self.hold_until>now and self.phase=='running' and (self.current_action=='hold' or self.run_kind=='motor'):
            self.hold_until=now+.45

    # 收取任务结果，更新当前状态。
    def update(self, link):
        if self.magnet_job and self.magnet_job[1].done():
            epoch,job=self.magnet_job;self.magnet_job=None
            try:
                result=job.result()
                if epoch==self.epoch and result is not None:
                    self.magnet_active=result
                    if result: self.safe_acknowledged=False
            except Exception as exc:
                if epoch==self.epoch:
                    self.home.invalidate();self.blocked_reason=str(exc);self.stop(link)
        if self.hold_until and time.monotonic()>=self.hold_until:
            self.stop(link, motors_only=self.directional_active)
        if self.run_future and self.run_future.done():
            job,self.run_future=self.run_future,None
            try:
                result=job.result()
                if self.run_epoch==self.epoch and not self.closing:
                    self.last_run=result; self.progress=result.get('rows',{})
                    if self.run_kind=='home': self.magnet_active=False
                    self.hold_until=0.
                    self.phase='idle';self.holding=result.get('holding',False);self.safe_acknowledged=not self.holding
                    if self.motion:
                        if result.get('operation') in ('transfer','supervised_demo'): self.motion.invalidate()
                        if result.get('applied'): self.motion.applied=result['applied']
                        if 'point' in result: self.motion.estimated_xy=list(result['point'])
                        if result.get('origin') is not None: self.motion.manual_origin=list(result['origin'])
                    if result.get('status'): self.status=result['status']
                    self.message='DONE: issued pulses complete; physical displacement unverified. '+result.get('response','')
            except Exception as exc:
                if self.run_epoch==self.epoch:
                    self.home.invalidate()
                    self.blocked_reason=str(exc); self.stop(link)
        # Home counts are read on Set Home/Home and after STOP, never in this
        # event loop: a serial wait can starve the 450 ms direction renewal.
        if self.phase=='running' and self.run_kind=='motor' and not self.directional_active and not self.job and time.monotonic()-self.last_progress>.2:
            self.last_progress=time.monotonic()
            self.job=(self.epoch,self.io.submit(self.pulse_status,self.link,self.run_max_sps))
        elif (self.phase=='running' and self.run_kind=='calibrated' and self.current_action in ('xy','square','origin','position','distance','hold')
                and not self.job and time.monotonic()-self.last_progress>.2):
            self.last_progress=time.monotonic()
            self.job=(self.epoch,self.io.submit(lambda:dict(estimated_position=position(self.link))))
        if self.owned and link is not self.link and not self.stop_job:
            self.home.invalidate()
            self.link = link
            self.stop(link, exit_mode=True)
        if self.job and self.job[1].done():
            epoch, job = self.job; self.job = None
            try:
                status = job.result()
                if epoch == self.epoch and not self.closing:
                    if 'held_status' in status:
                        self.status=status['held_status'];self.phase='idle'
                        if self.motion: self.motion.estimated_xy=status['estimated_position']
                        return
                    if 'estimated_position' in status:
                        if self.phase=='running' and self.motion: self.motion.estimated_xy=status['estimated_position']
                        return
                    if 'A' in status:
                        if self.phase=='running': self.progress=status
                        return
                    self.blocked_reason=''  # A successful safe reread resolves the prior diagnostic error.
                    self.status, self.phase, self.safe_acknowledged = status, 'idle', True
                    if self.simple_session: self.authorized=True
                    self.message = ('GPTimer diagnostics available: confirm safety per test. Calibrated operations require the measured profile/evidence; gameplay remains gated.'
                                    if status.get('test')=='1' else 'Not ready: measured calibration, hardware and path verification are required.')
            except Exception as exc:
                if epoch == self.epoch:
                    self.home.invalidate()
                    self.blocked_reason = str(exc)
                    self.stop(link)
        if self.stop_job and self.stop_job.done():
            job, self.stop_job = self.stop_job, None
            try:
                status=job.result()
                self.status = status or {}
                self.authorized=bool(status and self.simple_session and not self.closing and not self.blocked_reason)
                self.safe_acknowledged = True
                self.phase = 'closed' if self.closing else 'error' if self.blocked_reason else 'idle'
                self.message = (self.blocked_reason + '. ' if self.blocked_reason else '') + 'STOP acknowledged; reference discarded. Verify physical outputs are safe.'
                if self.closing:
                    self.owned = False
            except Exception as exc:
                self.home.invalidate()
                self.phase, self.message = 'error', f'Safe shutdown unverified: {exc}. Check outputs physically.'

    # 把当前状态交给界面。
    def state(self):
        return dict(one_shot_defaults=dict(self.one_shot_defaults), magnet_active=self.magnet_active, magnet_busy=self.magnet_job is not None or (self.phase=='running' and self.run_kind in ('magnet','magnet_latch')), home_valid=self.home.reference is not None, homing_status=self.home.status, homing_duration=self.home.duration, owned=self.owned, closing=self.closing, phase=self.phase,
                    authorized=self.authorized, actuation_ready=False,
                    confirmation_available=self.owned and self.authorized and self.phase=='idle' and self.status.get('test')=='1' and not self.closing and not self.run_future and not self.job,
                    progress=self.progress, last_run=self.last_run,
                    saved_measurements=self.saved, storage_error=self.storage_error,
                    calibrated_motion=self.motion.state() if self.motion else {},holding=self.holding,
                    message=self.message, status=self.status, safe_acknowledged=self.safe_acknowledged)

    # 停止任务，释放资源。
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
