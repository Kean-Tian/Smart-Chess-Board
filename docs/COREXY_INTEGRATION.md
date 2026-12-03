# Production CoreXY integration preparation — restored version

The selected version includes the completed CoreXY integration and Motor & Magnet
Test framework. The later UI-only rollback is withdrawn. No new features are
added by this restoration; no firmware was flashed or hardware connected.
The two original root Automated Movement review documents remain unchanged as
pre-integration snapshots, not descriptions of the integrated firmware.

## Controller and readiness

ScbCore delegates STEP/DIR/shared ENABLE to one existing ScbMotor instance.
The legacy X-then-Y pulse callback/engine is removed. The unchanged component
provides signed CoreXY transforms, DDA, acceleration/deceleration, emitted-step
position and endpoint/quantized/intermediate travel checks. The standalone bench
and reusable component tests remain unchanged. GPIO35/34, 37/36, active-LOW EN38
and active-HIGH magnet33 are preserved, as are sensor/LED mappings and USB/UART.

Production automatic readiness remains closed. No computer move is automatically
dispatched. Main chess GOTO/MOVE return PATH_UNVERIFIED; HOME still returns
NO_HOME_SWITCHES. Legacy SET_STEPS/ORIGIN/JOG reject with USE_COREXY_CALIBRATION.
STATUS retains its format with steps=0; legacy per-square calibration must not be
used to authorize this controller. The old Pi execute_motion helper is preserved
behind the closed gate, not an enabled current hardware transfer path.

## Explicit volatile calibration interface

ACK confirms a declaration, not physical verification. Configuration requires
idle/disarmed/magnet-OFF hardware and invalidates reference on every edit. All
seven groups (mask 127) and valid component setup are needed for engineering
motor commands. No mechanical values are supplied by default.

| Command | Declaration / field bit |
|---|---|
| `MOTOR_MAP ax ay bx by` | +/-1 orthogonal signed rows, motor order/directions; 1 |
| `MOTOR_SCALE a b` | Positive emitted STEP pulses/mm at actual driver mode; 2 |
| `MOTOR_LIMITS xmin xmax ymin ymax` | Finite increasing workspace bounds; 4 |
| `MOTOR_PROFILE speed acceleration` | Positive approved mm/s and mm/s²; 8 |
| `MOTOR_MICROSTEPS n` | Actual mode declaration, power-of-two 1..256; 16. No hardware pins or hidden scale multipliers. |
| `MOTOR_GEOMETRY pitch_x pitch_y offset_x offset_y` | Positive pitches and raw-square centre offsets, stored for future mapping; 32 |
| `MOTOR_TIMING pickup_us release_us` | Explicit integer settling declarations, pickup <5 s/release <30 s; 64 |
| `MOTOR_RESET` | Clear declarations/reference while disarmed/idle; safe outputs |
| `MOTOR_STATUS` | STATUS config/required/origin/enabled/moving/microsteps; verified=0 |
| `MOTOR_POSITION` | Estimated mechanical x_mm/y_mm while reference valid; otherwise ERR |

Reset/re-measure/re-enter the complete configuration after changing driver mode,
wiring, belt/motor order or mechanics. Calibration is volatile and never stored
in production game records. Configuration bits are not physical certification.
The component's older bench full-step assumption does not establish actual driver
mode; measure pulse scales for the declared hardware mode.

## Authorized one-shot engineering interface

These existing restored commands are for a separately approved, cleared-workspace
technician session, not the native diagnostic page or normal gameplay:

1. PING/ARM supplies the existing heartbeat/arming guards; ARM alone does not
   energize the motors.
2. MOTOR_ENABLE CONFIRM explicitly enables the shared drivers after complete
   configuration and starts a maximum 5 s idle holding window. Repeated ENABLE
   is rejected while enabled and cannot extend that window.
3. MOTOR_REFERENCE x_mm y_mm records the observed manual alignment while enabled
   and idle. This is not physical homing or measured carriage feedback.
4. MOTOR_JOG A/B signed_steps permits +/-1..1000 independent-driver pulses,
   also checked against Cartesian travel limits. A-only is generally diagonal
   Cartesian motion. MOTOR_XY x_mm y_mm uses the same component for bounded
   absolute Cartesian diagnostics in a deliberately cleared workspace.
5. On normal pulse completion, immediately disable drivers, turn magnet OFF,
   disarm and invalidate reference. Re-enable/re-check/reference explicitly before
   another diagnostic movement. DONE proves pulses only, not relocation.

STOP/DISARM/IDLE/fault/configuration edits invalidate reference. Rejected
out-of-bounds reference/motion also latches LIMIT and safe-offs. Idle holding
expires after 5 s (HOLD_TIMEOUT); moving commands retain the 30 s watchdog.
The unchanged component/bench may hold enabled on completion; this main wrapper
intentionally applies the stricter one-shot policy. All handling is cooperative,
so physical timing/safe output behavior still needs measurement.

