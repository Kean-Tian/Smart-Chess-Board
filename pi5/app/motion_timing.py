"""Pure measured-budget check, not a trajectory planner or actuation permission."""
import math


def transfer_budget(*, approach_us, pickup_us, carry_us, magnet_off_us,
                    release_us, snapshot_us, scheduler_margin_us, measured=False):
    if not isinstance(measured, bool):
        raise ValueError('Measurement provenance must be an explicit boolean')
    values = (approach_us, pickup_us, carry_us, magnet_off_us, release_us,
              snapshot_us, scheduler_margin_us)
    if any(isinstance(v, bool) or not isinstance(v, (int, float)) or
           not math.isfinite(v) or v < 0 for v in values):
        raise ValueError('Every transfer phase needs an explicit nonnegative measured budget')
    total = sum(values)
    magnet = pickup_us + carry_us + magnet_off_us + scheduler_margin_us
    feasible = total < 30_000_000 and magnet < 5_000_000
    return dict(total_us=total, magnet_on_upper_us=magnet, deadline_us=30_000_000,
                magnet_limit_us=5_000_000, within_limits=feasible,
                status='BOUNDED' if measured and feasible else 'BLOCKED',
                actuation_ready=False)  # Timing alone never certifies clearance or hardware.
