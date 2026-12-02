# Automated Movement framework and embedded implementation review

Review date: 2026-12-02 (America/Indianapolis). Baseline Git commit:
`9fe9b61dda1ca4db01d80230643815e542ca7585`.
The working tree was clean at task start. No firmware, motor/magnet algorithm,
coordinate mapping, rules, clock, database or preset implementation was changed.
No real serial port was opened, no actuator energized, and no firmware flashed.

The companion [source export](AUTOMATED_MOVEMENT_SOURCE_CODE.md) contains complete
verbatim baseline and current files, hashes, original line ranges, a symbol index
and the exact working-tree patch. References below describe code, not a measured
physical installation or proof of a deployed firmware version.

## 1. Findings and implementation boundary

**Existing motion is a guarded, user-triggered framework, not a completed
Autonomous/CoreXY chess-piece transporter.** The main firmware controls the two
STEP/DIR channels sequentially as X then Y. A separate board-independent CoreXY
module already implements signed transforms, DDA coordination and acceleration,
but the main `ScbCore` never calls that API. Merely listing `motor_control` in the
ESP-IDF component dependencies does not connect its algorithm to chess commands.
The separate CoreXY bench actually uses it and keeps the electromagnet OFF.

The main firmware explicitly rejects `HOME` with `NO_HOME_SWITCHES`. No physical
homing/limit inputs, current feedback, clearance verification, board-centre mm
calibration, occupancy-aware trajectory planner or piece pickup sensor was found
in either motion integration. Source cannot establish actual 3.3 V levels,
0.5 A phase current, mechanical travel, magnetic grip or physical completion.

### New UI/framework changes in this task

- PvC setup and Current game now expose **Automated Movement: ON/OFF**, independent
  of Human Player Guidance and the chosen human color. It applies to Traditional,
  edited/FEN, built-in and user-saved starting positions through the same prepare
  API. New game entry and backend preparation default it OFF.
- `GameSession.automated_movement` stores only a session preference. The runtime
  setter does not tick clocks, commit records, change guidance, start a search,
  cancel a movement or submit work. Busy movement/stopping rejects changes.
- `UiCore.automatic_movement_readiness()` separately reports runtime opt-in,
  integration/calibration/path verification and readiness. **Readiness is
  deliberately false in production.** The UI shows manual instructions and an
  explicit not-ready notice; no automatic dispatch was added.
- `execute_computer` now requires the preference and verified readiness before
  reaching the original runtime opt-in, connection/fault/busy, rules, calibrated
  STATUS, DONE, fresh snapshot and matching occupancy gates. A request containing
  `ready=true` or other claimed verification cannot override the gate.
- The existing `SCB_AUTOMATIC_MOTION` environment flag is preserved as a legacy
  necessary opt-in, not physical verification. Previously that flag could expose
  explicit Execute automatically. It can no longer enable unreviewed actuation.
- No firmware/kinematic/planning implementation was completed. The existing
  manual computer-move instructions and accepted/rejected feedback remain.

## 2. Architecture and complete control flow

```text
Native C/LVGL setup/game/instructions
  -> existing private Unix-socket UI protocol
  -> UiCore / GameSession (authoritative native chess rules + GameStore)
     -> preference update only; no motion job
     -> proposed execution: preference + verified readiness [CLOSED]
        -> existing SCB_AUTOMATIC_MOTION + fault/link/busy gates
        -> GameSession.begin_motion(validated pending computer move)
        -> single motion worker: ui_hardware.execute_motion
        -> BoardCoordinateLink -> ScbLink -> USB Serial/JTAG or UART1
        -> main ScbCore command parser -> legacy X-then-Y pulses + magnet
        -> DONE -> IDLE -> newly requested SNAPSHOT -> safe STATUS
        -> service generation/link/cancel/fault check
        -> finish_motion -> exact expected occupancy -> existing transactional commit

Separate firmware target, not connected to the above chess core:
  bench/corexy_s3 -> motor_bench -> scb_motor_* -> GPIO callback
  (configured CoreXY/mm/DDA/profile; magnet permanently OFF in harness)
```

