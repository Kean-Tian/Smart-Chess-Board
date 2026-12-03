# Proposed Motor & Magnet calibration/testing procedure

Preparation only; no physical step below was executed. The restored version
includes CoreXY integration and a deliberately status/STOP-only native page.
No new production image was built/flashed. Hardware testing, firmware deployment
and opening a real port require separate approval. Read
[CoreXY integration](COREXY_INTEGRATION.md) for current protocol and policies.

## Required measurements — no assumed values

Record final PCB/driver/motor/belt identities, firmware/image hashes, instruments,
uncertainty, operator/date and every failed attempt. Leave unknown values blocked.

| Item | Required measurement |
|---|---|
| GPIO | A STEP/DIR35/34, B STEP/DIR37/36, shared active-LOW EN38 and active-HIGH EM33; actual nominal 3.3 V, polarity, pulse/edge timing |
| Drivers | Actual model/mode, each motor phase <=0.5 A using a suitable waveform/current method; no guessed VREF/resistor formula |
| Kinematics | Motor order/belt winding, signed CoreXY coefficients and separate emitted pulses/mm at actual microstep mode |
| Mechanics | Safe X/Y bounds/margins, square pitches/centre offsets, frame orientation, carriage/magnet centre and height |
| Profile | Approved loaded speed/acceleration, repeatability/slip and actual scheduling under sensor/LED load |
| Magnet | Electrical/thermal limits, grip, pickup/OFF/release timing; preserve 5 s energization limit |
| Reference/home | Observed manual alignment and rotor settling, finite holding policy; home hardware/direction/backoff/timeout still unverified |
| Transfer budgets | Worst-case approach/pickup/carry/OFF/release/fresh occupancy/serial/scheduling within one 30 s envelope and magnet ON <5 s |

## Proposed electrical sequence

1. With actuator power OFF, have the electrical team inspect grounds, wiring,
   supplies, driver identity/current setting and accessible physical cutoff. Do
   not unplug an energized motor or rely solely on software STOP. USB VBUS does
   not power the board's system rail.
2. Under a reviewed logic-only arrangement, scope startup/reset STEP LOW,
   EN HIGH and EM LOW at actual driver inputs. Verify nominal 3.3 V levels and
   active polarities; do not externally drive MCU output pins.
3. Establish each motor's <=0.5 A phase-current setting/measurement before enable.
   Measure the actual driver waveform under approved conditions, not inferred
   current from GPIO or an unverified VREF formula.
4. After separate motion approval, measure STEP high/low/DIR setup, paired skew
   and scheduling during bounded commands. The component uses >=5 us margins
   and 1 ms polling (nominal <=500 major events/s); actual rate needs measurement.
5. Capture EN HIGH and EM LOW after STOP and agreed safe timeout/fault fixtures.
   The final stop-trigger criterion is <=1 s; the separate existing link-loss
   watchdog is 2 s, not a claimed <=1 s link-loss guarantee. No uncontrolled crash
   or physical hard-stop experiment is authorized by this document.

## Proposed technician session — not current GUI actions

After explicit hardware/deployment approval, finish the game and quit the normal
application safely. Ensure it released the port; do not kill/restart services or
open a competing serial client. Use the existing console with the actual port:

```sh
pi5/.venv/bin/python pi5/app/scb_link.py --port ACTUAL_FINAL_BOARD_PORT
```

That command opens real hardware and must not run during software development.
The console supplies heartbeat and STOP on exit. Inspect STATUS/MOTOR_STATUS,
require fault NONE, outputs idle and reference invalid, then STOP and physically
verify safe outputs. An existing old release lacking MOTOR_STATUS is not proof
of this integration; stop rather than substitute old behavior.

Replace every placeholder below with measured/approved worksheet values:

```text
MOTOR_RESET
MOTOR_MAP <ax> <ay> <bx> <by>
MOTOR_SCALE <A-pulses-per-mm> <B-pulses-per-mm>
MOTOR_LIMITS <xmin> <xmax> <ymin> <ymax>
MOTOR_PROFILE <approved-speed> <approved-acceleration>
MOTOR_MICROSTEPS <actual-mode>
MOTOR_GEOMETRY <pitch-x> <pitch-y> <raw-offset-x> <raw-offset-y>
MOTOR_TIMING <measured-pickup-us> <measured-release-us>
MOTOR_STATUS
```

Require each ACK and config=127, origin=0, enabled=0, moving=0, verified=0.
Declarations are not certification. Reset/re-enter all measurements after any
mode/wiring/mechanical change. Check all future square centres against limits;
no square mover is enabled. Unknown/invalid parameters remain blocked.

