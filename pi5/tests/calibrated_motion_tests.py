"""Measured-motion framework regressions. ALL dimensions/evidence below are
software fixtures in temporary files; no physical verification is performed."""
import copy
import json
from pathlib import Path
import sys
import tempfile
import threading
import queue
import time
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from calibrated_motion import (BASE_CHECKS,TRANSFER_CHECKS,POSITIONING_CHECKS,CalibratedMotion,validate_profile,
    fingerprint,missing_checks,square_xy,pulse_target,route,transfer_plan,apply_profile,
    execute_transfer,execute_supervised_demo,demo_requirements,reference,move_xy,template)
from motor_calibration import MotorCalibration,measurement
from board_game import fen_board,occupancy,expected_occupancy,square
from position_presets import STANDARD_FEN
from scb_link import Frame
from ui_service import UiCore
sys.path.insert(0,str(Path(__file__).resolve().parent))
from guidance_tests import Harness


def profile():
    return dict(kinematics="cartesian",scales=[10.,12.],map=[[1,0],[0,1]],microsteps=16,square_spacing_mm=[40.,40.],
        a1_xy_mm=[30.,30.],board_axes=[[1,0],[0,1]],limits_mm=[[0.,360.],[0.,360.]],
        speed_mm_s=100.,acceleration_mm_s2=100.,pulse_profile=[1000,2000,1000],
        pickup_us=0,release_us=0,reference_settle_us=0,
        transfer=dict(piece_radii_mm=dict.fromkeys('pnbrqk',3.),carriage_radius_mm=2.,clearance_mm=1.,magnetic_clearance_mm=7.,
            planner_margin_mm=.5,exclusion_zones_mm=[],timing_us=dict(prepare=100000,snapshot=10000,
                magnet_on=10000,magnet_off=10000,scheduler_margin=10000,segment_overhead=10000)))


def document():
    p=profile();digest=fingerprint(p)
    return dict(parameters=p,fingerprint=digest,evidence={key:dict(fingerprint=digest,confirmed=True,
        operator='software fixture only',reference='simulated evidence; not physical proof') for key in TRANSFER_CHECKS})


class Link:
    _failure=None
    def __init__(self):
        self.commands=[];self.point=None;self.enabled=self.armed=self.magnet=False
        self.configured=False;self.mask=expected_occupancy(STANDARD_FEN,'e2e4');self.hook=lambda c:None
        self.released=False
        self.position_configured=False
        self.events=queue.Queue()
    def close(self): pass
    def request(self,cmd,**kwargs):
        self.commands.append(cmd);self.hook(cmd)
        parts=cmd.split();kind=parts[0]
        if kind=='STATUS': return Frame('STATUS',1,f'armed={int(self.armed)} moving=0 magnet={int(self.magnet)} fault=NONE')
        if kind=='MOTOR_STATUS': return Frame('STATUS',1,f'config={127 if self.configured else 63 if self.position_configured else 0} required=127 enabled={int(self.enabled)} moving=0 origin={int(self.point is not None)} microsteps=16 test=1 verified=0')
        if kind=='MOTION_CAPS': return Frame('STATUS',1,'coordinated=1 transfer=1 axes=xy pos=1 max_sps=10000')
        if kind=='MTEST_STATUS': return Frame('STATUS',1,f'available=1 enabled={int(self.enabled)} busy=0 failed=0 limit=10000')
        if kind=='MOTOR_RESET': self.configured=self.position_configured=False
        if kind=='MOTOR_GEOMETRY': self.position_configured=True
        if kind=='MOTOR_TIMING': self.configured=True
        if kind=='ARM': self.armed=True
        if kind=='MOTOR_ENABLE':
            if not self.armed or not (self.configured or self.position_configured): raise ValueError('Unarmed/unconfigured')
            self.enabled=True
        if kind=='MOTOR_REFERENCE': self.point=list(map(float,parts[1:3]))
        if kind=='MOTOR_POSITION':
            if self.point is None: raise ValueError('REFERENCE')
            return Frame('STATUS',1,f'x_mm={self.point[0]} y_mm={self.point[1]} estimated=1')
        if kind=='MOTOR_COORD':
            if not self.armed or not self.enabled or self.point is None: raise ValueError('REFERENCE')
            self.point=list(map(float,parts[1:3]));return Frame('DONE',1,'COORDINATED')
        if kind=='MAGNET':
            if self.magnet and parts[1]=='OFF': self.released=True
            self.magnet=parts[1]=='ON'
        if kind in ('STOP','MOTION_END'):
            self.armed=self.enabled=self.magnet=False;self.point=None
        if kind=='SNAPSHOT':
            mask=self.mask if self.released else occupancy(fen_board(STANDARD_FEN))
            return Frame('SNAPSHOT',1,f'occupy={mask:016X} frame=100 fault=NONE')
        return Frame('ACK',1,cmd)