Before this task, a motion request required an explicit native instructions-page
button and process-level opt-in; it did not automatically fire after engine
results. That remains true, with the new closed readiness gate. Stockfish still
only selects a candidate. Its result does not cause a motor command.

Existing transfer sequence (`ui_hardware.execute_motion`, unchanged):

1. Check cancellation; request safe, fault-free idle STATUS with `origin=1` and
   positive numeric `steps`.
2. LED_CLEAR, cancellation check, ARM, cancellation check.
3. `GOTO source`, wait for correlated DONE (30 s host budget), cancellation check.
4. `MOVE source destination`, wait for DONE (separate 30 s host budget).
5. Cancellation check, IDLE, safe STATUS, correlated fresh SNAPSHOT, safe STATUS,
   final cancellation check; return mask and its receipt timestamp.
6. `UiCore.update` rejects late work from a different link/session/generation or
   canceled/faulted run. It establishes the snapshot barrier, calls
   `finish_motion`, and only the original successful rules/occupancy/DB path can
   advance play. Human events and explicit commits are blocked during movement.
7. Failed worker execution attempts STOP in `finally`. Service failures cancel,
   latch a fault, pause, and require manual restoration/reset/resume. No retry.

Main MCU piece-transfer behavior (`scb_core.c`): GOTO requires an armed/current
heartbeat and declared reference, turns the magnet OFF and targets the source.
MOVE additionally checks the current emitted-step X/Y equals the named source,
turns the magnet ON, waits 100 ms, pulses to the target, then turns it OFF and
disables drivers before reporting DONE. This is a commanded sequence with
unverified grip, path, scale and endpoint accuracy. There is no dedicated release
settle delay or physical pickup/release verification. GOTO alone is not a full
transfer, and raw MOVE does not automatically approach its source.

## 3. Motor channels, GPIO and peripheral use

Sources: `esp32/main/board_pins.h`, `app_main.c:configure_gpio/pulse_pin/control_task`,
`scb_core.c:begin_motion/motion_tick`, and the exported PCB connection map.

| Output | Main firmware assignment and behavior |
|---|---|
| Motor A / driver X STEP | GPIO35; independently pulsed |
| Motor A / driver X DIR | GPIO34; positive step selects HIGH with current inversion=0 |
| Motor B / driver Y STEP | GPIO37; independently pulsed |
| Motor B / driver Y DIR | GPIO36; same polarity convention |
| Shared ENABLE | GPIO38; LOW enables both drivers, HIGH disables both |
| Electromagnet EM_CTRL | GPIO33; active HIGH digital output |
| USB | native D-/D+ GPIO19/20; default application transport |
| UART1 | TX17/RX18, 115200 8N1, optional transport choice |

There is a shared driver enable, not independently addressable enables. STEP/DIR
can be driven independently (`JOG X/Y`); coordinated Cartesian motion is a
separate issue. Actual output voltage, edges, load and connector routing require
measurement on the final PCB. The repository's GPIO map is a source-level design
record, not a new physical measurement.

Main STEP generation is a GPIO callback with `esp_rom_delay_us(5)` for DIR setup,
HIGH for at least 5 us, then LOW. `motion_tick` emits at most one pulse per due
iteration, schedules the next at now + 10,000 us and never catches up with bursts.
Nominal commanded rate is at most 100 steps/s, subject to scheduling. It changes
DIR before each pulse, counts each successful emitted step in integer `x/y`,
finishes X completely before Y, and has **no acceleration/deceleration**.

A pinned FreeRTOS control task targets 1 ms periods and reads `esp_timer_get_time`.
There is no STEP hardware timer, RMT, DMA, MCPWM or interrupt pulse engine in this
path. The main RMT channel is for WS2812B LED output, not motors. Serial TX and LED
output have separate tasks/queues so their normal blocking work is outside the
control owner. Scheduler/task stalls can still delay safety handling.

No main/bench code sets driver phase current, samples phase current, or adjusts a
current-control DAC/PWM. The driver-side current limit and actual hardware
configuration must be established by the electrical team. No software evidence
establishes <=0.5 A; do not invent a VREF value or sense-resistor formula for an
unverified assembled driver. Microstepping is also not configured by code; the
component documentation assumes MS1/MS2/MS3 grounded/full-step operation. Verify
the actual pins, jumpers and driver setting before treating that as calibration.

