"""Measured diagnostic records in the existing application data directory.

No controller configuration or gameplay readiness is changed by saving a record.
"""
# 保存电机测量和验证记录。
import datetime
import json
import math
import os
from pathlib import Path
import tempfile
import fcntl
from contextlib import contextmanager


# 整理电机实际移动的测量值。
def measurement(run, dx, dy, confirmed):
    if confirmed is not True or not run or not run.get('completed') or run.get('operation') in ('magnet','calibrated','transfer','one_shot'):
        raise ValueError('Confirm a measured displacement from a completed independent motor test')
    if any(isinstance(v, bool) or not isinstance(v,(int,float)) or not math.isfinite(v) for v in (dx,dy)):
        raise ValueError('Enter finite signed X/Y displacement in mm')
    if abs(dx)+abs(dy)==0:
        raise ValueError('Zero displacement cannot calibrate steps/mm; inspect for stall/backlash')
    a,b=run['steps']
    if bool(a)==bool(b): raise ValueError('Measure motor A or B independently before calibrating')
    if dx!=0 and dy!=0:
        raise ValueError('Independent lead screws require displacement on exactly one axis')
    axis=0 if dx!=0 else 1
    displacement=(dx,dy)[axis]
    n=run['issued'][0 if a else 1]
    if not n: raise ValueError('No issued pulses are available')
    direction=1 if (a or b)>0 else -1
    axis_direction=(1 if displacement>0 else -1)*direction
    return dict(motor='A' if a else 'B', direction=direction,
                kinematics='cartesian',axis='XY'[axis],
                issued_pulses=n, delta_x_mm=dx, delta_y_mm=dy,
                steps_per_mm=n/abs(displacement), units='emitted STEP pulses/mm',
                direction_observation=[1 if dx>0 else -1 if dx<0 else 0,1 if dy>0 else -1 if dy<0 else 0],
                axis_direction_candidate=axis_direction,
                axis_map_candidate=[axis_direction if i==axis else 0 for i in range(2)],
                profile=run['profile'], microsteps=16, hardware_confirmation='operator declared',
                verification='operator measured independent axis; direction/backlash review required',
                automated_movement_ready=False, timestamp=datetime.datetime.now(datetime.timezone.utc).isoformat())


class MotorCalibration:
    # 准备初始状态。
    def __init__(self,path): self.path=Path(path)
    # 锁住文件，防止同时改写。
    @contextmanager
    def locked(self):
        self.path.parent.mkdir(parents=True,exist_ok=True)
        with open(str(self.path)+'.lock','a') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX)
            try: yield
            finally: fcntl.flock(lock,fcntl.LOCK_UN)
    # 读取校准文件，检查格式。
    def document(self):
        if not self.path.exists(): return dict(version=1,measurements=[])
        data=json.loads(self.path.read_text())
        if not isinstance(data,dict) or data.get('version')!=1 or not isinstance(data.get('measurements'),list):
            raise ValueError('Invalid motor calibration file; preserve it and recover manually')
        return data
    # 读取已保存的测量记录。
    def records(self):
        data=self.document()
        if len(data['measurements'])>1000: raise ValueError('Calibration record limit reached')
        for row in data['measurements']:
            if (not isinstance(row,dict) or row.get('motor') not in ('A','B') or
                    row.get('direction') not in (-1,1) or not isinstance(row.get('steps_per_mm'),(int,float)) or
                    not math.isfinite(row['steps_per_mm']) or row['steps_per_mm']<=0):
                raise ValueError('Invalid saved motor measurement; preserve file and recover manually')
        return data['measurements']
    # 保存新的测量记录。
    def save(self,record):
        with self.locked():
            records=self.records()
            if len(records)>=1000: raise ValueError('Calibration record limit reached')
            records.append(record)
            data=self.document();data['measurements']=records
            self.write(data)
        return record
    # 读取电机配置和验证记录。
    def profile(self):
        from calibrated_motion import validate_profile, fingerprint
        value=self.document().get('motion_profile')
        if value is None: return None
        if not isinstance(value,dict) or not isinstance(value.get('evidence'),dict) or 'parameters' not in value:
            raise ValueError('Invalid stored motion configuration')
        p=validate_profile(value['parameters'])
        if value.get('fingerprint')!=fingerprint(p): raise ValueError('Motion configuration fingerprint mismatch')
        return value
    # 检查配置后保存，不自动放行电机。
    def save_profile(self,parameters,confirmed,*,provisional=False):
        from calibrated_motion import validate_profile,fingerprint
        if confirmed is not True and not provisional: raise ValueError('Confirm measured configuration explicitly')
        p=validate_profile(parameters);digest=fingerprint(p)
        if provisional and not p.get('positioning_only'): raise ValueError('Provisional import requires positioning_only=true')
        with self.locked():
            self.records();data=self.document();previous=data.get('motion_profile',{})
            data['motion_profile']=dict(parameters=p,fingerprint=digest,
                evidence=previous.get('evidence',{}) if not provisional and previous.get('fingerprint')==digest and previous.get('parameters')==p else {})
            if provisional: data['motion_profile']['provisional']=True
            self.write(data)
        return self.profile()
    # 记下谁验证了哪一项。
    def attest(self,check,operator,reference,confirmed):
        from calibrated_motion import EVIDENCE_CHECKS
        if (check not in EVIDENCE_CHECKS or confirmed is not True or
                any(not isinstance(v,str) or not v.strip() or len(v)>512 for v in (operator,reference))):
            raise ValueError('Explicit operator and actual hardware evidence reference required')
        with self.locked():
            p=self.profile()
            if not p: raise ValueError('Store measured parameters before recording evidence')
            if p.get('provisional'): raise ValueError('Complete measured parameters and reimport with --confirm-measured before recording evidence')
            p['evidence'][check]=dict(operator=operator,reference=reference,confirmed=True,
                fingerprint=p['fingerprint'],timestamp=datetime.datetime.now(datetime.timezone.utc).isoformat())
            data=self.document();data['motion_profile']=p;self.write(data)
        return p
    # 先写新文件，写完再替换旧文件。
    def write(self,data):
        self.path.parent.mkdir(parents=True,exist_ok=True)
        name=None
        try:
            with tempfile.NamedTemporaryFile('w',dir=self.path.parent,prefix='.motor-',delete=False) as out:
                name=out.name
                json.dump(data,out,allow_nan=False,indent=2)
                out.flush(); os.fsync(out.fileno())
            os.replace(name,self.path); name=None
            fd=os.open(self.path.parent,os.O_RDONLY)
            try: os.fsync(fd)
            finally: os.close(fd)
        finally:
            if name: Path(name).unlink(missing_ok=True)
