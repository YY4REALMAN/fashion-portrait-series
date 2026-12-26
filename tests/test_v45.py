"""Run with python tests/test_v45.py. No private photos or network required."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
MODEL = ['--model','assets/guides/A01.png']
ITEM = ['--outfit','assets/guides/A02.png']
SELL = ['--purpose','commerce',*ITEM]


def run(script, *args, ok=True):
    result = subprocess.run([sys.executable,'-B','-X','utf8','scripts/'+script+'.py',*args],
                            cwd=ROOT, capture_output=True, encoding='utf8')
    if (result.returncode == 0) != ok:
        raise AssertionError(result.stderr or result.stdout[:200])
    return result.stdout


def plan(*args):
    return [json.loads(x) for x in run('angles','plan',*args).splitlines()]


class Modes(unittest.TestCase):
    def test_default(self):
        rows=plan(*MODEL,*ITEM,'--seed','7')
        self.assertEqual(len(rows),7)
        self.assertTrue(all((r['purpose'],r['aspect'],r['retouch'])==('portrait','9:16','R02') for r in rows))
        self.assertEqual(len(plan(*MODEL,'--test')),2)

    def test_angles(self):
        rows=plan(*MODEL,'--ids','A01–A07')
        self.assertEqual(len(rows),7)
        self.assertTrue(all(r['mode']=='hybrid' for r in rows))
        self.assertEqual(plan(*MODEL,'--ids','A10','--mode','text')[0]['mode'],'text')

    def test_views(self):
        rows=plan(*SELL,*MODEL,'--back','assets/guides/A03.png','--side','assets/guides/A04.png',
                  '--detail','assets/guides/A05.png')
        self.assertEqual([r['id'] for r in rows],['B%02d'%i for i in range(1,8)])
        self.assertTrue(all(r['aspect']=='3:4' and r['grade']['code']=='C01' and 'substitution' not in r for r in rows))
        for i,key in [(2,'side'),(3,'back'),(5,'detail')]:
            self.assertTrue(any(key in ref['roles'] for ref in rows[i]['references']))
        self.assertEqual(rows[-1]['posture'],'行走')

    def test_fallback(self):
        rows=plan(*SELL)
        self.assertEqual([r['id'] for r in rows if r.get('substitution')],['B03','B04','B06'])
        self.assertEqual([r['id'] for r in plan(*SELL,'--test')],['B02','B06'])
        rows=plan(*ITEM,'--ids','B04-B06','--retouch','R04','--aspect','4:5')
        self.assertTrue(all(r['aspect']=='4:5' for r in rows))
        self.assertIn('商业精修',rows[1]['prompt_core'])
        self.assertIsNone(rows[0]['prompt_core'])
        self.assertEqual(rows[2]['requires_reference'],'detail')

    def test_proof(self):
        for args in (MODEL,SELL):
            rows=plan(*args,'--grade-test')
            self.assertEqual(len(rows),3)
            self.assertEqual(len({r['proof_group'] for r in rows}),1)
        self.assertEqual(plan(*MODEL,'--grade','C04-L2','--count','1')[0]['grade']['level'],'L2')

    def test_invalid_input(self):
        for args in [MODEL+['--purpose','commerce'],MODEL+['--purpose','portrait','--ids','B01'],
                     SELL+['--aspect','0:4'],SELL+['--ids','B08']]:
            run('angles','plan',*args,ok=False)

    def test_review(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'review.json'
            Image.new('RGB',(300,400)).save(path.with_suffix('.png'))
            fields='identity skin left right support kit space grade silhouette anatomy handsFeet gait garment series scale baseline occludedBody source color structure'
            row=dict(version='4.5',shot='B06',variant='test',purpose='commerce',posture='局部',
                     mode='text',file='review.png',grade='C01',status='通过',round=1,
                     issue='',change='',result='',remaining='',checks=dict.fromkeys(fields.split(),'test fixture'))
            def check(ok):
                path.write_text(json.dumps([row]),encoding='utf8')
                run('audit44',path,'--final','--expected','1','--purpose','commerce',ok=ok)
            check(False)
            row['verified']=True
            check(True)
            row['status']='未检查'
            check(False)
            row['status']='必须返修'
            check(False)
            row['status']='通过'
            del row['checks']['scale']
            check(False)


if __name__=='__main__':
    unittest.main()
