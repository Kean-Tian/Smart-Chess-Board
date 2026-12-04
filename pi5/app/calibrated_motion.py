"""Measured runtime configuration, conservative geometry and bounded transport.

Pure planning is not physical verification. All hardware entry points require
explicit operator attestation bound to this exact configuration fingerprint.
Logical chess coordinates never pass through the serial rank adapter twice:
only numeric mechanical coordinates are sent to MOTOR_COORD/MOTOR_REFERENCE.
"""
# 用实测参数规划并执行受限移动。
import argparse
import copy
import hashlib
import heapq
import json
import math
import time

from board_game import Game, fen_board, occupancy, expected_occupancy, square
from motion_timing import transfer_budget
from ui_hardware import values, stopped_status, fresh_snapshot

BASE_CHECKS=('electrical','calibration','direction_mapping','travel_limits','motor_profile')
TRANSFER_CHECKS=BASE_CHECKS+('reference_alignment','coordinated_motion','path_clearance','magnet','timing','piece_transfer')
POSITIONING_CHECKS=BASE_CHECKS+('reference_settling','interior_travel')
EVIDENCE_CHECKS=tuple(dict.fromkeys(TRANSFER_CHECKS+POSITIONING_CHECKS))


# 检查数字是否有效、有没有超范围。
def number(value, positive=False):
    if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(value) or (positive and value<=0):
        raise ValueError('Every mechanical parameter must be an explicit finite measured value')
    return value


# 检查是不是两个有效数字。
def pair(value,positive=False):
    if not isinstance(value,list) or len(value)!=2: raise ValueError('Expected two measured coordinates/scales')
    return [number(v,positive) for v in value]


