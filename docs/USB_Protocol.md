# MCU–Pi USB Protocol v1

The current MCU is **SCB Master PCB V3 (bare ESP32-S3)**. J5 USB-B is directly wired to native USB Serial/JTAG on GPIO19/20, not a CP210x bridge. J5 VBUS connects to ESD protection and a capacitor, not the system power rail, so external PCB power is required. Default USB device names are `/dev/ttyACM0` on Pi and a detected `/dev/cu.usbmodem*` on macOS. A wired-UART firmware option uses J6 TX17/RX18 (UART1) at 115200 8N1; ROM UART0 pins43/44 are unconnected. USB and UART are mutually exclusive application transports selected at build time. The same line protocol is retained. See [PCB connection map](PCB_Connection_Map.md).

## Framing

- ASCII lines end in LF; CRLF is accepted.
- `@42 STATUS` uses an optional nonnegative request ID, 0..2147483647. Omitting the prefix uses ID 0. The Python client supplies IDs to match concurrent replies.
- Requests have a maximum of 127 bytes before LF. Overflow or invalid control bytes cause the complete line to be discarded through LF.
- Replies include `ACK 42 COMMAND`, `ERR 42 REASON`, `DONE 42 MOTION` and `STATUS 42 armed=0 moving=0 magnet=0 origin=0 steps=0 polarity=HIGH`.
- Boot identifier: `HELLO SCB_MASTER_PCB_V3_S3 1`. It is sent once and may be missed when opening later.
- Unsolicited messages include BOARD, SENSOR, EVENT and FAULT.
- BOARD/RAW masks contain exactly 16 hexadecimal digits, with bit0=a1, bit7=h1 and bit63=h8. These are logical coordinates; physical board orientation is not yet calibrated.
- Under TX backpressure, only complete lines are dropped. A command may then time out. Motion requests must not be automatically replayed.

## Sensor Messages and Display

```text
BOARD 0000000000000080
SENSOR frame=2 mux=000 A0=6:0 A1=5:0 A2=4:0 inputs=00000001 occupy=0000000000000080 polarity=HIGH
```

The Python terminal renders these as:

```text
BOARD | OCCUPY=h1
MUX(A2,A1,A0)=000 [GPIO10,9,8=000] | INPUTS(DIG_OUT1..8)=00000001 | OCCUPY=h1 | frame=2
```

- `mux` is A2,A1,A0; the bracketed GPIO levels are A0,A1,A2. Address 001 therefore has GPIO10,9,8 = 100.
- `inputs` contains the captured raw electrical levels in DIG_OUT1..8 order. Its leftmost character is DIG_OUT1, not DIG_OUT8.
- `occupy` is the whole debounced board, not just this row. Raw inputs, row address and occupancy belong to the same accepted frame.
- HIGH currently means occupied. Empty/full terminal masks display `Empty` / `All 64 squares`; the transmitted masks remain hexadecimal.
- Automatic SENSOR reports include occupied and changed rows, including the row where the last magnet was removed. They are coalesced to at most five snapshots per second, with up to eight row lines per snapshot. This limits debug traffic, not the nominal 100 Hz full-board scanning schedule. SCAN bypasses the trace throttle and reports all eight rows from the latest accepted snapshot, including empty rows. INPUTS shows captured electrical levels; OCCUPY follows the selected polarity.
- `frame` identifies the accepted scan frame. It is not a square number. A logical `h1` result does not by itself mean physical top-right; the user observed it at physical lower-left. See the orientation procedure in the test guide.

## Current motion integration

The transport, sensor and LED formats below are unchanged. Motion-only behavior
has advanced: the main controller now uses the existing CoreXY component.
Legacy SET_STEPS/ORIGIN/JOG reject with USE_COREXY_CALIBRATION; GOTO/MOVE reject
with PATH_UNVERIFIED. STATUS keeps its shape, but `steps=0` is no longer a
per-square calibration declaration. The historical motion rows below are not
instructions for the new main controller. See the [firmware guide](../esp32/README.md)
for MOTOR_* calibration/status and explicitly authorized engineering commands,
reference invalidation and timing policies. No automatic piece transport is enabled.

## Commands

