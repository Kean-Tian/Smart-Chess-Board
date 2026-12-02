# Native Guidance regression notes

The change is restricted to `GameSession` guidance evidence and cleanup. The
existing rules engine, validation/commit path, asynchronous LED worker, native
UI, coordinate adapter and firmware remain the implementations used by the game.

## Guidance evidence

A fresh, matching accepted board establishes an anchor. A subsequent stable
occupancy with exactly one active-side piece missing and no added squares can
produce guidance immediately, even if the following MCU LIFT event is delayed.
The source and destinations come from the accepted position and native legal
moves. This observation never commits a move or changes restoration or ambiguity
flags. Repeated BOARD/LIFT reports reuse the same guide.

Multiple changes, AMBIGUOUS and WAIT PLACE invalidate the guide. Full restoration
is required before another inferred guide after uncertainty; ordinary capture
and confirmation processing is unchanged. Cleanup only clears a desired GUIDE,
not an accepted or rejected MARK. Pause, disconnection, position/session changes,
end and explicit OFF invalidate private lift evidence. An in-flight serial request
still finishes; the existing single worker then dispatches the newest desired
MARK or CLEAR. This is not cancellation of an already submitted wire command.

## Per-player configuration

`GameSession.guidance_sides` is the single stored preference dictionary.
`guidance_enabled()` derives eligibility from mode, authoritative turn, selected
human color in PvC, and that side's preference. The compatibility `guidance`
state field is this derived value. `guidance_white`, `guidance_black`,
`guidance_human` and `human` expose preferences and the selected human side.

The native setup sends explicit `guidance_white`/`guidance_black` for PvP or
`guidance_human` for PvC. Legacy PvP `prepare(guidance=bool)` still initializes
both sides; a side-less runtime `set_guidance(bool)` changes only the player to
move. New runtime requests include `side: "w"` or `"b"`; PvC accepts only its
human side. Computer and Coaching never receive local destination guidance.
The existing PvP Hint action enables only the current player's preference.

Inactive preference changes do not clear the current guide or affect search
jobs. Preferences survive turns, pause/resume and navigation within the session.
Fresh preparation defaults all preferences OFF unless explicitly configured.
The existing validated lift activation, fallback, deduplication, MARK priority
and serial worker continue to be used. Cleanup can clear guide fields without
reading a rules handle that has already been closed during repeated teardown.

`player_guidance_tests.py` adds coverage for all four PvP combinations, accepted
versus rejected/ambiguous turns, active/inactive toggles, human White/Black PvC,
computer candidate validation and late results, custom and saved positions,
state/protocol compatibility, defaults and Coaching isolation. Native widget
regressions check setup labels/bounds and both player controls through the real
socket service, as well as PvC human-side selection and runtime changes.

For final hardware, repeat the lift/return and acceptance/rejection cases below
with each PvP combination. In PvC test both human colors ON and OFF, switching
human color in setup, and human runtime toggles. On computer turns only the
existing computer instructions/acceptance feedback should appear. Confirm
preferences persist through pause, reconnect and page navigation.

## Frozen Guidance OFF comparison

`guidance_off_baseline.json` records behavior of the original `ui_game.py` at
commit `e38301cf714f532146ae051a9864640ad9e000e4`, before this guidance change:

```
SHA-256 09012cb7cfa5cc550c511ce7489fd5b4568326515324d0815c238c7750ddea00
```

The initial three traces were captured before editing. The expanded seven-case
fixture was verified using that byte-identical pre-edit module saved outside the
repository, including the original three traces. Tests compare current outcomes
and commands submitted by the actual `UiCore.feedback_update` dispatcher against
this frozen fixture. Coverage includes Traditional, Custom, a persisted user
preset, capture, castling, en passant and promotion. Outcomes include accepted
FEN/history, stored positions, clocks, restore/ambiguity flags, pending/promotions,
status messages and feedback. Do not regenerate this baseline from the new code
to hide a regression.

`Compact Four-Piece Practice` is not a current built-in preset. The isolated
custom test fixture `7k/8/8/8/8/8/P7/N5K1 w - - 0 1` verifies Na1 → b3/c2;
no built-in preset is added or changed. Saved-position coverage uses the real
persistent preset API and a temporary file.

## Local software checks

From the repository root, after building the rules library:

```sh
cmake -S . -B build/mode-selection
cmake --build build/mode-selection -j 4
ctest --test-dir build/mode-selection --output-on-failure
```

The suite registers `guidance_tests.py` with the built native rules library.
It uses real rules and temporary SQLite/preset storage, controlled time and
emulated sensor/transport inputs. It opens no physical serial device.
Native UI checks use the existing UI build/test instructions in `pi5/ui/README.md`.

## Final-hardware verification still required

1. Launch the normal native application with `sh pi5/start.sh ui`; use one serial
   owner. Start Two players in Traditional Mode with Guidance ON and complete
   normal occupancy and identity verification.
2. Lift g1: only f3/h3 should be green; g1 should stay unlit. Wait across several
   scans, then return g1: guidance must clear. Lift a1: destinations are empty.
   Return it, then lift an opponent piece: no guide should appear.
3. Lift e2 then d2, and restore the full position: obsolete green guidance must
   clear. Also exercise real AMBIGUOUS/WAIT PLACE reports and a legal capture;
   canceling guidance must not add a restoration or confirmation requirement.
4. Accept e2e4: preserve blue e2/green e4 across matching scans. On Black's turn,
   attempt e7e4: preserve red warnings until full restoration, including while
   switching Guidance OFF. Turn OFF during a valid guide: clear only the guide.
5. Repeat in Custom Mode and with a user-saved position, using native legal moves.
   Test pause/reconnect/resume, end/new game, and LED Test exclusive ownership.
6. Measure actual illumination with synchronized optical evidence. Software
   execution, transport ACK and the tests above do not establish the 500 ms
   physical illumination requirement. No physical verification was performed
   while implementing this change.

No firmware update is required. Raspberry Pi deployment is intentionally pending
approval/commit/push. After the changes are available on the remote, quit the
application normally, run `git pull --ff-only` from the Pi checkout, then use the
existing `sh pi5/ui/setup.sh` and `sh pi5/start.sh ui` workflow. A conflicting local
checkout must be resolved without overwriting user changes.
