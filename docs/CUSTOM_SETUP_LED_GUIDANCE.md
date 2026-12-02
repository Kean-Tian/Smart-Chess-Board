# Custom starting-position setup LEDs

This is part of the normal **New game → Custom → Set up the board** workflow.
It supports built-in and saved presets, edited boards and imported FENs in all
three game modes. Traditional setup is unchanged. No additional toggle exists.

| Expected position / physical occupancy | RGB | Meaning |
| --- | --- | --- |
| White piece / empty | 8, 8, 8 | Place the required white piece |
| Black piece / empty | 12, 0, 12 | Place the required black piece |
| Empty / occupied | 20, 0, 0 | Remove the unexpected piece |
| Occupancy matches | 0, 0, 0 | No occupancy correction needed |

These are steady setup-only colors. The FEN supplies expected identity/color;
Hall sensors supply presence only. An occupied required square turns OFF even
if the wrong kind/color of piece was placed there. **Check position**, full-board
occupancy verification, manual piece-type/color confirmation and **Start game**
remain mandatory. All LEDs OFF never starts a game or automatically verifies it.

The existing target rendering, red mismatch borders and controls remain. A small
legend occupies free space beside **Pieces / differences** in initial Custom
setup. Leaving that page, including opening the differences page, stops setup
guidance; returning recomputes it from the prepared target and fresh occupancy.

## Implementation and ownership

`setup_leds.py` derives all 64 desired colors from the validated prepared FEN.
`UiCore` gates eligibility on page visibility, a prepared Custom position with
no started game, a connected fresh debounced board report, known idle actuator
status, no fault, no diagnostics owner and no outstanding movement/stopping.
It never changes the game, records, clocks or production FEN validation.

The existing `BoardCoordinateLink` transforms logical squares once. The existing
single LED executor and serial connection send `LED_CLEAR` and individual `LED`
commands. Only one request can be in flight, with its existing 400 ms timeout;
there is no setup command queue or added delay. After an initial clear ACK, only
changed squares are sent. Duplicate reports generate no additional commands.
The next command is recomputed from the latest desired state, clearing obsolete
colors first. Applying a large pattern is cooperative, not an atomic 64-pixel
frame; scanning and touchscreen processing continue during the updates.

On leave, reprepare, stale/invalid data, disconnect, fault, game start or motion,
the desired setup pattern is withdrawn. Any already-running request finishes
before a clear, and newer gameplay feedback follows that clear. LED diagnostics
retain their existing ownership/drain/clear workflow. Failed setup requests
latch the existing service fault and stop retries; reconnection or successful
explicit Reset fault permits cleanup to be retried. Controller loss also disables
the setup page. Normal application exit drains the pending request and attempts
a final clear using the same executor and connection.

The `setup_leds` backend state distinguishes requested eligibility from
acknowledged pixels/clear and never reports optical verification. Disconnect
invalidates pixel knowledge. No physical clear is claimed without communication;
a shutdown clear failure is reported. Later gameplay feedback invalidates the
old setup pixel snapshot. Setup does not activate on an active/paused game's
reconnection page.

## Electrical scope

The firmware and its 32/255 channel limit are unchanged. Setup uses at most 20
on any one channel and at most 24 summed channel units per square, or 1536 for
64 squares. This is below the previously operator-approved full-array test
envelope of 64 × RGB(32,32,32), component by component. Entry clears previous
feedback before adding setup colors. This comparison is a software load bound,
**not measured current or an implemented 2 A current limiter**. No electrical
limits are raised. Verify actual supply current, LED visibility, mapping and
update timing on the final assembled board before accepting hardware performance.

## Software checks

From the repository root, using the normal host build:

```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build -j 4
ctest --test-dir build --output-on-failure
```

The `setup_leds_tests` group uses real native rules, isolated SQLite and a software
transport. It covers colors/deltas, source FENs/modes, stale data, lifecycle,
verification gates, delayed requests, ownership, failure/reset and coordinate
adaptation. Native Custom UI integration also checks page entry, exit, reentry
and game-start ownership. PTY/software results do not verify physical hardware.

## Raspberry Pi update and manual verification

After this change is approved and published, normally quit the running application.
From the Pi's existing repository directory:

```sh
git pull --ff-only origin main
sh pi5/ui/setup.sh
sh pi5/start.sh ui
```

No firmware flash, service restart or production database change is required.
Use the normal single application/USB owner; close external serial monitors.

1. Select Custom and **Basic Knight Practice**, choose players/mode and prepare
   the board. Connect the final ESP32-S3 normally. With an empty board, expect
   a8, a2 and g1 white; h8 purple; all others OFF. Compare with the target diagram.
2. Place each required piece: its LED should turn OFF. Remove it: the appropriate
   white/purple LED should return. Place an extra piece on d4: expect red; remove
   it: expect OFF. Do not press Check after every placement.
3. Arrange the complete target. Confirm all LEDs are OFF while Start remains
   gated by Check and manual identity confirmation. A wrong-color/type piece on
   a required square is not detectable; manually verify every required piece.
4. Leave for Pieces / differences or New game/editor: expect setup indications
   to clear. Return/reprepare: expect the current FEN and fresh board comparison.
   Repeat with a saved preset, a modified editor position and an imported FEN.
5. Repeat setup in Two players, Vs computer and With coaching. Human Guidance,
   coaching and Automated Movement preferences must not affect setup colors.
6. Start through the usual verification controls, then make legal/illegal moves.
   Verify normal human/computer guidance, accepted blue/green, red warnings and
   restoration. Setup colors must not reappear during play or paused reconnection.
7. Normally leave setup before opening LED/Motor diagnostics. Verify exclusive
   ownership. Test disconnect/reconnect through the existing workflow; no obsolete
   placement pattern should be used without fresh occupancy and cleared faults.
8. Normally quit. Observe the real LEDs clearing when connected. Record video,
   supply-current readings and observed update times separately; an ACK alone
   does not prove illumination or darkness.

No hardware session or hardware PASS result is supplied by these software tests.