### Independent motors and Cartesian checks

1. Clear the workspace and keep magnet OFF. Manually align to a known point with
   outputs disabled. Prepare observed coordinates and a small, approved in-bounds
   signed pulse count; never use software-test calibration on the real mechanism.
2. ARM, then MOTOR_ENABLE CONFIRM explicitly energizes drivers and starts a
   maximum 5 s idle holding window. Observe settling and re-check the actual pose.
   If safe reference establishment cannot fit that window, STOP and mark BLOCKED;
   do not automatically rearm or repeat enable to prolong holding.
3. MOTOR_REFERENCE <observed-x-mm> <observed-y-mm> establishes manual reference.
   MOTOR_POSITION is an estimate, not measured carriage feedback or homing.
4. MOTOR_JOG A <small-signed-count>: capture A pulses, no B rising edges and actual
   displacement/direction. A-only generally moves both Cartesian coordinates.
   On DONE require drivers disabled, EM OFF, origin invalid and position query
   rejected. DONE confirms pulses, not relocation.
5. Re-align/check and explicitly enable/reference for each A reverse, B forward
   and B reverse case. Then test MOTOR_XY <x-mm> <y-mm> in the cleared workspace
   for X/Y/diagonal movement, profile, limits, displacement and repeatability.
6. STOP during an approved move: confirm no further pulses, EN HIGH, EM LOW,
   invalid reference and ERR STOPPED. Out-of-bounds reference/motion must latch
   LIMIT and safe-off; clear faults only after physical safety and establish a
   new reference. Do not hit a physical endstop to test software limits.
7. Observe Hall scan/TIMING and LED behavior under motion load. Neither nominal
   timing nor host emulation proves actual scan/STOP performance.

### Magnet separately

STOP and verify both drivers disabled. With an approved power/load/thermal
fixture, ARM then MAGNET ON; verify GPIO33 and actual response. MAGNET OFF or STOP
must release the output. A separately approved continuous-ON watchdog test with
heartbeat must fault at 5 s; repeated ON must not extend it. Never raise the
limit or equate HIGH with pickup. Motor enable/motion with an active magnet and
magnet ON with enabled motors must reject. No blind homing or automatic retry.

After every trial: STOP -> STATUS, verify outputs physically, retain measurements
and failure IDs, discard reference and close the single console normally. Restore
pieces manually. Disconnect/fault/timeout means unknown physical position until
fresh safe alignment; never accept a game move from diagnostic DONE.

## Native page and deferred automatic transport

The page is accessible offline/uncalibrated with a read-only calibration/config
view. When safe session conditions hold it reads STATUS/MOTOR_STATUS only,
records consent and provides priority STOP/exit. GPTimer-capable firmware supports
small independent A/B tests and 1..1000 ms magnet pulses through explicit parameter/
safety confirmation dialogs. Reference, Cartesian and transfer controls remain
disabled. Measure signed X/Y after each independent jog, then tap Calibration /
config text to confirm/save a candidate; repeat reverse trials for gearbox backlash.
Hardware session acquisition
and refresh exclude games, motion, LED ownership, USB activity and faults; these
conditions do not block page navigation. Unknown shutdown
retains ownership; reconnect/reset in Sensor Test, reopen and retry STOP.

Automatic readiness remains closed. A future complete transfer needs magnet-OFF
approach -> pickup settle -> verified-path carry -> magnet OFF/release settle ->
fresh occupancy/expected-position check -> completion, or safe-off/fault/no retry.
It needs one whole 30 s deadline, not two independent host 30 s waits, and the
pickup/carry/OFF/uncertainty interval must finish before 5 s. The pure timing helper
never grants actuation readiness, even for measured bounded arithmetic.

Remaining blockers include measured calibration, physical homing design, verified
clearance/path planning, current/thermal/load testing, complete transfer state
handling and physical evidence. No automatic captures, castling, en passant or
promotion are implemented. Manual computer gameplay remains unchanged.

## Software evidence only

The selected implementation has host/native UI/portable simulated-GPIO regression
coverage, including nine diagnostic/timing cases and the unchanged component/bench
suites. Exact restoration validation is reported in the delivery message. Existing
motion tests preserve assertions under clearly labelled software readiness fixtures;
none represents physical verification. ESP-IDF is unavailable in this shell;
no production image, release, flash, motor/magnet experiment or real connection
was performed. Both earlier root review documents remain unchanged.