# 检查电机比例、方向、范围和时间。
def validate_profile(data):
    if not isinstance(data,dict): raise ValueError('A measured motion profile is required')
    p=copy.deepcopy(data)
    if not isinstance(p.get('positioning_only',False),bool): raise ValueError('positioning_only must be boolean')
    if p.get('kinematics')!='cartesian':
        raise ValueError('Independent Cartesian calibration required; legacy CoreXY profiles need remeasurement and new evidence')
    for key in ('scales','square_spacing_mm'): pair(p.get(key),True)
    pair(p.get('a1_xy_mm'))
    mapping=p.get('map');axes=p.get('board_axes')
    if (not isinstance(mapping,list) or len(mapping)!=2 or any(not isinstance(row,list) or len(row)!=2 for row in mapping)
            or any(isinstance(v,bool) or v not in (-1,0,1) for row in mapping for v in row)
            or any(sum(abs(v) for v in row)!=1 for row in mapping)
            or sum(mapping[0][i]*mapping[1][i] for i in range(2))!=0):
        raise ValueError('Independent axes require one +/-1 per motor row and one motor per X/Y axis')
    if (not isinstance(axes,list) or len(axes)!=2 or any(not isinstance(row,list) or len(row)!=2 for row in axes)
            or any(isinstance(v,bool) or v not in (-1,0,1) for row in axes for v in row)
            or any(sum(abs(v) for v in row)!=1 for row in axes)
            or sum(axes[0][i]*axes[1][i] for i in range(2))!=0):
        raise ValueError('Board file/rank axes must be a measured signed permutation')
    limits=p.get('limits_mm')
    if not isinstance(limits,list) or len(limits)!=2: raise ValueError('Measured X/Y limits required')
    for row in limits:
        pair(row)
        if row[0]>=row[1]: raise ValueError('Travel limits must be increasing')
    interior=p.get('positioning_limits_mm')
    if interior is not None:
        if not isinstance(interior,list) or len(interior)!=2: raise ValueError('Two verified interior axis ranges required')
        for i,row in enumerate(interior):
            pair(row)
            if not limits[i][0]<=row[0]<row[1]<=limits[i][1]: raise ValueError('Interior positioning range must lie within physical travel')
    if p.get('positioning_only') or interior is not None:
        for key in ('positioning_error_mm','stopping_clearance_mm'):
            v=p.get(key)
            if v is not None and number(v)<0: raise ValueError('Positioning error/stop margins must be measured nonnegative values')
    for key in ('speed_mm_s','acceleration_mm_s2'): number(p.get(key),True)
    profile=p.get('pulse_profile')
    if not isinstance(profile,list) or len(profile)!=3 or any(isinstance(v,bool) or not isinstance(v,int) for v in profile):
        raise ValueError('Explicit start/max STEP/s and acceleration STEP/s2 required')
    if not 1<=profile[0]<=profile[1]<=10000 or not 1<=profile[2]<=1000000:
        raise ValueError('Pulse profile exceeds existing driver bounds')
    if p.get('microsteps')!=16 or isinstance(p.get('microsteps'),bool): raise ValueError('Confirm actual 1/16 driver wiring')
    for key,limit in (('pickup_us',5000000),('release_us',30000000),('reference_settle_us',5000000)):
        v=p.get(key)
        if p.get('positioning_only') and v is None: continue
        if isinstance(v,bool) or not isinstance(v,int) or not 0<=v<limit: raise ValueError('Explicit bounded settling times required')
    q=sum(1/v for v in p['scales'])
    if not math.isfinite(q): raise ValueError('Motor scale cannot represent bounded coordinates')
    for i in range(64):
        xy=square_xy(p,chr(97+i%8)+str(1+i//8))
        if not inside(p,xy,0 if p.get('positioning_only') else q): raise ValueError('All square centres need measured travel and quantization clearance')
        pulse_target(p,xy,p['a1_xy_mm'])
    return p


# 给配置做个标记，改动后旧验证失效。
def fingerprint(profile):
    return hashlib.sha256(json.dumps(profile,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()


# 列出定位还需要哪些条件。
def positioning_requirements(p):
    """Allow offline provisional storage, never bypass runtime clearance/timing."""
    if not p or not (p.get('positioning_only') or p.get('positioning_limits_mm') is not None): return []
    missing=[]
    v=p.get('reference_settle_us')
    if isinstance(v,bool) or not isinstance(v,int) or not 0<=v<5000000: missing.append('reference_settle_us')
    q=sum(1/v for v in p['scales'])
    interior=p.get('positioning_limits_mm')
    for key in ('positioning_error_mm','stopping_clearance_mm'):
        if p.get(key) is None: missing.append(key)
    margin=q+sum(p.get(key) or 0 for key in ('positioning_error_mm','stopping_clearance_mm'))
    if interior is None or any(row[1]-row[0]<=2*margin for row in interior): missing.append('positioning_limits_mm')
    return missing


# 检查位置是否在已验证范围里。
def positioning_inside(p,point,margin):
    if not p.get('positioning_only') and p.get('positioning_limits_mm') is None: return inside(p,point,margin)
    if any(p.get(key) is None for key in ('positioning_error_mm','stopping_clearance_mm')): return False
    margin+=p['positioning_error_mm']+p['stopping_clearance_mm']
    if not inside(p,point,margin): return False
    bounds=p.get('positioning_limits_mm')
    return bounds is not None and all(bounds[i][0]+margin<=point[i]<=bounds[i][1]-margin for i in range(2))


# 把可用范围换成固件需要的格式。
def firmware_positioning_limits(p):
    if not p.get('positioning_only') and p.get('positioning_limits_mm') is None: return p['limits_mm']
    margin=p['positioning_error_mm']+p['stopping_clearance_mm']
    return [[row[0]+margin,row[1]-margin] for row in p['positioning_limits_mm']]


# 找出还没验证的项目。
def missing_checks(document,transfer=False):
    p=document.get('parameters') if isinstance(document,dict) else None
    if p is None: return list(TRANSFER_CHECKS if transfer else BASE_CHECKS)
    digest=fingerprint(p);evidence=document.get('evidence',{})
    checks=TRANSFER_CHECKS if transfer else POSITIONING_CHECKS if p.get('positioning_only') else BASE_CHECKS
    if p.get('positioning_limits_mm') is not None:
        checks=tuple(dict.fromkeys(checks+POSITIONING_CHECKS))
    missing=[key for key in checks
            if not isinstance(evidence.get(key),dict) or evidence[key].get('fingerprint')!=digest
            or evidence[key].get('confirmed') is not True or not evidence[key].get('operator')
            or not evidence[key].get('reference')]
    return missing+positioning_requirements(p)+(['provisional_profile'] if document.get('provisional') else [])


# 检查坐标有没有越界。
def inside(p,point,margin=0):
    return all(math.isfinite(point[i]) and p['limits_mm'][i][0]+margin<=point[i]<=p['limits_mm'][i][1]-margin for i in range(2))


# 把棋盘格换成机械 X、Y 坐标。
def square_xy(p,name):
    i=square(name);file=i%8;rank=i//8
    return tuple(p['a1_xy_mm'][j]+p['board_axes'][0][j]*file*p['square_spacing_mm'][0]
                 +p['board_axes'][1][j]*rank*p['square_spacing_mm'][1] for j in range(2))


# 把毫米换成步数，检查是否超范围。
def pulse_target(p,point,reference):
    # Match C llround: ties away from zero, not Python banker's rounding.
    def rounded(v):
        if not math.isfinite(v) or abs(v)>1000000000: raise ValueError('Position exceeds controller pulse-coordinate range')
        return math.floor(v+.5) if v>=0 else math.ceil(v-.5)
    return tuple(rounded(p['scales'][i]*sum(p['map'][i][j]*(point[j]-reference[j]) for j in range(2))) for i in range(2))


# 检查这段路有没有碰到禁入区。
def _hits(a,b,rect):
    """Closed segment/closed AABB test; touching an inflated obstacle is blocked."""
    lo,hi=0.,1.
    for i in range(2):
        d=b[i]-a[i];mn,mx=rect[i],rect[i+2]
        if d==0:
            if not mn<=a[i]<=mx: return False
        else:
            u,v=(mn-a[i])/d,(mx-a[i])/d
            lo=max(lo,min(u,v));hi=min(hi,max(u,v))
            if lo>hi: return False
    return True


# 绕开棋子和禁入区，寻找可走路径。
def route(p,start,end,rectangles,margin):
    """Visibility graph over conservative rectangular obstacle envelopes."""
    if not positioning_inside(p,start,margin) or not positioning_inside(p,end,margin): raise ValueError('Route endpoint outside verified travel envelope')
    if any(_hits(start,start,r) or _hits(end,end,r) for r in rectangles): raise ValueError('Route endpoint intersects a clearance envelope')
    if start==end: return [tuple(start)]
    nodes=[tuple(start),tuple(end)]
    for x0,y0,x1,y1 in rectangles:
        for point in ((x0-margin,y0-margin),(x0-margin,y1+margin),(x1+margin,y0-margin),(x1+margin,y1+margin)):
            if positioning_inside(p,point,margin) and not any(_hits(point,point,r) for r in rectangles): nodes.append(point)
    distances={0:0.};previous={};queue=[(0.,0)];visited=set()
    while queue:
        cost,i=heapq.heappop(queue)
        if i in visited: continue
        visited.add(i)
        if i==1:
            path=[1]
            while path[-1]!=0: path.append(previous[path[-1]])
            return [nodes[n] for n in reversed(path)]
        for j,b in enumerate(nodes):
            if j in visited or any(_hits(nodes[i],b,r) for r in rectangles): continue
            new=cost+math.dist(nodes[i],b)
            if new<distances.get(j,math.inf):
                distances[j]=new;previous[j]=i;heapq.heappush(queue,(new,j))
    raise ValueError('No collision-free verified route; execute the computer move manually')


# 估算这一段最多需要多久。
def segment_budget(p,a,b):
    delta=[b[j]-a[j] for j in range(2)];distance=math.hypot(*delta)
    # Worst endpoint rounding plus the coordinated DDA envelope; never rely on
    # a favourable previous rounding residual to make a deadline pass.
    pulses=math.ceil(max(p['scales'][i]*abs(sum(p['map'][i][j]*delta[j] for j in range(2)))+1 for i in range(2)))
    if distance==0: return 0
    if pulses>32768: raise ValueError('Segment exceeds bounded pulse count')
    start,maximum,acceleration=p['pulse_profile']
    if pulses/start+.1>=29: raise ValueError('Segment exceeds nominal motion budget')
    density=pulses/distance
    if start>math.floor(min(maximum,p['speed_mm_s']*density)) or math.floor(min(acceleration,p['acceleration_mm_s2']*density))<1:
        raise ValueError('Pulse profile exceeds approved Cartesian speed/acceleration')
    return (pulses/start+.1+pulses*.000002)*1000000


# 检查棋子大小、间距和搬运计时。
def transfer_settings(p):
    if p.get('positioning_only'): raise ValueError('Positioning-only profile forbids magnet/transfer operations')
    settings=p.get('transfer')
    if not isinstance(settings,dict): raise ValueError('Measured collision geometry/timing is missing')
    radii=settings.get('piece_radii_mm')
    if not isinstance(radii,dict) or set(radii)!=set('pnbrqk'): raise ValueError('Measure all piece bounding radii')
    for v in radii.values(): number(v,True)
    for key in ('carriage_radius_mm','clearance_mm','planner_margin_mm'): number(settings.get(key),True)
    if not settings.get('magnetic_clearance_mm'):
        raise ValueError('Measure transfer.magnetic_clearance_mm (safe center separation)')
    number(settings['magnetic_clearance_mm'],True)
    zones=settings.get('exclusion_zones_mm')
    if not isinstance(zones,list) or len(zones)>64: raise ValueError('Declare measured exclusion zones explicitly')
    for z in zones:
        if not isinstance(z,list) or len(z)!=4: raise ValueError('Exclusion zone needs xmin,ymin,xmax,ymax')
        for v in z: number(v)
        if z[0]>=z[2] or z[1]>=z[3]: raise ValueError('Invalid exclusion zone')
    timing=settings.get('timing_us')
    if not isinstance(timing,dict): raise ValueError('Measured timing overheads required')
    for key in ('prepare','snapshot','magnet_on','magnet_off','scheduler_margin','segment_overhead'): number(timing.get(key),True)
    if (timing['prepare']<p['reference_settle_us'] or timing['prepare']+timing['scheduler_margin']>=5000000
            or timing['snapshot']+timing['magnet_on']+p['pickup_us']+2*timing['segment_overhead']+timing['scheduler_margin']>=5000000
            or timing['magnet_off']+p['release_us']+timing['segment_overhead']+timing['scheduler_margin']>=5000000):
        raise ValueError('Reference/pickup/release would exceed the unchanged 5 s idle motor hold')
    return settings


# 规划接近和搬运路径，算出预期占用。
def transfer_plan(document,fen,move,mask,current_xy):
    p=validate_profile(document['parameters'])
    missing=missing_checks(document,True)
    if missing: raise ValueError('Physical verification missing: '+', '.join(missing))
    board=fen_board(fen)
    with Game(fen=fen) as game:
        if not isinstance(move,str) or move not in game.legal_moves(): raise ValueError('Production rules reject this move')
    if (len(move)!=4 or square(move[:2]) not in board or square(move[2:]) in board or
            (board[square(move[:2])].lower()=='k' and abs(square(move[:2])%8-square(move[2:])%8)>1)
            or (board[square(move[:2])].lower()=='p' and move[0]!=move[2])):
        raise ValueError('Only single-piece noncapture/nonpromotion moves are eligible')
    if mask!=occupancy(board): raise ValueError('Fresh sensed occupancy must match accepted position')
    settings=transfer_settings(p);radii=settings['piece_radii_mm']
    carriage=settings['carriage_radius_mm'];clearance=settings['clearance_mm']
    margin=settings['planner_margin_mm']+sum(1/v for v in p['scales'])
    moving=max(carriage,radii[board[square(move[:2])].lower()])
    obstacles=[]
    approach_obstacles=[]
    for i,piece in board.items():
        if i==square(move[:2]): continue
        x,y=square_xy(p,chr(97+i%8)+str(1+i//8))
        # The carriage is below the pieces. Magnetic stand-off is measured center-to-center.
        r=max(radii[piece.lower()]+radii[board[square(move[:2])].lower()]+clearance,
              settings['magnetic_clearance_mm'])+margin
        obstacles.append((x-r,y-r,x+r,y+r))
        approach_obstacles.append(obstacles[-1])
    zones=settings['exclusion_zones_mm']
    for z in zones:
        r=carriage+clearance+margin
        approach_obstacles.append((z[0]-r,z[1]-r,z[2]+r,z[3]+r))
        r=moving+clearance+margin;obstacles.append((z[0]-r,z[1]-r,z[2]+r,z[3]+r))
    source=square_xy(p,move[:2]);destination=square_xy(p,move[2:])
    approach=route(p,tuple(current_xy),source,approach_obstacles,margin)
    carry=route(p,source,destination,obstacles,margin)
    timing=settings['timing_us']
    def duration(path): return sum(segment_budget(p,a,b)+timing['segment_overhead'] for a,b in zip(path,path[1:]))
    budget=transfer_budget(approach_us=duration(approach)+timing['prepare']+timing['snapshot'],pickup_us=p['pickup_us']+timing['magnet_on'],carry_us=duration(carry),
        magnet_off_us=timing['magnet_off'],release_us=p['release_us'],snapshot_us=timing['snapshot'],
        scheduler_margin_us=timing['scheduler_margin'],measured=True)
    if budget['status']!='BOUNDED': raise ValueError('Whole transfer must fit <30 s and magnet ON <5 s; use manual execution')
    return dict(approach=approach,carry=carry,budget=budget,expected=expected_occupancy(fen,move),fingerprint=fingerprint(p))


# 把已确认配置发给 MCU，再核对。
def apply_profile(link,document,confirmed,cancelled=None,*,supervised_demo=False):
    if confirmed is not True: raise ValueError('Explicit calibration application confirmation required')
    p=validate_profile(document['parameters']);missing=missing_checks(document)
    if missing: raise ValueError('Unverified calibration: '+', '.join(missing))
    if supervised_demo and demo_requirements(document): raise ValueError('Supervised demo checks incomplete')
    stopped_status(link)
    caps=values(link.request('MOTION_CAPS',timeout=.6))
    if caps.get('axes')!='xy':
        raise ValueError('Independent Cartesian firmware required before applying calibration')
    if p.get('positioning_only') and caps.get('pos')!='1':
        raise ValueError('Magnet-OFF positioning firmware capability required')
    commands=['MOTOR_RESET','MOTOR_MAP '+' '.join(str(v) for row in p['map'] for v in row),
        'MOTOR_SCALE '+' '.join(format(v,'.12g') for v in p['scales']),
        'MOTOR_LIMITS '+' '.join(format(v,'.12g') for row in firmware_positioning_limits(p) for v in row),
        f"MOTOR_PROFILE {p['speed_mm_s']:.12g} {p['acceleration_mm_s2']:.12g}",'MOTOR_MICROSTEPS 16',
        'MOTOR_GEOMETRY '+' '.join(format(v,'.12g') for v in p['square_spacing_mm']+p['a1_xy_mm'])]
    if not p.get('positioning_only') or supervised_demo: commands.append(f"MOTOR_TIMING {p['pickup_us']} {p['release_us']}")
    try:
        for command in commands:
            if cancelled and cancelled.is_set(): raise ValueError('Calibration application stopped')
            if link.request(command,timeout=.6).kind!='ACK': raise ValueError('Calibration command not acknowledged')
        status=values(link.request('MOTOR_STATUS',timeout=.6))
        caps=values(link.request('MOTION_CAPS',timeout=.6))
        expected='63' if p.get('positioning_only') and not supervised_demo else '127'
        if status.get('config')!=expected or status.get('origin')!='0' or caps.get('coordinated')!='1':
            raise ValueError('Controller calibration/capability verification failed')
        return fingerprint(p)
    except BaseException:
        link.request('STOP',timeout=.6);raise


# 读取估计位置，不是实测位置。
def position(link):
    frame=link.request('MOTOR_POSITION',timeout=.6);row=values(frame)
    if frame.kind!='STATUS' or row.get('estimated')!='1': raise ValueError('Manual mechanical reference required')
    return pair([float(row['x_mm']),float(row['y_mm'])])


# 在用户确认的格子建立位置参考。
def reference(link,p,name,confirmed,cancelled=None):
    if confirmed is not True: raise ValueError('Manually align carriage and confirm the known square before enabling')
    if positioning_requirements(p): raise ValueError('Positioning measurements missing: '+', '.join(positioning_requirements(p)))
    point=square_xy(p,name)
    if not positioning_inside(p,point,sum(1/v for v in p['scales'])):
        raise ValueError('Manual reference square must lie inside the verified interior positioning range')
    stopped_status(link)
    try:
        if cancelled and cancelled.is_set(): raise ValueError('Reference cancelled')
        link.request('ARM',timeout=.6)
        if cancelled and cancelled.is_set(): raise ValueError('Reference cancelled')
        link.request('MOTOR_ENABLE CONFIRM',timeout=.6)
        if cancelled:
            if cancelled.wait(p['reference_settle_us']/1000000): raise ValueError('Reference settling cancelled')
        else: time.sleep(p['reference_settle_us']/1000000)
        if cancelled and cancelled.is_set(): raise ValueError('Reference cancelled')
        link.request(f'MOTOR_REFERENCE {point[0]:.12g} {point[1]:.12g}',timeout=.6)
        return position(link)
    except BaseException:
        link.request('STOP',timeout=.6);raise


# 检查边界后移动，并等待完成。
def move_xy(link,p,target,cancelled,deadline=None):
    if positioning_requirements(p): raise ValueError('Positioning measurements missing: '+', '.join(positioning_requirements(p)))
    if p.get('positioning_only') and values(link.request('STATUS',timeout=.6)).get('magnet')!='0':
        raise ValueError('Positioning requires electromagnet OFF')
    point=pair(list(target));current=position(link)
    margin=sum(1/v for v in p['scales'])
    if not positioning_inside(p,point,margin): raise ValueError('Cartesian target outside calibrated positioning limits')
    if not positioning_inside(p,current,margin):
        raise ValueError('Current reference lies outside the verified interior positioning range')
    nominal=segment_budget(p,current,point)
    if cancelled.is_set() or (deadline is not None and time.monotonic()+nominal/1000000>=deadline):
        raise ValueError('Movement cancelled or remaining whole-transfer time is insufficient')
    rates=' '.join(str(v) for v in p['pulse_profile'])
    reply=link.request(f'MOTOR_COORD {point[0]:.12g} {point[1]:.12g} {rates} CONFIRM',timeout=min(30,deadline-time.monotonic()) if deadline else 30,wait_done=True)
    if reply.kind!='DONE' or cancelled.is_set(): raise ValueError('Coordinated movement did not complete')
    return position(link)


# 接近、吸取、搬运、释放，再核对棋盘。
def execute_transfer(link,document,fen,move,mask,cancelled,*,reference_square=None,reference_confirmed=False,stage=lambda name: None):
    """No game mutation here. Caller accepts only our correlated fresh snapshot."""
    p=validate_profile(document['parameters'])
    # Validate EVERYTHING geometrical/timing before the first ARM/enable.
    current=square_xy(p,reference_square) if reference_square else position(link)
    plan=transfer_plan(document,fen,move,mask,current)
    if reference_square and reference_confirmed is not True: raise ValueError('Physical reference confirmation required')
    deadline=time.monotonic()+30
    try:
        if cancelled.is_set(): raise ValueError('Transfer cancelled')
        if reference_square:
            apply_profile(link,document,True,cancelled)
            reference(link,p,reference_square,reference_confirmed,cancelled)
        initial,_=fresh_snapshot(link)
        if initial!=mask: raise ValueError('Physical board changed before approach')
        remaining_budget=(plan['budget']['total_us']-p['transfer']['timing_us']['prepare'])/1000000
        if time.monotonic()+remaining_budget>=deadline: raise TimeoutError('Preparation consumed the remaining whole-transfer budget')
        caps=values(link.request('MOTION_CAPS',timeout=.6))
        if caps.get('transfer')!='1': raise ValueError('Coordinated transfer firmware is required')
        link.request(f'MOTION_BEGIN {max(1,int((deadline-time.monotonic())*1000))} CONFIRM',timeout=.6)
        stage('Moving to source')
        for target in plan['approach'][1:]: move_xy(link,p,target,cancelled,deadline)
        if cancelled.is_set(): raise ValueError('Transfer cancelled before pickup')
        before_pickup,_=fresh_snapshot(link)
        if before_pickup!=mask: raise ValueError('Physical board changed before pickup')
        timing=p['transfer']['timing_us']
        reserve=(plan['budget']['magnet_on_upper_us']+p['release_us']+timing['snapshot'])/1000000
        if time.monotonic()+reserve>=deadline: raise TimeoutError('Approach consumed the remaining verified transfer budget')
        stage('Picking up piece')
        magnet_at=time.monotonic()
        link.request('MAGNET ON',timeout=.6)
        if cancelled.wait(p['pickup_us']/1000000): raise ValueError('Pickup cancelled')
        stage('Transporting piece')
        for target in plan['carry'][1:]:
            if time.monotonic()-magnet_at>=5: raise TimeoutError('Magnet budget exhausted')
            move_xy(link,p,target,cancelled,min(deadline,magnet_at+5-timing['magnet_off']/1000000-timing['scheduler_margin']/1000000))
        stage('Releasing piece')
        link.request('MAGNET OFF',timeout=.6)
        if time.monotonic()-magnet_at>=5: raise TimeoutError('Magnet OFF missed deadline')
        if cancelled.wait(p['release_us']/1000000): raise ValueError('Release cancelled')
        link.request('MOTION_END',timeout=.6)  # Disable -> reference becomes invalid.
        stopped_status(link)
        stage('Verifying occupancy')
        snapshot,barrier=fresh_snapshot(link)
        if cancelled.is_set() or time.monotonic()>=deadline or snapshot!=plan['expected']:
            raise ValueError('Fresh physical occupancy or whole-transfer deadline failed')
        return snapshot,barrier
    finally:
        link.request('STOP',timeout=.6)
        if time.monotonic()>=deadline: raise TimeoutError('Whole transfer/cleanup exceeded 30 seconds')


# 检查单棋子演示还缺什么条件。
def demo_requirements(document):
    p=document.get('parameters',{}) if isinstance(document,dict) else {}
    missing=missing_checks(document)
    if not p.get('positioning_only'): missing.append('positioning_only')
    if 'magnet' in missing_checks(document,True): missing.append('magnet')
    for key in ('pickup_us','release_us'):
        v=p.get(key)
        if isinstance(v,bool) or not isinstance(v,int) or not 0<=v<5000000: missing.append(key)
    settings=p.get('transfer') or {};radii=settings.get('piece_radii_mm') or {}
    carriage=settings.get('carriage_radius_mm')
    if (isinstance(carriage,bool) or not isinstance(carriage,(int,float)) or not math.isfinite(carriage) or carriage<=0
            or set(radii)!=set('pnbrqk') or any(isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or not 0<v<=carriage for v in radii.values())):
        missing.append('piece_within_verified_carriage_envelope')
    return missing


# 做受限制的单棋子演示，保留 STOP。
def execute_supervised_demo(link,document,move,cancelled):
    """One first-trial move, empty board except its piece; never a game transaction."""
    p=validate_profile(document['parameters'])
    missing=demo_requirements(document)
    if missing: raise ValueError('Supervised demo requires: '+', '.join(missing))
    if not isinstance(move,str) or len(move)!=4: raise ValueError('Enter source/destination squares')
    a,b=square(move[:2]),square(move[2:])
    if abs(a%8-b%8)+abs(a//8-b//8)!=1: raise ValueError('Demo permits one adjacent square only')
    start,end=square_xy(p,move[:2]),square_xy(p,move[2:]);margin=sum(1/v for v in p['scales'])
    if not all(positioning_inside(p,point,margin) for point in (start,end)):
        raise ValueError('Demo must stay inside verified interior bounds')
    nominal=segment_budget(p,start,end)/1000000
    # Existing enforced request timeouts reserve ON/OFF and enable-to-motion time.
    if p['pickup_us']/1000000+nominal+1.2>=5 or p['release_us']/1000000+1.2>=5:
        raise ValueError('Measured pickup/carry/release exceeds unchanged 5-second limits')
    deadline=time.monotonic()+30
    try:
        if cancelled.is_set(): raise ValueError('Demo cancelled')
        stopped_status(link)
        if fresh_snapshot(link)[0]!=1<<a: raise ValueError('Board must contain exactly one piece at the source square')
        apply_profile(link,document,True,cancelled,supervised_demo=True)
        hold_deadline=time.monotonic()+5  # Earlier than actual enable; never extend the firmware idle hold.
        reference(link,p,move[:2],True,cancelled)
        if fresh_snapshot(link)[0]!=1<<a: raise ValueError('Board changed before pickup')
        if cancelled.is_set() or time.monotonic()>=deadline: raise ValueError('Demo cancelled or timed out')
        link.request(f'MOTION_BEGIN {max(1,int((deadline-time.monotonic())*1000))} CONFIRM',timeout=.6)
        if time.monotonic()+p['pickup_us']/1000000+1.2>=hold_deadline:
            raise TimeoutError('Insufficient existing idle hold for pickup and motion start')
        magnet_at=time.monotonic();link.request('MAGNET ON',timeout=.6)
        if cancelled.wait(p['pickup_us']/1000000): raise ValueError('Pickup cancelled')
        remaining=min(deadline,magnet_at+5)-time.monotonic()-.6
        if cancelled.is_set() or nominal>=remaining: raise TimeoutError('Insufficient bounded magnet time')
        rates=' '.join(str(v) for v in p['pulse_profile'])
        reply=link.request(f'MOTOR_COORD {end[0]:.12g} {end[1]:.12g} {rates} CONFIRM',timeout=remaining,wait_done=True)
        if reply.kind!='DONE' or cancelled.is_set(): raise ValueError('Demo carry interrupted')
        link.request('MAGNET OFF',timeout=.6)
        if time.monotonic()-magnet_at>=5: raise TimeoutError('Magnet OFF missed deadline')
        if cancelled.wait(p['release_us']/1000000): raise ValueError('Release cancelled')
        link.request('MOTION_END',timeout=.6);stopped_status(link)
        if fresh_snapshot(link)[0]!=1<<b: raise ValueError('Fresh occupancy did not confirm arrival')
        if cancelled.is_set() or time.monotonic()>=deadline: raise TimeoutError('Demo cancelled or timed out')
    finally:
        link.request('STOP',timeout=.6)


# 生成待填实测值的配置模板。
def template():
    return dict(kinematics='cartesian',scales=[None,None],map=[[None,None],[None,None]],microsteps=16,
        square_spacing_mm=[None,None],a1_xy_mm=[None,None],board_axes=[[None,None],[None,None]],
        limits_mm=[[None,None],[None,None]],speed_mm_s=None,acceleration_mm_s2=None,
        pulse_profile=[None,None,None],pickup_us=None,release_us=None,reference_settle_us=None,
        transfer=dict(piece_radii_mm=dict.fromkeys('pnbrqk'),carriage_radius_mm=None,
            clearance_mm=None,magnetic_clearance_mm=None,planner_margin_mm=None,exclusion_zones_mm=None,
            timing_us=dict.fromkeys(('prepare','snapshot','magnet_on','magnet_off','scheduler_margin','segment_overhead'))))


class CalibratedMotion:
    """State-loop-owned cache. Reading state never sends a hardware command."""
    # 准备初始状态。
    def __init__(self,store):
        self.store=store;self.document=None;self.error='';self.applied=None
        self.link=None;self.capabilities={};self.capability_link=None;self.estimated_xy=None;self.manual_origin=None
        self.reload()
    # 重新读取配置，保留错误提示。
    def reload(self):
        try:
            document=self.store.profile()
            if self.document and (not document or document['fingerprint']!=self.document['fingerprint']): self.invalidate()
            self.document=document;self.error=''
        except (OSError,ValueError,KeyError,TypeError) as exc:
            self.document=None;self.error=str(exc);self.invalidate()
        return self.document
    # 清掉旧参考和已应用配置。
    def invalidate(self):
        self.applied=None;self.estimated_xy=None;self.manual_origin=None
    # 连接或原点变了，就撤销旧估计。
    def observe(self,link,status=None):
        if link is not self.link:
            self.link=link;self.invalidate();self.capabilities={};self.capability_link=None
        if status is not None and status.get('origin')!='1': self.estimated_xy=None
    # 记住这块控制板支持的功能。
    def accept_caps(self,link,caps):
        if link is self.link:
            self.capabilities=caps;self.capability_link=link
    # 汇总条件，判断哪些操作能执行。
    def readiness(self,runtime,link,*,fault='',diagnostic_owned=False):
        document=self.document or {}
        base=missing_checks(document);checks=missing_checks(document,True)
        capable=(link is not None and link is self.capability_link and
                 self.capabilities.get('coordinated')=='1' and self.capabilities.get('transfer')=='1'
                 and self.capabilities.get('axes')=='xy')
        geometry_error=''
        if document:
            try: transfer_settings(document['parameters'])
            except ValueError as exc: geometry_error=str(exc)
        available=bool(document and not checks and not geometry_error and runtime and capable and not fault and not diagnostic_owned)
        referenced=(self.estimated_xy is not None and self.applied==document.get('fingerprint') and link is self.link)
        return dict(ready=available and referenced,can_reference=available,runtime_opt_in=bool(runtime),
                    calibration_verified=bool(document and not base),
                    path_clearance_verified=bool(document and 'path_clearance' not in checks),
                    motion_integration_verified=bool(document and 'coordinated_motion' not in checks and 'piece_transfer' not in checks),
                    missing_verification=checks,reason=('Ready for validated path planning; occupancy and whole-transfer budget still required.' if available and referenced else
                        'Not ready: '+(self.error or geometry_error or ('hardware evidence missing: '+', '.join(checks) if checks else
                        'runtime opt-in / firmware capability / exclusive ownership / fault / mechanical reference required.'))))
    # 把当前状态交给界面。
    def state(self):
        transfer_verified=False
        p=self.document['parameters'] if self.document else {}
        positioning_only=bool(p.get('positioning_only'))
        if self.document and not missing_checks(self.document,True):
            try: transfer_settings(self.document['parameters']);transfer_verified=True
            except ValueError: pass
        estimated_square=None
        if self.estimated_xy is not None and p:
            offset=[v-a for v,a in zip(self.estimated_xy,p['a1_xy_mm'])]
            file,rank=(math.floor(.5+sum(d*u for d,u in zip(offset,axis))/pitch)
                       for axis,pitch in zip(p['board_axes'],p['square_spacing_mm']))
            if 0<=file<8 and 0<=rank<8: estimated_square=chr(97+file)+str(rank+1)
        return dict(estimated_square=estimated_square,profile_loaded=self.document is not None,applied_fingerprint=self.applied,
                    applied=bool(self.document and self.applied==self.document['fingerprint']),
                    estimated_xy_mm=self.estimated_xy,reference_valid=self.estimated_xy is not None,
                    calibration_ready=bool(self.document and not missing_checks(self.document)),
                    transfer_verified=transfer_verified,
                    supervised_demo_ready=bool(self.document and not demo_requirements(self.document)),
                    positioning_only=positioning_only,
                    positioning_limits_mm=p.get('positioning_limits_mm'),
                    full_board_positioning_ready=bool(self.document and not missing_checks(self.document) and
                        all(positioning_inside(p,square_xy(p,chr(97+i%8)+str(1+i//8)),sum(1/v for v in p['scales'])) for i in range(64))),
                    origin_xy_mm=self.manual_origin,
                    error=self.error,missing_verification=missing_checks(self.document or {},not positioning_only),
                    transfer_missing_verification=missing_checks(self.document or {},True))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description='Offline measured motion configuration. Never opens hardware.')
    parser.add_argument('--template',action='store_true');parser.add_argument('--profile')
    parser.add_argument('--store');parser.add_argument('--confirm-measured',action='store_true')
    parser.add_argument('--provisional',action='store_true',help='Import an unverified positioning-only profile; no hardware evidence is retained')
    parser.add_argument('--evidence',choices=EVIDENCE_CHECKS);parser.add_argument('--operator');parser.add_argument('--reference')
    args=parser.parse_args()
    if args.template: print(json.dumps(template(),indent=2))
    elif args.store:
        from motor_calibration import MotorCalibration
        store=MotorCalibration(args.store)
        if args.profile: store.save_profile(json.loads(open(args.profile).read()),args.confirm_measured,provisional=args.provisional)
        elif args.evidence: store.attest(args.evidence,args.operator,args.reference,args.confirm_measured)
        else: parser.error('Use --profile or --evidence')
        print('Configuration saved offline. No controller apply, enable, movement or hardware verification was performed.')
    else: parser.error('Use --template or --store')