| Request | Behavior |
|---|---|
| `PING` | Refresh the heartbeat; other commands do not refresh it |
| `STATUS` | Armed/moving/magnet state, manual origin, steps per square, polarity and latched `fault=NONE` or fault code |
| `INPUTS` | Instantaneous remapped sensor column electrical levels, in DIG_OUT order; not a full scan or necessarily the row in the last SENSOR report |
| `SCAN` | Report the latest stable whole BOARD and occupied-row SENSOR snapshot, then ACK; NOT_READY until a stable frame exists |
| `SNAPSHOT` | Wait for new stable frames after this request; return `SNAPSHOT id occupy=16HEX frame=N fault=NONE`; reject during motion or a latched fault |
| `CLEAR_FAULT` | Explicitly reset the fault latch after safely disabling outputs; invalidate carriage origin; never arm or move |
| `IDLE` | Disable outputs and disarm after completed motion, preserving the declared origin; reject while moving |
| `RAW` | Report the most recent complete, polarity-normalized pre-debounce RAW board, then ACK; also requires the initial stable frame |
| `TIMING` | Complete-frame count, last/maximum interval, intervals >=20 ms and candidate-to-accept debounce time, in microseconds |
| `PLATFORM` | LED queue-to-RMT-completion timing, >=100 ms counts/failures and free/minimum internal heap |
| `POLARITY HIGH` / `LOW` | Select occupied input level; reset debounce, move baseline and scan timing counters |
| `LED e4 0 20 0` | Set an external RGB square; accept 0..255 and cap actual channels at 32; preserve other pixels |
| `LED_CLEAR` | Clear all external RGB pixels |
| `GUIDE 0000000010100000` | Replace all pixels with green legal destinations selected by bitmask (bit 0 = a1); zero clears guidance |
| `MARK e2 e4 LEGAL` | Clear pixels; source blue and destination green |
| `MARK e2 e5 ILLEGAL` | Clear pixels; source and destination red |
| `SET_STEPS n` | Set 1..2000 steps per square and invalidate the old origin; no assumed calibration |
| `ORIGIN a1` | Record manual alignment without moving |
| `ARM` | Enable actuator commands after a fresh PING |
| `STOP` / `DISARM` | Abort motion, release magnet, disable motors and invalidate origin; scanning and reports continue |
| `GOTO e2` | Move to a square with magnet off; requires ARM, calibration and origin |
| `MOVE e2 e4` | Require alignment at e2, energize magnet, wait, move X then Y and release |
| `JOG X 20` / `JOG Y -20` | Bench relative steps, magnitude 1..1000; requires ARM, invalidates origin |
| `MAGNET ON` / `OFF` | Manual magnet control; ON requires ARM; cannot override during movement |
| `HOME` | Return NO_HOME_SWITCHES; no automatic homing is implemented |

MOVE/GOTO/JOG return ACK id MOTION and later DONE id MOTION or ERR id reason. DONE confirms commanded pulses, not successful physical transport. Compare BOARD separately.

The native UI uses correlated SNAPSHOT after DONE, rather than a cached BOARD frame, before accepting automated movement. Faults remain latched across PING, STOP and reconnect; an explicit CLEAR_FAULT is required. Reset confirms commanded safe output levels, not physical repair or measured motor position. Resolve the physical cause before resetting and resuming. Reset invalidates the manually declared carriage reference.

## Timing and Fault Handling

Calibrated extension (numeric **mechanical** coordinates; no extra rank conversion):
`MOTION_CAPS` advertises coordinated/transfer support and unchanged timing limits.
Production advertises `kinematics=cartesian` in MOTOR_STATUS and `axes=xy` in MOTION_CAPS:
A=physical X (STEP35/DIR34), B=expected Y (STEP37/DIR36, verify physically).
`MOTOR_MAP sX 0 0 sY` accepts separate +/-1 direction signs; `MOTOR_SCALE a b`
sets measured emitted pulses/mm. A=sX*a*dX and B=sY*b*dY; old CoreXY maps are
rejected. All calibrated jogs, square/origin moves and transfers use this map.
After the seven existing MOTOR_* calibration groups, ARM, MOTOR_ENABLE CONFIRM
and observed MOTOR_REFERENCE, use `MOTOR_COORD x_mm y_mm start_sps max_sps accel CONFIRM`.
One GPTimer clocks a shared integer DDA; component transforms/absolute rounding
and quantization-padded travel bounds are reused. DONE COORDINATED retains a
reference only while drivers hold enabled, with the existing 5 s idle timeout.
`MOTION_BEGIN ms CONFIRM` starts a nonextendable 1..30000 ms whole-transfer deadline;
only this explicit session permits magnet-ON coordinated carry. MAGNET ON retains
its independent 5 s watchdog. `MOTION_END` disables outputs/disarms/invalidates
reference; STOP/fault/link loss also abort the session. HOME and ordinary GOTO/MOVE
retain NO_HOME_SWITCHES/PATH_UNVERIFIED. Host path/evidence gates remain mandatory;
these engineering commands do not certify physical clearance or successful pickup.

