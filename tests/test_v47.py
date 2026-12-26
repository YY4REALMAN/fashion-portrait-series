"""Use only public composition diagrams for CLI regression tests."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
IMAGE = 'assets/guides/A01.png'


def run(script, *args, ok=True):
    p = subprocess.run([sys.executable,'-X','utf8','-B','scripts/'+script+'.py',*args],
                       cwd=ROOT, capture_output=True, encoding='utf8')
    if (p.returncode == 0) != ok:
        raise AssertionError(p.stderr or p.stdout[:100])
    return [json.loads(line) for line in p.stdout.splitlines()]


class Cinema(unittest.TestCase):
    def test_series(self):
        group = run('angles','plan','--model',IMAGE,'--space','日落')
        self.assertEqual(len(group),7)
        self.assertTrue(all(r['cinema']['style']=='M06' for r in group))
        shot = run('angles','plan','--model',IMAGE,'--test','--cinema','M05',
                   '--cinema-level','M-L3','--grade','C04-L1')
        self.assertEqual(len(shot),2)
        self.assertEqual(shot[0]['grade']['level'],'L1')
        self.assertEqual(shot[0]['cinema']['intensity'],'M-L3')
        self.assertIn('高反差电影感',shot[0]['prompt_core'])

    def test_guardrails(self):
        rows = run('angles','plan','--outfit',IMAGE,'--ids','B02','B04')
        self.assertEqual(rows[0]['cinema']['intensity'],'M-L1')
        self.assertIsNone(rows[1]['prompt_core'])
        for flag in (['--grade-test'],['--cinema-level','M-L0']):
            rows = run('angles','plan','--model',IMAGE,*flag)
            self.assertTrue(all(not r['cinema']['direction'] for r in rows))

    def test_master(self):
        proofs = run('cinema47',IMAGE)
        self.assertEqual(len({r['style'] for r in proofs}),3)
        self.assertEqual({r['sha256'] for r in proofs},{hashlib.sha256((ROOT/IMAGE).read_bytes()).hexdigest()})
        self.assertEqual([r['intensity'] for r in run('cinema47',IMAGE,'--cinema','M05')],
                         ['M-L1','M-L2','M-L3'])
        rows = run('cinema47',IMAGE,'--proof','M01-L0','M04-L2')
        self.assertEqual([r['action'] for r in rows],['copy-master','edit-master'])
        for args in [('M07',), ('M01-L0','M03-L0'), ('M04-L5',)]:
            run('cinema47',IMAGE,'--proof',*args,ok=False)


if __name__ == '__main__':
    unittest.main()
