"""Measured diagnostic records in the existing application data directory.

No controller configuration or gameplay readiness is changed by saving a record.
"""
import datetime
import json
import math
import os
from pathlib import Path
import tempfile


def measurement(run, dx, dy, confirmed):
    if confirmed is not True or not run or not run.get('completed') or run.get('operation')=='magnet':
        raise ValueError('Confirm a measured displacement from a completed independent motor test')
    if any(isinstance(v, bool) or not isinstance(v,(int,float)) or not math.isfinite(v) for v in (dx,dy)):
        raise ValueError('Enter finite signed X/Y displacement in mm')
    if abs(dx)+abs(dy)==0:
        raise ValueError('Zero displacement cannot calibrate steps/mm; inspect for stall/backlash')
    if dx==0 or dy==0:
        raise ValueError('Independent standard CoreXY motion must change both X and Y; verify mechanics before using this formula')
    a,b=run['steps']
    if bool(a)==bool(b): raise ValueError('Measure A or B independently before mapping CoreXY')
    n=run['issued'][0 if a else 1]
    if not n: raise ValueError('No issued pulses are available')
    # Candidate is valid only for operator-confirmed standard CoreXY geometry.
    direction=1 if (a or b)>0 else -1
    return dict(motor='A' if a else 'B', direction=direction,
                issued_pulses=n, delta_x_mm=dx, delta_y_mm=dy,
                steps_per_mm=n/(abs(dx)+abs(dy)), units='emitted STEP pulses/mm',
                diagonal_ratio=abs(dx)/abs(dy) if dy else None,
                direction_observation=[1 if dx>0 else -1 if dx<0 else 0,1 if dy>0 else -1 if dy<0 else 0],
                corexy_map_candidate=[(1 if dx>0 else -1)*direction,(1 if dy>0 else -1)*direction],
                diagonal_asymmetry=abs(abs(dx)-abs(dy))/(abs(dx)+abs(dy)),
                profile=run['profile'], microsteps=16, hardware_confirmation='operator declared',
                motor_configuration=dict(model='28BYJ-48',wiring='four-wire bipolar',rated_voltage_v=5,
                                         driver='A4988',microsteps=16,nominal_full_steps_rev=2048,
                                         nominal_step_pulses_rev=32768,pulley_geometry='unknown'),
                verification='operator measured; CoreXY consistency/backlash review required',
                automated_movement_ready=False, timestamp=datetime.datetime.now(datetime.timezone.utc).isoformat())


class MotorCalibration:
    def __init__(self,path): self.path=Path(path)
    def records(self):
        if not self.path.exists(): return []
        data=json.loads(self.path.read_text())
        if not isinstance(data,dict) or data.get('version')!=1 or not isinstance(data.get('measurements'),list):
            raise ValueError('Invalid motor calibration file; preserve it and recover manually')
        if len(data['measurements'])>1000: raise ValueError('Calibration record limit reached')
        for row in data['measurements']:
            if (not isinstance(row,dict) or row.get('motor') not in ('A','B') or
                    row.get('direction') not in (-1,1) or not isinstance(row.get('steps_per_mm'),(int,float)) or
                    not math.isfinite(row['steps_per_mm']) or row['steps_per_mm']<=0):
                raise ValueError('Invalid saved motor measurement; preserve file and recover manually')
        return data['measurements']
    def save(self,record):
        records=self.records()
        if len(records)>=1000: raise ValueError('Calibration record limit reached')
        records.append(record)
        self.path.parent.mkdir(parents=True,exist_ok=True)
        name=None
        try:
            with tempfile.NamedTemporaryFile('w',dir=self.path.parent,prefix='.motor-',delete=False) as out:
                name=out.name
                json.dump(dict(version=1,measurements=records),out,allow_nan=False,indent=2)
                out.flush(); os.fsync(out.fileno())
            os.replace(name,self.path); name=None
            fd=os.open(self.path.parent,os.O_RDONLY)
            try: os.fsync(fd)
            finally: os.close(fd)
        finally:
            if name: Path(name).unlink(missing_ok=True)
        return record
