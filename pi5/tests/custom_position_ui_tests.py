"""Native widget/socket integration with isolated records and PTY-only sensor input."""
import os
from contextlib import closing
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import time
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
from ui_service_tests import EmulatedMcu
from board_coordinates import rank_mask
from game_store import GameStore
from position_presets import PRESETS
from user_position_presets import UserPositionPresets
from board_game import occupancy,fen_board,expected_occupancy
PI=Path(__file__).resolve().parents[1]


class CustomUiTests(unittest.TestCase):
    def test_native_product_workflow(self):
        binary=os.environ['SCB_TOUCH_UI_BINARY']
        fen=PRESETS[1]['fen']
        with tempfile.TemporaryDirectory(prefix='scb-custom-') as temp:
            db=Path(temp)/'test.sqlite3';sock=Path(temp)/'ui.sock'
            store=GameStore(db)
            store.db.executescript("INSERT INTO players(name) VALUES('Custom White'); INSERT INTO players(name) VALUES('Custom Black');")
            store.close()
            mcu=EmulatedMcu();mcu.mask=occupancy(fen_board(fen))
            marker=Path(temp)/'feedback-stage.txt'
            env=dict(os.environ,SCB_UI_SOCKET=str(sock),SCB_PLAYER_DB=str(db),SCB_SERIAL_PORT=mcu.port,
                     SCB_UI_FEEDBACK_MARKER=str(marker))
            env.pop('SCB_UI_TEST_MODE',None)
            service=ui=None
            try:
                with (Path(temp)/'service.log').open('w+') as log:
                    service=subprocess.Popen([sys.executable,'-B',str(PI/'app/ui_service.py'),'--socket',str(sock),'--database',str(db)],env=env,stdout=log,stderr=log)
                    deadline=time.monotonic()+8
                    while not sock.exists() and time.monotonic()<deadline and service.poll() is None:time.sleep(.02)
                    log.flush();log.seek(0)
                    self.assertIsNone(service.poll(),log.read())
                    ui=subprocess.Popen([binary,'--custom-service-test','--database',str(db)],env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
                    injected=False;last_stage='';deadline=time.monotonic()+35
                    while ui.poll() is None and time.monotonic()<deadline:
                        stage=marker.read_text() if marker.exists() else ''
                        if stage and stage!=last_stage:
                            mcu.mask=occupancy(fen_board(fen)) ^ (1 if stage=='mismatch' else 0)
                            mcu.send(f'BOARD {rank_mask(mcu.mask):016X}\n')
                            last_stage=stage
                        with closing(sqlite3.connect(db)) as con:
                            active=con.execute("SELECT count(*) FROM games WHERE status='active'").fetchone()[0]
                        if active and not injected:
                            mcu.mask=expected_occupancy(fen,'g1f3')
                            mcu.send(f'BOARD {rank_mask(mcu.mask):016X}\nEVENT MOVE g8f6\n');injected=True
                        time.sleep(.02)
                    if ui.poll() is None:ui.kill()
                    out,err=ui.communicate(timeout=3)
                    log.flush();log.seek(0)
                    self.assertEqual(ui.returncode,0,out+err+log.read())
                    with closing(sqlite3.connect(db)) as con:
                        self.assertEqual(con.execute('SELECT initial_fen,status FROM games').fetchall(),[(fen,'completed')])
                        self.assertEqual(con.execute('SELECT uci FROM game_moves').fetchall(),[('g1f3',)])
                    saved=UserPositionPresets(Path(temp)/'position_presets.json').page('user')
                    self.assertEqual([p['name'] for p in saved['presets']],['Renamed Knight','Imported Practice'])
                    self.assertTrue(all(p['fen']==fen for p in saved['presets']))
                    self.assertTrue(injected)
                    self.assertEqual(last_stage,'restore')
                    self.assertFalse(any(c.split()[0] in {'ARM','MOVE','GOTO','JOG','MAGNET'} for c in mcu.commands))
            finally:
                if ui and ui.poll() is None:ui.terminate();ui.wait(timeout=3)
                if service and service.poll() is None:service.terminate();service.wait(timeout=5)
                mcu.close()


if __name__=='__main__':unittest.main()
