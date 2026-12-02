import datetime as dt
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
import generate

ART_BLOB_2015='4230e87fac2b567be4f47560b0e1ed92fc1600d4'  # hello-world.svg as preserved at 39d3de6

def make_repo(root):
    """Create a local clone whose origin/master matches its own master."""
    repo=Path(root)/'repo'
    origin=Path(root)/'origin.git'
    repo.mkdir()
    origin.mkdir()
    generate.git(repo,'init','-q','-b','master')
    generate.git(origin,'init','-q','--bare','-b','master')
    generate.git(repo,'config','user.name','Synthetic Art Test')
    generate.git(repo,'config','user.email','test@example.invalid')
    generate.git(repo,'config','commit.gpgsign','false')
    generate.git(repo,'commit','-q','--allow-empty','-m','Synthetic art pixel [1995-01-05] — existing legacy art must survive')
    generate.git(repo,'remote','add','origin',str(origin))
    generate.git(repo,'push','-q','-u','origin','master')
    return repo

class DesignTests(unittest.TestCase):
    def test_manifest_for_2021(self):
        self.assertEqual(generate.YEAR, 2021)
        self.assertEqual(generate.GRID_START, dt.date(2020, 12, 27))
        self.assertEqual(generate.ART_START, dt.date(2021, 2, 7))
        self.assertEqual(generate.DESIGN_ID, 'hello-world-2021-02-07-v1')
        entries=generate.design()
        self.assertEqual(len(entries),98)
        self.assertEqual(entries[0]['date'],'2021-02-07')
        self.assertEqual(entries[-1]['date'],'2021-12-01')
        self.assertEqual(len({e['date'] for e in entries}),len(entries))
        self.assertEqual(entries,sorted(entries,key=lambda e:e['date']))
        for e in entries:
            self.assertEqual(e['commits'],1)
            self.assertEqual(dt.date.fromisoformat(e['date']),generate.GRID_START+dt.timedelta(days=e['week']*7+e['weekday']))
            self.assertLess(e['week'],53)
        data=json.loads(Path(__file__).with_name('dates.json').read_text())
        self.assertEqual(data['year'], generate.YEAR)
        self.assertEqual(data['entries'],entries)
        self.assertEqual(data['design_id'],generate.DESIGN_ID)
        self.assertEqual(dt.date.fromisoformat(entries[0]['date']).weekday(),6)
        self.assertTrue(all(e['date'].startswith('2021-') for e in entries))
        self.assertTrue(all(e['kind']!='start-marker' for e in entries))
        self.assertIn('2021', generate.svg(entries))
        self.assertNotIn('2015', generate.svg(entries))
        self.assertEqual(Path(__file__).with_name('hello-world.svg').read_text(),generate.svg(entries))

    def test_archive_is_byte_exact_copy_of_2015_preview(self):
        here=Path(__file__).parent
        self.assertEqual(generate.git(here,'hash-object','archive/hello-world-2015.svg'),ART_BLOB_2015)
        self.assertIn('2015', (here/'archive'/'hello-world-2015.svg').read_text(encoding='utf-8'))

    def test_git_executable_runs(self):
        version=subprocess.check_output([generate.git_executable(),'--version'],text=True).strip()
        self.assertTrue(version.startswith('git version'))

    def test_history_and_duplicate_protection(self):
        with tempfile.TemporaryDirectory() as root:
            repo=make_repo(root)
            original=generate.git(repo,'rev-parse','HEAD')
            generate.append_history(repo,generate.design())
            self.assertEqual(generate.git(repo,'rev-list','--count','HEAD'),'99')
            self.assertEqual(generate.git(repo,'rev-parse','HEAD~98'),original)
            records=generate.git(repo,'log','--reverse','--format=%aI|%cI|%G?',original+'..HEAD').replace('Z','+00:00').splitlines()
            expected=[e['timestamp']+'|'+e['timestamp']+'|N' for e in generate.design()]
            self.assertEqual(records,expected)
            self.assertEqual(generate.git(repo,'log','--reverse','--format=%an <%ae>|%cn <%ce>',original+'..HEAD').splitlines()[0],
                             'Synthetic Art Test <test@example.invalid>|Synthetic Art Test <test@example.invalid>')
            with self.assertRaises(SystemExit):
                generate.append_history(repo,generate.design())
            self.assertEqual(generate.git(repo,'rev-list','--count','HEAD'),'99')
            self.assertEqual(generate.git(repo,'status','--porcelain'),'')

    def test_refuses_dirty_tree_and_wrong_branch(self):
        with tempfile.TemporaryDirectory() as root:
            repo=make_repo(root)
            (repo/'pending.txt').write_text('uncommitted',encoding='utf-8')
            with self.assertRaises(SystemExit):
                generate.append_history(repo,generate.design())
            self.assertEqual(generate.git(repo,'rev-list','--count','HEAD'),'1')
            (repo/'pending.txt').unlink()
            generate.git(repo,'switch','-q','-c','feature')
            with self.assertRaises(SystemExit):
                generate.append_history(repo,generate.design())
            self.assertEqual(generate.git(repo,'rev-list','--count','HEAD'),'1')

    def test_refuses_branch_behind_origin(self):
        with tempfile.TemporaryDirectory() as root:
            repo=make_repo(root)
            generate.git(repo,'commit','-q','--allow-empty','-m','commit that will exist only on origin')
            generate.git(repo,'push','-q','origin','master')
            generate.git(repo,'reset','-q','--hard','HEAD~1')
            self.assertEqual(generate.git(repo,'rev-list','--count','HEAD..origin/master'),'1')
            with self.assertRaises(SystemExit) as caught:
                generate.append_history(repo,generate.design())
            self.assertIn('behind',str(caught.exception))
            self.assertEqual(generate.git(repo,'rev-list','--count','HEAD'),'1')

    def test_refuses_without_remote_branch(self):
        with tempfile.TemporaryDirectory() as root:
            repo=Path(root)/'repo'
            repo.mkdir()
            generate.git(repo,'init','-q','-b','master')
            generate.git(repo,'config','user.name','Synthetic Art Test')
            generate.git(repo,'config','user.email','test@example.invalid')
            generate.git(repo,'config','commit.gpgsign','false')
            with self.assertRaises(SystemExit) as caught:
                generate.append_history(repo,generate.design())
            self.assertIn('origin/master',str(caught.exception))
            self.assertEqual(generate.git(repo,'rev-list','--count','--all'),'0')

    def test_missing_identity_gives_plain_message(self):
        with tempfile.TemporaryDirectory() as root:
            repo=make_repo(root)
            generate.git(repo,'config','user.name','')
            generate.git(repo,'config','user.email','')
            self.assertEqual(generate.config_value(repo,'user.email'),'')
            with self.assertRaises(SystemExit) as caught:
                generate.append_history(repo,generate.design())
            self.assertIn('identity',str(caught.exception))
            self.assertEqual(generate.git(repo,'rev-list','--count','HEAD'),'1')

if __name__=='__main__': unittest.main()
