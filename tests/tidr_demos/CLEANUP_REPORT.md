# Obsolete TA utility cleanup — 2026-12-02

This is repository cleanup only. No commit, push, Pi deployment, firmware flash,
physical hardware test or production service launch was performed.

## Deleted files

Paths below are relative to `tests/tidr_demos/`. Every file was inspected and
checked against production/build/launcher references and the transitive Python
import closure of all five retained selftest suites before individual deletion.
No directory, evidence collection or database was recursively removed.

| Deleted file | Why safe to remove |
|---|---|
| `run_demo_service.py` | Standalone checkoff service launcher; no product or retained test imports it. |
| `run_display_clock_service.py` | Checkoff-only observer launcher wrapping the retired service; no retained imports. |
| `run_led_service.py` | Checkoff-only observer launcher wrapping the retired service; no retained imports. |
| `run_move_validation_service.py` | Checkoff-only observer launcher wrapping the retired service; no retained imports. |
| `run_ta_service.py` | Unified TA launcher and TA-only observer subclass; no retained test uses either. |
| `preflight.py` | Only used by the retired TA service and direct mapping launchers, not normal product preflight. |
| `verify_led_mapping.py` | TA-only direct serial mapping collector, unused by retained tests; native Sensor Test/LED Test are preserved. |
| `record_evidence.py` | Checkoff-only attachment CLI; not the evidence files themselves, and no retained imports. |
| `checkoff_index.py` | Checkoff-only trace-index CLI; not test dependencies or historical trace files. |
| `README_DISPLAY_CLOCK.md` | Obsolete standalone #27/#28 launch/instrument procedures; separate historical validation reports retained. |
| `README_LED_FEEDBACK.md` | Obsolete standalone #37–39 launch procedures; separate historical validation reports retained. |
| `README_MOVE_VALIDATION.md` | Obsolete standalone #20/#22/#23 launch procedures; separate historical validation reports retained. |
| `TA_CHECKOFF_GUIDE.md` | Obsolete operational command guide, not a signed/result record; audit, preparation report and results template retained. |
| `display_visibility_example.json` | Unfilled placeholder example, not collected display measurements; no retained test reads it. |
| `led_optical_example.json` | Unfilled placeholder example, not collected LED evidence; no retained test reads it. |

## Retained files and reasons

- All five `selftests/test_*.py` files are unchanged reusable engineering tests.
- All ten `demo_*.py` files remain byte-identical: the tests import their evaluator
  functions directly. Deleting or relocating them would break retained tests.
- `generate_test_game.py` remains a native-rules/GameStore fixture dependency of
  four selftest suites. Its fixture generation is unchanged; only its printed
  instruction to run the deleted service and an obsolete comment were removed.
- Every `common/` module and `fixture_players.c` is retained for isolation,
  production API fixtures, observation, evidence evaluation or package imports.
  Optical and timing analysis remain available as engineering support; that does
  not establish current physical compliance.
- `VALIDATION.md`, `VALIDATION_MOVE_VALIDATION.md`,
  `VALIDATION_DISPLAY_CLOCK.md`, `VALIDATION_LED_FEEDBACK.md`,
  `TIDR_DEMO_PLAN.md`, `TA_COMMAND_AUDIT.md`, `TA_PREPARATION_REPORT.md` and
  `TA_CHECKOFF_RESULTS_TEMPLATE.md` are preserved byte-for-byte as historical
  verification/design records or a potentially reusable result form.
- `runs/` was empty before cleanup and is empty after selftest-owned temporary
  run cleanup. No existing collected evidence, database or signed result was
  deleted. Evidence outside this directory was not targeted or inspected.
- `pi5/app/led_hint_demo.py` is retained: the normal Pi README documents it as a
  console LED integration tool. It is not exclusively a TA checkoff utility.
- All product tests, test hosts, product Sensor Test/LED Test, firmware, mapping,
  motor functions, build/deployment scripts and normal application launchers are
  untouched by this cleanup.

## References updated

- Replaced this directory's root README with retained-regression instructions and
  a clear retirement notice. It points normal users to the native application.
- Removed the deleted service command from the fixture generator's output.
- Replaced three error messages naming removed observer launchers in
  `common/move_demo.py`, `common/display_clock_demo.py` and `common/led_demo.py`.
  No evaluation conditions, statuses or assertions changed.
- Updated one introductory sentence in `pi5/ui/LED_DIAGNOSTICS.md` that formerly
  said the standalone demos were unchanged. No diagnostic implementation changed.

Historical reports intentionally still contain names/commands of retired files.
They are preserved records, explicitly identified as historical in the new
README, not current executable instructions. Active Python imports, code/build
references and product launch scripts have no references to the deleted files.

## Executed verification

| Check | Actual result |
|---|---|
| Product host build, `cmake --build build/mode-selection -j 4` | Passed. |
| Product regression, `ctest --test-dir build/mode-selection --output-on-failure` | 20/20 groups passed, including per-player guidance, custom/saved presets, rules, emulated hardware, LED diagnostics and portable firmware/motor tests. |
| Native UI build, `cmake --build build/led-diagnostics-ui -j 6` | Passed. |
| Native UI regression with the built rules library | 5/5 groups passed, including actual widget/socket/rules/SQLite integration using PTY-only serial input. |
| Legacy selftests before cleanup | 31 tests ran; two test methods produced four failure entries. |
| Same legacy selftests after cleanup | Same 31 tests, same four failure identities; no new failures, deleted tests or weakened assertions. |
| Python dependency/active reference audit | No imports or active code/build references to deleted files. |
| Product launcher syntax (`sh -n` on existing start/setup/UI scripts) | Passed. Launcher contents unchanged. |
| Pre-existing uncommitted work | Every file matched its cleanup-start SHA-256, including all per-player Guidance edits and its new test file. |
| Source/history preservation | Hash inventory confirmed all production sources, firmware, build/launch scripts, all retained selftests, all ten evaluators and historical records unchanged. |
| `git diff --check` | Passed. |

Native integration tests required permission to create local Unix sockets; they
used temporary databases and emulated MCU ports only. These are software checks,
not physical touchscreen or LED timing verification.

### Existing legacy selftest failures

In `selftests/test_move_validation.py`:

- `test_23_correct_sets_include_empty_blocked_rook_and_no_unproven_timing_pass`
  fails its e2, g1 and a1 subtests (three entries).
- `test_23_timing_math_and_incorrect_guidance_detection_are_conservative`
  produces the fourth entry.

The old evaluator expects a rules query nested inside `GameSession.event(LIFT)`.
The current production guidance can already compute that result on the preceding
BOARD, then deduplicate LIFT; legal destination sets match but the old nested
query/timing assumptions do not. The same failures were reproduced before any
cleanup edits. Fixing these retained legacy verification assumptions is outside
this deletion-only task; no product or test behavior was changed to hide them.
The product Guidance suites and frozen OFF comparison pass separately.

## Remaining limits and normal launch

Physical mapping and optical latency still need final-hardware evidence. This
cleanup does not establish that an outstanding requirement has passed. The
normal native Sensor Test/LED Test and existing product hardware procedures are
preserved. Retained legacy collectors/evaluators should not be presented as a
validated current TA launch workflow without a separate compatibility review.

From the repository root, the unchanged normal launch command is:

```sh
sh pi5/start.sh ui
```

It was checked for file/import/script consistency, not launched against hardware.
The 15 deletions are tracked-file working-tree changes and remain reversible
through Git. No unrelated untracked files or user records were removed.