class ProfileTests(unittest.TestCase):
    def test_provisional_positioning_import_never_supplies_evidence(self):
        p=profile();p.update(positioning_only=True,positioning_limits_mm=None,reference_settle_us=1000000,
            scales=[8192/7,8192/7],map=[[0,-1],[1,0]],square_spacing_mm=[15,15],a1_xy_mm=[0,0],
            limits_mm=[[-20,133],[0,108]],pulse_profile=[6000,10000,4800],speed_mm_s=8.5449,acceleration_mm_s2=4.1016)
        p.pop('pickup_us');p.pop('release_us');validate_profile(p)
        unknown=copy.deepcopy(p);unknown['reference_settle_us']=None;unknown['positioning_limits_mm']=[[10,100],[10,100]]
        validate_profile(unknown);unready=Link()
        with self.assertRaises(ValueError): reference(unready,unknown,'e3',True)
        self.assertEqual(unready.commands,[])
        with tempfile.TemporaryDirectory() as temp:
            store=MotorCalibration(Path(temp)/'calibration.json');store.save_profile(p,False,provisional=True)
            motion=CalibratedMotion(store);state=motion.state();link=Link()
            self.assertFalse(state['calibration_ready']);self.assertFalse(state['full_board_positioning_ready'])
            self.assertFalse(state['transfer_verified']);self.assertIn('positioning_limits_mm',state['missing_verification'])
            self.assertIn('provisional_profile',state['missing_verification']);self.assertEqual(store.profile()['evidence'],{})
            with self.assertRaises(ValueError): store.attest('electrical','fixture','not physical proof',True)
            with self.assertRaises(ValueError): apply_profile(link,store.profile(),True)
            with self.assertRaises(ValueError): reference(link,p,'a1',True)
            with self.assertRaises(ValueError): move_xy(link,p,[15,15],threading.Event())
            self.assertEqual(link.commands,[])
    def test_positioning_uses_interior_bounds_without_transfer_timing(self):
        p=profile();p.update(positioning_only=True,positioning_limits_mm=[[40,300],[40,300]],positioning_error_mm=.5,stopping_clearance_mm=1.)
        p.pop('pickup_us');p.pop('release_us');p.pop('transfer');validate_profile(p)
        digest=fingerprint(p);doc=dict(parameters=p,fingerprint=digest,evidence={key:dict(fingerprint=digest,
            confirmed=True,operator='software fixture',reference='not physical evidence') for key in POSITIONING_CHECKS})
        link=Link();apply_profile(link,doc,True)
        self.assertIn('MOTOR_LIMITS 41.5 298.5 41.5 298.5',link.commands)
        self.assertFalse(any(cmd.startswith('MOTOR_TIMING') for cmd in link.commands))
        reference(link,p,'e3',True);move_xy(link,p,[191,110],threading.Event())
        before=len(link.commands)
        with self.assertRaises(ValueError): reference(link,p,'a1',True)
        self.assertEqual(len(link.commands),before)
        before=sum(cmd.startswith('MOTOR_COORD') for cmd in link.commands)
        with self.assertRaises(ValueError): move_xy(link,p,[30,30],threading.Event())
        with self.assertRaises(ValueError): move_xy(link,p,[41,110],threading.Event())
        link.magnet=True
        with self.assertRaises(ValueError): move_xy(link,p,[192,110],threading.Event())
        self.assertEqual(sum(cmd.startswith('MOTOR_COORD') for cmd in link.commands),before)
        with self.assertRaises(ValueError): transfer_plan(doc,STANDARD_FEN,'e2e4',occupancy(fen_board(STANDARD_FEN)),[190,110])
        forged=copy.deepcopy(doc)
        for key in TRANSFER_CHECKS: forged['evidence'][key]=dict(fingerprint=digest,confirmed=True,operator='fixture',reference='not physical evidence')
        with self.assertRaisesRegex(ValueError,'forbids'): transfer_plan(forged,STANDARD_FEN,'e2e4',occupancy(fen_board(STANDARD_FEN)),[190,110])
        motion=CalibratedMotion.__new__(CalibratedMotion);motion.document=doc;motion.applied=None
        motion.estimated_xy=motion.manual_origin=None;motion.error=''
        self.assertTrue(motion.state()['calibration_ready']);self.assertFalse(motion.state()['transfer_verified'])
        self.assertFalse(motion.state()['full_board_positioning_ready'])
    def test_no_assumed_parameters_and_strict_validation(self):
        with self.assertRaises(ValueError): validate_profile(template())
        self.assertEqual(validate_profile(profile()),profile())
        for key,value in [('scales',[0,12]),('scales',[True,12]),('map',[[1,1],[1,1]]),
                          ('board_axes',[[1,0],[1,0]]),('microsteps',1),('speed_mm_s',float('nan')),
                          ('pulse_profile',[6000,12000,4800]),('pickup_us',5000000),
                          ('limits_mm',[[0,200],[0,200]])]:
            with self.subTest(key=key),self.assertRaises(ValueError): validate_profile(dict(profile(),**{key:value}))
    def test_all_square_centres_and_orientation_without_wire_relabel(self):
        p=profile();points={square_xy(p,chr(97+i%8)+str(1+i//8)) for i in range(64)}
        self.assertEqual(len(points),64);self.assertEqual(square_xy(p,'a1'),(30,30));self.assertEqual(square_xy(p,'h8'),(310,310))
        p['board_axes']=[[0,1],[-1,0]];p['a1_xy_mm']=[310,30]
        validate_profile(p);self.assertEqual(square_xy(p,'h8'),(30,310))
    def test_absolute_rounding_separate_motor_scales(self):
        p=profile();self.assertEqual(pulse_target(p,(.05,0),(0,0)),(1,0))
        self.assertEqual(pulse_target(p,(-.05,0),(0,0)),(-1,0))
        self.assertEqual(pulse_target(p,(1,1),(0,0)),(10,12))
        for _ in range(100): self.assertEqual(pulse_target(p,(1,0),(0,0)),(10,0))
        for x in (-1,1):
            for y in (-1,1):
                p=profile();p['map']=[[x,0],[0,y]];validate_profile(p)
                self.assertEqual(pulse_target(p,(1,2),(0,0)),(10*x,24*y))
                self.assertEqual(pulse_target(p,(0,2),(0,0)),(0,24*y))
    def test_measured_swapped_axis_calibration(self):
        p=profile();p.update(map=[[0,-1],[1,0]],scales=[8192/7,8192/7],square_spacing_mm=[15,15],pulse_profile=[6000,10000,4800])
        validate_profile(p)
        for steps,dx,dy,axis,row in [([8192,0],0,-7,'Y',[0,-1]),([-8192,0],0,7,'Y',[0,-1]),
                                    ([0,8192],7,0,'X',[1,0]),([0,-8192],-7,0,'X',[1,0])]:
            run=dict(completed=True,steps=steps,issued=[abs(n) for n in steps],profile=p['pulse_profile'])
            record=measurement(run,dx,dy,True)
            self.assertEqual(record['axis'],axis);self.assertEqual(record['axis_map_candidate'],row)
            self.assertEqual(record['steps_per_mm'],8192/7)
            self.assertFalse(record['automated_movement_ready'])
            self.assertEqual(pulse_target(p,(dx,dy),(0,0)),tuple(steps))
        for invalid in ([[0,1],[0,-1]],[[1,0],[-1,0]],[[0,0],[1,0]],[[1,1],[1,-1]]):
            with self.assertRaises(ValueError): validate_profile(dict(p,map=invalid))
    def test_legacy_corexy_profile_and_firmware_cannot_be_applied(self):
        p=profile();p.pop('kinematics');p['map']=[[1,1],[1,-1]]
        with self.assertRaises(ValueError): validate_profile(p)
        p['kinematics']='cartesian'
        with self.assertRaises(ValueError): validate_profile(p)
        link=Link();actual=link.request
        link.request=lambda cmd,**kw: Frame('STATUS',1,'coordinated=1 transfer=1') if cmd=='MOTION_CAPS' else actual(cmd,**kw)
        with self.assertRaisesRegex(ValueError,'Cartesian firmware'): apply_profile(link,document(),True)
        self.assertNotIn('MOTOR_RESET',link.commands);self.assertNotIn('ARM',link.commands)
        with tempfile.TemporaryDirectory() as temp:
            store=MotorCalibration(Path(temp)/'calibration.json');legacy=document()
            legacy['parameters'].pop('kinematics');legacy['parameters']['map']=[[1,1],[1,-1]]
            store.write(dict(version=1,measurements=[],motion_profile=legacy));before=store.path.read_bytes()
            motion=CalibratedMotion(store)
            self.assertFalse(motion.state()['calibration_ready']);self.assertFalse(motion.readiness(True,link)['ready'])
            self.assertEqual(store.path.read_bytes(),before)
            store.save_profile(profile(),True)
            self.assertEqual(len(missing_checks(store.profile(),True)),len(TRANSFER_CHECKS))
    def test_profile_persistence_preserves_records_and_invalidates_evidence_on_change(self):
        with tempfile.TemporaryDirectory() as temp:
            store=MotorCalibration(Path(temp)/'motor_calibration.json')
            run=dict(completed=True,steps=[16,0],issued=[16,0],profile=[100,200,200])
            store.save(measurement(run,1,0,True));store.save_profile(profile(),True)
            for key in TRANSFER_CHECKS: store.attest(key,'operator fixture','test fixture reference',True)
            self.assertEqual(missing_checks(store.profile(),True),[])
            store.save(measurement(run,1,0,True))
            reopened=MotorCalibration(store.path)
            self.assertEqual(len(reopened.records()),2);self.assertEqual(missing_checks(reopened.profile(),True),[])
            changed=profile();changed['scales'][0]=11
            reopened.save_profile(changed,True)
            self.assertEqual(len(missing_checks(reopened.profile(),True)),len(TRANSFER_CHECKS))
            before=store.path.read_bytes()
            with patch('motor_calibration.os.replace',side_effect=OSError('fixture disk failure')):
                with self.assertRaises(OSError): store.save_profile(profile(),True)
            self.assertEqual(store.path.read_bytes(),before)
            with self.assertRaises(ValueError): store.attest('calibration','','',True)
    def test_apply_requires_real_evidence_and_no_ready_boolean_bypass(self):
        link=Link();doc=document();doc['evidence']={}
        with self.assertRaises(ValueError): apply_profile(link,doc,True)
        self.assertEqual(link.commands,[])
        with tempfile.TemporaryDirectory() as temp:
            store=MotorCalibration(Path(temp)/'calibration.json');store.save_profile(profile(),True)
            motion=CalibratedMotion(store);motion.observe(link)
            motion.accept_caps(link,dict(coordinated='1',transfer='1',axes='xy'))
            readiness=motion.readiness(True,link)
            self.assertFalse(readiness['ready']);self.assertFalse(readiness['can_reference'])
            for key in TRANSFER_CHECKS: store.attest(key,'operator fixture','software fixture',True)
            motion.reload();self.assertTrue(motion.readiness(True,link)['can_reference'])
            motion.applied=store.profile()['fingerprint'];motion.estimated_xy=[110,110]
            self.assertTrue(motion.readiness(True,link)['ready'])
            motion.observe(link,dict(origin='0'));self.assertFalse(motion.readiness(True,link)['ready'])
            motion.observe(None);self.assertFalse(motion.readiness(True,link)['can_reference'])


class PlanningTests(unittest.TestCase):
    def test_direct_and_around_obstacle_and_no_safe_route(self):
        p=profile();obstacles=[(80,80,120,120)]
        path=route(p,(50,100),(150,100),obstacles,1)
        self.assertGreater(len(path),2)
        with self.assertRaises(ValueError): route(p,(100,100),(150,100),obstacles,1)
        with self.assertRaises(ValueError): route(p,(50,100),(150,100),[(80,0,120,360)],1)
    def test_single_piece_plan_uses_real_rules_occupancy_and_timing(self):
        doc=document();mask=occupancy(fen_board(STANDARD_FEN))
        plan=transfer_plan(doc,STANDARD_FEN,'e2e4',mask,square_xy(doc['parameters'],'e3'))
        self.assertEqual(plan['expected'],expected_occupancy(STANDARD_FEN,'e2e4'))
        self.assertEqual(plan['carry'][-1],square_xy(doc['parameters'],'e4'))
        self.assertTrue(plan['budget']['within_limits'])
        for move in ('e2e5','e2f3','e1g1'):
            with self.assertRaises(ValueError): transfer_plan(doc,STANDARD_FEN,move,mask,(190,110))
        with self.assertRaises(ValueError): transfer_plan(doc,STANDARD_FEN,'e2e4',0,(190,110))
        with self.assertRaises(ValueError): transfer_plan(doc,STANDARD_FEN,'e2e4',mask,(30,30))
    def test_blocked_deadlines_missing_dimensions_and_stale_proofs(self):
        mask=occupancy(fen_board(STANDARD_FEN))
        for modify in ('dimensions','proof','time','profile'):
            doc=document()
            if modify=='dimensions': doc['parameters']['transfer']['piece_radii_mm']={}
            elif modify=='proof': del doc['evidence']['magnet']
            elif modify=='time': doc['parameters']['pickup_us']=4900000
            else: doc['parameters']['scales'][0]=13
            if modify in ('dimensions','time'):
                for row in doc['evidence'].values(): row['fingerprint']=fingerprint(doc['parameters'])
            with self.subTest(modify=modify),self.assertRaises(ValueError):
                transfer_plan(doc,STANDARD_FEN,'e2e4',mask,(190,110))


class TransferTests(unittest.TestCase):
    def execute(self,link,cancelled=None):
        return execute_transfer(link,document(),STANDARD_FEN,'e2e4',occupancy(fen_board(STANDARD_FEN)),
            cancelled or threading.Event(),reference_square='e3',reference_confirmed=True)
    def test_sequence_fresh_snapshot_and_safe_shutdown(self):
        link=Link();mask,barrier=self.execute(link)
        self.assertEqual(mask,link.mask);self.assertGreater(barrier,0)
        names=[c.split()[0] for c in link.commands]
        self.assertLess(names.index('MOTOR_REFERENCE'),names.index('MOTION_BEGIN'))
        self.assertLess(names.index('MOTOR_COORD'),names.index('MAGNET'))
        on=link.commands.index('MAGNET ON');off=link.commands.index('MAGNET OFF')
        self.assertTrue(any(c.startswith('MOTOR_COORD') for c in link.commands[on+1:off]))
        self.assertEqual(names.count('SNAPSHOT'),3)
        self.assertLess(names.index('MOTION_END'),max(i for i,v in enumerate(names) if v=='SNAPSHOT'))
        self.assertEqual(link.commands[-1],'STOP');self.assertFalse(link.enabled or link.magnet or link.armed)
    def test_bad_snapshot_cancel_and_error_never_succeed(self):
        link=Link();link.mask=0
        with self.assertRaises(ValueError): self.execute(link)
        self.assertEqual(link.commands[-1],'STOP')
        link=Link();cancel=threading.Event();cancel.set()
        with self.assertRaises(ValueError): self.execute(link,cancel)
        self.assertNotIn('ARM',link.commands)
        link=Link()
        def fail(cmd):
            if cmd.startswith('MOTOR_COORD'): raise TimeoutError('fixture motor timeout')
        link.hook=fail
        with self.assertRaises(TimeoutError): self.execute(link)
        self.assertEqual(link.commands[-1],'STOP');self.assertNotIn('MAGNET ON',link.commands)
    def test_whole_transfer_and_magnet_deadlines_do_not_restart_per_segment(self):
        for trigger in ('MOTOR_COORD','MAGNET ON'):
            link=Link();clock=[0.]
            def delayed(cmd):
                if cmd.startswith(trigger): clock[0]+=31 if trigger=='MOTOR_COORD' else 5.1
            link.hook=delayed
            with patch('calibrated_motion.time.monotonic',side_effect=lambda:clock[0]):
                with self.assertRaises(TimeoutError): self.execute(link)
            self.assertEqual(link.commands[-1],'STOP');self.assertFalse(link.magnet)
    def test_rejected_path_does_not_arm(self):
        link=Link();doc=document();doc['evidence'].pop('path_clearance')
        with self.assertRaises(ValueError): execute_transfer(link,doc,STANDARD_FEN,'e2e4',
            occupancy(fen_board(STANDARD_FEN)),threading.Event(),reference_square='e3',reference_confirmed=True)
        self.assertEqual(link.commands,[])
    def test_runtime_apply_reference_and_absolute_move(self):
        link=Link();doc=document();digest=apply_profile(link,doc,True)
        self.assertEqual(digest,fingerprint(doc['parameters']))
        reference(link,doc['parameters'],'e3',True,threading.Event())
        result=move_xy(link,doc['parameters'],square_xy(doc['parameters'],'g3'),threading.Event())
        self.assertEqual(result,list(square_xy(doc['parameters'],'g3')))
        self.assertNotIn('GOTO',link.commands);self.assertNotIn('MOVE',link.commands)


class SupervisedDemoTests(unittest.TestCase):
    def setup_demo(self):
        p=profile();p.update(positioning_only=True,positioning_limits_mm=[[40,300],[40,300]],
            positioning_error_mm=.5,stopping_clearance_mm=1.)
        p['transfer']['carriage_radius_mm']=4.
        digest=fingerprint(p)
        doc=dict(parameters=p,fingerprint=digest,evidence={key:dict(fingerprint=digest,confirmed=True,
            operator='software fixture',reference='not physical evidence') for key in POSITIONING_CHECKS+('magnet',)})
        class DemoLink(Link):
            wrong=False
            def request(self,cmd,**kw):
                if cmd=='SNAPSHOT':
                    self.commands.append(cmd)
                    mask=0 if self.wrong else 1<<square('f3' if self.released else 'e3')
                    return Frame('SNAPSHOT',1,f'occupy={mask:016X} frame=100 fault=NONE')
                return super().request(cmd,**kw)
        return doc,DemoLink()
    def test_first_supervised_trial_never_grants_transfer_readiness(self):
        doc,link=self.setup_demo();before=copy.deepcopy(doc)
        execute_supervised_demo(link,doc,'e3f3',threading.Event())
        self.assertEqual(doc,before);self.assertEqual(link.commands[-1],'STOP')
        self.assertFalse(link.armed or link.enabled or link.magnet)
        self.assertEqual(sum(c.startswith('MOTOR_COORD') for c in link.commands),1)
        self.assertIn('MOTOR_LIMITS 41.5 298.5 41.5 298.5',link.commands)
        self.assertLess(next(i for i,c in enumerate(link.commands) if c.startswith('MOTION_BEGIN')),link.commands.index('MAGNET ON'))
        with self.assertRaises(ValueError): transfer_plan(doc,STANDARD_FEN,'e2e4',occupancy(fen_board(STANDARD_FEN)),[190,110])
    def test_rejects_missing_checks_outside_range_nonadjacent_and_wrong_occupancy(self):
        for change in ('magnet','margin','delay','outside','far','board'):
            doc,link=self.setup_demo();move='e3f3'
            if change=='magnet': del doc['evidence']['magnet']
            elif change=='margin': doc['parameters']['positioning_error_mm']=None
            elif change=='delay': doc['parameters']['pickup_us']=4900000
            elif change=='outside': move='a1b1'
            elif change=='far': move='e3g3'
            else: link.wrong=True
            with self.subTest(change=change),self.assertRaises(ValueError): execute_supervised_demo(link,doc,move,threading.Event())
            self.assertNotIn('ARM',link.commands);self.assertNotIn('MAGNET ON',link.commands)
    def test_stop_failure_and_changed_arrival_always_disable(self):
        for failure in ('stop','timeout','snapshot'):
            doc,link=self.setup_demo();cancel=threading.Event()
            def hook(cmd):
                if cmd=='MAGNET ON' and failure=='stop': cancel.set()
                if cmd.startswith('MOTOR_COORD') and failure=='timeout': raise TimeoutError('fixture timeout')
                if cmd=='MAGNET OFF' and failure=='snapshot': link.wrong=True
            link.hook=hook
            with self.subTest(failure=failure),self.assertRaises((ValueError,TimeoutError)):
                execute_supervised_demo(link,doc,'e3f3',cancel)
            self.assertEqual(link.commands[-1],'STOP');self.assertFalse(link.armed or link.enabled or link.magnet)
    def test_idle_and_magnet_deadlines_are_not_extended(self):
        for phase in ('reference','carry'):
            doc,link=self.setup_demo();clock=[0.]
            def hook(cmd):
                if (phase=='reference' and cmd.startswith('MOTOR_REFERENCE')) or (phase=='carry' and cmd.startswith('MOTOR_COORD')):
                    clock[0]+=5
            link.hook=hook
            with patch('calibrated_motion.time.monotonic',side_effect=lambda:clock[0]):
                with self.assertRaises(TimeoutError): execute_supervised_demo(link,doc,'e3f3',threading.Event())
            self.assertEqual(link.commands[-1],'STOP');self.assertFalse(link.magnet or link.enabled)
            if phase=='reference': self.assertNotIn('MAGNET ON',link.commands)


class ServiceTests(unittest.TestCase):
    def setUp(self):
        self.h=Harness();self.s=self.h.s;self.s.end();self.s.maybe_search=lambda **kwargs:None
        self.s.prepare('pvc',1,2,'b',5,automated_movement=True)
        self.s.on_board(self.h.mask());self.s.check();self.s.start(True)
        from concurrent.futures import Future
        answer=Future();answer.set_result('e2e4')
        self.s.search,self.s.search_key,self.s.search_role=answer,(self.s.generation,self.s.game.fen()),'computer'
        self.s.poll_search()
        self.core=UiCore(self.h.store,session=self.s,now=self.h.clock,automatic_motion=True)
        self.link=Link();self.core.link=self.link;self.core.last_ports=self.core.last_poll=self.h.clock()
        self.configure(profile())
    def configure(self,p):
        store=self.core.calibrated_motion.store;store.save_profile(p,True)
        for key in TRANSFER_CHECKS: store.attest(key,'operator fixture','software-only test',True)
        motion=self.core.calibrated_motion;motion.observe(self.link);motion.reload()
        motion.accept_caps(self.link,dict(coordinated='1',transfer='1',axes='xy'))
    def tearDown(self):
        self.core.close();self.h.close()
    def settle(self,condition):
        deadline=time.monotonic()+3
        while time.monotonic()<deadline:
            self.core.update()
            if condition(): return
            time.sleep(.002)
        self.fail(self.core.state())
    def request(self):
        self.core.handle(dict(cmd='execute_computer',move='e2e4',reference_square='e3',
                              reference_confirmed=True,hardware_confirmed=True))
    def test_supervised_interior_demo_has_no_game_or_evidence_side_effects(self):
        self.s.end();doc,link=SupervisedDemoTests().setup_demo();self.link=link;self.core.link=link
        store=self.core.calibrated_motion.store;store.save_profile(doc['parameters'],True)
        for key in doc['evidence']: store.attest(key,'software fixture','not physical evidence',True)
        before=list(self.h.store.db.iterdump());evidence=copy.deepcopy(store.profile()['evidence'])
        self.core.handle(dict(cmd='motor_diag_enter'));self.settle(lambda:self.core.motor_diagnostics.phase=='idle')
        self.core.handle(dict(cmd='motor_diag_authorize',enabled=True))
        request=dict(cmd='motor_diag_transfer',move='e3f3',supervised_demo=True,hardware_confirmed=True,identity_confirmed=True)
        with self.assertRaises(ValueError): self.core.handle(dict(request,hardware_confirmed=False))
        self.assertNotIn('ARM',link.commands)
        self.core.handle(request)
        self.settle(lambda:self.core.motor_diagnostics.last_run is not None)
        self.assertEqual(self.core.motor_diagnostics.last_run['operation'],'supervised_demo')
        self.assertEqual(link.commands[-1],'STOP');self.assertEqual(list(self.h.store.db.iterdump()),before)
        self.assertEqual(store.profile()['evidence'],evidence)
        self.assertFalse(self.core.automatic_movement_readiness()['ready'])
        self.assertFalse(self.core.calibrated_motion.state()['transfer_verified'])
    def test_existing_transaction_accepts_only_after_completed_transfer_and_fresh_board(self):
        self.request()
        self.assertEqual(self.s.game.move_history,[])
        self.settle(lambda:self.s.game.move_history==['e2e4'])
        self.assertEqual(self.s.feedback_command,'MARK e2 e4 LEGAL')
        self.assertFalse(self.s.motion_active)
        rows=self.h.store.db.execute('SELECT uci FROM game_moves WHERE game_id=?',(self.s.game_id,)).fetchall()
        self.assertEqual([row[0] for row in rows],['e2e4'])
        self.assertFalse(self.core.calibrated_motion.state()['reference_valid'])
    def test_rejected_plan_preserves_manual_leds_game_and_clocks_without_arming(self):
        p=profile();p['transfer']['piece_radii_mm']=dict.fromkeys('pnbrqk',25.)
        self.configure(p);before=(self.s.game.fen(),self.s.clock_values(),list(self.h.store.db.iterdump()))
        self.request();self.settle(lambda:self.core.motion_job is None)
        self.assertEqual(self.core.fault,'');self.assertFalse(self.s.paused)
        self.assertEqual(self.s.feedback_command,'MARK e2 e4 LEGAL')
        self.assertNotIn('ARM',self.link.commands)
        self.assertEqual(before,(self.s.game.fen(),self.s.clock_values(),list(self.h.store.db.iterdump())))
    def test_failed_snapshot_does_not_advance_accepted_position(self):
        self.link.mask=0;self.request();self.settle(lambda:bool(self.core.fault))
        self.assertEqual(self.s.game.fen(),STANDARD_FEN);self.assertEqual(self.s.game.move_history,[])
        self.assertTrue(self.s.paused);self.assertIn('STOP',self.link.commands)
    def test_changed_then_restored_board_cancels_preflight_without_arming(self):
        entered=threading.Event();release=threading.Event()
        actual=transfer_plan
        def wait_plan(*args):
            entered.set()
            if not release.wait(2): raise TimeoutError('test fixture release')
            return actual(*args)
        try:
            with patch('ui_service.transfer_plan',side_effect=wait_plan):
                self.request();self.assertTrue(entered.wait(1))
                initial=self.s.mask
                self.link.events.put(Frame('BOARD',None,f'{initial:016X}'));self.core.update()
                self.assertFalse(self.core.motion_cancel.is_set())
                self.link.events.put(Frame('BOARD',None,f'{initial & ~(1<<12):016X}'))
                self.link.events.put(Frame('BOARD',None,f'{initial:016X}'))
                self.core.update();self.assertTrue(self.core.motion_cancel.is_set())
                release.set();self.settle(lambda:self.core.motion_job is None)
                self.assertNotIn('ARM',self.link.commands)
                self.assertEqual(self.s.game.move_history,[]);self.assertFalse(self.s.paused)
        finally: release.set()
    def test_calibration_apply_reference_jog_square_origin_and_stop(self):
        self.s.end();self.core.handle(dict(cmd='motor_diag_enter'))
        self.settle(lambda:self.core.motor_diagnostics.phase=='idle')
        self.core.handle(dict(cmd='motor_diag_authorize',enabled=True))
        def run(action,**kwargs):
            self.core.handle(dict(cmd='motor_diag_calibrated',action=action,hardware_confirmed=True,**kwargs))
            self.settle(lambda:self.core.motor_diagnostics.run_future is None and self.core.motor_diagnostics.phase=='idle')
        run('apply');self.assertTrue(self.core.calibrated_motion.state()['applied'])
        run('reference',square='e3');self.assertTrue(self.core.motor_diagnostics.holding)
        origin=self.core.calibrated_motion.manual_origin[:]
        stops=self.link.commands.count('STOP')
        self.core.handle(dict(cmd='motor_diag_refresh'))
        self.settle(lambda:self.core.motor_diagnostics.phase=='idle')
        self.assertEqual(self.link.commands.count('STOP'),stops)
        run('xy',delta_mm=[1,0]);self.assertEqual(self.core.calibrated_motion.estimated_xy,[origin[0]+1,origin[1]])
        run('square',square='f3');run('origin')
        self.assertEqual(self.core.calibrated_motion.estimated_xy,origin)
        self.core.handle(dict(cmd='motor_diag_stop'));self.settle(lambda:self.core.motor_diagnostics.stop_job is None)
        self.assertFalse(self.core.calibrated_motion.state()['reference_valid'])
        self.assertFalse(self.link.enabled)
    def test_distance_and_expired_hold_stop(self):
        self.s.end()
        self.core.handle(dict(cmd='motor_diag_enter'))
        self.settle(lambda:self.core.motor_diagnostics.phase=='idle')
        self.core.handle(dict(cmd='motor_diag_authorize',enabled=True))
        def run(action,**kwargs):
            self.core.handle(dict(cmd='motor_diag_calibrated',action=action,hardware_confirmed=True,**kwargs))
            self.settle(lambda:self.core.motor_diagnostics.run_future is None)
        run('apply')
        run('reference',square='e3')
        initial=self.core.calibrated_motion.estimated_xy[:]
        run('distance',direction='X+',cm=.5,speed='start')
        self.assertEqual(self.core.calibrated_motion.estimated_xy,[initial[0]+5,initial[1]])
        self.core.handle(dict(cmd='motor_diag_calibrated',action='hold',direction='Y+',speed='start',hardware_confirmed=True))
        self.core.motor_diagnostics.hold_until=time.monotonic()-1
        self.settle(lambda:self.core.motor_diagnostics.stop_job is None and not self.core.motor_diagnostics.holding)
        self.assertIn('STOP',self.link.commands)
        self.assertFalse(self.core.calibrated_motion.state()['reference_valid'])

    def test_toggle_off_during_transfer_preserves_current_transaction(self):
        def turn_off(command):
            if command=='MAGNET ON':
                self.core.handle(dict(cmd='automated_movement',enabled=False))
        self.link.hook=turn_off
        self.request()
        self.settle(lambda:self.s.game.move_history==['e2e4'])
        self.assertFalse(self.s.automated_movement)
        self.assertFalse(self.s.paused)

    def test_board_restart_invalidates_reference_and_faults_diagnostic_owner(self):
        self.s.end();self.core.handle(dict(cmd='motor_diag_enter'))
        self.settle(lambda:self.core.motor_diagnostics.phase=='idle')
        motion=self.core.calibrated_motion
        motion.applied='software fixture';motion.manual_origin=[1,2];motion.estimated_xy=[1,2]
        self.link.events.put(Frame('HELLO',None,'SCB'))
        self.core.update()
        self.assertEqual(self.core.fault,'Board restarted')
        self.assertFalse(motion.state()['reference_valid'])
        self.assertFalse(motion.capabilities)
        self.assertIsNone(motion.capability_link)
        self.assertIn('STOP',self.link.commands)

    def test_diagnostic_transfer_verifies_snapshot_without_mutating_game_records(self):
        self.s.end();self.core.handle(dict(cmd='motor_diag_enter'))
        self.settle(lambda:self.core.motor_diagnostics.phase=='idle')
        self.core.handle(dict(cmd='motor_diag_authorize',enabled=True))
        for action,extra in [('apply',{}),('reference',dict(square='e3'))]:
            self.core.handle(dict(cmd='motor_diag_calibrated',action=action,hardware_confirmed=True,**extra))
            self.settle(lambda:self.core.motor_diagnostics.run_future is None and self.core.motor_diagnostics.phase=='idle')
        before=list(self.h.store.db.iterdump())
        with self.assertRaises(ValueError): self.core.handle(dict(cmd='motor_diag_transfer',move='e2e4',hardware_confirmed=True))
        self.core.handle(dict(cmd='motor_diag_transfer',move='e2e4',hardware_confirmed=True,identity_confirmed=True))
        self.settle(lambda:self.core.motor_diagnostics.last_run is not None)
        self.assertEqual(self.core.motor_diagnostics.last_run['operation'],'transfer')
        self.assertEqual(self.s.game.fen(),STANDARD_FEN)
        self.assertEqual(before,list(self.h.store.db.iterdump()))
        self.assertFalse(self.core.calibrated_motion.state()['reference_valid'])


if __name__=='__main__': unittest.main()
