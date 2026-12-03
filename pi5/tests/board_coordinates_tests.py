"""Regression: preserve physical screen cells while using standard chess ranks."""
import sys
from pathlib import Path
import queue
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from board_coordinates import rank_mask, wire_command, logical_frame, BoardCoordinateLink
from scb_link import Frame


class CoordinatesTests(unittest.TestCase):
    def test_every_sensor_cell_keeps_its_screen_location(self):
        for row in range(8):
            for col in range(8):
                raw=row*8+col
                logical=(7-row)*8+col
                self.assertEqual(rank_mask(1<<raw),1<<logical)
                self.assertEqual(rank_mask(rank_mask(1<<raw)),1<<raw)
                f=logical_frame(Frame('BOARD',None,f'{1<<raw:016X}',123))
                self.assertEqual(int(f.payload,16),1<<logical)
                self.assertEqual(f.received_at,123)
        self.assertEqual(rank_mask(1),1<<56) # physical top-left is a8
        self.assertEqual(rank_mask(1<<56),1) # physical bottom-left is a1

    def test_lift_move_led_and_motion_use_same_coordinates(self):
        self.assertEqual(logical_frame(Frame('EVENT',None,'LIFT e7')).payload,'LIFT e2')
        self.assertEqual(logical_frame(Frame('EVENT',None,'MOVE e7e5')).payload,'MOVE e2e4')
        self.assertEqual(wire_command('MARK a1 h8 LEGAL'),'MARK a8 h1 LEGAL')
        self.assertEqual(wire_command('LED e2 0 32 0'),'LED e7 0 32 0')
        self.assertEqual(wire_command('MOVE e2 e4'),'MOVE e7 e5')
        self.assertEqual(wire_command('GOTO a1'),'GOTO a8')
        self.assertEqual(wire_command('GUIDE 0000000000000001'),'GUIDE 0100000000000000')
        self.assertEqual(wire_command('STOP'),'STOP')
        self.assertEqual(logical_frame(Frame('SNAPSHOT',42,'occupy=0000000000000001 frame=8 fault=NONE')).payload,
                         'occupy=0100000000000000 frame=8 fault=NONE')

    def test_debounce_evidence_uses_the_same_coordinate_boundary(self):
        from scb_link import parse_frame
        frame = parse_frame('DBSCAN frame=5 raw=0000000000000001 stable=0000000000000000 count=1 need=2 updated=0 known=1')
        mapped = logical_frame(frame)
        self.assertIn('raw=0100000000000000', mapped.payload)
        self.assertIn('stable=0000000000000000', mapped.payload)
        self.assertIn('count=1 need=2 updated=0', mapped.payload)
        self.assertIsNone(mapped.request_id)

    def test_invalid_data_is_not_hidden(self):
        self.assertEqual(logical_frame(Frame('BOARD',None,'invalid')).payload,'invalid')

    def test_adapter_single_boundary(self):
        class Link:
            def __init__(self): self.events=queue.Queue();self.commands=[]
            def request(self,cmd,**kw):
                self.commands.append((cmd,kw)); return Frame('ACK',42,cmd)
        raw=Link();link=BoardCoordinateLink(raw)
        reply=link.request('MARK a1 h8 ILLEGAL',timeout=.4)
        self.assertEqual(raw.commands,[('MARK a8 h1 ILLEGAL',{'timeout':.4})])
        self.assertEqual(reply.payload,'MARK a1 h8 ILLEGAL')
        raw.events.put(Frame('BOARD',None,'0000000000000001'))
        self.assertEqual(link.events.get_nowait().payload,'0100000000000000')

if __name__=='__main__':unittest.main()