## 4. CoreXY, positioning and calibration

### Main chess firmware

`SET_STEPS n` accepts 1..2000 steps per tile (one scale for both legacy axes),
invalidates the reference, and is volatile. `ORIGIN square` manually assigns
`x=(file)*steps_per_tile`, `y=(rank)*steps_per_tile`; it does not move or find a
switch. Physical placement must already be correct. GOTO/MOVE use these integer
coordinates; no mm scale, separate A/B scales, board-centre offsets or CoreXY
transform exists in this command path. It cannot accept arbitrary millimetre
coordinates. The `x/y` variables describe emitted pulses, not measured carriage
position. A physical stall/slip does not correct them.

Valid squares restrict command endpoints to 0..7 tile intervals; this is not
physical limit sensing. `JOG X/Y +/-1..1000` resets the reference and uses relative
pulse targets without a calibrated physical travel box. It is not a safe generic
populated-board trajectory interface. `STATUS` exports origin/steps but no main
absolute POSITION command. All calibration/reference state is lost on reset.

`BoardCoordinateLink` flips chess ranks and occupancy bytes between the native
logical board (a1 bottom-left) and legacy MCU numbering. GOTO/MOVE/LED/MARK are
converted; **ORIGIN is not among converted commands**. Manual calibration must
explicitly use the correct physical/raw frame; do not assume an ORIGIN command
passed through that adapter uses the same label convention as GOTO. No mapping
was changed in this task.

### Existing separate CoreXY component and bench

`ScbMotorConfig` requires a full signed orthogonal +/-1 matrix, A/B steps/mm,
X/Y min/max mm, requested speed/acceleration and polling period. There are no
mechanical defaults. The transform relative to a declared reference is:

```text
A = round(sA * (m00 * deltaX + m01 * deltaY))
B = round(sB * (m10 * deltaX + m11 * deltaY))
```

The inverse transform reports quantized open-loop position. The often-used
`A=X+Y, B=X-Y` is only a possible calibration convention, not a selected default.
The API supports arbitrary in-bounds Cartesian targets, independent relative A/B
steps, integer DDA coordination, a triangular/trapezoidal profile, 5 us minimum
edge margins, and checks of requested/quantized/intermediate points. It caps
major events at `1/(2*poll_period)`, nominally <=500 events/s for the 1 ms bench.
Sequential GPIO writes are not physically simultaneous; skew and achieved
profiles need instrument measurement. Late polling stretches the profile.
It uses no heap/tasks/peripherals internally and does not control the magnet.

The bench requires MAP, SCALE, LIMITS and PROFILE before ARM (configured mask 15),
then manual ORIGIN x_mm y_mm. GOTO x_mm y_mm, JOG A/B and POSITION are bench
commands with different formats from chess firmware. Bench link/move watchdogs
are 2 s / 30 s. Normal component completion holds driver enable/reference;
stop, fault or disable invalidates reference. These features are implemented in
software but not wired to main chess GOTO/MOVE, sensing or electromagnet control.
The main ESP-IDF CMake dependency links the component but `ScbCore` uses its own
legacy pulse callback; there is no production handover between owners.

### Calibration still required (no values invented)

- Actual motor/driver identity, phase current <=0.5 A, supply limits and microstep
  configuration; STEP/DIR/EN polarity and timing at the driver inputs.
- Motor A/B order, belt winding and signed CoreXY matrix; separate measured motor
  scales and backlash/slip/repeatability under a carried piece.
- Board square pitch, physical square-centre origin/offsets and orientation,
  carriage/magnet centre alignment, working X/Y extents and clearance margins.
- Verified home sensors, direction, approach/backoff/repeatability and timeout;
  manual origin is not a substitute for the final homing requirement.
- Loaded speed/acceleration, current/thermal behavior, magnet grip/release delays,
  carriage height and collision-free trajectories for both approach and dragging.
- Explicit coordinate-frame conversion between Pi chess squares, raw board
  numbering and physical CoreXY/mm axes. Persist/version calibration only in a
  future reviewed change; no stored calibration format was added here.

## 5. Electromagnet, homing and motion planning