The isolated GPTimer diagnostic extension advertises `test=1` in MOTOR_STATUS.
`MTEST_STATUS` reports availability/enabled/busy/failure and the 10000 STEP/s cap;
`MTEST_AXIS A` or `B` reports requested/issued/remaining pulses, signed direction,
current SPS and busy state. `MOTOR_TEST a b start_sps max_sps accel_sps2 0 CONFIRM16`
requires ARM, idle motors/magnet and explicit operator-confirmed 1/16 configuration.
It accepts signed counts up to 32768, maximum 10000 STEP/s, acceleration 1..1000000
STEP/s² and a nominal slow-start budget below 29 s. The reserved argument is 0.
It returns ACK, then the existing DONE MOTION/ERR lifecycle. Independent tests need
no geometric calibration; no emitted count certifies physical displacement.
With `reference=1` in `MTEST_STATUS`, the separate confirmation token
`CONFIRM16_REFERENCE` permits the fixed 6000/12000/4800 reference profile for
exactly one motor, at most 32768 signed pulses. Example (only after explicit
current/supply, actual 1/16 wiring, clearance and physical-cutoff confirmation):
`MOTOR_TEST 32768 0 6000 12000 4800 0 CONFIRM16_REFERENCE`.
ARM, heartbeat, STOP, timeout and automatic disable remain required; this does
not change the ordinary or calibrated 10000 STEP/s limit. GPTimer periods are
scheduled from before pulse generation; missed deadlines rebase without bursts.
`MAGNET_PULSE ms CONFIRM` requires ARM and idle outputs, accepts 1..1000 ms,
ACKs immediately and automatically safe-offs/disarms on completion; poll STATUS.
STOP remains priority safe-off; GOTO/MOVE stay PATH_UNVERIFIED and HOME disabled.

The Python client sends PING every 0.5 s. The MCU disables actuators after 2 s without PING while armed or active. Magnet ON is limited to 5 s and motion to 30 s. Repeated ON does not extend continuous energization. The old 100 STEP/s X-then-Y schedule is historical; the existing polled CoreXY component caps events at 500/s with 1 ms polling. Ordinary diagnostic GPTimer profiles support up to 10000 STEP/s per motor; only the explicit single-motor reference option above permits 12000. Neither raises the control-task rate or watchdogs. Delays stretch pulses without catch-up bursts. LED output failure also shuts down actuators.

A 1 ms control task schedules nominal 10 ms complete-board frames with 1 ms row settling and two matching frames for debounce. The S3 control task is pinned to core1 at priority10; serial and LED workers are priorities4/3. RMT uses interrupt refilling without DMA. LED ACK means queued, not illuminated. PLATFORM does not measure optical latency. Timing values reported by firmware are separate from optical or physical response measurements.

Motion-time occupancy is telemetry, not a human move; the move baseline is re-established afterward. EVENT MOVE is a candidate, not proof of legality. Multiple simultaneous changes can produce AMBIGUOUS. The Pi rules layer validates moves and compares occupancy. Recovery requires restoring the physical board when a move is rejected.

## Python Clients

`pi5/app/scb_link.py` owns the serial reader, request matching, event queue and heartbeat. Its terminal drains events while waiting for keyboard input; no Enter key is required to show sensor changes. Request timeout sends STOP and raises an error without retrying motion. `quit`/Ctrl-C closes the client and sends STOP. This does not mute firmware scanning; close the terminal to stop its display, and remove power to stop all MCU activity.

`pi5/app/ui_service.py` coordinates the touchscreen and MCU connection; `ui_game.py` validates moves and physical occupancy before advancing the game. `board_game.py` supplies shared board helpers only. Resolve ambiguous moves and required piece replacement through the UI confirmation controls; the retired terminal-game command loop is no longer available.

## Initial Sensor Test

From the project root:

```sh
esp32/.venv/bin/python pi5/app/scb_link.py --port PORT
```

Enter PING, STATUS, SCAN, RAW, INPUTS and TIMING. Keep actuator power disconnected. Verify wiring and calibration before LED or motion testing; no universal steps-per-square calibration is supplied.

## Raw versus confirmed sensor diagnostics

`SCAN` reports the latest confirmed occupancy and its captured row inputs. Its frame number now refreshes when an unchanged board is reconfirmed; this does not emit duplicate move events. If inputs keep changing before the required matching frames, the last confirmed board remains available and its frame number remains older.

`RAW TRACE` reports the latest COMPLETE, pre-debounce scan as the existing RAW mask plus eight `SENSOR_RAW` rows. The interactive Python terminal sends this verbose form when the user types RAW. Plain RAW remains a compact mask for automated sampling. These rows use a separate completed-frame input buffer, not live partially overwritten scan storage. RAW is available after the first complete scan, even before the board first stabilizes. The terminal prefixes these rows with `RAW (before debounce)`; game logic must not treat them as accepted moves. Comparing RAW with SCAN distinguishes a stable signal from a stale confirmed snapshot; it does not calibrate sensor thresholds or prove physical wiring.

### Full-board debounce evidence

`DEBOUNCE` returns up to eight retained `DBSCAN` events followed by the request's ACK. Each event contains `frame`, `raw` and `stable` 64-bit masks, `count`, `need`, `updated`, and `known`. Changed candidates are recorded with count 1; an accepted new state is recorded with count 2. `known=0` means no accepted baseline exists yet. Evidence is captured in a bounded MCU memory buffer; no continuous per-scan serial printing is added. The history is diagnostic only and never replaces authoritative BOARD reports.

Sensor Test polls this history while visible, translates both masks through the existing coordinate adapter, and retains it for inspection. The displayed raw/saved values describe the selected square; the consecutive-match count applies to the complete 64-square snapshot. An unknown command on older firmware is displayed as unavailable, not simulated evidence.