Magnet ON/OFF stays digital with the unchanged 5 s continuous-ON watchdog.
Repeated ON does not refresh it. Magnet ON is rejected while drivers are enabled;
motor enable/movement rejects an active magnet. Motor and magnet diagnostics are
separate. Pickup/release timing values do not implement a transfer state machine.

## Coordinate frames and future transfer

The Pi adapter still converts logical chess ranks to legacy raw MCU numbering
exactly as before; sensor/LED mappings are unchanged. Mechanical reference/XY
commands contain numeric mm and are not relabelled. Future square mapping needs
logical -> raw once, then measured centre offsets/pitches in an explicitly chosen
mechanical frame. Geometry is stored only; no square mover is enabled. Rejecting
square ORIGIN avoids silently reusing the prior rank-conversion ambiguity.

Future transfer states remain a proposal:
IDLE/readiness closed -> magnet-OFF approach -> magnet ON -> pickup settle ->
verified-path carry -> magnet OFF -> release settle -> fresh occupancy ->
expected-position verification -> completion; any failure -> safe-off/fault,
invalid reference and no automatic retry.

A complete transfer needs one 30 s deadline rather than separate successful
30 s approach/carry waits. Pickup+carry+OFF latency+scheduling uncertainty must
finish before the independent 5 s magnet watchdog. Release/fresh sensing still
consume the whole budget. `motion_timing.transfer_budget` is pure planning:
unmeasured/infeasible inputs are BLOCKED; even measured BOUNDED arithmetic
always returns actuation_ready=False. It neither plans paths nor enables motion.

## Motor & Magnet Test isolation

The page uses UiCore's existing serial connection and ordinary/priority STOP
executors. Page navigation and calibration/configuration viewing are available
offline and without completed calibration. When safe session prerequisites hold,
opening checks safe STATUS and reads MOTOR_STATUS; it never ARMs,
enables, moves or energizes a magnet. Missing calibration/status is explicit.
GPTimer diagnostic capability enables per-request confirmation prompts for bounded
independent A/B pulses and a short magnet pulse before Cartesian calibration.
The timer owner and legacy CoreXY owner are mutually exclusive; normal GOTO/MOVE
remain PATH_UNVERIFIED. Reference/square/transfer controls remain disabled.
Authorization records intent only; each execution still requires explicit current,
mode, clearance and cutoff confirmation. See the UI README for numeric bounds.

Active/paused games, disconnection, motion/stopping, USB activity, LED ownership
and unresolved faults block hardware session acquisition/status refresh, rather
than page entry. In those conditions the page is view-only with explicit reasons.
Calibration/configuration viewing reports declarations only; numeric values not
exposed by MOTOR_STATUS are identified as unavailable from that interface.
Ownership blocks gameplay prepare/start/resume/commit and LED diagnostics.
No diagnostic call mutates accepted game state or writes records. STOP/exit uses
the priority worker even if ordinary reads wait. Failed/unknown shutdown retains
blocked ownership; reconnect/reset faults through Sensor Test, reopen the page
and retry STOP. Late reads cannot reopen canceled sessions; old actions never
resume automatically. A controller acknowledgement is not physical safety proof.

## Files and verification

Firmware files: esp32/main/scb_core.c/.h, app_main.c and board_pins.h (sole motor
owner, safe defaults/calibration/watchdogs); esp32/tests/CMakeLists.txt,
esp32_core_tests.c and run_core_tests.sh (integrated portable tests).
The motor component C/header algorithm, standalone bench and its tests are intact.

Pi files: motor_diagnostics.py, motion_timing.py, ui_service.py; native page
motor_test_ui.inc plus scb_ui.c/.h and the Board Test menu in led_test_ui.inc;
motor_diagnostics_tests.py, ui_service_tests.py and pi5/CMakeLists.txt.
Compatibility/preparation documentation: esp32/README.md, component README,
docs/USB_Protocol.md, pi5/ui/README.md, this file and the companion procedure.
Earlier pending gameplay/Automated Movement changes and both root review files
are preserved. GameSession, serial/coordinate adapters, rules, schema and preset
implementations are unchanged by this integration increment.

The restored version is verified using host/native UI tests and simulated GPIO /
PTY inputs only. No physical motors, magnet, current, travel, homing or safe-off
latency were measured. ESP-IDF is unavailable in the active shell, so no new
production image/release was built. Existing binary artifacts are not this
controller. Build/deploy/flash and physical tests need separate authorization.
See [the procedure](MOTOR_MAGNET_TEST_PROCEDURE.md) for required measurements and
proposed command sequence. No commit, push, hardware connection or flash occurs
as part of restoring this version.