Main magnet control is fixed active-HIGH GPIO33. `MAGNET ON` needs armed/current
heartbeat/idle/no fault; OFF can be requested while idle without arming. Both
commands reject while moving, so STOP is the immediate interruption path.
There is no runtime polarity option, PWM/duty/current control, force sensor or
pickup detection. The low-level CoreXY component has no magnet API and the bench
explicitly preloads EM_CTRL LOW and never energizes it.

Main startup preloads EN HIGH, STEP LOW and magnet LOW before output setup; core
initialization writes safe levels again. Completion, STOP, DISARM, CLEAR_FAULT and
IDLE call `power_off`. There is no separate orderly MCU shutdown routine to
cover every brownout/reset/output-device failure; source cannot guarantee
external-driver behavior without working hardware.

`HOME` in the main parser returns `ERR id NO_HOME_SWITCHES`; physical return,
homing direction/speed, switch debounce/backoff, repeatability, home timeout and
reference acquisition are missing. Bench ORIGIN records manual coordinates and
has no physical HOME either. There is no physical limit-switch handler in main.

Main motion is an X-then-Y L-shaped pulse path; on an actual CoreXY mechanism this
is not a verified X/Y trajectory at all. The standalone component can coordinate
straight Cartesian/diagonal paths to a target, but has no board occupancy,
waypoint queue, collision avoidance or chess-square planner. Neither path knows
piece radius, bases, carriage clearance or safe routing between occupied squares.
A legal knight move to an empty square is not proof a dragging path is clear.
No automatic capture, castling, en passant or promotion was added.

## 6. Protocol, completion and disconnection

Main commands optionally carry `@id`; replies are newline-terminated ASCII.
Startup: `HELLO SCB_MASTER_PCB_V3_S3 1`. IDs disambiguate ACK/DONE/ERR and snapshots.
These are interface examples, not commands executed during this task.

| Main command | Main response / effect |
|---|---|
| `PING` | `ACK id PING`; heartbeat timestamp |
| `STATUS` | `STATUS id armed=... moving=... magnet=... origin=... steps=... polarity=... fault=...` |
| `ARM` | ACK or ERR PING_REQUIRED/FAULT_LATCHED/BUSY |
| `SET_STEPS n` | ACK; accepts 1..2000; invalidates origin |
| `ORIGIN square` | ACK; requires configured steps; manual reference only |
| `GOTO square` | `ACK id MOTION`, later `DONE id MOTION`, or ERR/fault |
| `MOVE source destination` | Same; requires aligned source and carries with magnet |
| `JOG X/Y signed_steps` | Same motion reply; +/-1..1000; discards origin |
| `MAGNET ON/OFF` | ACK or guarded ERR; digital control only |
| `STOP` / `DISARM` | Safe output writes; interrupted command ERR STOPPED; ACK stop; origin invalid |
| `IDLE` | Requires not moving; safe outputs, disarm, preserves declared origin |
| `CLEAR_FAULT` | Busy guarded; safe outputs, clear latch, disarm and invalidate origin; never resume |
| `HOME` | `ERR id NO_HOME_SWITCHES` |
| `SNAPSHOT` | Correlated `SNAPSHOT id occupy=<16HEX> frame=n fault=NONE`; requires new post-request stable frames |

FAULT is unsolicited: `FAULT LINK_TIMEOUT`, `MAGNET_TIMEOUT`, `MOTION_TIMEOUT`,
GPIO/other platform faults. Interrupted in-flight operations also receive ERR.
No new command, field or firmware protocol was added by the preference setting;
it adds only existing local UI-socket JSON prepare/runtime/state fields.

The closed gate is native-application policy, not a new firmware interlock.
Existing explicit console/bench commands remain separate operator-controlled
interfaces. The MCU does not validate chess legality or collision-free paths;
it relies on its existing actuator guards. No console behavior was changed.

ScbLink serializes writes, gives motion a request ID, ignores ACK when wait_done
is requested, and does not retry movement. A reply timeout attempts STOP. Its
reader latches serial failures and notifies waiting requests; heartbeat attempts
PING every 0.5 s and latches write failures. Known failures reject subsequent
writes. UiCore checks link failures, reports disconnection and pauses; controller
loss/fault stops owned movement, and late completion cannot commit into a new
link/session. Port enumeration is not proof of physical connection health.

