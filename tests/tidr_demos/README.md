# Retained checkoff regression support

The obsolete standalone TA hardware launch workflow was retired on 2026-12-02.
Normal gameplay, Custom Mode, user presets, per-player Guidance, Sensor Test and
LED Test belong to the native product. Use the existing product instructions in
[the native UI README](../../pi5/ui/README.md); from the repository root its
normal launch command is `sh pi5/start.sh ui`. This cleanup does not run it.

This directory remains because **all ten `demo_*.py` modules are imported by
retained software regression tests**. File names describe their origin; they are
not grounds for deleting reusable engineering verification code.

Retained, without moving or rewriting their verification logic:

- All five `selftests/test_*.py` suites and their assertions.
- All ten evaluator modules for #19/#20/#22/#23/#27/#28/#33/#37/#38/#39.
- `common/`: isolation/reporting, observation, duration and optical analysis,
  evaluator support, and the native `fixture_players.c` test adapter.
- `generate_test_game.py`: real rules/GameStore fixture generation used by four
  selftest suites. Only its obsolete launcher suggestion was removed.
- All `VALIDATION*.md`, `TIDR_DEMO_PLAN.md`, `TA_COMMAND_AUDIT.md`,
  `TA_PREPARATION_REPORT.md`, and `TA_CHECKOFF_RESULTS_TEMPLATE.md`.
- `runs/` and any collected evidence or databases: these are never purged.

The retained historical documents describe the earlier implementation and may
name retired files/commands. They are preserved records, **not current launch
instructions or a claim of current hardware compliance**. Hardware verification,
including optical timing, is still separate from these software tests. Normal
Sensor Test and LED Test remain available for operator mapping checks; physical
latency still needs external measurement. No new hardware PASS is inferred.

## Software regression commands

After building the native rules library, from the repository root:

```sh
cmake -S . -B build/mode-selection
cmake --build build/mode-selection -j 4
ctest --test-dir build/mode-selection --output-on-failure
SCB_RULES_LIBRARY="$PWD/build/mode-selection/lib/libscb_rules.so" \
  python3 -B -m unittest discover -s tests/tidr_demos/selftests -v
```

On macOS use `libscb_rules.dylib` instead of `libscb_rules.so`. These selftests
use temporary isolated records and synthetic input, never physical hardware.
The compiler is needed by the retained native player fixture adapter.

The legacy selftests already had four failure entries in two #23 test methods
before cleanup. They remain visible; no test was removed, weakened or skipped to
make the cleanup pass. See [the cleanup report](CLEANUP_REPORT.md) for the exact
before/after outcome, dependency rationale and deleted-file inventory.
