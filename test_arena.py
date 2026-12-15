import sys, unittest, tempfile, subprocess, json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/'plugins'/'arena-de-ideias'/'skills'/'arena-de-ideias'))
import arena as a

def batch(s):
    p=s['stage']
    rows={}
    for i,k in enumerate(a.targets(s)):
        v={f:f+' '+k for f in a.FIELDS[p].split()}
        if 'gravidade' in v: v['gravidade']='nenhuma'
        if p in ('notas','comparar'): v['notas']=dict.fromkeys(s['weights'],8)
        if p=='auditoria': v['aprovada']=True
        rows[k]=v
    return rows

class TestArena(unittest.TestCase):
    def test_normal(self): self.run_mode(False)
    def test_pro(self): self.run_mode(True)
    def run_mode(self,pro):
        s=a.new('teste',pro,7,'original')
        self.assertEqual(s['cards'],a.new('teste',pro,7)['cards'])
        self.assertEqual(len(set(tuple(v[1:]) for v in s['cards'].values())),48 if pro else 24)
        sizes=[]
        for _ in range(80):
            b=a.brief(s)
            if s['stage']=='fim': break
            if s['stage']=='critica':
                self.assertEqual(set(s['pairs'].values()),set(s['alive']))
                self.assertTrue(all(k!=v for k,v in s['pairs'].items()))
            if s['stage']=='notas':
                sizes.append(len(s['alive']))
                self.assertNotIn('labels',b)
            a.submit(s,batch(s))
            s=json.loads(json.dumps(s))
        self.assertEqual(sizes,([48] if pro else [])+[24,12,6,3])
        self.assertEqual(s['winner'],'original')
        self.assertEqual(b['resultado'],'original')
        self.assertTrue(a.summary(s)['cortes'][0]['repescagem'])
    def test_invalid(self):
        s=a.new('teste')
        with self.assertRaises(ValueError): a.submit(s,{'C01':{}})
        with self.assertRaises(ValueError): a.new('teste',weights={'x':3})
        with self.assertRaises(ValueError): a.grade(s,{'notas':dict.fromkeys(s['weights'],11)})
        with self.assertRaises(ValueError): json.loads('{"x":1,"x":2}',object_pairs_hook=a.unique)
        self.assertEqual(a.grade(s,{'notas':dict.fromkeys(s['weights'],9),'gravidade':'grave'}),7.5)
    def test_fatal(self):
        s=a.new('teste')
        while s['stage']!='notas': a.submit(s,batch(s))
        rows=batch(s)
        for r in rows.values(): r['gravidade']='fatal'
        a.submit(s,rows)
        self.assertEqual(s['stage'],'bloqueada')
    def test_audit(self):
        s=a.new('teste')
        while s['stage']!='auditoria': a.submit(s,batch(s))
        rows=batch(s)
        rows['final']['aprovada']=False
        a.submit(s,rows)
        self.assertEqual(s['stage'],'correcao')
        a.submit(s,batch(s))
        a.submit(s,batch(s))
        self.assertEqual(s['stage'],'fim')
    def test_restart(self):
        with tempfile.TemporaryDirectory() as d:
            def cli(*args,data={},ok=True):
                r=subprocess.run([sys.executable,'-B',a.__file__,d+'/test.db',*args],input=json.dumps(data,ensure_ascii=False),encoding='utf-8',capture_output=True)
                self.assertEqual(r.returncode==0,ok,r.stderr)
                if ok:return json.loads(r.stdout)
            cli('init',data={'task':'Ação e revisão 🏆'})
            row={'C01':batch(a.new('teste'))['C01']}
            cli('submit','--stage','0-proposta',data=row)
            cli('submit','--stage','0-proposta',data=row,ok=False)
            cli('submit','--stage','4-notas',data=row,ok=False)
            self.assertEqual(len(cli('next')['pendentes']),23)
            cli('init',data={'task':'outro'},ok=False)
            self.assertEqual(cli('export')['task'],'Ação e revisão 🏆')
if __name__=='__main__':unittest.main()