Disconnection detection remains cooperative/background and can race a cable
failure; source alone cannot prove the final timing/order on physical USB/UART.
The 2 s MCU heartbeat watchdog is not a 1 s end-to-end stop guarantee. The new
closed execution gate prevents all new normal automatic requests regardless.

## 7. Safety and timing: actual configured values and limits

| Condition | Existing implementation | Limit / remaining concern |
|---|---|---|
| STOP/DISARM or MCU fault | `power_off`: magnet LOW, EN HIGH, STEP LOW; clear armed/moving/origin; report interruption/fault | Software immediate writes when parser/control owner runs; <=1 s physical shutdown not measured. GPIO failures report but cannot guarantee outputs. |
| Link loss | Main motion watchdog when armed/moving/magnet; evaluated in feed and tick | >=2,000,000 us since PING; missed/stalled task can delay action; not a hardware emergency circuit. |
| Magnet energization | Independent watchdog checked before move timeout | >=5,000,000 us -> MAGNET_TIMEOUT, even if the allowed motion budget is 30 s. |
| Main move timeout | >=30,000,000 us since each begin_motion | Faults scheduled pulse execution; cannot detect a piece left behind after an apparently successful pulse sequence. |
| Magnet pickup settle | 100,000 us before carrying pulses | No verified release settle; force/grip/travel not measured. |
| Main STEP schedule | 10,000 us interval; 5 us DIR setup and HIGH pulse margin | <=100 commanded pulses/s, X then Y; no acceleration; not proven actual speed. |
| Main travel checking | Square endpoints / source alignment | No physical switch or Cartesian runtime travel-limit monitor. JOG lacks calibrated travel limits. |
| CoreXY component limits | Endpoints, quantized point, every intermediate DDA event, position cap +/-1e9 steps | Component/bench only; software bounds require correct calibration and cannot detect missed steps. |
| Bench watchdogs | 2 s link, 30 s move; disable, fault, discard reference | No homing, magnet or populated-board integration. |
| UI failure/recovery | Dedicated STOP worker, cancel event, latched fault, pause; explicit reset/status/fresh matching snapshot/resume | Normal manual restoration remains; no automatic retry. |

Important source-level limitations:

1. At the permitted maximum 2000 steps/tile, the main 100-step/s schedule needs
   about 20 s per tile **before other delays**. An opposite-corner 14-tile
   X-plus-Y path would require about 280 s of pulses, so it cannot finish under
   the 30 s command timeout. These are derived command-budget examples, not
   measured or assumed mechanical scales. A 5 s magnet timeout can terminate a
   carried move earlier; increasing timeouts would not establish the requirement.
2. Host GOTO and MOVE each have their own 30 s wait, so the combined approach and
   transfer are not bounded to 30 s by those two calls. Neither proves #7.
3. Main completion calls power_off, disabling holding torque while preserving
   origin_valid. IDLE also preserves origin. Physical position/reference may
   therefore drift even though STATUS still says origin=1. The separate CoreXY
   API deliberately invalidates on disable; the implementations differ.
4. No hardware E-stop, encoder, switch/temperature/current feedback or safe-stop
   path independent of a functioning control owner is established in source.
   Existing open-loop counts and DONE mean emitted pulses, not transported piece.
5. Occupancy verification catches missing/unexpected occupied squares but cannot
   identify the piece, prove carriage position, or certify grip/clearance.

These findings are documented, not fixed, to preserve the read-only embedded
scope. No unrelated LED, sensor, game or timing behavior was changed.

## 8. Final 38-item TIDR mapping

This table uses **only the final IDs supplied for this task**, not preliminary
checkoff numbers. No row is awarded a physical PASS from source or simulation.
“Source determination” describes implementation completeness, not compliance.

