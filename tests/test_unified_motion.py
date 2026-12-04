"""Host builds use the production core and the unchanged Motor Test pulse engine."""
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class UnifiedMotionTests(unittest.TestCase):
    def test_firmware_motion_regressions(self):
        compiler = shutil.which('cc')
        self.assertIsNotNone(compiler, 'A host C compiler is required')
        engine = ['esp32/main/motor_test.c']
        core = engine + ['esp32/main/scb_core.c', 'esp32/main/motion_position.c',
                         'esp32/components/board_logic/src/sensor_matrix.c',
                         'esp32/components/board_logic/src/led_grid.c']
        with tempfile.TemporaryDirectory() as folder:
            for name in ('diagnostic_ramp', 'diagnostic_steps', 'diagnostic_core', 'unified_motion_core'):
                with self.subTest(harness=name):
                    binary = str(Path(folder) / name)
                    subprocess.run([compiler, '-std=gnu17', '-Wall', '-Wextra', '-Werror',
                                    '-Iesp32/main', '-Iesp32/components/board_logic/include',
                                    f'tests/{name}.c', *(engine if name in ('diagnostic_ramp', 'diagnostic_steps') else core),
                                    '-lm', '-o', binary], cwd=ROOT, check=True, capture_output=True)
                    subprocess.run([binary], check=True, capture_output=True)
