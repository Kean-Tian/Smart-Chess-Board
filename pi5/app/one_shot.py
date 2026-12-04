"""Independent diagnostic defaults; never updates motion calibration."""
import json
import os
from pathlib import Path

# Provisional positioning_profile.json scale: 105 * (8192 / 7) pulses/mm.
DEFAULTS = dict(pulses=122880, start=6000, maximum=10000, acceleration=4800)


def segments(parameters):
    if (not isinstance(parameters, dict) or set(parameters) != set(DEFAULTS) or
            any(isinstance(v, bool) or not isinstance(v, int) for v in parameters.values())):
        raise ValueError('One Shot requires integer pulse and profile values')
    n, start, maximum, acceleration = (parameters[k] for k in DEFAULTS)
    if not (1 <= n <= 1000000 and 1 <= start <= maximum <= 65535 and
            1 <= acceleration <= 1000000):
        raise ValueError('One Shot parameters out of bounds')
    chunks = [min(32768, n-i) for i in range(0, n, 32768)]
    if n/start + len(chunks)*.1 >= 29:
        raise ValueError('One Shot conservative total must be below 29 seconds')
    return chunks


def load(path):
    if path is None or not path.exists():
        return dict(DEFAULTS)
    data = json.loads(path.read_text())
    segments(data)
    return data


def save(path, data):
    segments(data)
    if path is not None:
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = Path(str(path)+'.tmp')
        temporary.write_text(json.dumps(data)+'\n')
        os.replace(temporary, path)