| Final TIDR and exact supplied criterion | Existing implementation / source | Missing functionality and required future software | Required final-hardware evidence / source determination |
|---|---|---|---|
| **#7 (2.1.3)** Move a chess piece between any two squares within 30 seconds. | Main GOTO/MOVE, magnet sequence, Pi execute_motion. | Integrate calibrated CoreXY, source approach, safe paths and reliable pickup/release; bound complete requested transport, not each subcommand. Current maximum step budget conflicts with timeout. | Any-pair/worst-case physical transport <=30 s, actual arrival/grip/release. Partial implementation; completion cannot be established from source. |
| **#8 (2.1.5)** Independently control both stepper motors using 3.3 V STEP and DIR signals. | STEP35/DIR34, STEP37/DIR36, GPIO pulse callback and JOG X/Y; CoreXY component relative A/B API. | Existing independent command-level control; final driver polarity/mapping and production CoreXY integration still need confirmation. | Scope both channels independently under final loads, nominal 3.3 V, pulse timing, direction and EN. Software paths exist; electrical success is not provable from source. |
| **#9 (2.1.6)** Limit each motor's phase current to 0.5 A or less. | No software current limit or measurement interface found. | Establish actual driver-side current-limit setup; add software only if the selected hardware exposes a supported interface and the requirement calls for it. Do not invent calibration. | Measure each motor's phase current over operating conditions; verify driver/current-setting hardware. Source cannot establish the <=0.5 A condition. |
| **#10 (2.1.7)** Turn the electromagnet on and off using a 3.3 V control signal. | GPIO33 active HIGH, MAGNET ON/OFF, begin_motion and power_off. | Digital implementation exists; verify output stage/polarity/load and pickup/release timing. PWM not required by this criterion and absent. | Measure actual 3.3 V control and on/off magnet behavior. GPIO logic exists; physical behavior unverified. |
| **#11 (2.2.1)** Return to the home position within 30 seconds of a homing command. | HOME explicitly returns NO_HOME_SWITCHES; ORIGIN is manual declaration only. | Physical home sensing/reference and bounded homing/backoff/fault state machine missing. Requires agreed hardware before code. | Actual repeatable return <=30 s plus missing/stuck sensor cases. Missing implementation is determinable from source; cannot claim homing. |
| **#12 (2.3.1)** Disable both stepper drivers and turn off the electromagnet within 1 second of a stop command, motion timeout, or travel-limit fault. | Main power_off, STOP/DISARM, fault watchdogs; separate CoreXY limit faults stop its motor API. | Integrate verified travel limits with production safe-off; retain STOP priority, handle scheduling/output failures; do not conflate 2 s communication watchdog with 1 s stop criterion. | Measure EN HIGH and EM LOW <=1 s from each required trigger under load/stress. Main software shutdown paths partial; physical time and main travel-limit fault coverage unverified. |
| **#13 (2.3.2)** Report a fault if movement is not completed within 30 seconds. | Main MOTION_TIMEOUT at >=30 s, ERROR for interrupted ID and unsolicited FAULT; bench similar. | Define full movement boundary and detect actual transport failure, not only active pulse duration; integrate future motion owner without losing watchdog. | Stall/timeout fault observation at final system; distinguish actual relocation failure and communication delay. Command watchdog exists; complete physical fulfillment cannot be inferred. |
| **#18 (3.3.2)** Request automatic movement only for valid single-piece computer moves to empty squares and accept the move only after movement completion and matching board occupancy. | computer_action excludes removal/coordinated/replacement; begin_motion validates pending legal computer turn; execute waits DONE and fresh SNAPSHOT; finish_motion checks occupancy and original transactional commit. New preference/readiness gate closed. | Verified collision-free approach/drag path, calibration and hardware readiness before enabling requests; special moves remain manual. No new automatic dispatch yet. | Valid/invalid/special move, stale/ACK-only/mismatched completion and interrupted movement checks on final system. Software acceptance framework exists; execution deliberately BLOCKED until reviewed/verified. |
| **#35 (5.1.2)** Transfer requested source and destination movement commands from the Raspberry Pi to the ESP32. | ScbLink ID-framed GOTO/MOVE over native USB or UART1; BoardCoordinateLink transforms motion square labels; MCU parser dispatches. | Verify exact deployed transport, coordinate frame and completed controller integration; no new transport needed in this task. | Capture real Pi->ESP source/destination traffic and response on final boards. Source and PTY tests support protocol implementation only. |
| **#36 (5.1.3)** Report disconnection before accepting additional automated movement commands. | ScbLink failure latch/ERR, UiCore disconnect notice/pause, link/fault/busy gates, MCU heartbeat and no retries. New readiness gate rejects all unverified requests. | Validate physical failure detection and ordering; retain explicit reconnection/reset/recalibration/resume before future enabling. | Unplug USB/UART during idle/request/in-flight movement; observe disconnect and rejection of subsequent requests, no unintended reexecution. Partial cooperative safeguards; strict end-to-end behavior not proved by source alone. |

