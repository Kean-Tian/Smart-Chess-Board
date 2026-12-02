"""Product Custom Mode: real native rules/temporary SQLite; no physical hardware."""
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from board_game import Game, fen_board, occupancy, expected_occupancy
from game_store import GameStore
from ui_game import GameSession, START_OCCUPANCY
from ui_service import UiCore
from position_presets import PRESETS, STANDARD_FEN, validate_position
from stockfish_engine import Stockfish
from openrouter_engine import CoachingHint

KNIGHT=PRESETS[1]['fen']


class FenTests(unittest.TestCase):
    def test_catalog_and_preset_legal_moves_from_engine(self):
        self.assertEqual(PRESETS[1]['name'],'Basic Knight Practice')
        for p in PRESETS:
            self.assertEqual(validate_position(p['fen'])['fen'],p['fen'])
        with Game(fen=KNIGHT) as g:
            self.assertEqual(g.fen(), 'K6k/8/8/8/8/8/P7/6N1 w - - 0 1')
            self.assertEqual(fen_board(g.fen()),{56:'K',8:'P',6:'N',63:'k'})
            self.assertEqual({m[2:4] for m in g.legal_moves() if m[:2]=='g1'}, {'e2','f3','h3'})
            self.assertEqual({m for m in g.legal_moves() if m[:2]=='a2'}, {'a2a3','a2a4'})
            self.assertNotIn('g1g3',g.legal_moves())
            self.assertFalse(g.play('g1g3'))
            self.assertTrue(g.play('g1f3'))
    def test_invalid_syntax_and_logical_positions(self):
        cases=[('', 'syntax'), ('8/8/8/8/8/8/8/8 w - - 0 1','Position'),
          ('4k3/8/8/8/8/8/4K3/4K3 w - - 0 1','Position'),
          ('8/8/8/8/8/8/4k3/4K3 w - - 0 1','Position'),
          ('4k3/8/8/8/8/8/8/P3K3 w - - 0 1','Position'),
          (KNIGHT.replace(' w ',' x '),'syntax'),(KNIGHT.replace(' w - ',' w K '),'Position'),
          (KNIGHT.replace(' w - ',' w KK '),'Position'),
          (KNIGHT.replace(' - - ',' - e3 '),'Position'),
          ('4k3/8/8/8/8/8/4R3/4K3 w - - 0 1','Position'),
          (KNIGHT.replace('0 1','-1 1'),'syntax'),(KNIGHT.replace('0 1','0 0'),'Position'),
          (KNIGHT+' extra','syntax'),(KNIGHT+'\x00ignored','syntax'),(KNIGHT.replace('K6k','9k'),'syntax'),
          (KNIGHT.replace('K6k','K33k'),'syntax'),('z'*201,'syntax')]
        for fen,error in cases:
            with self.subTest(fen=fen):
                with self.assertRaisesRegex(ValueError,error): Game(fen=fen)
        with self.assertRaises(ValueError): Game(fen='♞')
    def test_check_checkmate_stalemate_and_black_turn(self):
        for fen,status in [
          ('4r1k1/8/8/8/8/8/8/4K3 w - - 0 1','Check.'),
          ('7k/6Q1/6K1/8/8/8/8/8 b - - 0 1','Checkmate. White wins.'),
          ('7k/5Q2/6K1/8/8/8/8/8 b - - 0 1','Stalemate.')]:
            with Game(fen=fen) as g:
                self.assertEqual(g.status(),status)
                if status!='Check.': self.assertEqual(g.legal_moves(),[])
        with Game(fen=KNIGHT.replace(' w ',' b ')) as g:
            self.assertEqual(g.fen().split()[1],'b'); self.assertIn('h8h7',g.legal_moves())
    def test_castling_en_passant_and_promotion(self):
        for fen,move in [
          ('r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1','e1g1'),
          ('4k3/8/8/3pP3/8/8/8/4K3 w - d6 0 2','e5d6'),
          ('4k3/P7/8/8/8/8/8/4K3 w - - 0 1','a7a8q')]:
            with Game(fen=fen) as g:
                self.assertIn(move,g.legal_moves()); self.assertTrue(g.play(move))
        # FEN permits an EP target even when the active side has no capturing pawn.
        with Game(fen='4k3/8/8/3p4/8/8/8/4K3 w - d6 0 2') as g: self.assertTrue(g.legal_moves())
    def test_invalid_ep_history(self):
        for fen in ['4k3/8/8/3pP3/8/8/8/4K3 w - d6 1 2',
                    '4k3/3n4/8/3pP3/8/8/8/4K3 w - d6 0 2',
                    '4k3/8/8/3pP3/8/8/8/4K3 w - d6 0 1']:
            with self.assertRaises(ValueError): Game(fen=fen)


class SessionTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.path=Path(self.temp.name)/'test.sqlite3'
        self.store=GameStore(self.path)
        self.store.db.executescript("INSERT INTO players(name) VALUES('White'); INSERT INTO players(name) VALUES('Black');")
        self.t=100.
        self.session=GameSession(self.store,now=lambda:self.t)
        self.session.connection(True)
    def tearDown(self):
        self.session.close();self.store.close();self.temp.cleanup()
    def prepare(self,fen=KNIGHT,mode='pvp',minutes=5,**kw):
        self.session.prepare(mode,1,2,'w',minutes,True,True,True,starting_position='custom',fen=fen,**kw)
    def start(self,fen=KNIGHT,mode='pvp'):
        self.prepare(fen,mode)
        self.session.on_board(occupancy(fen_board(fen)))
        self.assertTrue(self.session.check());self.session.start(True)
    def move(self,uci):
        s=self.session;s.on_board(expected_occupancy(s.game.fen(),uci));s.event('MOVE '+uci)
    def test_default_traditional_and_existing_standard_initialization(self):
        self.assertEqual(self.session.starting_position,'traditional')
        self.session.prepare('pvp',1,2,'w',5)
        self.assertEqual(self.session.game.fen(),STANDARD_FEN)
        self.session.on_board(START_OCCUPANCY);self.assertTrue(self.session.check());self.session.start(True)
    def test_custom_gate_identity_and_board_changed_invalidation(self):
        s=self.session;self.prepare();s.on_board(START_OCCUPANCY)
        self.assertFalse(s.check())
        s.on_board(occupancy(fen_board(KNIGHT)));self.assertTrue(s.check())
        with self.assertRaises(ValueError): s.start(False)
        self.t+=3
        with self.assertRaises(ValueError): s.start(True)
        s.on_board(occupancy(fen_board(KNIGHT)));s.check()
        self.prepare(KNIGHT.replace(' w ',' b '))
        self.assertFalse(s.ready);self.assertFalse(s.fresh());self.assertFalse(s.verified)
    def test_repeated_matching_sensor_reports_preserve_ready_until_board_changes(self):
        s=self.session;self.prepare();mask=occupancy(fen_board(KNIGHT))
        s.on_board(mask);self.assertTrue(s.check())
        s.on_board(mask);self.assertTrue(s.ready)
        s.on_board(mask ^ (1<<6));self.assertFalse(s.ready);self.assertFalse(s.verified)

    def test_illegal_restore_guidance_clocks_and_record_atomicity(self):
        self.start();s=self.session;self.t+=1
        s.on_board(s.mask & ~(1<<6));s.event('LIFT g1')
        self.assertEqual(s.legal_destinations,['e2','f3','h3'])
        self.assertTrue(s.feedback_command.startswith('GUIDE '))
        before=s.game.fen()
        s.on_board((s.mask & ~(1<<6)) | (1<<22));s.event('MOVE g1g3')
        self.assertTrue(s.restore);self.assertEqual(s.game.fen(),before)
        self.assertEqual(self.store.review(s.game_id,0)['total'],0)
        s.on_board(occupancy(fen_board(before)));self.assertFalse(s.restore)
        self.move('g1f3');self.assertEqual(s.game.move_history,['g1f3'])
        self.assertEqual(s.game.fen().split()[1],'b')
        self.assertEqual(s.clock_values(),(299000,300000))
        self.assertEqual(self.store.review(s.game_id,0)['fen'],KNIGHT)
        self.assertEqual(self.store.review(s.game_id,1)['fen'],s.game.fen())
    def test_failed_write_preserves_custom_live_position(self):
        self.start();s=self.session;before=s.game.fen()
        self.store.db.execute("CREATE TRIGGER reject_custom BEFORE INSERT ON game_moves BEGIN SELECT RAISE(ABORT,'isolated failure'); END")
        s.on_board(expected_occupancy(before,'a2a4'))
        with self.assertRaises(Exception): s.commit('a2a4')
        self.assertEqual(s.game.fen(),before);self.assertEqual(s.game.move_history,[])
        self.assertEqual(self.store.review(s.game_id,0)['total'],0)
    def test_black_starts_and_only_black_clock_runs(self):
        fen=KNIGHT.replace(' w ',' b ');self.start(fen)
        self.t+=.5;self.session.tick()
        self.assertEqual(self.session.clock_values(),(300000,299500))
        self.move('h8h7');self.assertEqual(self.session.game.fen().split()[1],'w')
    def test_active_and_paused_games_cannot_be_replaced(self):
        self.start();s=self.session;before=s.game.fen();gid=s.game_id
        for paused in (False,True):
            s.paused=paused
            with self.assertRaises(ValueError): self.prepare(STANDARD_FEN)
            self.assertEqual((s.game.fen(),s.game_id),(before,gid))
    def test_invalid_prepare_preserves_previous_prepared_position(self):
        self.prepare();before=self.session.game.fen();generation=self.session.generation
        with self.assertRaises(ValueError): self.prepare('invalid')
        self.assertEqual(self.session.game.fen(),before);self.assertEqual(self.session.generation,generation)
    def test_terminal_start_saved_atomically_no_clock_or_engine(self):
        for fen,result in [('7k/6Q1/6K1/8/8/8/8/8 b - - 0 1','1-0'),
                           ('7k/5Q2/6K1/8/8/8/8/8 b - - 0 1','1/2-1/2')]:
            self.start(fen,'pvc');s=self.session
            self.assertFalse(s.active);self.assertIsNone(s.search)
            self.assertEqual(self.store.review(s.game_id,0)['fen'],fen)
            self.assertEqual(self.store.review(s.game_id,0)['result'],result)
            with self.assertRaises(ValueError): s.start(True)
    def test_custom_capture_castle_ep_promotion_use_same_commit(self):
        for fen,move in [('r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1','e1c1'),
                         ('4k3/8/8/3pP3/8/8/8/4K3 w - d6 0 2','e5d6'),
                         ('4k3/P7/8/8/8/8/8/4K3 w - - 0 1','a7a8q')]:
            self.start(fen)
            s=self.session;s.on_board(expected_occupancy(fen,move))
            self.assertTrue(s.commit(move,explicit=True))
            self.assertEqual(s.game.move_history,[move]);s.end('*')
    def test_persistence_reopen_and_backward_compatible_traditional(self):
        self.start();self.move('a2a4');s=self.session;gid=s.game_id;s.end('*')
        self.session.prepare('pvp',1,2,'w',0);s.on_board(START_OCCUPANCY);s.check();s.start(True);old=s.game_id;s.end('*')
        with_store=GameStore(self.path)
        try:
            self.assertEqual(with_store.review(gid,0)['fen'],KNIGHT)
            self.assertEqual(with_store.review(gid,1)['move'],'a2a4')
            self.assertEqual(with_store.review(old,0)['fen'],STANDARD_FEN)
            self.assertEqual(with_store.db.execute('PRAGMA user_version').fetchone()[0],2)
        finally:with_store.close()
    def test_coaching_receives_custom_fen_and_legal_moves(self):
        received=[]
        def coach(fen,legal): received.append((fen,legal));return CoachingHint(legal[0],'software fixture')
        self.session.coach_request=coach
        self.start(KNIGHT,'coach')
        self.session.search.result(timeout=1)
        self.assertEqual(received[0][0],KNIGHT)
        self.assertIn('g1f3',received[0][1])
    def test_custom_stockfish_history_uses_actual_starting_fen(self):
        s=self.session
        calls=[]
        class Engine:
            def best_move(self,*args,**kw): calls.append((args,kw));return 'h8h7'
            def close(self): pass
        s.engine_factory=Engine
        self.start(KNIGHT.replace(' w ',' b '),'pvc')
        s.search.result(timeout=1);s.poll_search()
        self.assertEqual(s.computer_move,'h8h7')
        self.assertEqual(calls[0][1]['initial_fen'],KNIGHT.replace(' w ',' b '))
    def test_native_stockfish_emits_fen_history_not_startpos(self):
        # Mock only UCI transport, retaining the production command construction.
        from threading import Lock
        engine=object.__new__(Stockfish)
        engine._transaction=Lock();commands=[]
        engine._ready=lambda *args:None
        engine._send=commands.append
        engine._until=lambda *args:'bestmove g1f3'
        engine.best_move(KNIGHT,['g1f3'],50,[],initial_fen=KNIGHT)
        self.assertIn('position fen '+KNIGHT,commands)
        self.assertFalse(any(c.startswith('position startpos') for c in commands))
    def test_future_diagnostic_uses_separate_store_without_polluting_main_history(self):
        diagnostic_store=GameStore(Path(self.temp.name)/'diagnostic-only.sqlite3')
        diagnostic_store.db.executescript("INSERT INTO players(name) VALUES('Fixture White'); INSERT INTO players(name) VALUES('Fixture Black');")
        diagnostic=GameSession(diagnostic_store,now=lambda:self.t)
        try:
            diagnostic.prepare('pvp',1,2,'w',0,starting_position='custom',fen=KNIGHT)
            diagnostic.connection(True);diagnostic.on_board(occupancy(fen_board(KNIGHT)));diagnostic.check();diagnostic.start(True)
            diagnostic.on_board(expected_occupancy(KNIGHT,'a2a4'));diagnostic.event('MOVE a2a4');diagnostic.end('*')
            self.assertEqual(diagnostic_store.history()['total'],1)
            self.assertEqual(self.store.history()['total'],0)
        finally:diagnostic.close();diagnostic_store.close()
    def test_terminal_start_write_failure_leaves_no_record(self):
        fen='7k/6Q1/6K1/8/8/8/8/8 b - - 0 1'
        self.prepare(fen);s=self.session;s.on_board(occupancy(fen_board(fen)));s.check()
        self.store.db.execute("CREATE TRIGGER fail_start BEFORE INSERT ON games BEGIN SELECT RAISE(ABORT,'isolated failure'); END")
        with self.assertRaises(Exception):s.start(True)
        self.assertFalse(s.active);self.assertIsNone(s.game_id);self.assertEqual(self.store.history()['total'],0)
    def test_engine_worker_receives_start_snapshot_even_after_draft_changes(self):
        seen=[]
        class Engine:
            def best_move(self,*args,**kw):seen.append(kw['initial_fen']);return 'g1f3'
            def close(self):pass
        self.session.engine=Engine()
        self.session.initial_fen=STANDARD_FEN
        self.session._search_move(KNIGHT,['g1f3'],[],KNIGHT)
        self.assertEqual(seen,[KNIGHT])

    def test_core_validation_edit_and_diagnostic_isolation(self):
        core=UiCore(self.store,session=self.session)
        try:
            self.prepare();s=self.session;s.on_board(occupancy(fen_board(KNIGHT)));s.check()
            result=core.handle({'cmd':'position_validate','fen':KNIGHT,'revision':7})
            self.assertTrue(result['valid']);self.assertEqual(result['revision'],7)
            self.assertFalse(core.handle({'cmd':'position_validate','fen':'bad'})['valid'])
            board_at=s.board_at
            core.handle({'cmd':'position_edit'});self.assertFalse(s.ready);self.assertFalse(s.verified)
            self.assertEqual(s.board_at,board_at)
            self.assertTrue(s.fresh())  # Draft edits must not hide current mismatch feedback.
            self.prepare()
            self.assertFalse(s.fresh())  # Preparing the actual game still requires a new scan.
            with self.assertRaises(ValueError):s.start(True)
            self.assertEqual(self.store.history()['total'],0)
            self.assertEqual(core.state()['position_presets'][1]['name'],'Basic Knight Practice')
        finally: core.close()

if __name__=='__main__': unittest.main()
