"""Real rules and atomic temporary-file persistence; no hardware or production data."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from position_presets import PRESETS,validate_position
from user_position_presets import UserPositionPresets,PresetStorageError,MAX_PRESETS
from game_store import GameStore
from ui_service import UiCore

FEN=PRESETS[1]['fen']
ADVANCED='r3k2r/8/8/3pP3/8/8/8/R3K2R w KQkq d6 0 17'
BLACK='r3k2r/8/8/8/3Pp3/8/8/R3K2R b KQkq d3 0 23'


class PresetFileTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.path=Path(self.temp.name)/'data/position_presets.json'
        self.store=UserPositionPresets(self.path)
    def tearDown(self):self.temp.cleanup()
    def test_missing_file_is_empty_and_read_does_not_create_it(self):
        self.assertFalse(self.path.exists());self.assertEqual(self.store.page('user')['total'],0)
        self.assertFalse(self.path.exists());self.assertFalse(self.store.error)
    def test_save_valid_position_and_load_after_restart(self):
        p=self.store.save('My Knight',FEN)
        page=UserPositionPresets(self.path).page('user')
        self.assertEqual(page['presets'][0]['fen'],FEN)
        self.assertEqual(page['presets'][0]['id'],p['id'])
        self.assertEqual(page['presets'][0]['piece_count'],4)
        self.assertEqual(page['presets'][0]['starting_player'],'w')
    def test_imported_fen_preserves_all_six_fields_and_black_turn(self):
        for i,fen in enumerate((ADVANCED,BLACK,FEN.replace('0 1','29 38'))):
            imported=validate_position(fen)['fen']
            self.store.save('Imported '+str(i),imported)
        actual=UserPositionPresets(self.path).page('user')['presets']
        self.assertEqual([p['fen'] for p in actual],[ADVANCED,BLACK,FEN.replace('0 1','29 38')])
        self.assertEqual(actual[1]['starting_player'],'b')
    def test_invalid_fen_is_rejected_without_file_creation(self):
        for fen in ('bad','8/8/8/8/8/8/8/8 w - - 0 1',None):
            with self.assertRaises(ValueError):self.store.save('Invalid',fen)
        self.assertFalse(self.path.exists())
    def test_rename_delete_and_confirmation(self):
        p=self.store.save('Original',ADVANCED)
        renamed=self.store.rename(p['id'],'Renamed')
        self.assertEqual(renamed['fen'],ADVANCED)
        with self.assertRaises(ValueError):self.store.delete(p['id'])
        self.assertEqual(UserPositionPresets(self.path).page('user')['total'],1)
        self.store.delete(p['id'],confirmed=True)
        self.assertEqual(UserPositionPresets(self.path).page('user')['total'],0)
    def test_duplicate_names_never_overwrite_and_names_trim(self):
        p=self.store.save(' Practice ',FEN);before=self.path.read_bytes()
        for name in ('Practice','practice',' PRACTICE '):
            with self.assertRaises(ValueError):self.store.save(name,ADVANCED)
        self.assertEqual(self.path.read_bytes(),before)
        self.assertEqual(p['name'],'Practice')
        self.assertEqual(self.store.rename(p['id'],'PRACTICE')['fen'],FEN)
    def test_invalid_names_and_builtin_name_collisions(self):
        for name in ('','   ','x'*25,'Chinese 棋','bad\nname',None,PRESETS[1]['name']):
            with self.assertRaises(ValueError):self.store.save(name,FEN)
        self.assertFalse(self.path.exists())
    def test_save_edited_position_as_new_keeps_original(self):
        a=self.store.save('Original',FEN)
        b=self.store.save('Black turn',FEN.replace(' w ',' b '))
        self.assertNotEqual(a['id'],b['id'])
        self.assertEqual([p['fen'] for p in self.store.page('user')['presets']],[FEN,FEN.replace(' w ',' b ')])
    def test_builtin_protected_and_catalog_unchanged(self):
        before=[dict(p) for p in PRESETS]
        self.store.save('My own',FEN)
        for builtin in PRESETS:
            with self.assertRaisesRegex(ValueError,'Built-in'):self.store.rename(builtin['id'],'Changed')
            with self.assertRaisesRegex(ValueError,'Built-in'):self.store.delete(builtin['id'],confirmed=True)
        self.assertEqual(list(PRESETS),before)
        self.assertTrue(all(p['builtin'] for p in self.store.page('builtin')['presets']))
    def test_rename_duplicate_preserves_both_entries(self):
        a=self.store.save('First',FEN);self.store.save('Second',BLACK)
        before=self.path.read_bytes()
        for name in ('second',PRESETS[1]['name']):
            with self.assertRaises(ValueError):self.store.rename(a['id'],name)
        self.assertEqual(before,self.path.read_bytes())
    def test_atomic_replace_failure_keeps_previous_data_and_removes_temp_file(self):
        self.store.save('Original',FEN);before=self.path.read_bytes()
        with patch('user_position_presets.os.replace',side_effect=OSError('disk failure')):
            with self.assertRaises(PresetStorageError):self.store.save('New',BLACK)
        self.assertEqual(before,self.path.read_bytes())
        self.assertFalse(list(self.path.parent.glob('.position-presets-*.tmp')))
        self.assertEqual(UserPositionPresets(self.path).page('user')['total'],1)
    def test_file_sync_failure_keeps_previous_record(self):
        self.store.save('Original',FEN);before=self.path.read_bytes()
        with patch('user_position_presets.os.fsync',side_effect=OSError('sync failure')):
            with self.assertRaises(PresetStorageError):self.store.rename(self.store.items[0]['id'],'Changed')
        self.assertEqual(before,self.path.read_bytes())
    def test_directory_sync_failure_is_reported_as_uncertain_durability(self):
        import os
        real_sync=os.fsync;calls=[]
        def sync(fd):
            calls.append(fd)
            if len(calls)==2:raise OSError('directory sync failure')
            return real_sync(fd)
        with patch('user_position_presets.os.fsync',side_effect=sync):
            with self.assertRaisesRegex(PresetStorageError,'durability'):self.store.save('New',FEN)
        self.assertEqual(UserPositionPresets(self.path).page('user')['presets'][0]['name'],'New')
    def test_corrupt_data_blocks_writes_without_overwriting_original(self):
        self.path.parent.mkdir()
        for raw in (b'{ broken',b'{"version":2,"presets":[]}',b'[]',b'\xff'):
            self.path.write_bytes(raw);store=UserPositionPresets(self.path)
            self.assertTrue(store.error)
            self.assertTrue(store.page('builtin')['presets'])
            with self.assertRaises(PresetStorageError):store.save('New',FEN)
            self.assertEqual(self.path.read_bytes(),raw)
    def test_invalid_stored_positions_duplicate_names_and_ids_are_blocked(self):
        a=self.store.save('First',FEN);b=self.store.save('Second',BLACK)
        for bad in ([dict(a,fen='bad')], [dict(a,fen=None)], [a,dict(b,name='first')], [a,dict(b,id=a['id'])]):
            raw=json.dumps({'version':1,'presets':bad}).encode();self.path.write_bytes(raw)
            store=UserPositionPresets(self.path);self.assertTrue(store.error)
            with self.assertRaises(PresetStorageError):store.rename(a['id'],'Changed')
            self.assertEqual(self.path.read_bytes(),raw)
    def test_read_error_is_reported_and_builtin_remains_available(self):
        with patch.object(Path,'open',side_effect=PermissionError('denied')):
            store=UserPositionPresets(self.path)
            self.assertTrue(store.error);self.assertEqual(store.page('builtin')['total'],len(PRESETS))
    def test_separate_store_instances_reload_before_mutating(self):
        other=UserPositionPresets(self.path)
        a=self.store.save('First',FEN);b=other.save('Second',BLACK)
        self.store.rename(a['id'],'First updated')
        self.assertEqual([p['id'] for p in UserPositionPresets(self.path).items],[a['id'],b['id']])
    def test_pagination_and_invalid_library_requests(self):
        for i in range(6):self.store.save('Position '+str(i),FEN)
        self.assertEqual(len(self.store.page('user')['presets']),4)
        self.assertEqual(len(self.store.page('user',4)['presets']),2)
        self.assertEqual(self.store.page('user',999)['offset'],4)
        for section,offset in (('bad',0),('user',-1),('user',True)):
            with self.assertRaises(ValueError):self.store.page(section,offset)
    def test_library_capacity_failure_preserves_previous(self):
        self.store.save('First',FEN);before=self.path.read_bytes()
        with patch('user_position_presets.MAX_PRESETS',1):
            with self.assertRaisesRegex(ValueError,'full'):self.store.save('Second',FEN)
        self.assertEqual(before,self.path.read_bytes())


class CorePresetTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.db=GameStore(Path(self.temp.name)/'players.sqlite3')
        self.core=UiCore(self.db)
    def tearDown(self):self.core.close();self.db.close();self.temp.cleanup()
    def call(self,cmd,**kwargs):return self.core.handle(dict(cmd=cmd,request_id=42,**kwargs))
    def test_save_without_hardware_or_game_and_no_database_or_session_mutation(self):
        before='\n'.join(self.db.db.iterdump());session=self.core.session
        accepted=(session.game,session.game_id,session.ready,session.active,session.paused,session.clock_values())
        session.tick_clock_only=lambda:self.fail('Preset operation changed game clocks')
        result=self.call('preset_save',name='Offline',fen=ADVANCED)
        self.assertTrue(result['success']);self.assertEqual(result['request_id'],42)
        self.assertIsNone(self.core.link)
        self.assertEqual(before,'\n'.join(self.db.db.iterdump()))
        self.assertEqual(accepted,(session.game,session.game_id,session.ready,session.active,session.paused,session.clock_values()))
        listed=self.call('preset_list',section='user')
        self.assertEqual(listed['presets'][0]['fen'],ADVANCED)
        self.assertEqual(self.core.presets.path,self.db.path.parent/'position_presets.json')
    def test_service_recreation_keeps_presets(self):
        self.assertTrue(self.call('preset_save',name='Retained',fen=FEN)['success'])
        self.core.close();self.core=UiCore(self.db)
        self.assertEqual(self.call('preset_list',section='user')['presets'][0]['name'],'Retained')
    def test_api_errors_do_not_raise_or_overwrite_and_delete_requires_confirmation(self):
        p=self.call('preset_save',name='Position',fen=FEN)
        self.assertFalse(self.call('preset_save',name='Position',fen=BLACK)['success'])
        self.assertFalse(self.call('preset_save',name='Invalid',fen='bad')['success'])
        self.assertFalse(self.call('preset_delete',id=p['id'])['success'])
        self.assertTrue(self.call('preset_rename',id=p['id'],name='Renamed')['success'])
        self.assertTrue(self.call('preset_delete',id=p['id'],confirmed=True)['success'])
        self.assertEqual(self.call('preset_list',section='user')['total'],0)
    def test_save_and_delete_do_not_change_physical_verification_gate(self):
        s=self.core.session
        s.ready=True;s.verified=True
        p=self.call('preset_save',name='Independent',fen=FEN)
        self.assertTrue(s.ready);self.assertTrue(s.verified)
        self.call('preset_delete',id=p['id'],confirmed=True)
        self.assertTrue(s.ready);self.assertTrue(s.verified)
        with self.assertRaises(ValueError):s.start(True)  # Still no prepared/connected matching board.


if __name__=='__main__':unittest.main()