## 9. Recommended incremental implementation sequence

1. Jointly review these source findings and confirm the actual firmware image,
   mechanics, driver/current settings, board orientation and homing hardware.
2. Verify STEP/DIR/EN/EM electrical behavior and phase current on the final board;
   validate STOP/fault shutdown independently before piece transport.
3. Establish home sensing and reference validity, signed A/B mapping, scales,
   physical square-centre geometry, travel limits, speed/acceleration and magnet
   timing from measurements. Do not seed guessed values.
4. In a separately authorized change, integrate the existing motor component
   under the **single** main controller owner; remove dual writers rather than
   running both engines. Preserve the production command/response and fault gates.
5. Implement/review safe source-approach and dragging path eligibility with
   physical clearance, initially only single-piece noncapture empty-square moves.
   Keep unsupported moves manual; do not extend to special-move automation here.
6. Validate DONE/new-snapshot/occupancy/transaction behavior and failures on final
   hardware. Then replace the closed readiness gate with auditable capabilities
   and verified, versioned calibration/path checks in a future reviewed change.
7. Enable only explicit, confirmed execution first; consider scheduling automatic
   execution after an accepted human move only after independent approval and
   completion of all readiness/safety tests. A preference toggle must not trigger it.
8. Collect final TIDR measurements separately. No software suite substitutes for
   <=30 s physical movement/homing, <=1 s safe-off or <=0.5 A current evidence.

## 10. Executed verification and files changed

- Root host build passed; **21/21 CTest groups passed**, including native rules,
  per-player guidance, custom/user presets, motion/fault/LED emulation and firmware
  host tests.
- Native C/LVGL UI build passed; **5/5 UI groups passed**, using real widgets,
  Unix sockets, rules and SQLite with PTY-only serial input.
- New preference/readiness suite: **10 tests passed** with Release and Debug
  native rules. It verifies defaults/mode restrictions, both human colors,
  standard/custom/built-in/user-saved positions, independent guidance, no motion
  submissions, locked busy settings, unchanged accepted state/records/clocks,
  manual fallback and inability to bypass readiness through request fields.
- Existing eight motion/fault/LED integration tests retain their assertions.
  They use an explicit **test-only mocked readiness result** to exercise existing
  downstream execution/cancel/DONE/snapshot/fault paths; the production gate
  remains closed. The new suite separately tests the real closed gate.
- Portable main-core and CoreXY/bench suites passed with undefined-behavior
  sanitization via `esp32/tests/run_core_tests.sh`; GPIO/time are simulated.
- Actual ESP-IDF firmware build was not run (`idf.py` unavailable in this shell).
  No physical touchscreen, GPIO, motor, magnet, current, transport, home or optical
  timing verification was performed. Legacy TA evaluator failures recorded in the
  prior cleanup report were not altered or represented as passing here.

Changed implementation/test files: `pi5/app/ui_game.py`, `pi5/app/ui_service.py`,
`pi5/ui/src/scb_ui.c`, `pi5/tests/automated_movement_tests.py`,
`pi5/tests/ui_hardware_tests.py`, `pi5/CMakeLists.txt`.
Updated product documentation: `pi5/ui/README.md`.
New temporary review documents: this file and `AUTOMATED_MOVEMENT_SOURCE_CODE.md`.
Firmware and existing motor/magnet/transport/mapping source hashes are checked
against the task-start inventory. Guidance/commit/clock/search/feedback function
bodies are also checked against the original source; no algorithms were changed.

No commit, push, deployment or flash is included. After a future approved commit
and push, quit the Pi application normally; from its checkout run
`git pull --ff-only`, `sh pi5/ui/setup.sh`, then `sh pi5/start.sh ui`.
No firmware update is needed to display/store this preference. Those commands
have not been executed on a Pi during this task.
