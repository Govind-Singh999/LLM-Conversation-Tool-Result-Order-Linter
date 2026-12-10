import unittest, subprocess, sys, json, tempfile
from pathlib import Path
from main import analyze

def example(): return json.loads(Path('examples/input.json').read_text(encoding='utf-8'))

class Tests(unittest.TestCase):
    def test_valid(self):
        self.assertTrue(analyze(example())['valid_so_far'])
    def test_next(self):
        self.assertEqual(analyze(example())['next_role'],'user')
    def test_pending(self):
        p=example(); p['messages']=p['messages'][:3]; self.assertEqual(analyze(p)['pending_results'],2)
    def test_orphan(self):
        self.assertFalse(analyze({'messages':[{'role':'tool','call_id':'a'}]})['valid_so_far'])
    def test_late_system(self):
        self.assertFalse(analyze({'messages':[{'role':'user'},{'role':'system'}]})['valid_so_far'])
    def test_early_turn(self):
        p=example(); p['messages']=p['messages'][:3]+[{'role':'user'}]; self.assertFalse(analyze(p)['valid_so_far'])
    def test_reused(self):
        p=example(); p['messages']+= [{'role':'user'},{'role':'assistant','calls':['a']}]; self.assertEqual(analyze(p)['violations'][0]['reason'],'reused_call_id')
    def test_duplicate(self):
        with self.assertRaises(ValueError): analyze({'messages':[{'role':'user'},{'role':'assistant','calls':['a','a']}]})
    def test_cli_demo(self):
        r=subprocess.run([sys.executable,'main.py','examples/input.json'],capture_output=True,encoding='utf-8',env={**__import__('os').environ,'PYTHONIOENCODING':'utf-8'})
        self.assertEqual(r.returncode,0,r.stderr)
        self.assertEqual(json.loads(r.stdout),json.loads(Path('examples/output.json').read_text(encoding='utf-8')))
    def test_cli_bad_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            f=Path(tmp)/'bad.json'; f.write_text('{')
            r=subprocess.run([sys.executable,'main.py',str(f)],capture_output=True,text=True)
            self.assertEqual(r.returncode,2)
            self.assertEqual(r.stdout,'')
