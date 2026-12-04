"""Record operator measurements offline. No controller connection."""
# 离线填写电机实测参数，不驱动硬件。
import argparse
import copy
import json
from pathlib import Path

from calibrated_motion import (POSITIONING_CHECKS, TRANSFER_CHECKS, validate_profile,
                               transfer_settings, missing_checks)
from game_store import database_path
from motor_calibration import MotorCalibration


# 读取参数，启动程序。
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--store',type=Path,default=database_path().parent/'motor_calibration.json')
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument('--prepare',action='store_true',help='Initialize only when no profile exists')
    mode.add_argument('--transfer',action='store_true',help='Record verified interior transfer configuration')
    args=parser.parse_args()
    store=MotorCalibration(args.store)
    doc=store.profile()
    if args.prepare:
        if not doc:
            candidate=json.loads(Path(__file__).with_name('positioning_profile.json').read_text())
            store.save_profile(candidate,False,provisional=True)
            print('Provisional positioning profile imported. Actuation remains blocked.')
        else:
            print('Existing profile retained.')
        return
    if not doc or not doc['parameters'].get('positioning_only'):
        raise SystemExit('An existing positioning-only profile is required. Use --prepare for first setup.')
    p=copy.deepcopy(doc['parameters'])
    operator=input('Operator: ').strip()
    record=input('Lab record/video covering every check below: ').strip()
    if args.transfer:
        if missing_checks(doc) or 'magnet' in missing_checks(doc,True):
            raise SystemExit('Complete interior positioning and magnet verification first.')
        if input('Prior supervised transfer succeeded with fresh matching occupancy? Type YES: ')!='YES':
            raise SystemExit('Nothing changed.')
        p['positioning_only']=False
        t=p['transfer']
        t['clearance_mm']=float(input('Verified extra mechanical gap (mm): '))
        t['magnetic_clearance_mm']=float(input('Verified safe magnetic center-to-center separation (mm): '))
        t['planner_margin_mm']=float(input('Conservative path uncertainty incl. backlash, stopping and measurement error (mm): '))
        if t['planner_margin_mm']<p['positioning_error_mm']+p['stopping_clearance_mm']:
            raise SystemExit('Path margin must cover both existing measured bounds.')
        t['exclusion_zones_mm']=json.loads(input('Measured exclusion rectangles [[xmin,ymin,xmax,ymax],...], [] only if clear: '))
        for key in t['timing_us']:
            t['timing_us'][key]=int(input(f'Conservative measured {key} upper bound (us): '))
        transfer_settings(p)
        checks=tuple(dict.fromkeys(POSITIONING_CHECKS+TRANSFER_CHECKS))
    else:
        print('Reuse the four measured motor directions. Verify mode, phase current, cutoff and the selected motion profile.')
        print('Candidate interior carriage-center rectangle:',p['positioning_limits_mm'])
        rectangle=input('Verified rectangle as JSON, or Enter to confirm the displayed rectangle: ').strip()
        if rectangle: p['positioning_limits_mm']=json.loads(rectangle)
        for key in ('positioning_error_mm','stopping_clearance_mm'):
            p[key]=float(input(f'{key}, including ruler uncertainty and backlash: '))
            if p[key]<2: raise SystemExit('For two 1 mm ruler readings include the conservative 2 mm reading allowance.')
        p['reference_settle_us']=int(input('Physically verified enable settling allowance in us (candidate 1000000): '))
        checks=POSITIONING_CHECKS
        if input('Record measured magnet timing and electrical verification too? [y/N] ').lower()=='y':
            for key in ('pickup_us','release_us'): p[key]=int(input(f'Measured {key} (us): '))
            checks+=('magnet',)
    validate_profile(p)
    print('Verify the recorded evidence applies to this configuration and the interior rectangle only:')
    print(', '.join(checks))
    if not operator or not record or input('All listed checks completed and documented? Type VERIFIED: ')!='VERIFIED':
        raise SystemExit('Nothing changed.')
    p['parameter_status']='Operator-verified interior scope only; outer limits remain provisional.'
    store.save_profile(p,True)
    for key in checks:
        store.attest(key,operator,record,True)
    print('Saved offline. No reference, motion or electrical command issued.')


if __name__=='__main__':
    main()
