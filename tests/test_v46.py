"""Synthetic notebook checks. Run from the repository root."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts' / 'learn.py'


class Notebook(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.project = Path(tmp.name)
        self.item = ['--kind','preference','--note','示例','--evidence','synthetic','--action','check']

    def call(self, *args, ok=True):
        r = subprocess.run([sys.executable,'-X','utf8',str(SCRIPT),*args,'--project',str(self.project)],
                           capture_output=True, encoding='utf8')
        self.assertEqual(r.returncode == 0, ok, r.stderr)
        if ok:
            return json.loads(r.stdout)

    def test_scope_and_history(self):
        query = ['context','--scope','portrait']
        self.assertEqual(self.call(*query), [])
        self.assertFalse((self.project/'.fashion-learning').exists())
        self.call('add',*self.item,'--state','hypothesis')
        r = self.call('add',*self.item,'--scope','portrait','--state','confirmed')
        self.assertEqual([x['id'] for x in self.call(*query)], [r['id']])
        self.assertFalse(self.call('context','--scope','commerce'))
        self.call('add',*self.item,'--state','retired','--replaces',r['id'])
        self.assertFalse(self.call(*query))
        self.assertEqual(len(list(self.project.glob('.fashion-learning/records/*.json'))),3)

    def test_assets(self):
        asset = self.project/'sample.txt'
        asset.write_bytes(b'example')
        args = ['add',*self.item,'--asset',str(asset)]
        self.call(*args)
        self.call(*args)
        self.assertEqual(len(list(self.project.glob('.fashion-learning/materials/*'))),1)
        self.assertEqual(self.call('summary')['total'],2)
        self.call('add',*self.item,'--kind','case','--state','tested',ok=False)
        self.call('add',*self.item,'--kind','case','--state','tested','--test','synthetic comparison')
        self.assertEqual(len(self.call('context','--scope','commerce')),1)

    def test_git(self):
        (self.project/'.git').write_text('gitdir: test')
        self.call('add',*self.item,ok=False)
        self.assertFalse((self.project/'.fashion-learning').exists())


if __name__ == '__main__':
    unittest.main()
